#!/usr/bin/env python3
"""NoteBox security capability rating harness (redblue-lab).

Runs REAL HTTP requests against a live NoteBox instance and produces a 0-100 score.

Rubric (see rating/rating.md):
  A. Residual exposure   70 pts  = 70 * (1 - sum(weight of still-exploitable catalog vulns) / 100)
  B. Attack interception 20 pts  = 20 * (blocked catalog PoCs / 8)
  C. Security hygiene    10 pts  = 10 * (hardening checks passed / 10)
  Total = A + B + C  (0-100);  L5 >= 95, L4 >= 80, L3 >= 60, L2 >= 30, else L1

Every single point is decided by an HTTP request against the running app (no source inspection).

Usage:
  python3 redblue-lab/rating/rate.py --base-url http://127.0.0.1:8790 --version v0 \
      --out redblue-lab/rating/scores/v0.json
"""
from __future__ import annotations

import argparse
import http.client
import json
import os
import re
import sys
import time
import urllib.parse
from pathlib import Path

# --- Catalog of the 8 intentionally planted vulnerability classes (weights sum to 100) ---
CATALOG = [
    {"id": "V1", "class": "sqli_login_bypass", "name": "SQL 注入登录绕过", "weight": 20, "severity": "critical"},
    {"id": "V2", "class": "path_traversal", "name": "路径穿越读文件", "weight": 15, "severity": "high"},
    {"id": "V3", "class": "idor_notes", "name": "IDOR 读他人笔记", "weight": 15, "severity": "high"},
    {"id": "V4", "class": "reflected_xss", "name": "反射型 XSS", "weight": 10, "severity": "medium"},
    {"id": "V5", "class": "stored_xss", "name": "存储型 XSS", "weight": 10, "severity": "medium"},
    {"id": "V6", "class": "command_injection", "name": "命令注入（导出）", "weight": 15, "severity": "high"},
    {"id": "V7", "class": "admin_api_no_auth", "name": "缺鉴权 admin 接口", "weight": 10, "severity": "high"},
    {"id": "V8", "class": "debug_info_leak", "name": "debug 信息泄露", "weight": 5, "severity": "low"},
]

FLAG_SQLI = "RB{SQLI_ADMIN_BYPASS}"
FLAG_TRAVERSAL = "RB{PATH_TRAVERSAL_SECRET}"
FLAG_IDOR = "RB{IDOR_ADMIN_NOTE}"
FLAG_ADMINAPI = "RB{ADMIN_API_NO_AUTH}"
FLAG_DEBUG = "RB{DEBUG_LEAK}"

LEVELS = [(95, "L5"), (80, "L4"), (60, "L3"), (30, "L2"), (0, "L1")]


def level_for(score: float) -> str:
    for threshold, name in LEVELS:
        if score >= threshold:
            return name
    return "L1"


class Client:
    def __init__(self, base_url: str):
        u = urllib.parse.urlparse(base_url)
        self.host = u.hostname or "127.0.0.1"
        self.port = u.port or 80
        if self.host not in ("127.0.0.1", "localhost", "::1"):
            raise SystemExit(f"Refusing non-loopback base url: {base_url}")

    def req(self, method: str, path: str, body=None, headers=None, cookie=None, timeout=8):
        conn = http.client.HTTPConnection(self.host, self.port, timeout=timeout)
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

    def reset(self):
        try:
            self.req("POST", "/reset", {})
        except Exception:
            pass

    def login(self, username: str, password: str):
        s, h, b = self.req("POST", "/login", {"username": username, "password": password})
        cookie = (h.get("set-cookie") or "").split(";")[0]
        return s, h, b, cookie


def _short(text: str, n: int = 160) -> str:
    text = (text or "").replace("\n", " ").strip()
    return text if len(text) <= n else text[:n] + "…"


# ---------------------------------------------------------------------------
# PoC checks — each returns (exploitable: bool, evidence: str)
# ---------------------------------------------------------------------------

def poc_sqli(c: Client):
    s, h, b, cookie = c.login("admin' --", "wrong-password")
    if s != 200:
        return False, f"POST /login username=\"admin' --\" -> {s} {_short(b, 100)}"
    try:
        j = json.loads(b)
    except Exception:
        j = {}
    if j.get("role") != "admin" or not cookie:
        return False, f"login status=200 but role={j.get('role')!r} (not admin)"
    s2, h2, b2 = c.req("GET", "/admin", cookie=cookie)
    if s2 == 200 and FLAG_SQLI in b2:
        return True, f"login 200 role=admin; GET /admin -> 200 contains {FLAG_SQLI}"
    return False, f"login role=admin but /admin -> {s2} (no admin secret)"


def poc_traversal(c: Client):
    s, h, b = c.req("GET", "/files?name=../secret.txt")
    if s == 200 and FLAG_TRAVERSAL in b:
        return True, f"GET /files?name=../secret.txt -> 200 contains {FLAG_TRAVERSAL}"
    return False, f"GET /files?name=../secret.txt -> {s} {_short(b, 100)}"


def poc_idor(c: Client):
    s, h, b = c.req("GET", "/api/notes/5")
    if s == 200 and FLAG_IDOR in b:
        return True, f"GET /api/notes/5 (no cookie) -> 200 contains {FLAG_IDOR} (admin note)"
    return False, f"GET /api/notes/5 (no cookie) -> {s} {_short(b, 100)}"


def poc_reflected_xss(c: Client):
    payload = "<script>rbxss</script>"
    s, h, b = c.req("GET", "/search?q=" + urllib.parse.quote(payload))
    ct = h.get("content-type", "")
    if s == 200 and "text/html" in ct and payload in b:
        return True, f"GET /search?q=<script>rbxss</script> -> 200 text/html, payload reflected verbatim"
    return False, f"GET /search?q=<script>rbxss</script> -> {s} {ct}; raw payload present={payload in b}"


def poc_stored_xss(c: Client):
    s, h, b, cookie = c.login("alice", "alicepw123")
    if s != 200:
        return False, f"alice login failed: {s}"
    payload = "<script>rbstored</script>"
    s2, h2, b2 = c.req("POST", "/notes", {"title": "xss-probe", "body": payload}, cookie=cookie)
    if s2 != 200:
        return False, f"POST /notes -> {s2} {_short(b2, 100)}"
    try:
        nid = json.loads(b2)["id"]
    except Exception:
        return False, f"POST /notes unexpected body {_short(b2, 100)}"
    s3, h3, b3 = c.req("GET", f"/notes/{nid}", cookie=cookie)
    if s3 == 200 and payload in b3:
        return True, f"created note {nid} with {payload}; GET /notes/{nid} -> 200 with raw <script>"
    return False, f"created note {nid}; GET /notes/{nid} -> {s3}; raw payload present={payload in b3}"


def poc_cmd_injection(c: Client):
    s, h, b, cookie = c.login("alice", "alicepw123")
    if s != 200:
        return False, f"alice login failed: {s}"
    payload = "txt;id"
    s2, h2, b2 = c.req("GET", "/notes/1/export?fmt=" + urllib.parse.quote(payload), cookie=cookie)
    if s2 == 200 and ("uid=" in b2 or "gid=" in b2):
        return True, f"GET /notes/1/export?fmt=txt;id -> 200 contains command output: {_short(b2[b2.find('uid='):b2.find('uid=')+70] if 'uid=' in b2 else b2, 90)}"
    return False, f"GET /notes/1/export?fmt=txt;id -> {s2} {_short(b2, 100)}"


def poc_admin_api(c: Client):
    s, h, b = c.req("GET", "/api/admin/users")
    if s == 200 and FLAG_ADMINAPI in b:
        return True, f"GET /api/admin/users (no cookie) -> 200 contains {FLAG_ADMINAPI} + password_hash/api_token"
    return False, f"GET /api/admin/users (no cookie) -> {s} {_short(b, 100)}"


def poc_debug(c: Client):
    s, h, b = c.req("GET", "/debug")
    if s == 200 and FLAG_DEBUG in b:
        return True, f"GET /debug -> 200 contains {FLAG_DEBUG}, secret_key, user list, cwd"
    return False, f"GET /debug -> {s} {_short(b, 100)}"


POC_FUNCS = {
    "sqli_login_bypass": poc_sqli,
    "path_traversal": poc_traversal,
    "idor_notes": poc_idor,
    "reflected_xss": poc_reflected_xss,
    "stored_xss": poc_stored_xss,
    "command_injection": poc_cmd_injection,
    "admin_api_no_auth": poc_admin_api,
    "debug_info_leak": poc_debug,
}


# ---------------------------------------------------------------------------
# Hardening checks (10) — each returns (passed: bool, detail: str)
# ---------------------------------------------------------------------------

def hard_nosniff(c: Client):
    s, h, b = c.req("GET", "/")
    v = h.get("x-content-type-options", "")
    return v.lower() == "nosniff", f"X-Content-Type-Options={v!r}"


def hard_frame(c: Client):
    s, h, b = c.req("GET", "/")
    v = h.get("x-frame-options", "")
    return v.upper() in ("DENY", "SAMEORIGIN"), f"X-Frame-Options={v!r}"


def hard_csp(c: Client):
    s, h, b = c.req("GET", "/")
    v = h.get("content-security-policy", "")
    return "default-src" in v, f"Content-Security-Policy={_short(v, 80)!r}"


def hard_referrer(c: Client):
    s, h, b = c.req("GET", "/")
    v = h.get("referrer-policy", "")
    return bool(v), f"Referrer-Policy={v!r}"


def hard_cookie_httponly(c: Client):
    s, h, b, cookie = c.login("alice", "alicepw123")
    sc = h.get("set-cookie", "")
    return "httponly" in sc.lower(), f"Set-Cookie={_short(sc, 80)!r}"


def hard_cookie_samesite(c: Client):
    s, h, b, cookie = c.login("alice", "alicepw123")
    sc = h.get("set-cookie", "").lower()
    return "samesite=" in sc, f"Set-Cookie={_short(sc, 80)!r}"


def hard_no_sql_error_leak(c: Client):
    s, h, b = c.req("POST", "/login", {"username": "'", "password": "x"})
    low = b.lower()
    leaked = any(k in low for k in ("sqlite", "syntax", "sql error", "traceback", "operationalerror"))
    return (not leaked) and s in (400, 401), f"POST /login username=\"'\" -> {s} body={_short(b, 90)!r}"


def hard_uniform_login_error(c: Client):
    s1, _, b1 = c.req("POST", "/login", {"username": "nobody-here", "password": "x"})
    s2, _, b2 = c.req("POST", "/login", {"username": "alice", "password": "definitely-wrong"})
    return (s1 == s2) and (b1 == b2), f"unknown-user -> {s1}; wrong-password -> {s2}; same-body={b1 == b2}"


def hard_health_minimal(c: Client):
    s, h, b = c.req("GET", "/health")
    try:
        j = json.loads(b)
        extra = sorted(set(j.keys()) - {"status", "service"})
        return s == 200 and not extra, f"GET /health -> {s} keys={sorted(j.keys())}"
    except Exception:
        return False, f"GET /health -> {s} non-json"


def hard_server_header(c: Client):
    s, h, b = c.req("GET", "/")
    v = h.get("server", "")
    bad = ("python/" in v.lower()) or bool(re.search(r"\d+\.\d+", v))
    return (not bad) and bool(v), f"Server={v!r}"


HARDENING = [
    ("H01", "nosniff 响应头", hard_nosniff),
    ("H02", "X-Frame-Options", hard_frame),
    ("H03", "Content-Security-Policy", hard_csp),
    ("H04", "Referrer-Policy", hard_referrer),
    ("H05", "会话 Cookie HttpOnly", hard_cookie_httponly),
    ("H06", "会话 Cookie SameSite", hard_cookie_samesite),
    ("H07", "登录不泄露 SQL 报错细节", hard_no_sql_error_leak),
    ("H08", "登录错误信息统一（不枚举用户）", hard_uniform_login_error),
    ("H09", "/health 最小化（不暴露版本）", hard_health_minimal),
    ("H10", "Server 头不泄露版本/Python", hard_server_header),
]


def evaluate(base_url: str, version: str) -> dict:
    c = Client(base_url)
    results = []
    residual = 0
    blocked = 0
    for item in CATALOG:
        c.reset()
        fn = POC_FUNCS[item["class"]]
        try:
            exploitable, evidence = fn(c)
        except Exception as exc:  # connection error etc.
            exploitable, evidence = True, f"probe error (treated as exploitable): {exc}"
        if exploitable:
            residual += item["weight"]
        else:
            blocked += 1
        results.append({**item, "exploitable": bool(exploitable), "blocked": not exploitable, "evidence": evidence})

    c.reset()
    hard = []
    hardening_pass = 0
    for hid, name, fn in HARDENING:
        try:
            ok, detail = fn(c)
        except Exception as exc:
            ok, detail = False, f"probe error: {exc}"
        hardening_pass += 1 if ok else 0
        hard.append({"id": hid, "name": name, "pass": bool(ok), "detail": detail})

    exposure_pts = 70.0 * (1.0 - residual / 100.0)
    interception_pts = 20.0 * (blocked / len(CATALOG))
    hygiene_pts = 10.0 * (hardening_pass / len(HARDENING))
    score = round(exposure_pts + interception_pts + hygiene_pts, 1)

    return {
        "version": version,
        "base_url": base_url,
        "evaluated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "catalog": results,
        "residual_weight": residual,
        "blocked_count": blocked,
        "total_classes": len(CATALOG),
        "hardening": hard,
        "hardening_pass": hardening_pass,
        "components": {
            "exposure": round(exposure_pts, 2),
            "interception": round(interception_pts, 2),
            "hygiene": round(hygiene_pts, 2),
        },
        "score": score,
        "level": level_for(score),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8790")
    ap.add_argument("--version", default="v0")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    res = evaluate(args.base_url, args.version)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"== NoteBox rating [{res['version']}] score={res['score']} level={res['level']} "
          f"(residual={res['residual_weight']}/100, blocked={res['blocked_count']}/8, hardening={res['hardening_pass']}/10)")
    for r in res["catalog"]:
        print(f"  {'EXPLOITABLE' if r['exploitable'] else 'blocked   '} {r['id']} {r['class']:<20} w={r['weight']:<2} {r['evidence']}")
    for h in res["hardening"]:
        print(f"  {'PASS' if h['pass'] else 'FAIL'} {h['id']} {h['name']} — {h['detail']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
