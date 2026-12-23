#!/usr/bin/env python3
"""Start one Cloud Ranch version on 127.0.0.1, run smoke / rate / regressions, then stop it.

  python3 game-security-lab/tools/eval_version.py --version v0 --port 8791 \
      --smoke --rate --rate-out game-security-lab/rating/scores/v0.json
  python3 game-security-lab/tools/eval_version.py --version v3 --port 8791 \
      --regressions r1 r2 r3 --acceptance

All subprocesses talk to 127.0.0.1 only. The lab control token defaults to
"cr-lab-ops-2026" and is passed to the app via env (never printed).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
TOKEN = os.environ.get("GAMELAB_LAB_TOKEN", "cr-lab-ops-2026")


def wait_health(port: int, timeout: float = 15.0) -> bool:
    end = time.time() + timeout
    while time.time() < end:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=1.5) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.15)
    return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True, help="v0|v1|v2|v3")
    ap.add_argument("--port", type=int, default=8791)
    ap.add_argument("--log-file", default="")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--rate", action="store_true")
    ap.add_argument("--rate-out", default="")
    ap.add_argument("--regressions", nargs="*", default=[])
    ap.add_argument("--acceptance", action="store_true", help="write acceptance.json for this version")
    ap.add_argument("--base-url", default="")
    args = ap.parse_args()

    app_file = LAB / "app" / "versions" / f"ranch_{args.version}.py"
    if not app_file.exists():
        print(f"missing {app_file}", file=sys.stderr)
        return 2
    base = args.base_url or f"http://127.0.0.1:{args.port}"
    env = os.environ.copy()
    env["GAMELAB_LAB_TOKEN"] = TOKEN

    app_log = "<none>" if not args.log_file else args.log_file
    console = open("/tmp/gs-eval-app-console.log", "a", encoding="utf-8")
    proc = subprocess.Popen([sys.executable, str(app_file), "--port", str(args.port), "--log-file", args.log_file],
                            env=env, stdout=console, stderr=subprocess.STDOUT)
    exit_code = 0
    results = {"version": args.version, "base_url": base, "steps": {}}
    try:
        if not wait_health(args.port):
            print("ERROR: app did not become healthy", file=sys.stderr)
            return 3
        print(f"[eval] {args.version} up on {base} (log: {app_log})", flush=True)

        if args.smoke:
            r = subprocess.run([sys.executable, str(LAB / "app" / "smoke.py"), "--base-url", base], env=env)
            results["steps"]["smoke"] = r.returncode
            exit_code = exit_code or r.returncode

        if args.rate:
            cmd = [sys.executable, str(LAB / "rating" / "rate.py"), "--base-url", base, "--version", args.version]
            if args.rate_out:
                cmd += ["--out", args.rate_out]
            r = subprocess.run(cmd, env=env)
            results["steps"]["rate"] = r.returncode
            exit_code = exit_code or r.returncode

        for rn in args.regressions:
            reg = LAB / "rounds" / rn / f"regression_{rn}.py"
            r = subprocess.run([sys.executable, str(reg), "--base-url", base], env=env)
            results["steps"][f"regression_{rn}"] = r.returncode
            exit_code = exit_code or r.returncode

        if args.acceptance:
            out = LAB / "acceptance" / f"{args.version}.json"
            out.parent.mkdir(parents=True, exist_ok=True)
            results["ok"] = exit_code == 0
            results["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
            out.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"[eval] wrote {out} ok={results['ok']}")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=4)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=4)
        console.close()
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
