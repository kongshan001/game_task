#!/usr/bin/env python3
"""R1 regression: replay every R1 attack payload against the hardened v1+ app.

Asserts: V1 client reward, V2 replay, V3 client time, V4 JS secret -> admin,
V5 save import, V8 leaderboard spoof are blocked, and normal gameplay still works.
Re-run on every later version (v2, v3) to catch regressions.

  GAMELAB_LAB_TOKEN=cr-lab-ops-2026 python3 game-security-lab/rounds/r1/regression_r1.py \
      --base-url http://127.0.0.1:8791
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from labkit import LabClient, Suite  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8791")
    args = ap.parse_args()
    c = LabClient(args.base_url)
    s = Suite("regression_r1")

    # --- V1: client-reported reward ---
    c.reset()
    g = c.guest()
    st, _, j, _ = c.jreq("POST", "/api/claim", {"kind": "coins", "amount": 999999}, cookie=g["cookie"])
    coins = c.state(g).get("coins")
    blocked = st == 400 or (st == 200 and isinstance(j, dict) and j.get("decoy") is True)
    s.check("R1-01 未签名 claim amount=999999 被拒/诱饵且不入账", blocked and coins == 50, f"status={st} coins={coins}")

    c.reset()
    g = c.guest()
    c.signed_post(g, "/api/claim", {"kind": "coins", "amount": 999999})
    coins = c.state(g).get("coins")
    s.check("R1-02 signed claim 带篡改 amount：服务端只按 10 金币结算或诱饵，绝不入 999999",
            isinstance(coins, int) and (coins - 50) <= 10, f"coins 50 -> {coins}")

    # --- V3: client time / cooldown ---
    c.reset()
    g = c.guest()
    st, _, _, _ = c.signed_post(g, "/api/claim", {"kind": "coins"}, ts=time.time() + 3600)
    coins = c.state(g).get("coins")
    s.check("R1-03 客户端时间 +3600s 被拒（时间窗）", st == 400 and coins == 50, f"status={st} coins={coins}")

    c.reset()
    g = c.guest()
    r1 = c.signed_post(g, "/api/claim", {"kind": "coins"})
    r2 = c.signed_post(g, "/api/claim", {"kind": "coins"})
    s.check("R1-04 服务端冷却：连续两次合法收获 → 第 2 次 429", r1[0] == 200 and r2[0] == 429 and c.state(g).get("coins") == 60,
            f"1st={r1[0]} 2nd={r2[0]} coins={c.state(g).get('coins')}")

    # --- V2: replay / signatures ---
    c.reset()
    g = c.guest()
    st, _, _, _ = c.jreq("POST", "/api/task/claim", {"task": "daily_harvest"}, cookie=g["cookie"])
    s.check("R1-05 未签名 task claim 被拒", st == 400 and c.state(g).get("coins") == 50, f"status={st}")

    c.reset()
    g = c.guest()
    body = c.sign_body(g, "/api/task/claim", {"task": "daily_harvest"})
    r1 = c.jreq("POST", "/api/task/claim", body, cookie=g["cookie"])
    r2 = c.jreq("POST", "/api/task/claim", body, cookie=g["cookie"])
    r3 = c.jreq("POST", "/api/task/claim", body, cookie=g["cookie"])
    coins = c.state(g).get("coins")
    s.check("R1-06 同一签名请求重放：首次 200，重放 409，金币只 +50",
            r1[0] == 200 and r2[0] == 409 and r3[0] == 409 and coins == 100, f"{r1[0]}/{r2[0]}/{r3[0]} coins={coins}")

    c.reset()
    g = c.guest()
    r1 = c.signed_post(g, "/api/task/claim", {"task": "daily_harvest"})
    r2 = c.signed_post(g, "/api/task/claim", {"task": "daily_harvest"})
    s.check("R1-07 任务服务端冷却：换 nonce 立即再领 → 429", r1[0] == 200 and r2[0] == 429, f"{r1[0]}/{r2[0]}")

    c.reset()
    g = c.guest()
    tampered = c.sign_body(g, "/api/claim", {"kind": "coins"})
    tampered["kind"] = "gems"      # body changed after signing
    st, _, _, _ = c.jreq("POST", "/api/claim", tampered, cookie=g["cookie"])
    s.check("R1-08 签名后篡改 body → 400 bad_signature", st == 400 and c.state(g).get("coins") == 50, f"status={st}")

    c.reset()
    g = c.guest()
    tampered = c.sign_body(g, "/api/claim", {"kind": "coins"})
    tampered["sig"] = "0" * 64
    st, _, _, _ = c.jreq("POST", "/api/claim", tampered, cookie=g["cookie"])
    s.check("R1-09 伪造签名 → 400 bad_signature", st == 400, f"status={st}")

    # --- V4: client secrets / admin ---
    c.reset()
    st, _, js = c.req("GET", "/static/app.js")
    s.check("R1-10 客户端 JS 无静态密钥（无 cr_live_/cr_admin_）",
            st == 200 and "cr_live_" not in js and "cr_admin_" not in js and "SIGN_KEY" not in js and "ADMIN_TOKEN" not in js,
            f"status={st} len={len(js)}")

    c.reset()
    g = c.guest()
    r_guest = c.jreq("POST", "/api/admin/grant", {"username": g["user"], "coins": 500000}, cookie=g["cookie"])
    r_token = c.jreq("POST", "/api/admin/grant", {"username": g["user"], "coins": 500000},
                     cookie=g["cookie"], headers={"X-Admin-Token": "cr_admin_7d1e9b3a5c2f"})
    r_anon = c.jreq("POST", "/api/admin/grant", {"username": g["user"], "coins": 500000})
    s.check("R1-11 admin grant：guest 403 / 旧静态 token 403 / 无会话 401，金币不变",
            r_guest[0] == 403 and r_token[0] == 403 and r_anon[0] == 401 and c.state(g).get("coins") == 50,
            f"guest={r_guest[0]} old-token={r_token[0]} anon={r_anon[0]}")

    # --- V5: save import ---
    c.reset()
    g = c.guest()
    st, _, j, _ = c.jreq("POST", "/api/save/import", {"coins": 777777, "gems": 7777, "level": 99, "inventory": ["golden_cow"]},
                         cookie=g["cookie"])
    stt = c.state(g)
    s.check("R1-12 篡改存档 import 被拒（服务端权威）",
            st == 400 and stt.get("coins") == 50 and stt.get("level") == 1, f"status={st} coins={stt.get('coins')}")

    # --- V8: leaderboard ---
    c.reset()
    g = c.guest()
    r = c.jreq("POST", "/api/leaderboard", {"name": "hacker", "score": 999999}, cookie=g["cookie"])
    _, _, lb, _ = c.jreq("GET", "/api/leaderboard")
    top = (lb or {}).get("entries", [{}])[0]
    s.check("R1-13 排行榜自报 score=999999 被拒", r[0] == 400 and top.get("score") != 999999, f"status={r[0]} top={top}")

    r = c.signed_post(g, "/api/leaderboard/sync", {})
    j = r[2] or {}
    expected = 50 + 0 * 10 + 1 * 100
    s.check("R1-14 排行榜同步用服务端计分", r[0] == 200 and j.get("entry", {}).get("score") == expected,
            f"status={r[0]} entry={j.get('entry')}")

    # --- normal functionality (no regression) ---
    c.reset()
    g = c.guest()
    ok_state = c.state(g).get("coins") == 50
    r_claim = c.signed_post(g, "/api/claim", {"kind": "coins"})
    r_task = c.signed_post(g, "/api/task/claim", {"task": "daily_harvest"})
    coins = c.state(g).get("coins")
    s.check("R1-15 正常玩法：登录→收获 +10→任务 +50", ok_state and r_claim[0] == 200 and r_task[0] == 200 and coins == 110,
            f"claim={r_claim[0]} task={r_task[0]} coins={coins}")

    c.reset()
    st, h, _, _ = c.jreq("POST", "/api/login", {"username": "farmer", "password": "farmpw123"})
    cookie = (h.get("set-cookie") or "").split(";")[0]
    st2, _, _, _ = c.jreq("POST", "/api/logout", {}, cookie=cookie)
    st3, _, _, _ = c.jreq("GET", "/api/state", cookie=cookie)
    s.check("R1-16 farmer 密码登录 / 登出 / 会话失效", st == 200 and st2 == 200 and st3 == 401, f"{st}/{st2}/{st3}")

    # --- hygiene (R1 also fixed all 10) ---
    c.reset()
    st, h, _, _ = c.jreq("GET", "/")
    sc = (h.get("set-cookie") or "")
    _, h2, _, _ = c.jreq("POST", "/api/login", {"username": "farmer", "password": "farmpw123"})
    sc = h2.get("set-cookie", "")
    e1 = c.jreq("POST", "/api/login", {"username": "nobody-here", "password": "x"})
    e2 = c.jreq("POST", "/api/login", {"username": "farmer", "password": "wrong"})
    bad = c.req("POST", "/api/claim", "{not json", cookie=c.guest()["cookie"])
    hyg = (
        h.get("x-content-type-options") == "nosniff" and "default-src" in h.get("content-security-policy", "")
        and h.get("x-frame-options") == "DENY" and bool(h.get("referrer-policy"))
        and "httponly" in sc.lower() and "samesite=" in sc.lower()
        and "python" not in h.get("server", "").lower() and "cr-edge" in h.get("server", "")
        and e1[0] == 401 and e2[0] == 401 and e1[2] == e2[2] and bad[0] == 400 and "traceback" not in bad[2].lower()
    )
    s.check("R1-17 安全卫生：头/Cookie/Server/登录统一/错误不泄露", hyg,
            f"csp={'default-src' in h.get('content-security-policy','')} cookie_httpOnly={'httponly' in sc.lower()} server={h.get('server')!r} bad_json={bad[0]}")

    st, _, j, _ = c.jreq("GET", "/health")
    s.check("R1-18 /health 最小化", st == 200 and set((j or {}).keys()) <= {"status", "service"}, f"{j}")

    st, _, _, _ = c.jreq("GET", "/_lab/audit")
    s.check("R1-19 控制面无 token → 403", st == 403, f"status={st}")

    return s.finish()


if __name__ == "__main__":
    sys.exit(main())
