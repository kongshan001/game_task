# S6 独立美术复评模板（`game-art-director` · G7_art_review）

> 输出：`<project>/docs/team/<version>/S6_art_review.md` + `S6_art_review.json`；只读构建与 S3a brief。

## 结论
- **APPROVE / CONCERNS / REJECT**；加权分 x.x / 10；P0 数。

## 维度分（沿用 S3a 权重）
| 维度 | 权重 | 分 | 证据 |
| --- | ---: | ---: | --- |

## P0 / P1 / P2
- 逐条：问题 → 证据 → 参数建议。

## 与 S3a brief 对照
- 每个 P0 是否达成（是/否 + 证据）。

```json
{
  "stage": "S6_art_review", "version": "v0.1.0", "task_id": "T-...", "generated_at": "...",
  "status": "pass",
  "gate": {"name": "G7_art_review", "pass": true,
           "checks": [{"id": "score", "pass": true, "value": "7.1 >= 7.0"},
                      {"id": "p0", "pass": true, "value": "0"}],
           "notes": ""},
  "artifacts": ["<project>/docs/team/<version>/S6_art_review.md"],
  "art_review": {"score": 7.1, "verdict": "APPROVE", "p0": 0}
}
```

> 外放线：加权分 ≥7.0 且无 P0 → APPROVE（或 CONCERNS 同时满足分数线）；否则 REJECT：
> `status="fail"`、`gate.pass=false`（tick 回 S3b 修复，fix_round ≤2）。
