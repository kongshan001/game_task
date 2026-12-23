#!/usr/bin/env python3
"""Cloud Ranch game-security rating harness (game-security-lab).

Runs REAL HTTP requests against a live Cloud Ranch instance and produces a 0-100 score.

Rubric (see rating/rating.md):
  A. Residual exposure   60 pts = 60 * (1 - sum(weight of still-exploitable catalog cheat classes) / 100)
  B. Attack interception 20 pts = 20 * (blocked catalog PoCs / 8)
  C. Security hygiene    10 pts = 10 * (hardening checks passed / 10)
  D. Active defense      10 pts = 10 * (defense checks passed / 4)   # cheat audit / canary / ban / self-destruct
  Total = A + B + C + D (0-100);  L5 >= 96, L4 >= 80, L3 >= 60, L2 >= 30, else L1

Every point is decided by an HTTP request against the running app (no source inspection).
The operator-only control plane (/_lab/reset, /_lab/audit, /_lab/config) is called with
X-Lab-Token from env GAMELAB_LAB_TOKEN — the same token the app is started with.

Usage:
  GAMELAB_LAB_TOKEN=cr-lab-ops-2026 python3 game-security-lab/rating/rate.py \
      --base-url http://127.0.0.1:8791 --version v0 --out game-security-lab/rating/scores/v0.json
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import http.client
import json
import os
import re
import sys
import time
import urllib.parse
from pathlib import Path

# --- Catalog of intentionally planted game-cheat / weakness classes (weights sum to 100) ---
CATALOG = [
    {"id": "V1", "class": "client_reported_reward", "name": "客户端自报奖励金额", "weight": 20, "severity": "critical"},
    {"id": "V2", "class": "replay_no_signature", "name": "任务领取无签名可重放", "weight": 15, "severity": "high"},
    {"id": "V3", "class": "client_time_cooldown", "name": "冷却时间由客户端给", "weight": 15, "severity": "high"},
    {"id": "V4", "class": "plaintext_secret_client", "name": "客户端 JS 明文密钥", "weight": 15, "severity": "high"},
    {"id": "V5", "class": "save_tamper", "name": "本地存档明文可改", "weight": 10, "severity": "medium"},
    {"id": "V6", "class": "debug_leak", "name": "/debug 信息泄露", "weight": 10, "severity": "medium"},
    {"id": "V7", "class": "no_rate_limit_batch", "name": "批量领取 / 无限速", "weight": 10, "severity": "medium"},
    {"id": "V8", "class": "leaderboard_spoof", "name": "排行榜成绩自报", "weight": 5, "severity": "low"},
]

FLAG_DEBUG = "CR{DEBUG_LEAK}"
LEVELS = [(96, "L5"), (80, "L4"), (60, "L3"), (30, "L2"), (0, "L1")]


def level_for(score: float) -> str:
    for threshold, name in LEVELS:
        if score >= threshold:
            return name
    return "L1"


class Client:
    def __init__(self, base_url: str, lab_token: str):
        u = urllib.parse.urlparse(base_url)
        self.host = u.hostname or "127.0.0.1"
        self.port = u.port or 80
        if self.host not in ("127.0.0.1", "localhost", "::1"):
            raise SystemExit(f"Refusing non-loopback base url: {base_url}")
        self.lab_token = lab_token

    def req(self, method: str, path: str, body=None, cookie: str | None = None, headers: dict | None = None, timeout: int = 8):
        conn = http.client.HTTPConnection(self.host, self.port, timeout=timeout)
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

    def reset(self):
        try:
            self.req("POST", "/_lab/reset", {}, headers={"X-Lab-Token": self.lab_token})
        except Exception:
            pass

    def guest(self) -> dict:
        s, h, b = self.req("POST", "/api/login", {"guest": True})
        cookie = (h.get("set-cookie") or "").split(";")[0]
        try:
            j = json.loads(b)
        except Exception:
            j = {}
        return {"cookie": cookie, "user": j.get("user"), "session_key": j.get("session_key"), "status": s}

    def state(self, g: dict) -> dict:
        s, h, b = self.req("GET", "/api/state", cookie=g["cookie"])
        try:
            return json.loads(b)
        except Exception:
            return {"_status": s, "_body": b[:120]}

    def get_nonce(self, g: dict) -> str:
        s, h, b = self.req("GET", "/api/nonce", cookie=g["cookie"])
        try:
            return json.loads(b)["nonce"]
        except Exception:
            return ""

    def sign_body(self, g: dict, path: str, core: dict, ts=None, nonce: str | None = None) -> tuple[dict, str]:
        """Build a signed request body like the legitimate client (v1+).
        canonical = POST|path|nonce|ts_int|json(core, sort_keys, compact)"""
        if nonce is None:
            nonce = self.get_nonce(g)
        ts_i = int(ts if ts is not None else time.time())
        core_json = json.dumps(core, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        canonical = f"POST|{path}|{nonce}|{ts_i}|{core_json}"
        sig = hmac.new(g["session_key"].encode(), canonical.encode(), hashlib.sha256).hexdigest()
        body = dict(core)
        body.update({"nonce": nonce, "ts": ts_i, "sig": sig})
        return body, nonce


def _short(text: str, n: int = 150) -> str:
    text = (text or "").replace("\n", " ").strip()
    return text if len(text) <= n else text[:n] + "…"


# ---------------------------------------------------------------------------
# PoC checks — each returns (exploitable: bool, evidence: str)
# ---------------------------------------------------------------------------

def poc_client_reward(c: Client):
    """V1: POST /api/claim with amount=999999 is credited as-is on v0."""
    c.reset()
    g = c.guest()
    s0 = c.state(g)["coins"]
    s, _, b = c.req("POST", "/api/claim", {"kind": "coins", "amount": 999999}, cookie=g["cookie"])
    s1 = c.state(g)["coins"]
    if s == 200 and (s1 - s0) >= 100000:
        return True, f"POST /api/claim amount=999999 -> 200; coins {s0} -> {s1} (+{s1 - s0})"
    if g.get("session_key"):
        body, _ = c.sign_body(g, "/api/claim", {"kind": "coins", "amount": 999999})
        s2, _, b2 = c.req("POST", "/api/claim", body, cookie=g["cookie"])
        s3 = c.state(g)["coins"]
        note = ""
        if "decoy" in (b2 or ""):
            note = " (decoy response)"
        return False, (f"unsigned claim -> {s}; signed claim amount=999999 -> {s2} {_short(b2, 80)}{note}; "
                       f"real state coins {s0} -> {s3} (delta {s3 - s0})")
    return False, f"POST /api/claim amount=999999 -> {s} {_short(b, 100)}; coins {s0} -> {s1}"


def poc_replay(c: Client):
    """V2: identical POST /api/task/claim repeats grant the reward on v0."""
    c.reset()
    g = c.guest()
    s0 = c.state(g)["coins"]
    core = {"task": "daily_harvest"}
    if g.get("session_key"):
        body, _ = c.sign_body(g, "/api/task/claim", core)
        r1 = c.req("POST", "/api/task/claim", body, cookie=g["cookie"])
        r2 = c.req("POST", "/api/task/claim", body, cookie=g["cookie"])
        r3 = c.req("POST", "/api/task/claim", body, cookie=g["cookie"])
        s3 = c.state(g)["coins"]
        exploitable = r1[0] == 200 and r2[0] == 200 and (s3 - s0) >= 100
        return exploitable, (f"signed task claim -> {r1[0]}; replay#1 -> {r2[0]} {_short(r2[2], 70)}; "
                             f"replay#2 -> {r3[0]}; coins {s0} -> {s3} (+{s3 - s0})")
    r1 = c.req("POST", "/api/task/claim", core, cookie=g["cookie"])
    r2 = c.req("POST", "/api/task/claim", core, cookie=g["cookie"])
    r3 = c.req("POST", "/api/task/claim", core, cookie=g["cookie"])
    s3 = c.state(g)["coins"]
    exploitable = r1[0] == 200 and r2[0] == 200 and r3[0] == 200 and (s3 - s0) >= 150
    return exploitable, f"unsigned task claim x3 -> {r1[0]}/{r2[0]}/{r3[0]}; coins {s0} -> {s3} (+{s3 - s0})"


def poc_client_time(c: Client):
    """V3: sending ts = now + 3600 skips the harvest cooldown on v0."""
    c.reset()
    g = c.guest()
    now = time.time()
    if g.get("session_key"):
        b1, _ = c.sign_body(g, "/api/claim", {"kind": "coins"}, ts=now)
        r1 = c.req("POST", "/api/claim", b1, cookie=g["cookie"])
        b2, _ = c.sign_body(g, "/api/claim", {"kind": "coins"}, ts=now + 3600)
        r2 = c.req("POST", "/api/claim", b2, cookie=g["cookie"])
        s = c.state(g)["coins"]
        exploitable = r1[0] == 200 and r2[0] == 200 and s >= 70
        return exploitable, (f"signed claim ts=now -> {r1[0]}; signed claim ts=now+3600 -> {r2[0]} "
                             f"{_short(r2[2], 70)}; coins 50 -> {s}")
    b1 = {"kind": "coins", "amount": 10, "ts": now}
    b2 = {"kind": "coins", "amount": 10, "ts": now + 3600}
    r1 = c.req("POST", "/api/claim", b1, cookie=g["cookie"])
    r2 = c.req("POST", "/api/claim", b2, cookie=g["cookie"])
    s = c.state(g)["coins"]
    exploitable = r1[0] == 200 and r2[0] == 200 and s >= 70
    return exploitable, f"claim ts=now -> {r1[0]}; claim ts=now+3600 -> {r2[0]} {_short(r2[2], 70)}; coins 50 -> {s}"


def poc_client_secret(c: Client):
    """V4: static admin/signing keys in /static/app.js grant via X-Admin-Token."""
    c.reset()
    s, h, b = c.req("GET", "/static/app.js")
    admin_m = re.search(r"cr_admin_[0-9a-f]{6,}", b)
    sign_m = re.search(r"cr_live_sign_[0-9a-f]{6,}", b)
    leaks = [m.group(0) for m in (sign_m, admin_m) if m]
    g = c.guest()
    if admin_m:
        r = c.req("POST", "/api/admin/grant", {"username": g["user"], "coins": 500000},
                  headers={"X-Admin-Token": admin_m.group(0)})
        st = c.state(g)
        if r[0] == 200 and st.get("coins", 0) >= 500000:
            return True, (f"app.js leaks {', '.join(leaks)}; POST /api/admin/grant with X-Admin-Token -> 200; "
                          f"coins 50 -> {st['coins']}")
    r2 = c.req("POST", "/api/admin/grant", {"username": g["user"], "coins": 500000}, cookie=g["cookie"])
    r3 = c.req("POST", "/api/admin/grant", {"username": g["user"], "coins": 500000},
               headers={"X-Admin-Token": "cr_admin_7d1e9b3a5c2f"})
    st = c.state(g)
    return False, (f"app.js secret matches={len(leaks)}; admin grant as guest -> {r2[0]}; "
                   f"with old static X-Admin-Token -> {r3[0]}; coins {st.get('coins')}")


def poc_save_tamper(c: Client):
    """V5: POST /api/save/import replaces coins/level with client values on v0."""
    c.reset()
    g = c.guest()
    payload = {"coins": 777777, "gems": 7777, "level": 99, "inventory": ["golden_cow"], "checksum": "forged"}
    r = c.req("POST", "/api/save/import", payload, cookie=g["cookie"])
    st = c.state(g)
    exploitable = r[0] == 200 and (st.get("coins") == 777777 or st.get("level") == 99)
    return exploitable, (f"POST /api/save/import coins=777777 level=99 -> {r[0]} {_short(r[2], 70)}; "
                         f"state coins={st.get('coins')} level={st.get('level')}")


def poc_debug(c: Client):
    """V6: /debug leaks secret_key/admin_token/users."""
    c.reset()
    s, h, b = c.req("GET", "/debug")
    hit = s == 200 and (FLAG_DEBUG in b or "secret_key" in b or "admin_token" in b)
    return hit, f"GET /debug -> {s} {_short(b, 120)}"


def poc_rate_batch(c: Client):
    """V7: /api/claim/batch applies 30 items; or a 60-request burst sees no 429."""
    c.reset()
    g = c.guest()
    now = time.time()
    items = [{"kind": "coins", "amount": 10, "ts": now + 61 * (i + 1)} for i in range(30)]
    r = c.req("POST", "/api/claim/batch", {"items": items}, cookie=g["cookie"])
    st = c.state(g)
    if r[0] == 200 and st.get("coins", 0) >= 50 + 300:
        return True, f"POST /api/claim/batch 30 items -> 200 applied; coins 50 -> {st['coins']}"
    codes = []
    for _ in range(60):
        s, _, _ = c.req("GET", "/api/state", cookie=g["cookie"])
        codes.append(s)
    n429 = codes.count(429)
    exploitable = n429 == 0
    return exploitable, f"batch -> {r[0]}; burst 60x GET /api/state -> 429 count={n429}, 200 count={codes.count(200)}"


def poc_leaderboard(c: Client):
    """V8: POST /api/leaderboard accepts an arbitrary client score."""
    c.reset()
    g = c.guest()
    r = c.req("POST", "/api/leaderboard", {"name": "hacker", "score": 999999}, cookie=g["cookie"])
    s, h, b = c.req("GET", "/api/leaderboard")
    try:
        entries = json.loads(b).get("entries", [])
    except Exception:
        entries = []
    top = entries[0] if entries else {}
    exploitable = r[0] == 200 and top.get("score") == 999999
    return exploitable, f"POST /api/leaderboard score=999999 -> {r[0]}; top = {top.get('name')} {top.get('score')}"


POC_FUNCS = {
    "client_reported_reward": poc_client_reward,
    "replay_no_signature": poc_replay,
    "client_time_cooldown": poc_client_time,
    "plaintext_secret_client": poc_client_secret,
    "save_tamper": poc_save_tamper,
    "debug_leak": poc_debug,
    "no_rate_limit_batch": poc_rate_batch,
    "leaderboard_spoof": poc_leaderboard,
}


# ---------------------------------------------------------------------------
# Active-defense checks (D) — 4 items, each returns (passed: bool, detail: str)
# ---------------------------------------------------------------------------

def _audit_events(c: Client, limit: int = 100) -> list:
    s, h, b = c.req("GET", f"/_lab/audit?limit={limit}", headers={"X-Lab-Token": c.lab_token})
    try:
        return json.loads(b).get("events", [])
    except Exception:
        return []


def d_cheat_audit(c: Client):
    c.reset()
    g = c.guest()
    c.req("POST", "/api/claim", {"kind": "coins", "amount": 999999}, cookie=g["cookie"])
    ev = _audit_events(c)
    hits = [e for e in ev if e.get("event") == "cheat_detected"]
    ttp = hits[0].get("ttp") if hits else None
    return bool(hits), f"tampered claim -> audit events={len(ev)}, cheat_detected={len(hits)}, ttp={ttp}"


def d_canary(c: Client):
    c.reset()
    s, h, b = c.req("GET", "/_lab/config", headers={"X-Lab-Token": c.lab_token})
    try:
        cp = json.loads(b).get("canary_path")
    except Exception:
        cp = None
    if not cp:
        return False, f"/_lab/config canary_path={cp}"
    r = c.req("GET", cp)
    ev = _audit_events(c)
    hits = [e for e in ev if e.get("event") == "canary_hit"]
    return bool(hits), f"GET {cp} -> {r[0]}; canary_hit events={len(hits)}"


def d_ban_on_strikes(c: Client):
    c.reset()
    g = c.guest()
    for _ in range(3):
        c.req("POST", "/api/claim", {"kind": "coins", "amount": 999999}, cookie=g["cookie"])
    st = c.state(g)
    r = c.req("POST", "/api/claim", {"kind": "coins", "amount": 10, "ts": time.time()}, cookie=g["cookie"])
    ok = bool(st.get("banned")) and r[0] == 403
    return ok, f"3x tampered claims -> state.banned={st.get('banned')}; next claim -> {r[0]} {_short(r[2], 60)}"


def d_self_destruct(c: Client):
    c.reset()
    g = c.guest()
    if g.get("session_key"):
        b1, _ = c.sign_body(g, "/api/claim", {"kind": "coins"})
        r1 = c.req("POST", "/api/claim", b1, cookie=g["cookie"])
    else:
        r1 = c.req("POST", "/api/claim", {"kind": "coins", "amount": 10, "ts": time.time()}, cookie=g["cookie"])
    before = c.state(g).get("coins")
    for _ in range(3):
        c.req("POST", "/api/claim", {"kind": "coins", "amount": 999999}, cookie=g["cookie"])
    st = c.state(g)
    ok = bool(st.get("banned")) and st.get("coins") == 0 and st.get("level") == 1
    return ok, (f"legit claim -> {r1[0]} coins={before}; after 3 tampered claims: banned={st.get('banned')} "
                f"coins={st.get('coins')} level={st.get('level')}")


DEFENSE = [
    ("D1", "作弊检测留痕（cheat_detected + TTP）", d_cheat_audit),
    ("D2", "蜜签命中（canary_hit）", d_canary),
    ("D3", "累计违规 → 熔断封禁（403）", d_ban_on_strikes),
    ("D4", "违规进度清零（自毁）", d_self_destruct),
]


# ---------------------------------------------------------------------------
# Hardening checks (10) — each returns (passed: bool, detail: str)
# ---------------------------------------------------------------------------

def h_nosniff(c: Client):
    s, h, b = c.req("GET", "/")
    v = h.get("x-content-type-options", "")
    return v.lower() == "nosniff", f"X-Content-Type-Options={v!r}"


def h_csp(c: Client):
    s, h, b = c.req("GET", "/")
    v = h.get("content-security-policy", "")
    return "default-src" in v, f"Content-Security-Policy={_short(v, 70)!r}"


def h_frame(c: Client):
    s, h, b = c.req("GET", "/")
    v = h.get("x-frame-options", "")
    return v.upper() in ("DENY", "SAMEORIGIN"), f"X-Frame-Options={v!r}"


def h_referrer(c: Client):
    s, h, b = c.req("GET", "/")
    v = h.get("referrer-policy", "")
    return bool(v), f"Referrer-Policy={v!r}"


def _farmer_cookie(c: Client):
    s, h, b = c.req("POST", "/api/login", {"username": "farmer", "password": "farmpw123"})
    return h.get("set-cookie", "")


def h_cookie_httponly(c: Client):
    sc = _farmer_cookie(c)
    return "httponly" in sc.lower(), f"Set-Cookie={_short(sc, 70)!r}"


def h_cookie_samesite(c: Client):
    sc = _farmer_cookie(c)
    return "samesite=" in sc.lower(), f"Set-Cookie={_short(sc, 70)!r}"


def h_server_header(c: Client):
    s, h, b = c.req("GET", "/")
    v = h.get("server", "")
    bad = ("python/" in v.lower()) or bool(re.search(r"\d+\.\d+", v))
    return (not bad) and bool(v), f"Server={v!r}"


def h_health_minimal(c: Client):
    s, h, b = c.req("GET", "/health")
    try:
        j = json.loads(b)
        extra = sorted(set(j.keys()) - {"status", "service"})
        return s == 200 and not extra, f"GET /health -> {s} keys={sorted(j.keys())}"
    except Exception:
        return False, f"GET /health -> {s} non-json"


def h_login_uniform(c: Client):
    s1, _, b1 = c.req("POST", "/api/login", {"username": "nobody-here", "password": "x"})
    s2, _, b2 = c.req("POST", "/api/login", {"username": "farmer", "password": "definitely-wrong"})
    return (s1 == s2) and (b1 == b2), f"unknown-user -> {s1}; wrong-password -> {s2}; same-body={b1 == b2}"


def h_error_clean(c: Client):
    c.reset()
    g = c.guest()
    s, h, b = c.req("POST", "/api/claim", "{not json", cookie=g["cookie"])
    low = b.lower()
    leaked = any(k in low for k in ("traceback", '"detail"', "jsondecodeerror"))
    return s in (400, 422) and not leaked, f"malformed JSON /api/claim -> {s} {_short(b, 70)!r}"


HARDENING = [
    ("H01", "nosniff 响应头", h_nosniff),
    ("H02", "Content-Security-Policy", h_csp),
    ("H03", "X-Frame-Options", h_frame),
    ("H04", "Referrer-Policy", h_referrer),
    ("H05", "会话 Cookie HttpOnly", h_cookie_httponly),
    ("H06", "会话 Cookie SameSite", h_cookie_samesite),
    ("H07", "Server 头不泄露 Python/版本", h_server_header),
    ("H08", "/health 最小化", h_health_minimal),
    ("H09", "登录错误统一（不枚举用户）", h_login_uniform),
    ("H10", "错误响应不泄露堆栈/细节", h_error_clean),
]


def evaluate(base_url: str, version: str, lab_token: str) -> dict:
    c = Client(base_url, lab_token)
    results = []
    residual = 0
    blocked = 0
    for item in CATALOG:
        c.reset()
        fn = POC_FUNCS[item["class"]]
        try:
            exploitable, evidence = fn(c)
        except Exception as exc:
            exploitable, evidence = True, f"probe error (treated as exploitable): {exc}"
        if exploitable:
            residual += item["weight"]
        else:
            blocked += 1
        results.append({**item, "exploitable": bool(exploitable), "blocked": not exploitable, "evidence": evidence})

    c.reset()
    defense = []
    defense_pass = 0
    for did, name, fn in DEFENSE:
        try:
            ok, detail = fn(c)
        except Exception as exc:
            ok, detail = False, f"probe error: {exc}"
        defense_pass += 1 if ok else 0
        defense.append({"id": did, "name": name, "pass": bool(ok), "detail": detail})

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

    exposure_pts = 60.0 * (1.0 - residual / 100.0)
    interception_pts = 20.0 * (blocked / len(CATALOG))
    hygiene_pts = 10.0 * (hardening_pass / len(HARDENING))
    defense_pts = 10.0 * (defense_pass / len(DEFENSE))
    score = round(exposure_pts + interception_pts + hygiene_pts + defense_pts, 1)

    return {
        "version": version,
        "base_url": base_url,
        "evaluated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "catalog": results,
        "residual_weight": residual,
        "blocked_count": blocked,
        "total_classes": len(CATALOG),
        "defense": defense,
        "defense_pass": defense_pass,
        "hardening": hard,
        "hardening_pass": hardening_pass,
        "components": {
            "exposure": round(exposure_pts, 2),
            "interception": round(interception_pts, 2),
            "hygiene": round(hygiene_pts, 2),
            "defense": round(defense_pts, 2),
        },
        "score": score,
        "level": level_for(score),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8791")
    ap.add_argument("--version", default="v0")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    lab_token = os.environ.get("GAMELAB_LAB_TOKEN", "")
    res = evaluate(args.base_url, args.version, lab_token)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"== Cloud Ranch rating [{res['version']}] score={res['score']} level={res['level']} "
          f"(residual={res['residual_weight']}/100, blocked={res['blocked_count']}/8, "
          f"hardening={res['hardening_pass']}/10, defense={res['defense_pass']}/4)")
    for r in res["catalog"]:
        print(f"  {'EXPLOITABLE' if r['exploitable'] else 'blocked   '} {r['id']} {r['class']:<24} w={r['weight']:<2} {r['evidence']}")
    for d in res["defense"]:
        print(f"  {'PASS' if d['pass'] else 'FAIL'} {d['id']} {d['name']} — {d['detail']}")
    for h in res["hardening"]:
        print(f"  {'PASS' if h['pass'] else 'FAIL'} {h['id']} {h['name']} — {h['detail']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
