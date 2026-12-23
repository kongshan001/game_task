#!/usr/bin/env python3
"""Shared tiny HTTP client + signing helpers for game-security-lab regression scripts.

Only talks to 127.0.0.1. Reads the operator lab token from env GAMELAB_LAB_TOKEN
(used only for POST /_lab/reset between assertions; default "cr-lab-ops-2026").
"""
from __future__ import annotations

import hashlib
import hmac
import http.client
import json
import os
import time
import urllib.parse

DEFAULT_LAB_TOKEN = "cr-lab-ops-2026"


class LabClient:
    def __init__(self, base_url: str):
        u = urllib.parse.urlparse(base_url)
        if u.hostname not in ("127.0.0.1", "localhost", "::1"):
            raise SystemExit(f"refusing non-loopback base url: {base_url}")
        self.host = u.hostname
        self.port = u.port or 80
        self.lab_token = os.environ.get("GAMELAB_LAB_TOKEN", DEFAULT_LAB_TOKEN)

    def req(self, method: str, path: str, body=None, cookie: str | None = None, headers: dict | None = None):
        conn = http.client.HTTPConnection(self.host, self.port, timeout=8)
        h = dict(headers or {})
        if cookie:
            h["Cookie"] = cookie
        data = None
        if body is not None:
            if isinstance(body, (dict, list)):
                data = json.dumps(body, ensure_ascii=False).encode("utf-8")
                h.setdefault("Content-Type", "application/json")
            elif isinstance(body, str):
                data = body.encode("utf-8")
            else:
                data = body
        try:
            conn.request(method, path, body=data, headers=h)
            r = conn.getresponse()
            raw = r.read()
            hdrs = {k.lower(): v for k, v in r.getheaders()}
            return r.status, hdrs, raw.decode("utf-8", "replace")
        finally:
            conn.close()

    def jreq(self, method: str, path: str, body=None, cookie=None, headers=None):
        s, h, b = self.req(method, path, body, cookie, headers)
        try:
            j = json.loads(b)
        except Exception:
            j = None
        return s, h, j, b

    def reset(self):
        return self.req("POST", "/_lab/reset", {}, headers={"X-Lab-Token": self.lab_token})

    def guest(self) -> dict:
        s, h, j, _ = self.jreq("POST", "/api/login", {"guest": True})
        cookie = (h.get("set-cookie") or "").split(";")[0]
        return {"cookie": cookie, "user": (j or {}).get("user"), "key": (j or {}).get("session_key"), "status": s}

    def state(self, g: dict) -> dict:
        s, _, j, b = self.jreq("GET", "/api/state", cookie=g["cookie"])
        return j if isinstance(j, dict) else {"_status": s, "_body": b[:120]}

    def nonce(self, g: dict) -> str:
        s, _, j, _ = self.jreq("GET", "/api/nonce", cookie=g["cookie"])
        return (j or {}).get("nonce", "")

    def sign_body(self, g: dict, path: str, core: dict, ts=None, nonce: str | None = None) -> dict:
        if nonce is None:
            nonce = self.nonce(g)
        ts_i = int(ts if ts is not None else time.time())
        core_json = json.dumps(core, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        canonical = f"POST|{path}|{nonce}|{ts_i}|{core_json}"
        sig = hmac.new(g["key"].encode(), canonical.encode(), hashlib.sha256).hexdigest()
        body = dict(core)
        body.update({"nonce": nonce, "ts": ts_i, "sig": sig})
        return body

    def signed_post(self, g: dict, path: str, core: dict, ts=None, nonce: str | None = None):
        body = self.sign_body(g, path, core, ts=ts, nonce=nonce)
        return self.jreq("POST", path, body, cookie=g["cookie"])


class Suite:
    def __init__(self, title: str):
        self.title = title
        self.checks: list[tuple[str, bool, str]] = []

    def check(self, name: str, ok: bool, detail: str = ""):
        self.checks.append((name, bool(ok), detail))
        print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))

    def finish(self) -> int:
        passed = sum(1 for _, ok, _ in self.checks if ok)
        total = len(self.checks)
        print(f"== {self.title}: {passed}/{total} PASS")
        return 0 if passed == total else 1
