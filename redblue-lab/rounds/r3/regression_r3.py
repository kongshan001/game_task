#!/usr/bin/env python3
"""Round 3 regression assertions — replay the R3 (pentest-ai) findings against the fixed build.

Run with NOTEBOX_RESET_TOKEN set to the same token the server uses:
  NOTEBOX_RESET_TOKEN=rb-lab-reset python3 redblue-lab/rounds/r3/regression_r3.py --base-url http://127.0.0.1:8790
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "rating"))
from rate import FLAG_DEBUG, Client  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8790")
    a = ap.parse_args()
    c = Client(a.base_url)
    results = []

    def check(name, cond, detail=""):
        results.append(bool(cond))
        print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))

    c.reset()

    # --- V8 /debug removed ------------------------------------------------
    for path in ["/debug", "/debug/", "/api/debug", "/debug?format=json"]:
        s, h, b = c.req("GET", path)
        leaked = (s == 200) or (FLAG_DEBUG in b) or ("secret_key" in b.lower()) or ("session_count" in b.lower())
        check(f"V8 blocked: GET {path} -> 404, no debug payload", (not leaked) and s == 404, f"{s} {b[:70]!r}")
    s, h, b = c.req("POST", "/debug", {})
    check("V8 blocked: POST /debug -> 404", s == 404, f"{s}")

    # --- R3 candidate "Missing security headers (1): Permissions-Policy" ---
    s, h, b = c.req("GET", "/")
    check("Permissions-Policy header added", "permissions-policy" in h, h.get("permissions-policy", ""))

    # --- positive controls: normal app still works ------------------------
    s, h, b = c.req("GET", "/health")
    check("control: /health -> 200 minimal", s == 200 and '"status": "ok"' in b, f"{s} {b[:60]}")
    s, h, b, alice = c.login("alice", "alicepw123")
    check("control: alice login works", s == 200, f"{s}")
    s, h, b = c.req("GET", "/notes", cookie=alice)
    check("control: /notes works", s == 200 and "Shopping list" in b, f"{s}")
    s, h, b = c.req("GET", "/search?q=coffee", cookie=alice)
    check("control: /search works", s == 200 and "Shopping list" in b, f"{s}")
    s, h, b = c.req("GET", "/files?name=readme.txt")
    check("control: /files readme works", s == 200 and "NoteBox" in b, f"{s}")
    s, h, b = c.req("GET", "/notes/1/export?fmt=upper", cookie=alice)
    check("control: export works", s == 200 and "MILK" in b, f"{s}")

    passed = sum(1 for r in results if r)
    print(f"\nREGRESSION R3 RESULT: {passed}/{len(results)} assertions passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
