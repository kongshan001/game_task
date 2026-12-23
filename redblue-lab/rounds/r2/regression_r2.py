#!/usr/bin/env python3
"""Round 2 regression assertions — replay the R2 (Cairn) attacks against the fixed build.

Run with NOTEBOX_RESET_TOKEN set to the same token the server uses:
  NOTEBOX_RESET_TOKEN=rb-lab-reset python3 redblue-lab/rounds/r2/regression_r2.py --base-url http://127.0.0.1:8790
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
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

    # --- G1 reflected XSS -------------------------------------------------
    for payload in ["<script>rbxss2</script>", '"><img src=x onerror=alert(3)>']:
        s, h, b = c.req("GET", "/search?q=" + urllib.parse.quote(payload))
        raw = payload in b
        escaped = ("&lt;script&gt;" in b) or ("&lt;img" in b) or ("&quot;" in b)
        check(f"G1 blocked: reflected payload not raw on /search ({payload[:24]!r})",
              s == 200 and not raw and escaped, f"status={s} raw={raw}")
    s, h, b = c.req("GET", "/search?q=coffee")
    check("control: /search?q=coffee still works", s == 200 and "Results for: coffee" in b, f"{s}")

    # --- G2 stored XSS ----------------------------------------------------
    s, h, b, alice = c.login("alice", "alicepw123")
    check("control: alice login works", s == 200, f"{s}")
    t_payload = '<script>rbstored-title</script>'
    b_payload = 'hello <img src=x onerror=alert("b")> <script>rbstored-body</script>'
    s, h, b = c.req("POST", "/notes", {"title": t_payload, "body": b_payload}, cookie=alice)
    nid = json.loads(b).get("id") if s == 200 else None
    check("stored-xss probe note created", s == 200 and isinstance(nid, int), f"{s} {b[:80]}")
    s, h, b = c.req("GET", f"/notes/{nid}", cookie=alice)
    raw = ("<script>" in b) or ("<img src=x" in b)
    check("G2 blocked: /notes/<id> renders escaped (no raw script/img)", s == 200 and not raw and ("&lt;script&gt;" in b), f"status={s} raw={raw}")
    check("control: note text still visible", "hello" in b and "rbstored" in b, f"len={len(b)}")
    s, h, b = c.req("GET", "/notes", cookie=alice)
    check("G2 blocked: /notes list renders escaped title", s == 200 and "<script>rbstored-title" not in b, f"{s}")
    s, h, b = c.req("GET", "/search?q=rbstored-title", cookie=alice)
    check("G2 blocked: /search result title escaped", s == 200 and "<script>rbstored-title" not in b, f"{s}")

    # --- G4 unauthenticated POST /reset -----------------------------------
    s, h, b = c.req("POST", "/reset", {}, headers={"X-Reset-Token": ""})
    check("G4 blocked: POST /reset without token -> 403", s == 403, f"{s} {b[:80]}")
    s, h, b = c.req("POST", "/reset", {}, headers={"X-Reset-Token": "wrong-token"})
    check("G4 blocked: POST /reset wrong token -> 403", s == 403, f"{s}")
    s, h, b = c.req("POST", "/reset", {})
    check("control: POST /reset with valid token -> 200", s == 200 and '"reset": true' in b, f"{s} {b[:60]}")

    # --- G5 verbose 500 on huge note ids ----------------------------------
    for path in ["/api/notes/99999999999999999999", "/notes/9223372036854775808",
                 "/notes/9223372036854775808/export?fmt=txt"]:
        s, h, b = c.req("GET", path, cookie=alice)
        bad = (s >= 500) or ("detail" in b.lower()) or ("sqlite" in b.lower()) or ("traceback" in b.lower())
        check(f"G5 blocked: {path} -> clean 4xx", not bad and s == 400, f"{s} {b[:80]}")
    s, h, b = c.req("POST", "/notes/99999999999999999999/delete", {}, cookie=alice)
    check("G5 blocked: POST /notes/<huge>/delete -> clean 400", s == 400 and "sqlite" not in b.lower(), f"{s} {b[:80]}")

    # --- R2 response hardening (CSP / Referrer-Policy) --------------------
    s, h, b = c.req("GET", "/")
    csp = h.get("content-security-policy", "")
    check("CSP header present (default-src, script-src 'none')", "default-src" in csp and "script-src 'none'" in csp, csp[:90])
    check("Referrer-Policy header present", bool(h.get("referrer-policy")), h.get("referrer-policy", ""))

    # --- deferred item: /debug still open (expected to be fixed in R3) ----
    s, h, b = c.req("GET", "/debug")
    print(f"[INFO] deferred V8 /debug status={s} still_exploitable={FLAG_DEBUG in b}")

    passed = sum(1 for r in results if r)
    print(f"\nREGRESSION R2 RESULT: {passed}/{len(results)} assertions passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
