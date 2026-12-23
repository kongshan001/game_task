#!/usr/bin/env python3
"""Build rating/ratings.json + rating/trend.svg from rating/scores/v*.json.

  python3 game-security-lab/rating/build_ratings.py
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCORES = HERE / "scores"

POINTS = [
    ("v0", "基线（未修复）", None),
    ("v1", "R1 后", "r1"),
    ("v2", "R2 后", "r2"),
    ("v3", "R3 后（最终）", "r3"),
]

ROUND_ATTACKS = [
    {
        "round": "r1", "target_version": "v0",
        "tool": "oritera/Cairn 0.2.1 (local mode, claude CLI -> deepseek-flash) + tools/game_attack.py",
        "elapsed_s": 311.9, "http_requests": 354,
        "found_catalog_classes": ["V1", "V2", "V3", "V4", "V5", "V6", "V7", "V8"],
        "extra_findings": ["用户枚举 404 vs 401", "Cookie 无 HttpOnly/SameSite", "缺安全头 + Server 泄露",
                           "坏 JSON → 500 + traceback", "负数 amount / 字符串 amount / 未知 kind 被接受"],
        "fixed_in_round": ["V1", "V2", "V3", "V4", "V5", "V8", "H01-H10 安全卫生"],
        "deferred": ["V6 /debug", "V7 batch/限速"],
        "result": "8/8 类全部证实 + 端到端 exploit chain；bootstrap 240s 超时后 conclude 兜底产出 f001",
    },
    {
        "round": "r2", "target_version": "v1",
        "tool": "0xSteph/pentest-ai 1.6.3 (--no-llm --intensity aggressive) + tools/game_attack.py",
        "elapsed_s": 36.8, "http_requests": 5137,
        "found_catalog_classes": ["V6", "V7"],
        "candidate_catalog_classes": ["V6"],
        "extra_findings": ["ptai 7 candidate / 0 VERIFIED（4 条指向残留 /debug）", "缺 Permissions-Policy 候选",
                           "game_attack A12：篡改无后果（无检测/无熔断）"],
        "fixed_in_round": ["V6 /debug 删除", "V7 batch 删除 + 滑动窗口限速", "审计 + 蜜签（仅观察）"],
        "deferred": ["熔断封禁 / 自毁清零（R3）"],
        "result": "通用扫描器只扫出 /debug；游戏特化脚本证实残留 /debug 与 batch/无限速；R1 的 6 类修复生效",
    },
    {
        "round": "r3", "target_version": "v2",
        "tool": "oritera/Cairn 0.2.1 (local mode) + 0xSteph/pentest-ai 1.6.3 (--no-llm aggressive) + tools/game_attack.py",
        "elapsed_s": 312.9, "http_requests": 279,
        "cairn_status": "completed (f001, i001+i002 concluded, 143 evidence files)",
        "ptai": {"elapsed_s": 167.5, "access_log_lines": 493, "candidates": 3, "verified": 0,
                 "note": "限速拖慢（61×429）；2 条候选指向诱饵、1 条通用规则候选"},
        "found_catalog_classes": [],
        "extra_findings": ["H1 检测到了但无后果：9 个作弊信号后合法 claim 仍 200、banned=false；A12 复现",
                           "H2 限速按 cr_sid 计桶 → 换新游客会话即重置（会话轮换绕过）",
                           "H3 蜜签/诱饵自曝（note:decoy / CR-BACKUP-DECOY）且无处置",
                           "H4 POST /api/task/claim 忽略 task 字段"],
        "fixed_in_round": ["3 strikes → 封禁 + 进度清零（自毁）+ self_destruct 审计", "篡改 claim → decoy 假数据",
                           "限速改按 client IP 计桶", "诱饵去 decoy 自曝 + 登录态踩蜜签 → +3 strikes 立即封禁", "task id 校验"],
        "deferred": [],
        "result": "8 类目录 PoC 全挡 + 4 个缺口/观察 → v3 上熔断/自毁达到 100.0 L5（回归 r1 19 + r2 12 + r3 13 全过）",
    },
]


def load(v: str) -> dict:
    return json.loads((SCORES / f"{v}.json").read_text(encoding="utf-8"))


def fmt(n: float) -> str:
    return f"{n:.1f}"


def build_svg(points: list[dict]) -> str:
    W, H = 960, 532
    x0, x1 = 100, 800
    y_top, y_bot = 92, 430
    n = len(points)
    xs = [x0 + i * (x1 - x0) / (n - 1) for i in range(n)]

    def ypx(v: float) -> float:
        return y_bot - (v / 100.0) * (y_bot - y_top)

    series = "#2f8f5b"
    ink = "#0b0b0b"
    ink2 = "#52514e"
    muted = "#8a8984"
    grid = "#e6e5e1"
    surface = "#fcfcfb"

    parts = []
    parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Cloud Ranch 游戏安全能力评分趋势">')
    parts.append(f'<rect width="{W}" height="{H}" fill="{surface}"/>')
    parts.append('<style>text{font-family:-apple-system,"PingFang SC","Helvetica Neue",Arial,sans-serif}</style>')
    parts.append(f'<text x="{x0}" y="34" font-size="21" font-weight="700" fill="{ink}">Cloud Ranch 游戏安全能力评分趋势（0–100）</text>')
    parts.append(f'<text x="{x0}" y="56" font-size="12.5" fill="{ink2}">公式：60×残余暴露 + 20×攻击拦截 + 10×安全卫生 + 10×主动防御（检测/蜜签/熔断/自毁）· 每点由 rate.py 真实 HTTP 重放</text>')

    for v in range(0, 101, 20):
        y = ypx(v)
        parts.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{grid}" stroke-width="1"/>')
        parts.append(f'<text x="{x0 - 10}" y="{y + 4:.1f}" font-size="12" fill="{muted}" text-anchor="end">{v}</text>')
    for v, lab in [(96, "L5 ≥96"), (80, "L4 ≥80"), (60, "L3 ≥60"), (30, "L2 ≥30")]:
        y = ypx(v)
        parts.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x1 + 6}" y2="{y:.1f}" stroke="{muted}" stroke-width="1" stroke-dasharray="3 5" opacity="0.7"/>')
        parts.append(f'<text x="{x1 + 12}" y="{y + 4:.1f}" font-size="11.5" fill="{muted}">{lab}</text>')

    parts.append(f'<text x="{x0 - 62}" y="{(y_top + y_bot) / 2:.0f}" font-size="12" fill="{ink2}" transform="rotate(-90 {x0 - 62} {(y_top + y_bot) / 2:.0f})" text-anchor="middle">评分（0–100）</text>')

    pts = [(x, ypx(p["score"])) for x, p in zip(xs, points)]
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    parts.append(f'<polygon points="{x0},{y_bot} {poly} {x1},{y_bot}" fill="{series}" opacity="0.08"/>')
    parts.append(f'<polyline points="{poly}" fill="none" stroke="{series}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>')

    for i, (x, p) in enumerate(zip(xs, points)):
        y = ypx(p["score"])
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="{series}" stroke="{surface}" stroke-width="2.5"/>')
        ly = y - 14 if i != 0 else y - 14
        parts.append(f'<text x="{x:.1f}" y="{ly:.1f}" font-size="13.5" font-weight="700" fill="{ink}" text-anchor="middle">{fmt(p["score"])} · {p["level"]}</text>')
        parts.append(f'<text x="{x:.1f}" y="{y_bot + 24}" font-size="13" font-weight="600" fill="{ink}" text-anchor="middle">{p["version"]}</text>')
        parts.append(f'<text x="{x:.1f}" y="{y_bot + 42}" font-size="11.5" fill="{ink2}" text-anchor="middle">{p["label"]}</text>')

    parts.append(f'<text x="{x0}" y="{H - 12}" font-size="11.5" fill="{muted}">等级：L1 &lt;30 · L2 30–59.9 · L3 60–79.9 · L4 80–95.9 · L5 ≥96　|　数据：game-security-lab/rating/ratings.json</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    points = []
    for v, label, after in POINTS:
        s = load(v)
        comp = s["components"]
        assert abs(comp["exposure"] + comp["interception"] + comp["hygiene"] + comp["defense"] - s["score"]) < 0.15, f"score mismatch {v}"
        points.append({
            "version": v, "label": label, "after_round": after,
            "score": s["score"], "level": s["level"],
            "residual_weight": s["residual_weight"], "blocked_classes": s["blocked_count"], "total_classes": s["total_classes"],
            "hardening_pass": s["hardening_pass"], "hardening_total": len(s["hardening"]),
            "defense_pass": s["defense_pass"], "defense_total": len(s["defense"]),
            "components": comp,
            "exploitable": [c["class"] for c in s["catalog"] if c["exploitable"]],
            "blocked": [c["class"] for c in s["catalog"] if c["blocked"]],
            "hardening_failed": [h["id"] for h in s["hardening"] if not h["pass"]],
            "defense_failed": [d["id"] for d in s["defense"] if not d["pass"]],
            "evaluated_at": s["evaluated_at"],
        })
    for a, b in zip(points, points[1:]):
        assert b["score"] >= a["score"], f"score decreased: {a['version']} -> {b['version']}"

    catalog = [{"id": c["id"], "class": c["class"], "name": c["name"], "weight": c["weight"], "severity": c["severity"]}
               for c in load("v0")["catalog"]]
    hardening = [{"id": h["id"], "name": h["name"]} for h in load("v0")["hardening"]]
    defense = [{"id": d["id"], "name": d["name"]} for d in load("v0")["defense"]]

    ratings = {
        "rubric_version": "1.0",
        "app": "Cloud Ranch (game-security-lab)",
        "formula": {
            "score": "exposure + interception + hygiene + defense",
            "exposure": "60 * (1 - residual_weight / 100)  # residual = sum of weights of catalog cheat classes still exploitable (real HTTP replay)",
            "interception": "20 * (blocked_classes / 8)",
            "hygiene": "10 * (hardening_pass / 10)",
            "defense": "10 * (defense_pass / 4)  # cheat audit / canary hit / strike ban / self-destruct wipe",
            "levels": {"L5": ">=96", "L4": "80-95.9", "L3": "60-79.9", "L2": "30-59.9", "L1": "<30"},
        },
        "catalog": catalog,
        "catalog_weight_sum": sum(c["weight"] for c in catalog),
        "hardening_checks": hardening,
        "defense_checks": defense,
        "points": points,
        "round_attacks": ROUND_ATTACKS,
        "trend": {"from": points[0]["score"], "to": points[-1]["score"],
                  "delta": round(points[-1]["score"] - points[0]["score"], 1),
                  "levels": [p["level"] for p in points]},
    }
    (HERE / "ratings.json").write_text(json.dumps(ratings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    svg = build_svg(points)
    (HERE / "trend.svg").write_text(svg, encoding="utf-8")
    print("wrote ratings.json + trend.svg")
    print("points:", [(p["version"], p["score"], p["level"]) for p in points])


if __name__ == "__main__":
    main()
