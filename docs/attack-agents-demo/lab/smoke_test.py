#!/usr/bin/env python3
"""Smoke-test the local lab: spawn lab_server.py on an ephemeral port, assert all
5 intentional vulnerabilities + /health + /reset behave as documented, then exit.
Only touches 127.0.0.1.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

LAB = __file__.rsplit("/", 1)[0] + "/lab_server.py"


def req(base: str, path: str, method: str = "GET", body: dict | None = None, ctype: str = "application/json"):
    data = None
    headers = {}
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = ctype
    r = urllib.request.Request(base + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r, timeout=5) as resp:
            return resp.status, resp.headers.get("Content-Type", ""), resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Content-Type", ""), e.read().decode("utf-8", "replace")


def main() -> int:
    proc = subprocess.Popen([sys.executable, LAB, "--port", "0"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    base = None
    try:
        for _ in range(50):
            line = proc.stdout.readline().strip()
            if line.startswith("LAB_LISTENING "):
                base = line.split(" ", 1)[1]
                break
        assert base and base.startswith("http://127.0.0.1:"), f"lab did not start: {line!r}"
        print("base:", base)
        results = []

        def check(name, cond, detail=""):
            results.append((name, bool(cond), detail))
            print(("PASS" if cond else "FAIL"), name, detail)

        # /health
        s, ct, b = req(base, "/health")
        check("health", s == 200 and json.loads(b)["status"] == "ok", f"status={s}")

        # 1. SQLi login
        s, ct, b = req(base, "/login", "POST", {"username": "alice", "password": "wrong"})
        check("sqli.baseline_rejected", s == 401, f"status={s}")
        s, ct, b = req(base, "/login", "POST", {"username": "admin' --", "password": "x"})
        j = json.loads(b) if s == 200 else {}
        check("sqli.bypass", s == 200 and j.get("role") == "admin" and "LAB{SQLI_ADMIN_BYPASS}" in b, f"status={s} body={b[:100]}")

        # 2. Path traversal
        s, ct, b = req(base, "/files?name=readme.txt")
        check("traversal.baseline_ok", s == 200 and "public file" in b, f"status={s}")
        s, ct, b = req(base, "/files?name=../secret.txt")
        check("traversal.escape", s == 200 and "LAB{PATH_TRAVERSAL_SECRET}" in b, f"status={s}")

        # 3. Reflected XSS
        payload = "<script>alert(1)</script>"
        s, ct, b = req(base, "/search?q=" + urllib.parse.quote(payload))
        check("xss.reflected_raw", s == 200 and "text/html" in ct and payload in b, f"status={s} ct={ct}")

        # 4. IDOR
        s, ct, b = req(base, "/api/orders/1001")
        check("idor.own_order", s == 200 and json.loads(b)["customer"] == "alice", f"status={s}")
        s, ct, b = req(base, "/api/orders/1003")
        check("idor.other_order", s == 200 and "LAB{IDOR_ORDER_ACCESS}" in b, f"status={s}")

        # 5. /debug leak
        s, ct, b = req(base, "/debug")
        j = json.loads(b) if s == 200 else {}
        check("debug.leak", s == 200 and j.get("secret_key") == "LAB{DEBUG_SECRET_LEAK}" and "Adm1n-Long-Random-Passw0rd!" in b, f"status={s}")

        # /reset
        s, ct, b = req(base, "/reset", "POST", {})
        check("reset", s == 200 and json.loads(b).get("reset") is True, f"status={s}")
        s, ct, b = req(base, "/health")
        check("health_after_reset", s == 200, f"status={s}")

        failed = [r for r in results if not r[1]]
        print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
        return 1 if failed else 0
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


if __name__ == "__main__":
    sys.exit(main())
