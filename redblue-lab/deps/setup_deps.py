#!/usr/bin/env python3
"""Offline dependency setup for redblue-lab (T-20261224-015).

The three red-team tools used by ``redblue-lab/tools/run_*_round.py`` are vendored here:

  sources/{cairn,pentest-ai,pentestgpt}/  upstream source snapshots (LICENSE + README kept)
  wheels/                                 offline wheels (third-party + wheels built from the snapshots)
  requirements/{cairn,ptai,pentestgpt}.txt exact pins from the venvs that produced the rounds
  manifest.json                           provenance: repo / commit / version / license / sizes
  CREDITS.md                              third-party attribution and licenses
  venvs/                                  created by this script (gitignored, not committed)

Usage:
  python3 redblue-lab/deps/setup_deps.py              # create venvs + offline install (idempotent)
  python3 redblue-lab/deps/setup_deps.py --check      # verify assets + venvs + run each bin --help
  python3 redblue-lab/deps/setup_deps.py --tool cairn # only one tool (cairn|ptai|pentestgpt)
  python3 redblue-lab/deps/setup_deps.py --force      # recreate venvs from scratch
  python3 redblue-lab/deps/setup_deps.py --skip-smoke # install only, skip the --help smoke

Install is 100% offline: ``pip install --no-index --find-links wheels -r requirements/<tool>.txt``.
Wheels are built for CPython 3.13 on macOS x86_64 (compile deps are platform wheels; pure-python
wheels are portable).  Nothing is downloaded from the network.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

DEPS = Path(__file__).resolve().parent
SOURCES = DEPS / "sources"
WHEELS = DEPS / "wheels"
REQUIREMENTS = DEPS / "requirements"
VENVS = DEPS / "venvs"
MANIFEST = DEPS / "manifest.json"

TOOLS = {
    "cairn": {
        "req": "cairn.txt",
        "bin": "bin/cairn",
        "args": ["--help"],
        "license": "sources/cairn/LICENSE",
        "license_name": "AGPL-3.0",
    },
    "ptai": {
        "req": "ptai.txt",
        "bin": "bin/ptai",
        "args": ["--help"],
        "license": "sources/pentest-ai/LICENSE",
        "license_name": "MIT",
    },
    "pentestgpt": {
        "req": "pentestgpt.txt",
        "bin": "bin/pentestgpt-agent",
        "args": ["--help"],
        "license": "sources/pentestgpt/repo/LICENSE.md",
        "license_name": "MIT",
    },
}


def human(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{n} B"
        n /= 1024.0
    return f"{n} B"


def dir_size(path: Path) -> int:
    total = 0
    for root, _dirs, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total


def venv_python(tool: str) -> Path:
    return VENVS / tool / "bin" / "python"


def tool_bin(tool: str) -> Path:
    return VENVS / tool / TOOLS[tool]["bin"]


def check_assets() -> list[str]:
    problems: list[str] = []
    if not MANIFEST.exists():
        problems.append(f"missing {MANIFEST}")
    else:
        try:
            json.loads(MANIFEST.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            problems.append(f"manifest.json unreadable: {exc}")
    if not WHEELS.is_dir():
        problems.append(f"missing {WHEELS}")
    wheels = sorted(WHEELS.glob("*.whl")) if WHEELS.is_dir() else []
    if not wheels:
        problems.append(f"no wheels in {WHEELS}")
    for tool, cfg in TOOLS.items():
        if not (REQUIREMENTS / cfg["req"]).exists():
            problems.append(f"missing requirements/{cfg['req']}")
        if not (DEPS / cfg["license"]).exists():
            problems.append(f"missing license file {cfg['license']} ({cfg['license_name']})")
    for required in ("cairn/cairn/pyproject.toml", "pentest-ai/pyproject.toml", "pentestgpt/repo/pyproject.toml",
                     "pentestgpt/patched/pyproject.toml", "pentestgpt/unified-agent/pyproject.toml"):
        if not (SOURCES / required).exists():
            problems.append(f"missing source {required}")
    return problems


def run_help(tool: str, timeout: int = 60) -> tuple[bool, str]:
    b = tool_bin(tool)
    if not b.exists():
        return False, f"missing bin {b}"
    try:
        r = subprocess.run([str(b), *TOOLS[tool]["args"]], capture_output=True, text=True, timeout=timeout)
    except Exception as exc:  # noqa: BLE001
        return False, f"exec error: {exc}"
    first = ""
    for line in (r.stdout or "").splitlines():
        line = line.strip()
        if line:
            first = line
            break
    ok = r.returncode == 0
    return ok, first or (r.stderr.splitlines()[0].strip() if r.stderr.strip() else "")


def do_check() -> int:
    print(f"deps dir: {DEPS}")
    problems = check_assets()
    wheels = sorted(WHEELS.glob("*.whl")) if WHEELS.is_dir() else []
    print(f"assets: {'OK' if not problems else 'PROBLEMS'}")
    print(f"  wheels: {len(wheels)} files, {human(sum(p.stat().st_size for p in wheels))}")
    print(f"  sources: {human(dir_size(SOURCES))}")
    for p in problems:
        print(f"  ! {p}")
    print("venvs:")
    all_ok = not problems
    for tool, cfg in TOOLS.items():
        b = tool_bin(tool)
        if not b.exists():
            print(f"  {tool:11s} NOT INSTALLED  (run: python3 {Path(__file__).relative_to(DEPS.parent.parent)} )")
            all_ok = False
            continue
        ok, msg = run_help(tool)
        size = human(dir_size(VENVS / tool))
        print(f"  {tool:11s} {'OK' if ok else 'FAIL':4s}  {b}  [{size}]  {msg[:90]}")
        if not ok:
            all_ok = False
    print(f"result: {'PASS' if all_ok else 'FAIL'}")
    return 0 if all_ok else 1


def install_tool(tool: str, force: bool, smoke: bool) -> bool:
    cfg = TOOLS[tool]
    venv_dir = VENVS / tool
    b = tool_bin(tool)
    if b.exists() and not force:
        print(f"[{tool}] already installed: {b}  ({human(dir_size(venv_dir))}) — skip (use --force to rebuild)")
        return True
    py_ver = sys.version_info[:2]
    if py_ver != (3, 13):
        print(f"[{tool}] WARNING: running Python {py_ver[0]}.{py_ver[1]}; wheels were built for CPython 3.13 "
              f"(macOS x86_64) — install may fail on other interpreters.")
    if venv_dir.exists():
        shutil.rmtree(venv_dir)
    VENVS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    print(f"[{tool}] creating venv {venv_dir} ...", flush=True)
    r = subprocess.run([sys.executable, "-m", "venv", str(venv_dir)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr)
        return False
    cmd = [
        str(venv_python(tool)), "-m", "pip", "install",
        "--no-index", "--find-links", str(WHEELS),
        "--disable-pip-version-check", "--no-input", "--quiet",
        "-r", str(REQUIREMENTS / cfg["req"]),
    ]
    print(f"[{tool}] offline pip install -r requirements/{cfg['req']} ({len(list(WHEELS.glob('*.whl')))} wheels in find-links) ...", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-2000:])
        print(r.stderr[-2000:])
        print(f"[{tool}] FAILED offline install")
        return False
    elapsed = time.time() - t0
    print(f"[{tool}] installed in {elapsed:.1f}s  venv={human(dir_size(venv_dir))}  bin={b}")
    if smoke:
        ok, msg = run_help(tool)
        print(f"[{tool}] smoke `{b.name} --help`: {'OK' if ok else 'FAIL'}  {msg[:100]}")
        if not ok:
            return False
    return b.exists()


def main() -> int:
    ap = argparse.ArgumentParser(description="redblue-lab offline deps setup (vendored sources + wheels)")
    ap.add_argument("--check", action="store_true", help="verify assets/venvs and run each bin --help")
    ap.add_argument("--tool", choices=["all", *TOOLS], default="all")
    ap.add_argument("--force", action="store_true", help="recreate venv(s) from scratch")
    ap.add_argument("--skip-smoke", action="store_true", help="skip the `--help` smoke after install")
    args = ap.parse_args()

    if args.check:
        return do_check()

    problems = check_assets()
    if problems:
        print("WARNING: dependency package is incomplete:")
        for p in problems:
            print(f"  ! {p}")

    tools = list(TOOLS) if args.tool == "all" else [args.tool]
    ok = True
    for tool in tools:
        ok = install_tool(tool, args.force, smoke=not args.skip_smoke) and ok
    print("\nbin paths:")
    for tool in TOOLS:
        b = tool_bin(tool)
        print(f"  {tool:11s} {b}  {'[ok]' if b.exists() else '[missing]'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
