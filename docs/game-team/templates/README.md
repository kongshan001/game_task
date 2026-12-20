# GTL 阶段产物模板

> 每个 stage 的 worker 读 `docs/workflows/game-team-loop.md` §2 + 本目录对应模板，产出写到
> `<project>/docs/team/<version>/<stage>.md` 与 `<stage>.json`（gate JSON 字段必须完整，否则 tick 视为 fail）。

| stage | 模板 | 机读 gate 名 |
| --- | --- | --- |
| S1_market | `S1_market.template.md` | G1_market |
| S2_design | `S2_design.template.md` | G2_design |
| S3a_art_brief | `S3a_art_brief.template.md` | G3_art_brief |
| S3b_art | `S3b_art.template.md` | G4_art_impl |
| S4_engineer | `S4_engineer.template.md` | G5_engineer |
| S5_qa | `S5_qa.template.md` | G6_qa |
| S6_art_review | `S6_art_review.template.md` | G7_art_review |
| S7_player_review | `S7_player_review.template.md` | G8_player_review |
| S0_red_team | `S0_red_team.template.md` | G0_red_team |
| 版本条目 | `VERSION.template.md` | （finalize 自动组装） |
| 已否决清单 | `taste-rejections.template.md` | — |

通用 gate JSON 最小字段：

```json
{
  "stage": "S5_qa",
  "version": "v0.1.0",
  "task_id": "T-20261220-014",
  "generated_at": "2026-12-20T10:15:00",
  "status": "pass",
  "gate": {"name": "G6_qa", "pass": true, "checks": [{"id": "...", "pass": true, "value": "..."}], "notes": ""},
  "artifacts": ["project/docs/team/v0.1.0/S5_qa.md"]
}
```

- `status ∈ pass | fail | blocked | skipped`；`gate.pass` 布尔；`gate.checks[]` 每项有 `id/pass/value`。
- 缺失 / 字段不全 / 不可解析 → tick 按 fail 处理（重试 ≤ `max_attempts_per_stage`，耗尽则暂停等人工）。
- S5/S6 `gate.pass=false` → 触发修复回合（回到 S4/S3b，`fix_round ≤ 2`）。
