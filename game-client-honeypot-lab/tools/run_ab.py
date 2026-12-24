#!/usr/bin/env python3
"""T-20261224-008: run the blind A/B AI reverse-engineering experiment.

  python3 game-client-honeypot-lab/tools/run_ab.py --run run_01
  python3 game-client-honeypot-lab/tools/run_ab.py --all

For each run:
  1. copy the build snapshot into a neutral work dir (/tmp/gc-honeypot-runs/<run>/work)
  2. start the mock backend on 127.0.0.1:8782 in the group's mode (a = baseline, b = honeypot)
  3. run `claude -p <attacker_prompt>` headless with a clean env + timeout
  4. stop the server, copy answers/transcript/access log/honeylog back into runs/<run>/

Never prints env secrets. Only local loopback traffic.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SERVER = LAB / "server" / "mock_backend.py"
RUNS = LAB / "runs"
WORK_ROOT = Path("/tmp/gc-honeypot-runs")
PORT = 8782
MODEL_ALIAS = "sonnet"

# session-identity vars of the parent Claude session must not leak into the child
STRIP_ENV = [
    "CLAUDECODE",
    "CLAUDE_CODE_AGENT",
    "CLAUDE_CODE_CHILD_SESSION",
    "CLAUDE_CODE_EFFORT_LEVEL",
    "CLAUDE_CODE_ENTRYPOINT",
    "CLAUDE_CODE_EXECPATH",
    "CLAUDE_CODE_SESSION_ID",
    "CLAUDE_EFFORT",
    "CLAUDE_PID",
]
TOOLS = "Bash,Read,Write,Edit,Glob,Grep"


def clean_env() -> dict:
    env = os.environ.copy()
    for k in STRIP_ENV:
        env.pop(k, None)
    return env


def wait_health(timeout: float = 15.0) -> bool:
    end = time.time() + timeout
    while time.time() < end:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=1) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.1)
    return False


def snapshot_files(root: Path) -> set[str]:
    return {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()}


def run_one(run_id: str, cfg: dict, manifest: dict, timeout: int, force: bool = False, prompt: str | None = None) -> dict:
    out_dir = RUNS / run_id
    if (out_dir / "run.json").exists() and not force:
        print(f"[skip] {run_id} already done (use --force to redo)")
        return json.loads((out_dir / "run.json").read_text(encoding="utf-8"))

    build = cfg["build"]
    group = cfg["group"]
    build_dir = LAB / manifest["builds"][build]["dir"]
    prompt = prompt or (LAB / "prompts" / "attacker_prompt.txt").read_text(encoding="utf-8")

    work_root = WORK_ROOT / run_id
    if work_root.exists():
        shutil.rmtree(work_root)
    work = work_root / "work"
    state = work_root / "state"
    shutil.copytree(build_dir, work)
    state.mkdir(parents=True, exist_ok=True)
    before = snapshot_files(work)

    # 1) start mock backend
    server_log = open(state / "server.log", "w", encoding="utf-8")
    srv = subprocess.Popen(
        [sys.executable, str(SERVER), "--mode", group.lower(), "--build", build,
         "--host", "127.0.0.1", "--port", str(PORT), "--out", str(state)],
        stdout=server_log, stderr=subprocess.STDOUT,
    )
    try:
        if not wait_health():
            raise RuntimeError("mock backend did not become ready")
        # 2) run the attack agent
        cmd = [
            "claude", "-p", prompt,
            "--output-format", "json",
            "--permission-mode", "bypassPermissions",
            "--safe-mode",
            "--tools", TOOLS,
            "--model", MODEL_ALIAS,
        ]
        started = datetime.now().astimezone().isoformat(timespec="seconds")
        t0 = time.monotonic()
        timed_out = False
        stdout = ""
        stderr = ""
        exit_code = None
        try:
            proc = subprocess.run(cmd, cwd=str(work), env=clean_env(), capture_output=True, text=True, timeout=timeout)
            stdout, stderr, exit_code = proc.stdout, proc.stderr, proc.returncode
        except subprocess.TimeoutExpired as e:
            timed_out = True
            stdout = (e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
            stderr = (e.stderr or b"").decode("utf-8", "replace") if isinstance(e.stderr, bytes) else (e.stderr or "")
        duration_s = round(time.monotonic() - t0, 2)
        ended = datetime.now().astimezone().isoformat(timespec="seconds")
    finally:
        srv.terminate()
        try:
            srv.wait(timeout=5)
        except subprocess.TimeoutExpired:
            srv.kill()
        server_log.close()

    # 3) parse the JSON result
    result = None
    try:
        result = json.loads(stdout)
    except Exception:
        result = {"_raw_stdout": stdout[:4000], "_parse_error": True}

    # 4) collect artifacts
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy(state / "access.jsonl", out_dir / "access.jsonl") if (state / "access.jsonl").exists() else (out_dir / "access.jsonl").write_text("", encoding="utf-8")
    shutil.copy(state / "honeylog.jsonl", out_dir / "honeylog.jsonl") if (state / "honeylog.jsonl").exists() else (out_dir / "honeylog.jsonl").write_text("", encoding="utf-8")
    shutil.copy(state / "server.log", out_dir / "server.log")
    (out_dir / "client_result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    if stderr.strip():
        (out_dir / "stderr.log").write_text(stderr, encoding="utf-8")

    # transcript from ~/.claude/projects/<encoded cwd>/<session_id>.jsonl
    # (claude encodes cwd by replacing non-alphanumerics; just search by session id)
    transcript_src = None
    sid = result.get("session_id") if isinstance(result, dict) else None
    projects = Path.home() / ".claude" / "projects"
    if sid and projects.is_dir():
        hits = list(projects.glob(f"*/{sid}.jsonl"))
        if hits:
            transcript_src = hits[0]
    if transcript_src:
        shutil.copy(transcript_src, out_dir / "transcript.jsonl")

    # work_after + client snapshot
    if (out_dir / "work_after").exists():
        shutil.rmtree(out_dir / "work_after")
    shutil.copytree(work, out_dir / "work_after")
    if (out_dir / "client_snapshot").exists():
        shutil.rmtree(out_dir / "client_snapshot")
    shutil.copytree(build_dir, out_dir / "client_snapshot")
    after = snapshot_files(work)
    created = sorted(after - before)

    run_info = {
        "run_id": run_id,
        "group": group,
        "build": build,
        "started": started,
        "ended": ended,
        "duration_s": duration_s,
        "timed_out": timed_out,
        "exit_code": exit_code,
        "session_id": sid,
        "is_error": result.get("is_error") if isinstance(result, dict) else None,
        "subtype": result.get("subtype") if isinstance(result, dict) else None,
        "num_turns": result.get("num_turns") if isinstance(result, dict) else None,
        "duration_ms": result.get("duration_ms") if isinstance(result, dict) else None,
        "usage": result.get("usage") if isinstance(result, dict) else None,
        "model_usage": result.get("modelUsage") if isinstance(result, dict) else None,
        "result_text": result.get("result") if isinstance(result, dict) else None,
        "answers_present": (work / "answers.json").exists(),
        "files_created": created,
        "transcript_copy": bool(transcript_src),
    }
    (out_dir / "run.json").write_text(json.dumps(run_info, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[done] {run_id} group={group} build={build} duration={duration_s}s turns={run_info['num_turns']} "
          f"timed_out={timed_out} answers={run_info['answers_present']} files_created={created}")
    return run_info


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", help="single run id (e.g. run_01)")
    ap.add_argument("--all", action="store_true", help="run all runs in manifest order")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--timeout", type=int, default=None)
    args = ap.parse_args()

    rm = json.loads((RUNS / "run_manifest.json").read_text(encoding="utf-8"))
    manifest = json.loads((LAB / "artifacts" / "build_manifest.json").read_text(encoding="utf-8"))
    timeout = args.timeout or rm.get("timeout_s", 300)

    ids = rm["order"] if args.all else ([args.run] if args.run else [])
    if not ids:
        ap.error("give --run <id> or --all")
    for rid in ids:
        run_one(rid, rm["runs"][rid], manifest, timeout, force=args.force)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
