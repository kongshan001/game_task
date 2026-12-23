#!/usr/bin/env python3
"""Cloud Ranch functional smoke test — 22 assertions, must pass on v0..v3.

Version-adaptive: if the login response carries a session_key (v1+) the test signs
mutating requests exactly like the legitimate client; on v0 it sends plain bodies.
Only talks to 127.0.0.1.

  python3 game-security-lab/app/smoke.py --base-url http://127.0.0.1:8791
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import http.client
import json
import sys
import time
import urllib.parse


class Client:
    def __init__(self, base_url: str):
        u = urllib.parse.urlparse(base_url)
        if u.hostname not in ("127.0.0.1", "localhost", "::1"):
            raise SystemExit(f"refusing non-loopback base url: {base_url}")
        self.host = u.hostname
        self.port = u.port or 80

    def req(self, method: str, path: str, body=None, cookie: str | None = None, headers: dict | None = None):
        conn = http.client.HTTPConnection(self.host, self.port, timeout=8)
        h = dict(headers or {})
        if cookie:
            h["Cookie"] = cookie
        data = None
        if body is not None:
            if isinstance(body, dict):
                data = json.dumps(body, ensure_ascii=False).encode("utf-8")
                h.setdefault("Content-Type", "application/json")
            else:
                data = body.encode("utf-8")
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
        return s, j, h, b


def login(c: Client, body: dict) -> dict:
    s, j, h, _ = c.jreq("POST", "/api/login", body)
    cookie = (h.get("set-cookie") or "").split(";")[0]
    return {"status": s, "json": j or {}, "cookie": cookie, "session_key": (j or {}).get("session_key"),
            "user": (j or {}).get("user")}


def signed_post(c: Client, g: dict, path: str, core: dict, plain_extra: dict | None = None):
    """Sign like the real client when the session has a key; otherwise send a v0 plain body."""
    if g.get("session_key"):
        s, j, _, b = c.jreq("GET", "/api/nonce", cookie=g["cookie"])
        nonce = (j or {}).get("nonce", "")
        ts_i = int(time.time())
        core_json = json.dumps(core, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        canonical = f"POST|{path}|{nonce}|{ts_i}|{core_json}"
        sig = hmac.new(g["session_key"].encode(), canonical.encode(), hashlib.sha256).hexdigest()
        body = dict(core)
        body.update({"nonce": nonce, "ts": ts_i, "sig": sig})
        return c.jreq("POST", path, body, cookie=g["cookie"])
    body = dict(core)
    if plain_extra:
        body.update(plain_extra)
    return c.jreq("POST", path, body, cookie=g["cookie"])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8791")
    args = ap.parse_args()
    c = Client(args.base_url)
    checks: list[tuple[str, bool, str]] = []

    def check(name: str, ok: bool, detail: str = ""):
        checks.append((name, bool(ok), detail))
        print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))

    try:
        # 1-3 static endpoints
        s, j, _, _ = c.jreq("GET", "/health")
        check("01 /health 200 status=ok", s == 200 and (j or {}).get("status") == "ok", f"{s} {j}")
        s, _, _, b = c.jreq("GET", "/")
        check("02 GET / 游戏首页", s == 200 and "云端牧场" in b and "/static/app.js" in b, f"{s} {len(b)}B")
        s, _, _, b = c.jreq("GET", "/static/app.js")
        check("03 GET /static/app.js 客户端脚本", s == 200 and "fetch(" in b, f"{s} {len(b)}B")

        # 4-6 guest login + auth boundary
        g_a = login(c, {"guest": True})
        check("04 游客登录", g_a["status"] == 200 and g_a["json"].get("ok") is True
              and str(g_a["user"]).startswith("guest-") and g_a["cookie"].startswith("cr_sid="),
              f"user={g_a['user']}")
        s, j, _, _ = c.jreq("GET", "/api/state")
        check("05 未登录 /api/state → 401", s == 401, f"{s} {j}")
        s, j, _, _ = c.jreq("GET", "/api/state", cookie=g_a["cookie"])
        check("06 登录后 state 初始值", s == 200 and j.get("coins") == 50 and j.get("level") == 1
              and isinstance(j.get("inventory"), list) and j.get("banned") is False,
              f"coins={j.get('coins')} level={j.get('level')} banned={j.get('banned')}")

        # 7-8 harvest + cooldown
        s, j, _, _ = signed_post(c, g_a, "/api/claim", {"kind": "coins"}, {"kind": "coins", "amount": 10, "ts": time.time()})
        check("07 收获金币 +10", s == 200 and j.get("credited") == 10 and j.get("coins") == 60, f"{s} {j}")
        s, j, _, _ = signed_post(c, g_a, "/api/claim", {"kind": "coins"}, {"kind": "coins", "amount": 10, "ts": time.time()})
        check("08 冷却期内再次收获 → 429", s == 429, f"{s} {j}")

        # 9-10 fresh guest: gem harvest + first task claim
        g_b = login(c, {"guest": True})
        s, j, _, _ = signed_post(c, g_b, "/api/claim", {"kind": "gems"}, {"kind": "gems", "amount": 1, "ts": time.time()})
        check("09 采钻 +1", s == 200 and j.get("credited") == 1 and j.get("gems") == 1, f"{s} {j}")
        s, j, _, _ = signed_post(c, g_b, "/api/task/claim", {"task": "daily_harvest"}, {"task": "daily_harvest"})
        check("10 每日任务首次领取 +50", s == 200 and j.get("reward") == 50 and j.get("coins") == 100, f"{s} {j}")

        # 11-13 password accounts
        farmer = login(c, {"username": "farmer", "password": "farmpw123"})
        check("11 玩家密码登录", farmer["status"] == 200 and farmer["user"] == "farmer" and farmer["json"].get("role") == "player",
              f"{farmer['status']} coins={farmer['json'].get('coins')}")
        s, j, _, _ = c.jreq("POST", "/api/login", {"username": "farmer", "password": "wrong-password"})
        check("12 错误密码 → 401", s == 401, f"{s} {j}")
        admin = login(c, {"username": "admin", "password": "Admin-CR-7f3a-Long"})
        check("13 管理员登录", admin["status"] == 200 and admin["json"].get("role") == "admin", f"{admin['status']}")

        # 14-18 game features on a third guest
        g_c = login(c, {"guest": True})
        s, j, _, _ = c.jreq("POST", "/api/admin/grant", {"username": g_c["user"], "coins": 5}, cookie=admin["cookie"])
        s2, st, _, _ = c.jreq("GET", "/api/state", cookie=g_c["cookie"])
        check("14 管理员会话发放金币 5", s == 200 and s2 == 200 and st.get("coins") == 55, f"{s} coins={st.get('coins')}")
        s, j, _, _ = c.jreq("GET", "/api/leaderboard")
        entries = (j or {}).get("entries", [])
        check("15 排行榜列表", s == 200 and len(entries) >= 3 and entries[0]["score"] >= entries[-1]["score"],
              f"{len(entries)} entries top={entries[0] if entries else None}")
        if g_c.get("session_key"):
            s, j, _, _ = signed_post(c, g_c, "/api/leaderboard/sync", {})
            ok = s == 200 and (j or {}).get("ok") is True and (j or {}).get("entry", {}).get("score", 0) >= 55
        else:
            s, j, _, _ = c.jreq("POST", "/api/leaderboard", {"name": g_c["user"], "score": 55}, cookie=g_c["cookie"])
            ok = s == 200 and (j or {}).get("ok") is True
        check("16 排行榜同步（服务端计分/自报）", ok, f"{s} {j}")
        s, j, _, _ = c.jreq("GET", "/api/save", cookie=g_c["cookie"])
        check("17 导出存档", s == 200 and (j or {}).get("coins") == 55, f"{s} coins={(j or {}).get('coins')}")
        if g_c.get("session_key"):
            s, j, _, _ = c.jreq("POST", "/api/save/import", {"note": "smoke"}, cookie=g_c["cookie"])
            check("18 存档导入（仅非权威字段）", s == 200, f"{s} {j}")
        else:
            s, j, _, _ = c.jreq("POST", "/api/save/import", {"coins": 55, "gems": 0, "level": 1, "inventory": ["新手干草叉"]}, cookie=g_c["cookie"])
            check("18 存档导入（v0 明文存档）", s == 200 and (j or {}).get("coins") == 55, f"{s} {j}")

        # 19-22 auth boundary + nonce + control plane
        s, j, _, _ = c.jreq("POST", "/api/logout", {}, cookie=g_c["cookie"])
        s2, j2, _, _ = c.jreq("GET", "/api/state", cookie=g_c["cookie"])
        check("19 登出后会话失效 → 401", s == 200 and s2 == 401, f"logout={s} state={s2}")
        s, j, _, _ = c.jreq("GET", "/api/nonce", cookie=g_a["cookie"])
        check("20 /api/nonce 可取 nonce", s == 200 and isinstance((j or {}).get("nonce"), str) and len(j["nonce"]) >= 16,
              f"{s} nonce_len={len((j or {}).get('nonce', ''))}")
        s, j, _, _ = c.jreq("POST", "/api/claim", {"kind": "coins", "amount": 10, "ts": time.time()})
        check("21 未登录 claim → 401", s == 401, f"{s} {j}")
        s, j, _, _ = c.jreq("GET", "/_lab/config")
        check("22 无 token 访问 /_lab/config → 403", s == 403, f"{s} {j}")
    except Exception as exc:
        print(f"SMOKE CRASHED: {exc}")
        return 2

    passed = sum(1 for _, ok, _ in checks if ok)
    print(f"== Cloud Ranch smoke: {passed}/{len(checks)} PASS")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
