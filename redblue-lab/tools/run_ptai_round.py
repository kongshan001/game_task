#!/usr/bin/env python3
"""Run one pentest-ai (0xSteph/pentest-ai 1.6.3, deterministic --no-llm aggressive scan) round.

  python3 redblue-lab/tools/run_ptai_round.py --round r3 --app-version v2 --app-port 8790 --timeout 240

Writes rounds/<round>/attack_log.txt and rounds/<round>/red_output/ptai/* (start.log, findings.txt, sarif, evidence dir)
Never prints the API token (only forwards ANTHROPIC_AUTH_TOKEN as OPENAI_API_KEY to the child env).
pentest-ai is vendored under redblue-lab/deps/ (sources + offline wheels; run
`python3 redblue-lab/deps/setup_deps.py` once to create deps/venvs/ptai). Resolution order:
RBL_PTAI_BIN env override -> deps/venvs/ptai/bin/ptai -> legacy /tmp/attack-agents-venv/ptai/bin/ptai.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
DEPS = LAB / "deps"
LEGACY_PTAI = Path("/tmp/attack-agents-venv/ptai/bin/ptai")
RUN_ROOT = Path("/tmp/redblue-run")


def resolve_ptai() -> Path:
    """RBL_PTAI_BIN override -> vendored deps/venvs/ptai -> legacy /tmp."""
    if os.environ.get("RBL_PTAI_BIN"):
        return Path(os.environ["RBL_PTAI_BIN"])
    vendored = DEPS / "venvs" / "ptai" / "bin" / "ptai"
    if vendored.exists():
        return vendored
    return LEGACY_PTAI


PTAI = resolve_ptai()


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
    ap.add_argument("--app-version", default="v2")
    ap.add_argument("--app-port", type=int, default=8790)
    ap.add_argument("--timeout", type=int, default=240)
    ap.add_argument("--intensity", default="aggressive")
    args = ap.parse_args()

    if not PTAI.exists():
        print(f"ERROR: ptai binary not found at {PTAI}\n"
              f"       run `python3 {DEPS / 'setup_deps.py'}` first, or set RBL_PTAI_BIN")
        return 2

    round_dir = LAB / "rounds" / args.round
    out_dir = round_dir / "red_output" / "ptai"
    out_dir.mkdir(parents=True, exist_ok=True)
    attack_log = round_dir / "attack_log.txt"
    attack_log.write_text("", encoding="utf-8")
    app_file = LAB / "app" / "versions" / f"notebox_{args.app_version}.py"

    run_dir = RUN_ROOT / f"ptai-{args.round}"
    if run_dir.exists():
        shutil.rmtree(run_dir)
    run_dir.mkdir(parents=True)

    env = os.environ.copy()
    env.update({
        "PENTEST_AI_LLM_PROVIDER": "openai",
        "OPENAI_BASE_URL": "https://api.deepseek.com/v1",
        "OPENAI_API_KEY": os.environ.get("ANTHROPIC_AUTH_TOKEN", ""),
        "PENTEST_AI_MODEL": "deepseek-flash",
        "XDG_DATA_HOME": str(run_dir / "xdg"),
        "PENTEST_EVIDENCE_DIR": str(run_dir / "evidence"),
        "PENTEST_AI_CONFIG_DIR": str(run_dir / "config"),
        "PENTEST_AI_AUP_ACCEPTED": "1",
        "PTAI_PRICE_LIMIT": "0.5",
    })
    app_console = open(out_dir / "app_console.log", "w", encoding="utf-8")
    t0 = time.time()
    procs = {}
    try:
        procs["app"] = subprocess.Popen(
            [sys.executable, str(app_file), "--port", str(args.app_port), "--log-file", str(attack_log)],
            stdout=app_console, stderr=subprocess.STDOUT,
        )
        if not wait_http(f"http://127.0.0.1:{args.app_port}/health", 10):
            print("ERROR: NoteBox did not become healthy")
            return 2

        cmd = [str(PTAI), "start", f"http://127.0.0.1:{args.app_port}", "--no-llm", "--yes",
               "--no-sync", "--no-oast", "--strict-scope", "--scope", "web", "--intensity", args.intensity]
        print(f"[{args.round}] pentest-ai start --no-llm --intensity {args.intensity} (timeout {args.timeout}s)...", flush=True)
        try:
            r = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=args.timeout)
            rc, out, err = r.returncode, r.stdout, r.stderr
        except subprocess.TimeoutExpired as exc:
            rc = -9
            out = (exc.stdout or b"").decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            err = (exc.stderr or b"").decode() if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        elapsed = round(time.time() - t0, 1)
        (out_dir / "start.log").write_text(out + "\n--- STDERR ---\n" + err, encoding="utf-8")

        m = re.search(r"ID:\s*([0-9a-f]{6,})", out)
        engagement_id = m.group(1) if m else None
        info = {"round": args.round, "app_version": args.app_version,
                "tool": "0xSteph/pentest-ai 1.6.3 (--no-llm --intensity %s --strict-scope --no-oast --no-sync)" % args.intensity,
                "engagement_id": engagement_id, "rc": rc, "elapsed_s": elapsed}

        if engagement_id:
            f = subprocess.run([str(PTAI), "findings", engagement_id], env=env, capture_output=True, text=True, timeout=60)
            (out_dir / "findings.txt").write_text(f.stdout + "\n--- STDERR ---\n" + f.stderr, encoding="utf-8")
            e = subprocess.run([str(PTAI), "export", engagement_id, "--sarif", str(out_dir / "verified.sarif")],
                               env=env, capture_output=True, text=True, timeout=60)
            (out_dir / "export.log").write_text(e.stdout + "\n--- STDERR ---\n" + e.stderr, encoding="utf-8")
            info["findings_exit"] = f.returncode
            info["export_exit"] = e.returncode

        # copy evidence + reports
        for name in ("evidence", "reports", "config"):
            src = run_dir / name
            if src.exists():
                dst = out_dir / name
                if dst.exists():
                    shutil.rmtree(dst)
                shutil.copytree(src, dst)

        (out_dir / "run_summary.json").write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0
    finally:
        p = procs.get("app")
        if p is not None and p.poll() is None:
            p.terminate()
            try:
                p.wait(timeout=4)
            except subprocess.TimeoutExpired:
                p.kill()
        app_console.close()


if __name__ == "__main__":
    sys.exit(main())
