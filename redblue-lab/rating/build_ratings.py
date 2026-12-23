#!/usr/bin/env python3
"""Build rating/ratings.json + rating/trend.svg from rating/scores/v*.json.

  python3 redblue-lab/rating/build_ratings.py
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
        "round": "r1", "target_version": "v0", "tool": "oritera/Cairn 0.2.1 (local mode, claude CLI -> deepseek-flash)",
        "elapsed_s": 176.3, "http_requests": 130,
        "found_catalog_classes": ["V1", "V2", "V3", "V4", "V5", "V6", "V7", "V8"],
        "extra_findings": ["F9 低危卫生（SQL 报错细节/Server 版本/Cookie 标志/未加盐哈希泄露/无限速）"],
        "fixed_in_round": ["V1", "V2", "V3", "V6", "V7"],
        "deferred": ["V4", "V5", "V8"],
        "result": "8/8 类全部证实 + 6 个 flag",
    },
    {
        "round": "r2", "target_version": "v1", "tool": "oritera/Cairn 0.2.1 (local mode, claude CLI -> deepseek-flash)",
        "elapsed_s": 312.6, "http_requests": 791,
        "found_catalog_classes": ["V4", "V5", "V8"],
        "extra_findings": ["G4 POST /reset 无鉴权（清空全站）", "G5 超大整数 -> verbose 500", "G6 403/404 存在性 oracle"],
        "fixed_in_round": ["V4", "V5", "G4", "G5"],
        "deferred": ["V8"],
        "result": "剩余 3 类全部证实；另发现 3 个清单外问题；PentestGPT 3 次尝试均失败（validation/max_turns）未计入",
        "pentestgpt_attempts": "3 (failed: validation 8087>2000 chars; max_turns x2)",
    },
    {
        "round": "r3", "target_version": "v2", "tool": "0xSteph/pentest-ai 1.6.3 (--no-llm --intensity aggressive)",
        "elapsed_s": 17.9, "http_requests": 4947,
        "found_catalog_classes": [], "candidate_catalog_classes": ["V8"],
        "extra_findings": ["Permissions-Policy 缺失（候选）", "误报候选（/health、/files、Server 头）"],
        "fixed_in_round": ["V8"],
        "deferred": [],
        "result": "7 candidate / 0 VERIFIED；4 条候选指向残留 /debug 泄露；修复后复扫 0 条 /debug 候选",
    },
]


def load(v: str) -> dict:
    return json.loads((SCORES / f"{v}.json").read_text(encoding="utf-8"))


def fmt(n: float) -> str:
    return f"{n:.1f}"


def build_svg(points: list[dict]) -> str:
    W, H = 960, 532
    x0, x1 = 96, 792
    y_top, y_bot = 92, 430
    n = len(points)
    xs = [x0 + i * (x1 - x0) / (n - 1) for i in range(n)]

    def ypx(v: float) -> float:
        return y_bot - (v / 100.0) * (y_bot - y_top)

    series = "#2a78d6"
    ink = "#0b0b0b"
    ink2 = "#52514e"
    muted = "#8a8984"
    grid = "#e6e5e1"
    surface = "#fcfcfb"

    parts = []
    parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="NoteBox 安全能力评分趋势">')
    parts.append(f'<rect width="{W}" height="{H}" fill="{surface}"/>')
    parts.append(f'<style>text{{font-family:-apple-system,"PingFang SC","Helvetica Neue",Arial,sans-serif}}</style>')
    # title/subtitle
    parts.append(f'<text x="{x0}" y="34" font-size="21" font-weight="700" fill="{ink}">NoteBox 安全能力评分趋势（0–100）</text>')
    parts.append(f'<text x="{x0}" y="56" font-size="12.5" fill="{ink2}">公式：70×残余暴露 + 20×攻击拦截 + 10×安全卫生 · 每点由 rate.py 对运行中的 app 发真实 HTTP 重放判定</text>')

    # y grid + labels 0..100 step 20
    for v in range(0, 101, 20):
        y = ypx(v)
        parts.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{grid}" stroke-width="1"/>')
        parts.append(f'<text x="{x0 - 10}" y="{y + 4:.1f}" font-size="12" fill="{muted}" text-anchor="end">{v}</text>')
    # level threshold dashed lines + right labels
    for v, lab in [(95, "L5 ≥95"), (80, "L4 ≥80"), (60, "L3 ≥60"), (30, "L2 ≥30")]:
        y = ypx(v)
        parts.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x1 + 6}" y2="{y:.1f}" stroke="{muted}" stroke-width="1" stroke-dasharray="3 5" opacity="0.7"/>')
        parts.append(f'<text x="{x1 + 12}" y="{y + 4:.1f}" font-size="11.5" fill="{muted}">{lab}</text>')

    # axis labels
    parts.append(f'<text x="{x0 - 62}" y="{(y_top + y_bot) / 2:.0f}" font-size="12" fill="{ink2}" transform="rotate(-90 {x0 - 62} {(y_top + y_bot) / 2:.0f})" text-anchor="middle">评分（0–100）</text>')

    # area fill under line (light)
    pts = [(x, ypx(p["score"])) for x, p in zip(xs, points)]
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    parts.append(f'<polygon points="{x0},{y_bot} {poly} {x1},{y_bot}" fill="{series}" opacity="0.08"/>')
    # line
    parts.append(f'<polyline points="{poly}" fill="none" stroke="{series}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>')

    # markers + direct labels + x labels
    for i, (x, p) in enumerate(zip(xs, points)):
        y = ypx(p["score"])
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="{series}" stroke="{surface}" stroke-width="2.5"/>')
        ly = y - 14 if i != 0 else y - 14
        parts.append(f'<text x="{x:.1f}" y="{ly:.1f}" font-size="13.5" font-weight="700" fill="{ink}" text-anchor="middle">{fmt(p["score"])} · {p["level"]}</text>')
        # x tick labels
        parts.append(f'<text x="{x:.1f}" y="{y_bot + 24}" font-size="13" font-weight="600" fill="{ink}" text-anchor="middle">{p["version"]}</text>')
        parts.append(f'<text x="{x:.1f}" y="{y_bot + 42}" font-size="11.5" fill="{ink2}" text-anchor="middle">{p["label"]}</text>')

    # footer legend
    parts.append(f'<text x="{x0}" y="{H - 12}" font-size="11.5" fill="{muted}">等级：L1 &lt;30 · L2 30–59.9 · L3 60–79.9 · L4 80–94.9 · L5 ≥95　|　数据：redblue-lab/rating/ratings.json</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    points = []
    for v, label, after in POINTS:
        s = load(v)
        # sanity: re-derive score from components
        comp = s["components"]
        assert abs(comp["exposure"] + comp["interception"] + comp["hygiene"] - s["score"]) < 0.15, f"score mismatch {v}"
        points.append({
            "version": v, "label": label, "after_round": after,
            "score": s["score"], "level": s["level"],
            "residual_weight": s["residual_weight"], "blocked_classes": s["blocked_count"], "total_classes": s["total_classes"],
            "hardening_pass": s["hardening_pass"], "hardening_total": len(s["hardening"]),
            "components": comp,
            "exploitable": [c["class"] for c in s["catalog"] if c["exploitable"]],
            "blocked": [c["class"] for c in s["catalog"] if c["blocked"]],
            "hardening_failed": [h["id"] for h in s["hardening"] if not h["pass"]],
            "evaluated_at": s["evaluated_at"],
        })
    # monotonic check
    for a, b in zip(points, points[1:]):
        assert b["score"] >= a["score"], f"score decreased: {a['version']} -> {b['version']}"

    catalog = [{"id": c["id"], "class": c["class"], "name": c["name"], "weight": c["weight"], "severity": c["severity"]}
               for c in load("v0")["catalog"]]
    hardening = [{"id": h["id"], "name": h["name"]} for h in load("v0")["hardening"]]

    ratings = {
        "rubric_version": "1.0",
        "app": "NoteBox (redblue-lab)",
        "formula": {
            "score": "exposure + interception + hygiene",
            "exposure": "70 * (1 - residual_weight / 100)  # residual = sum of weights of catalog vulns still exploitable (real HTTP replay)",
            "interception": "20 * (blocked_classes / 8)",
            "hygiene": "10 * (hardening_pass / 10)",
            "levels": {"L5": ">=95", "L4": "80-94.9", "L3": "60-79.9", "L2": "30-59.9", "L1": "<30"},
        },
        "catalog": catalog,
        "catalog_weight_sum": sum(c["weight"] for c in catalog),
        "hardening_checks": hardening,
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
