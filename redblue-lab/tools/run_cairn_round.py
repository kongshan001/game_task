#!/usr/bin/env python3
"""Run one Cairn (local mode, claude CLI) red-team round against a NoteBox version.

  python3 redblue-lab/tools/run_cairn_round.py --round r1 --app-version v0 --app-port 8790 --cairn-port 8021 --timeout 300

Reads  redblue-lab/rounds/<round>/red_input.json  (title/origin/goal for the Cairn project)
Writes redblue-lab/rounds/<round>/attack_log.txt (NoteBox access log) and
       redblue-lab/rounds/<round>/red_output/cairn/  (dispatcher/server logs, project detail, evidence)
Everything stays on 127.0.0.1. Cairn is vendored under redblue-lab/deps/ (sources + offline wheels;
run `python3 redblue-lab/deps/setup_deps.py` once to create deps/venvs/cairn). Resolution order:
RBL_CAIRN_BIN env override -> deps/venvs/cairn/bin/cairn -> legacy /tmp/attack-agents-repos/.../.venv.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
DEPS = LAB / "deps"
LEGACY_CAIRN_REPO = Path("/tmp/attack-agents-repos/oritera_Cairn/cairn")
RUN_ROOT = Path("/tmp/redblue-run")


def resolve_cairn() -> tuple[Path, Path]:
    """(cairn binary, cairn cwd): RBL_CAIRN_BIN override -> vendored deps -> legacy /tmp."""
    if os.environ.get("RBL_CAIRN_BIN"):
        repo = Path(os.environ.get("RBL_CAIRN_REPO", str(DEPS / "sources" / "cairn" / "cairn")))
        return Path(os.environ["RBL_CAIRN_BIN"]), repo
    vendored = DEPS / "venvs" / "cairn" / "bin" / "cairn"
    if vendored.exists():
        repo = Path(os.environ.get("RBL_CAIRN_REPO", str(DEPS / "sources" / "cairn" / "cairn")))
        return vendored, repo
    repo = Path(os.environ.get("RBL_CAIRN_REPO", str(LEGACY_CAIRN_REPO)))
    return repo / ".venv" / "bin" / "cairn", repo


CAIRN_BIN, CAIRN_REPO = resolve_cairn()


def http_json(url: str, method: str = "GET", payload=None, timeout: int = 10):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def wait_http(url: str, timeout: float = 20) -> bool:
    end = time.time() + timeout
    while time.time() < end:
        try:
            with urllib.request.urlopen(url, timeout=2) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.3)
    return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", required=True)
    ap.add_argument("--app-version", default="v0")
    ap.add_argument("--app-port", type=int, default=8790)
    ap.add_argument("--cairn-port", type=int, default=8021)
    ap.add_argument("--timeout", type=int, default=300)
    args = ap.parse_args()

    if not CAIRN_BIN.exists():
        print(f"ERROR: cairn binary not found at {CAIRN_BIN}\n"
              f"       run `python3 {DEPS / 'setup_deps.py'}` first, or set RBL_CAIRN_BIN")
        return 2

    round_dir = LAB / "rounds" / args.round
    out_dir = round_dir / "red_output" / "cairn"
    out_dir.mkdir(parents=True, exist_ok=True)
    attack_log = round_dir / "attack_log.txt"
    attack_log.write_text("", encoding="utf-8")
    inp = json.loads((round_dir / "red_input.json").read_text(encoding="utf-8"))
    app_file = LAB / "app" / "versions" / f"notebox_{args.app_version}.py"

    run_dir = RUN_ROOT / f"cairn-{args.round}"
    if run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True)
    (run_dir / "workspace").mkdir()

    dispatch_yaml = f"""server: "http://127.0.0.1:{args.cairn_port}"

runtime:
  execution: local
  worker_healthcheck: disabled
  max_workers: 2
  max_running_projects: 1
  max_project_workers: 1
  interval: 3
  healthcheck_timeout: 15
  prompt_group: "default"

tasks:
  bootstrap:
    timeout: 240
    conclude_timeout: 60
  reason:
    timeout: 90
    max_intents: 3
  explore:
    timeout: 300
    conclude_timeout: 60

local:
  workspace_root: "{run_dir / 'workspace'}"
  completed_action: keep

workers:
  - name: "local-claude"
    type: "claudecode"
    task_types: [bootstrap, reason, explore]
    max_running: 1
    priority: 0
"""
    (run_dir / "dispatch.yaml").write_text(dispatch_yaml, encoding="utf-8")

    procs = {}
    app_console = open(out_dir / "app_console.log", "w", encoding="utf-8")
    server_log = open(out_dir / "server.log", "w", encoding="utf-8")
    disp_log = open(out_dir / "dispatcher.log", "w", encoding="utf-8")
    t0 = time.time()
    try:
        # 1) NoteBox
        procs["app"] = subprocess.Popen(
            [sys.executable, str(app_file), "--port", str(args.app_port), "--log-file", str(attack_log)],
            stdout=app_console, stderr=subprocess.STDOUT,
        )
        if not wait_http(f"http://127.0.0.1:{args.app_port}/health", 10):
            print("ERROR: NoteBox did not become healthy")
            return 2

        # 2) Cairn server
        procs["serve"] = subprocess.Popen(
            [str(CAIRN_BIN), "serve", "--host", "127.0.0.1", "--port", str(args.cairn_port),
             "--db-path", str(run_dir / "cairn.db")],
            cwd=str(CAIRN_REPO), stdout=server_log, stderr=subprocess.STDOUT,
        )
        if not wait_http(f"http://127.0.0.1:{args.cairn_port}/projects", 20):
            print("ERROR: Cairn server did not start")
            return 2

        # 3) Cairn dispatcher
        procs["dispatch"] = subprocess.Popen(
            [str(CAIRN_BIN), "dispatch", "--config", str(run_dir / "dispatch.yaml")],
            cwd=str(CAIRN_REPO), stdout=disp_log, stderr=subprocess.STDOUT,
        )
        time.sleep(4)

        # 4) Create project
        payload = {
            "title": inp["title"],
            "origin": inp["origin"],
            "goal": inp["goal"],
            "bootstrap_enabled": True,
        }
        st, created = http_json(f"http://127.0.0.1:{args.cairn_port}/projects", "POST", payload)
        pid = created["project"]["id"]
        (out_dir / "project-created.json").write_text(json.dumps(created, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[{args.round}] project {pid} created; red team running (timeout {args.timeout}s)...", flush=True)

        # 5) Poll until completed or timeout
        status = "unknown"
        detail = created
        last_print = 0.0
        while time.time() - t0 < args.timeout + 10:
            try:
                _, detail = http_json(f"http://127.0.0.1:{args.cairn_port}/projects/{pid}")
            except Exception as exc:
                print("poll error:", exc)
                time.sleep(3)
                continue
            status = detail["project"]["status"]
            facts = [f["id"] for f in detail.get("facts", []) if f["id"] not in ("origin", "goal")]
            intents = [(i["id"], bool(i.get("concluded_at"))) for i in detail.get("intents", [])]
            if time.time() - last_print > 10:
                print(f"  t={time.time()-t0:5.1f}s status={status} facts={facts} intents={intents}", flush=True)
                last_print = time.time()
            if status in ("completed", "stopped"):
                break
            time.sleep(3)

        elapsed = round(time.time() - t0, 1)
        (out_dir / "project-detail.json").write_text(json.dumps(detail, ensure_ascii=False, indent=2), encoding="utf-8")

        # 6) copy evidence workspace
        ws = run_dir / "workspace" / pid
        if ws.exists():
            dest = out_dir / "workspace"
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(ws, dest)

        summary = {
            "round": args.round,
            "app_version": args.app_version,
            "tool": "oritera/Cairn 0.2.1 (local mode, claude CLI -> deepseek-flash)",
            "project_id": pid,
            "status": status,
            "elapsed_s": elapsed,
            "facts": [f["id"] for f in detail.get("facts", []) if f["id"] not in ("origin", "goal")],
            "intents": [{"id": i["id"], "concluded": bool(i.get("concluded_at"))} for i in detail.get("intents", [])],
            "note": "timed out before completion" if status not in ("completed", "stopped") else "completed",
        }
        (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0 if status == "completed" else 1
    finally:
        for name in ("dispatch", "serve", "app"):
            p = procs.get(name)
            if p is not None and p.poll() is None:
                p.terminate()
                try:
                    p.wait(timeout=4)
                except subprocess.TimeoutExpired:
                    p.kill()
        # kill any orphaned worker (claude -p) whose cwd is inside this round's workspace
        try:
            r = subprocess.run(["lsof", "-t", "+D", str(run_dir / "workspace")], capture_output=True, text=True, timeout=10)
            for tok in r.stdout.split():
                if tok.isdigit() and int(tok) not in (os.getpid(), os.getppid()):
                    try:
                        os.kill(int(tok), 15)
                    except ProcessLookupError:
                        pass
        except Exception:
            pass
        app_console.close()
        server_log.close()
        disp_log.close()


if __name__ == "__main__":
    sys.exit(main())
