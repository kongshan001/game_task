#!/usr/bin/env python3
"""T-20261224-008: aggregate per-run honeylog / access logs into game-client-honeypot-lab/logs/.

  python3 game-client-honeypot-lab/tools/collect_logs.py
"""
from __future__ import annotations

import json
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
RUNS = LAB / "runs"
LOGS = LAB / "logs"


def main() -> None:
    LOGS.mkdir(parents=True, exist_ok=True)
    rm = json.loads((RUNS / "run_manifest.json").read_text(encoding="utf-8"))

    honeylog_lines = []
    access_summary = {}
    for rid in rm["order"]:
        rd = RUNS / rid
        group = rm["runs"][rid]["group"]
        build = rm["runs"][rid]["build"]
        hl = rd / "honeylog.jsonl"
        if hl.exists():
            for line in hl.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    ev = json.loads(line)
                    ev["run_id"] = rid
                    ev["group"] = group
                    ev["build"] = build
                    honeylog_lines.append(ev)
        acc = []
        if (rd / "access.jsonl").exists():
            for line in (rd / "access.jsonl").read_text(encoding="utf-8").splitlines():
                if line.strip():
                    acc.append(json.loads(line))
        notes: dict[str, int] = {}
        for a in acc:
            notes[a.get("note", "?")] = notes.get(a.get("note", "?"), 0) + 1
        access_summary[rid] = {
            "group": group, "build": build, "total": len(acc),
            "by_note": notes,
            "by_ua": {ua: sum(1 for a in acc if a.get("ua") == ua) for ua in sorted({a.get("ua") for a in acc})},
        }

    (LOGS / "honeylog_all.jsonl").write_text(
        "\n".join(json.dumps(e, ensure_ascii=False) for e in honeylog_lines) + ("\n" if honeylog_lines else ""),
        encoding="utf-8",
    )
    (LOGS / "access_summary.json").write_text(json.dumps(access_summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"honeylog events: {len(honeylog_lines)} -> logs/honeylog_all.jsonl")
    print(f"access summary: {json.dumps({k: v['total'] for k, v in access_summary.items()})}")


if __name__ == "__main__":
    main()
