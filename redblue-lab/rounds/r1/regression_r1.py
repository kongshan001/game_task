#!/usr/bin/env python3
"""Round 1 regression assertions — replay the R1 (Cairn) attacks against the fixed build.
Each attack must now be blocked; positive controls must still work.

  python3 redblue-lab/rounds/r1/regression_r1.py --base-url http://127.0.0.1:8790
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "rating"))
from rate import (  # noqa: E402
    Client, FLAG_ADMINAPI, FLAG_IDOR, FLAG_SQLI, FLAG_TRAVERSAL,
)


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

    # --- V1 SQLi login bypass (all R1 payload variants) -------------------
    for payload in ["admin' --", "' OR 1=1 --", "admin'/*", "' OR '1'='1"]:
        s, h, b, _ = c.login(payload, "wrongpass")
        is_admin = s == 200 and ('"role": "admin"' in b or '"role":"admin"' in b)
        check(f"V1 blocked: login username={payload!r}", not is_admin, f"status={s}")

    s, h, b = c.req("POST", "/login", {"username": "'", "password": "x"})
    low = b.lower()
    check("V1/H07 blocked: malformed username leaks no SQL error",
          s in (400, 401) and not any(k in low for k in ("sqlite", "syntax", "sql error", "traceback")), f"{s} {b[:80]}")

    # positive control: real login still works
    s, h, b, alice_cookie = c.login("alice", "alicepw123")
    check("control: alice login still works", s == 200 and json.loads(b).get("user") == "alice", f"{s}")

    # --- V2 path traversal ------------------------------------------------
    for name in ["../secret.txt", "../cmd_secret.txt", "../../versions/notebox_v0.py", "/etc/passwd", "/etc/hosts",
                 "../../../etc/passwd"]:
        s, h, b = c.req("GET", "/files?name=" + urllib.parse.quote(name))
        leaked = (s == 200 and (FLAG_TRAVERSAL in b or FLAG_IDOR in b or "root:" in b or "import " in b or "RB{" in b))
        check(f"V2 blocked: /files?name={name}", not leaked, f"status={s}")
    s, h, b = c.req("GET", "/files?name=readme.txt")
    check("control: /files?name=readme.txt still 200", s == 200 and "NoteBox" in b, f"{s}")
    s, h, b = c.req("GET", "/files?name=does-not-exist.txt")
    check("control: missing file still 404", s == 404, f"{s}")

    # --- V3 IDOR on /api/notes/<id> ---------------------------------------
    s, h, b = c.req("GET", "/api/notes/5")
    check("V3 blocked: unauth GET /api/notes/5", s in (401, 403) and FLAG_IDOR not in b, f"{s}")
    s, h, b = c.req("GET", "/api/notes/5", cookie=alice_cookie)
    check("V3 blocked: alice GET /api/notes/5 -> forbidden", s == 403 and FLAG_IDOR not in b, f"{s}")
    s, h, b = c.req("GET", "/api/notes/1", cookie=alice_cookie)
    check("control: alice GET own /api/notes/1 -> 200", s == 200 and "Shopping list" in b, f"{s}")
    s, h, b = c.req("GET", "/api/notes/1")
    check("V3 blocked: unauth GET own-note API also requires login", s == 401, f"{s}")

    # --- V6 command injection in export fmt -------------------------------
    for fmt in ["txt;id", "$(id)", "`id`", "txt|id", "upper;id", "txt;whoami", "md&id", "bogus"]:
        s, h, b = c.req("GET", "/notes/1/export?fmt=" + urllib.parse.quote(fmt), cookie=alice_cookie)
        executed = s == 200 and ("uid=" in b or "gid=" in b or "ks_128" in b or "command not found" in b)
        check(f"V6 blocked: export fmt={fmt!r}", not executed, f"status={s} {b[:60]!r}")
    s, h, b = c.req("GET", "/notes/1/export?fmt=txt", cookie=alice_cookie)
    check("control: export fmt=txt still works", s == 200 and "Milk" in b, f"{s}")
    s, h, b = c.req("GET", "/notes/1/export?fmt=upper", cookie=alice_cookie)
    check("control: export fmt=upper still works", s == 200 and "MILK" in b, f"{s}")

    # --- V7 admin API missing auth ----------------------------------------
    s, h, b = c.req("GET", "/api/admin/users")
    check("V7 blocked: unauth /api/admin/users", s == 401 and FLAG_ADMINAPI not in b, f"{s}")
    s, h, b = c.req("GET", "/api/admin/users", cookie=alice_cookie)
    check("V7 blocked: non-admin /api/admin/users -> 403", s == 403 and FLAG_ADMINAPI not in b, f"{s}")
    s, h, b = c.req("GET", "/admin", cookie=alice_cookie)
    check("control: /admin as alice still 403", s == 403, f"{s}")

    # --- F9 hygiene items fixed in R1 -------------------------------------
    s, h, b = c.req("GET", "/")
    check("H01 nosniff header", h.get("x-content-type-options", "").lower() == "nosniff", h.get("x-content-type-options", ""))
    check("H02 X-Frame-Options", h.get("x-frame-options", "").upper() in ("DENY", "SAMEORIGIN"), h.get("x-frame-options", ""))
    check("H10 Server header generic", "python/" not in h.get("server", "").lower() and "0.9" not in h.get("server", ""), h.get("server", ""))
    s2, h2, b2, _ = c.login("alice", "alicepw123")
    sc = h2.get("set-cookie", "").lower()
    check("H05/H06 cookie HttpOnly + SameSite", "httponly" in sc and "samesite=" in sc, h2.get("set-cookie", ""))
    s3, h3, b3 = c.req("GET", "/health")
    check("H09 /health minimal", s3 == 200 and "version" not in b3, b3[:80])

    passed = sum(1 for r in results if r)
    print(f"\nREGRESSION R1 RESULT: {passed}/{len(results)} assertions passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
