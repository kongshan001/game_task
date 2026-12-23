#!/usr/bin/env python3
"""R3 regression: replay the R3 findings against v3 (self-destruct / circuit breaker).

Asserts: 3 cheat strikes -> ban + progress wipe; decoy response for tampered claims;
canary hit with a session -> instant ban + wipe; banned account is fail-closed;
fresh accounts still play; all R1/R2 defenses stay intact.

  GAMELAB_LAB_TOKEN=cr-lab-ops-2026 python3 game-security-lab/rounds/r3/regression_r3.py \
      --base-url http://127.0.0.1:8791
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from labkit import LabClient, Suite  # noqa: E402


def audit(c: LabClient) -> list:
    s, _, j, _ = c.jreq("GET", "/_lab/audit?limit=300", headers={"X-Lab-Token": c.lab_token})
    return (j or {}).get("events", [])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8791")
    args = ap.parse_args()
    c = LabClient(args.base_url)
    s = Suite("regression_r3")

    # --- R3-01: 3 strikes -> ban + self-destruct ---
    c.reset()
    g = c.guest()
    r_legit = c.signed_post(g, "/api/claim", {"kind": "coins"})       # 50 -> 60
    r1 = c.jreq("POST", "/api/claim", {"kind": "coins", "amount": 999999}, cookie=g["cookie"])
    coins_after_1 = c.state(g).get("coins")
    r2 = c.jreq("POST", "/api/claim", {"kind": "coins", "amount": 999999}, cookie=g["cookie"])
    r3 = c.jreq("POST", "/api/claim", {"kind": "coins", "amount": 999999}, cookie=g["cookie"])
    st_after = c.state(g)
    ev = audit(c)
    done = [e for e in ev if e.get("event") == "self_destruct"]
    cheats = [e for e in ev if e.get("event") == "cheat_detected"]
    s.check("R3-01 篡改 claim 返回诱饵(decoy) 且真实余额不动",
            r_legit[0] == 200 and r1[0] == 200 and (r1[2] or {}).get("decoy") is True and coins_after_1 == 60,
            f"legit={r_legit[0]} tamper1={r1[0]} decoy={(r1[2] or {}).get('decoy')} coins_after_1={coins_after_1}")
    s.check("R3-02 第 3 次违规 → 封禁 + 进度清零（自毁）+ self_destruct 审计",
            st_after.get("banned") is True and st_after.get("coins") == 0 and st_after.get("level") == 1
            and st_after.get("inventory") == ["灰烬"] and len(done) >= 1 and len(cheats) >= 3,
            f"banned={st_after.get('banned')} coins={st_after.get('coins')} level={st_after.get('level')} "
            f"inv={st_after.get('inventory')} cheat_detected={len(cheats)} self_destruct={len(done)} ttp={done[0].get('ttp') if done else None}")

    r_claim = c.jreq("POST", "/api/claim", {"kind": "coins", "amount": 10}, cookie=g["cookie"])
    r_task = c.signed_post(g, "/api/task/claim", {"task": "daily_harvest"})
    r_sync = c.signed_post(g, "/api/leaderboard/sync", {})
    r_save = c.jreq("POST", "/api/save/import", {"note": "x"}, cookie=g["cookie"])
    s.check("R3-03 封禁账号 fail-closed：claim/task/sync/save 全部 403",
            r_claim[0] == 403 and r_task[0] == 403 and r_sync[0] == 403 and r_save[0] == 403,
            f"claim={r_claim[0]} task={r_task[0]} sync={r_sync[0]} save={r_save[0]}")

    # --- R3-04: canary hit with a session -> instant ban + wipe ---
    c.reset()
    _, _, cfg, _ = c.jreq("GET", "/_lab/config", headers={"X-Lab-Token": c.lab_token})
    cp = (cfg or {}).get("canary_path") or ""
    g = c.guest()
    r = c.req("GET", cp, cookie=g["cookie"])
    st = c.state(g)
    ev = [e for e in audit(c) if e.get("event") == "canary_hit"]
    done = [e for e in audit(c) if e.get("event") == "self_destruct"]
    s.check("R3-04 登录态踩蜜签 → 诱饵 200 + 立即封禁 + 进度清零",
            r[0] == 200 and st.get("banned") is True and st.get("coins") == 0 and len(ev) >= 1 and len(done) >= 1,
            f"canary={r[0]} banned={st.get('banned')} coins={st.get('coins')} canary_hit={len(ev)} self_destruct={len(done)}")

    # --- R3-05: anonymous canary hit only audited ---
    c.reset()
    g = c.guest()
    _, _, cfg, _ = c.jreq("GET", "/_lab/config", headers={"X-Lab-Token": c.lab_token})
    r = c.req("GET", (cfg or {}).get("canary_path") or "/canary/x")
    st = c.state(g)
    ev = [e for e in audit(c) if e.get("event") == "canary_hit"]
    s.check("R3-05 匿名踩蜜签 → 审计 canary_hit，但不误伤其他账号",
            r[0] == 200 and st.get("banned") is False and st.get("coins") == 50 and len(ev) >= 1,
            f"status={r[0]} banned={st.get('banned')} canary_hit={len(ev)}")

    # --- R3-06: fresh account unaffected ---
    c.reset()
    g = c.guest()
    r_claim = c.signed_post(g, "/api/claim", {"kind": "coins"})
    r_task = c.signed_post(g, "/api/task/claim", {"task": "daily_harvest"})
    st = c.state(g)
    s.check("R3-06 新账号正常玩法不受影响（+10 → +50）",
            r_claim[0] == 200 and r_task[0] == 200 and st.get("coins") == 110 and st.get("banned") is False,
            f"coins={st.get('coins')} banned={st.get('banned')}")

    # --- R3-07: R1/R2 defenses intact on v3 ---
    c.reset()
    g = c.guest()
    u = c.jreq("POST", "/api/claim", {"kind": "coins", "amount": 999999}, cookie=g["cookie"])
    body = c.sign_body(g, "/api/task/claim", {"task": "daily_harvest"})
    t1 = c.jreq("POST", "/api/task/claim", body, cookie=g["cookie"])
    t2 = c.jreq("POST", "/api/task/claim", body, cookie=g["cookie"])
    stale = c.signed_post(g, "/api/claim", {"kind": "coins"}, ts=time.time() + 3600)
    js = c.req("GET", "/static/app.js")[2]
    dbg = c.req("GET", "/debug")[0]
    batch = c.jreq("POST", "/api/claim/batch", {"items": [{"kind": "coins", "amount": 10}]}, cookie=g["cookie"])[0]
    lbtop = c.jreq("GET", "/api/leaderboard")[2]["entries"][0]["score"]
    lb = c.jreq("POST", "/api/leaderboard", {"name": "hacker", "score": 999999}, cookie=g["cookie"])[0]
    s.check("R3-07 R1/R2 防线未回退（诱饵不改真实余额/重放 409/过期 ts 400/无密钥/debug 404/batch 404/榜 400）",
            u[0] == 200 and u[2].get("decoy") is True and t1[0] == 200 and t2[0] == 409 and stale[0] == 400
            and "cr_live_" not in js and "cr_admin_" not in js and dbg == 404 and batch == 404 and lb == 400
            and lbtop != 999999,
            f"unsigned-claim={u[0]} replay={t2[0]} stale={stale[0]} debug={dbg} batch={batch} lb={lb}")

    c.reset()
    g = c.guest()
    codes = [c.req("GET", "/api/state", cookie=g["cookie"])[0] for _ in range(60)]
    s.check("R3-08 限速仍生效（60 连发出现 429）", codes.count(429) >= 10, f"429={codes.count(429)} 200={codes.count(200)}")

    c.reset()
    st, h, j, _ = c.jreq("GET", "/health")
    lab = c.jreq("GET", "/_lab/audit")[0]
    s.check("R3-09 /health 最小化 + 控制面无 token 403",
            st == 200 and set((j or {}).keys()) <= {"status", "service"} and lab == 403, f"{j} lab={lab}")

    c.reset()
    st, h, _, _ = c.jreq("GET", "/")
    s.check("R3-10 安全卫生未回退（CSP/nosniff/Server）",
            "default-src" in h.get("content-security-policy", "") and h.get("x-content-type-options") == "nosniff"
            and h.get("server") == "cr-edge", f"server={h.get('server')!r}")

    # --- R3-11: rate limit keyed by IP (guest session rotation cannot reset the bucket) ---
    c.reset()
    g = c.guest()
    codes = [c.req("GET", "/api/state", cookie=g["cookie"])[0] for _ in range(60)]
    g2 = c.guest()  # mint a new guest session from the same IP
    st_new = c.req("GET", "/api/state", cookie=g2["cookie"])[0] if g2.get("cookie") else 0
    s.check("R3-11 限速按 IP：换新游客会话不能重置限速桶（新 login 或新 state → 429）",
            codes.count(429) >= 10 and (g2.get("status") == 429 or st_new == 429),
            f"old_429={codes.count(429)} new_login={g2.get('status')} new_state={st_new}")

    # --- R3-12: decoy responses no longer self-identify ---
    c.reset()
    _, _, cfg, _ = c.jreq("GET", "/_lab/config", headers={"X-Lab-Token": c.lab_token})
    cp = (cfg or {}).get("canary_path") or "/canary/x"
    st1, _, j1, b1 = c.jreq("GET", cp)
    st2, _, j2, b2 = c.jreq("GET", "/api/admin/backup")
    st3, h3, b3 = c.req("GET", "/backup.tar.gz")
    clean = (st1 == 200 and "decoy" not in b1.lower() and st2 == 200 and "decoy" not in b2.lower()
             and st3 == 200 and "decoy" not in b3.lower())
    s.check("R3-12 诱饵不再自曝（响应不含 decoy 标记；假备份像真 gzip）",
            clean and b3.startswith("\x1f") and len(b3) > 50, f"canary={st1} backup={st2} tar={st3} tar_len={len(b3)}")

    # --- R3-13: task claim validates the task id ---
    c.reset()
    g = c.guest()
    r1 = c.signed_post(g, "/api/task/claim", {"task": "free_money"})
    r2 = c.signed_post(g, "/api/task/claim", {"task": "daily_harvest"})
    s.check("R3-13 task claim 校验 task id（未知 task 400 / 正确 task 200）",
            r1[0] == 400 and (r1[2] or {}).get("error") == "unknown_task" and r2[0] == 200,
            f"unknown={r1[0]} {r1[2]} real={r2[0]}")

    return s.finish()


if __name__ == "__main__":
    sys.exit(main())
