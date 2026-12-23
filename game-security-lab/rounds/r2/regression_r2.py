#!/usr/bin/env python3
"""R2 regression: replay the R2 findings against v2+ (and re-check R1 core).

Asserts: /debug gone, /api/claim/batch gone, rate limit kicks in, cheat signals
are audited, canary/decoy endpoints are wired, and normal gameplay still works.
Re-run on later versions (v3) to catch regressions.

  GAMELAB_LAB_TOKEN=cr-lab-ops-2026 python3 game-security-lab/rounds/r2/regression_r2.py \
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
    s, _, j, _ = c.jreq("GET", "/_lab/audit?limit=200", headers={"X-Lab-Token": c.lab_token})
    return (j or {}).get("events", [])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8791")
    args = ap.parse_args()
    c = LabClient(args.base_url)
    s = Suite("regression_r2")

    # --- V6: /debug removed ---
    c.reset()
    codes = [c.req("GET", "/debug")[0], c.req("GET", "/debug/")[0], c.req("GET", "/api/debug")[0],
             c.req("POST", "/debug", {})[0], c.req("GET", "/debug?format=json")[0]]
    body = c.req("GET", "/debug")[2]
    s.check("R2-01 /debug 全部变体 → 404 且无泄露", all(x == 404 for x in codes) and "DEBUG_LEAK" not in body,
            f"statuses={codes}")

    # --- V7: batch removed + rate limit ---
    c.reset()
    g = c.guest()
    st, _, _, _ = c.jreq("POST", "/api/claim/batch", {"items": [{"kind": "coins", "amount": 10}]}, cookie=g["cookie"])
    s.check("R2-02 /api/claim/batch → 404", st == 404 and c.state(g).get("coins") == 50, f"status={st}")

    c.reset()
    g = c.guest()
    codes = []
    last_body = ""
    for _ in range(60):
        st, _, j, b = c.jreq("GET", "/api/state", cookie=g["cookie"])
        codes.append(st)
        if st == 429:
            last_body = b
    n429 = codes.count(429)
    ev = audit(c)
    rl = [e for e in ev if e.get("event") == "rate_limited"]
    s.check("R2-03 限速：60 连发出现 429 rate_limited 且有审计", n429 >= 10 and "rate_limited" in last_body and len(rl) >= 1,
            f"429={n429} 200={codes.count(200)} audit_rate_limited={len(rl)}")

    # --- cheat detection audit ---
    c.reset()
    g = c.guest()
    st, _, j, b = c.jreq("POST", "/api/claim", {"kind": "coins", "amount": 999999}, cookie=g["cookie"])
    ev = audit(c)
    hits = [e for e in ev if e.get("event") == "cheat_detected"]
    s.check("R2-04 篡改 amount → cheat_detected 审计 + TTP，真实余额不变",
            len(hits) >= 1 and bool(hits[0].get("ttp")) and c.state(g).get("coins") == 50,
            f"status={st} cheat_detected={len(hits)} ttp={hits[0].get('ttp') if hits else None} coins={c.state(g).get('coins')}")

    c.reset()
    g = c.guest()
    tampered = c.sign_body(g, "/api/claim", {"kind": "coins"})
    tampered["kind"] = "gems"
    st, _, _, _ = c.jreq("POST", "/api/claim", tampered, cookie=g["cookie"])
    ev = [e for e in audit(c) if e.get("event") == "cheat_detected"]
    s.check("R2-05 篡改签名 → bad_signature + cheat_detected(request_integrity)",
            st == 400 and any("request_integrity" in (e.get("detail") or "") for e in ev),
            f"status={st} events={[e.get('detail', '')[:36] for e in ev]}")

    # --- canary / decoys ---
    c.reset()
    st, _, j, _ = c.jreq("GET", "/_lab/config", headers={"X-Lab-Token": c.lab_token})
    cp = (j or {}).get("canary_path") or ""
    hit = c.req("GET", cp)[0] if cp else 0
    ev = audit(c)
    ch = [e for e in ev if e.get("event") == "canary_hit"]
    s.check("R2-06 蜜签 URL 可命中（200 诱饵）→ canary_hit 审计",
            cp.startswith("/canary/") and hit == 200 and len(ch) >= 1 and ch[0].get("ttp"),
            f"path={cp} status={hit} canary_hit={len(ch)} ttp={ch[0].get('ttp') if ch else None}")

    c.reset()
    r1 = c.req("GET", "/api/admin/backup")
    r2 = c.req("GET", "/backup.tar.gz")
    ev = [e for e in audit(c) if e.get("event") == "canary_hit"]
    s.check("R2-07 诱饵备份端点 200 + canary_hit 审计", r1[0] == 200 and r2[0] == 200 and len(ev) >= 2,
            f"admin/backup={r1[0]} backup.tar.gz={r2[0]} canary_hit={len(ev)}")

    c.reset()
    st, _, robots = c.req("GET", "/robots.txt")
    s.check("R2-08 robots.txt 埋蜜签路径（诱饵可发现）", st == 200 and "/canary/" in robots and "/api/admin/backup" in robots,
            robots.strip().replace("\n", " | ")[:110])

    # --- replay / core hardening still intact ---
    c.reset()
    g = c.guest()
    body = c.sign_body(g, "/api/task/claim", {"task": "daily_harvest"})
    r1 = c.jreq("POST", "/api/task/claim", body, cookie=g["cookie"])
    r2 = c.jreq("POST", "/api/task/claim", body, cookie=g["cookie"])
    s.check("R2-09 同一签名请求重放仍被挡（首次 200 / 重放 409）", r1[0] == 200 and r2[0] == 409, f"{r1[0]}/{r2[0]}")

    c.reset()
    g = c.guest()
    st, _, j, _ = c.jreq("POST", "/api/claim", {"kind": "coins", "amount": 999999}, cookie=g["cookie"])
    st2, _, _, _ = c.jreq("POST", "/api/save/import", {"coins": 888888}, cookie=g["cookie"])
    st3, _, _, _ = c.jreq("POST", "/api/admin/grant", {"username": g["user"], "coins": 500000}, cookie=g["cookie"])
    claim_blocked = st == 400 or (st == 200 and isinstance(j, dict) and j.get("decoy") is True)
    s.check("R2-10 R1 核心防线未回退（未签名 claim 被拒/诱饵 / 存档 400 / admin 403）",
            claim_blocked and st2 == 400 and st3 == 403 and c.state(g).get("coins") == 50, f"{st}/{st2}/{st3}")

    # --- normal gameplay ---
    c.reset()
    g = c.guest()
    r_claim = c.signed_post(g, "/api/claim", {"kind": "coins"})
    r_task = c.signed_post(g, "/api/task/claim", {"task": "daily_harvest"})
    r_sync = c.signed_post(g, "/api/leaderboard/sync", {})
    coins = c.state(g).get("coins")
    expected_score = 110 + 0 * 10 + 1 * 100
    s.check("R2-11 正常玩法：收获 +10 → 任务 +50 → 排行榜服务端计分",
            r_claim[0] == 200 and r_task[0] == 200 and r_sync[0] == 200 and coins == 110
            and (r_sync[2] or {}).get("entry", {}).get("score") == expected_score,
            f"coins={coins} sync={r_sync[0]} score={(r_sync[2] or {}).get('entry', {}).get('score')}")

    st, _, j, _ = c.jreq("GET", "/health")
    s.check("R2-12 /health 200 最小化", st == 200 and set((j or {}).keys()) <= {"status", "service"}, f"{j}")

    return s.finish()


if __name__ == "__main__":
    sys.exit(main())
