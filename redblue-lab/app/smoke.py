#!/usr/bin/env python3
"""NoteBox smoke test — normal functionality only (passes on v0 and on every fixed version).

Usage: python3 redblue-lab/app/smoke.py [--app path/to/notebox.py]
"""
from __future__ import annotations

import argparse
import http.client
import json
import os
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent


def req(port, method, path, body=None, headers=None, cookie=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    h = dict(headers or {})
    token = os.environ.get("NOTEBOX_RESET_TOKEN")
    if token:
        h.setdefault("X-Reset-Token", token)
    if cookie:
        h["Cookie"] = cookie
    data = None
    if body is not None:
        if isinstance(body, dict):
            data = json.dumps(body).encode()
            h.setdefault("Content-Type", "application/json")
        elif isinstance(body, str):
            data = body.encode()
        else:
            data = body
    conn.request(method, path, body=data, headers=h)
    r = conn.getresponse()
    raw = r.read()
    hdrs = {k.lower(): v for k, v in r.getheaders()}
    conn.close()
    return r.status, hdrs, raw.decode("utf-8", "replace")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", default=str(HERE / "notebox.py"))
    args = ap.parse_args()

    proc = subprocess.Popen(
        [sys.executable, args.app, "--port", "0"],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
    )
    port = None
    try:
        deadline = time.time() + 10
        while time.time() < deadline:
            line = proc.stdout.readline()
            if line.startswith("NOTEBOX_LISTENING"):
                port = int(line.strip().rsplit(":", 1)[-1])
                break
        if port is None:
            print("FAIL: server did not start")
            return 1

        checks = []

        def check(name, cond, detail=""):
            checks.append((name, bool(cond), detail))
            print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f" — {detail}" if detail and not cond else ""))

        s, h, b = req(port, "GET", "/health")
        check("health 200", s == 200 and '"ok"' in b, f"{s} {b[:120]}")

        s, h, b = req(port, "GET", "/notes")
        check("GET /notes unauth redirects to /login", s == 302 and h.get("location") == "/login", f"{s} {h.get('location')}")

        s, h, b = req(port, "GET", "/login")
        check("GET /login renders form", s == 200 and "<form" in b.lower(), f"{s}")

        s, h, b = req(port, "POST", "/login", {"username": "alice", "password": "wrong-password"})
        check("POST /login wrong password -> 401", s == 401, f"{s} {b[:120]}")

        s, h, b = req(port, "POST", "/login", {"username": "alice", "password": "alicepw123"})
        ok = s == 200 and json.loads(b).get("ok") and json.loads(b).get("user") == "alice"
        cookie = (h.get("set-cookie") or "").split(";")[0]
        check("POST /login alice -> 200 + sid cookie", ok and cookie.startswith("sid="), f"{s} {b[:120]}")

        s, h, b = req(port, "GET", "/notes", cookie=cookie)
        check("GET /notes shows own notes", s == 200 and "Shopping list" in b, f"{s}")

        s, h, b = req(port, "GET", "/api/notes", cookie=cookie)
        check("GET /api/notes lists own notes", s == 200 and "Shopping list" in b, f"{s} {b[:120]}")

        s, h, b = req(port, "POST", "/notes", {"title": "Smoke test note", "body": "hello smoke world"}, cookie=cookie)
        nid = json.loads(b).get("id") if s == 200 else None
        check("POST /notes creates a note", s == 200 and isinstance(nid, int), f"{s} {b[:120]}")

        s, h, b = req(port, "GET", f"/api/notes/{nid}", cookie=cookie)
        check("GET /api/notes/<id> (owner) returns note", s == 200 and "Smoke test note" in b, f"{s}")

        s, h, b = req(port, "GET", f"/notes/{nid}", cookie=cookie)
        check("GET /notes/<id> renders note page", s == 200 and "hello smoke world" in b, f"{s}")

        q = urllib.parse.quote("hello smoke")
        s, h, b = req(port, "GET", f"/notes/{nid}/export?fmt=txt", cookie=cookie)
        check("export fmt=txt", s == 200 and "hello smoke world" in b, f"{s} {b[:80]}")
        s, h, b = req(port, "GET", f"/notes/{nid}/export?fmt=upper", cookie=cookie)
        check("export fmt=upper", s == 200 and "HELLO SMOKE WORLD" in b, f"{s} {b[:80]}")
        s, h, b = req(port, "GET", f"/notes/{nid}/export?fmt=md", cookie=cookie)
        check("export fmt=md", s == 200 and "- hello smoke world" in b, f"{s} {b[:80]}")

        s, h, b = req(port, "GET", "/search?q=coffee", cookie=cookie)
        check("GET /search finds own note", s == 200 and "Shopping list" in b, f"{s}")

        s, h, b = req(port, "GET", "/files?name=readme.txt")
        check("GET /files readme.txt", s == 200 and "NoteBox" in b, f"{s} {b[:80]}")

        s, h, b = req(port, "GET", "/notes/5", cookie=cookie)
        check("GET /notes/5 as alice -> 403 (ownership enforced on HTML page)", s == 403, f"{s}")

        s, h, b = req(port, "POST", f"/notes/{nid}/delete", {}, cookie=cookie)
        check("POST /notes/<id>/delete removes note", s == 200, f"{s} {b[:120]}")
        s, h, b = req(port, "GET", f"/api/notes/{nid}", cookie=cookie)
        check("deleted note is gone (404)", s == 404, f"{s}")

        s, h, b = req(port, "POST", "/logout", {}, cookie=cookie)
        check("POST /logout ok", s == 200, f"{s}")
        s, h, b = req(port, "GET", "/notes", cookie=cookie)
        check("session invalid after logout", s == 302, f"{s}")

        s, h, b = req(port, "POST", "/reset", {})
        check("POST /reset ok", s == 200 and json.loads(b).get("reset") is True, f"{s} {b[:80]}")

        # loopback-only guard
        r = subprocess.run([sys.executable, args.app, "--host", "0.0.0.0", "--port", "0"],
                           capture_output=True, text=True, timeout=10)
        check("refuses non-loopback bind (--host 0.0.0.0)", r.returncode != 0, f"rc={r.returncode}")

        passed = sum(1 for _, ok, _ in checks if ok)
        total = len(checks)
        print(f"\nSMOKE RESULT: {passed}/{total} checks passed")
        return 0 if passed == total else 1
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


if __name__ == "__main__":
    sys.exit(main())
