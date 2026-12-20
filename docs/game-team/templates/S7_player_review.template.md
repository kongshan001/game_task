# S7 玩家体验复盘模板（`game-market-researcher` · G8_player_review）

> 输出：`<project>/docs/team/<version>/S7_player_review.md` + `S7_player_review.json` + `version-metrics.json`

> 评分口径冻结（`state.config.experience_weights`，rubric v1）：fun .20 / clarity .15 / novelty .20 / depth .15 / polish .15 / replay .15。

## 体验分表
| 维度 | 权重 | 分（0–10） | 证据（链接/命令/文件） |
| --- | ---: | ---: | --- |
| 核心乐趣 fun | .20 | | |
| 清晰可教 clarity | .15 | | |
| 新鲜差异 novelty | .20 | | |
| 决策深度 depth | .15 | | |
| 完成度 polish | .15 | | |
| 再玩意愿 replay | .15 | | |
| **总分** | | **x.x** | 上一版 x.x · **Δ ±x.x** |

> 缺证据的维度标 `NOT ASSESSED`，总分封顶 6.0；v0.1 同行 rubric 补算 v0.0.0 基线（`baseline_experience`）。

## 用户可感知 delta
- `perceivable_delta`：是 / 否；一句话变更（≤40 字，玩家语言，禁止「重构/优化」）：…
- 媒体证据：GIF / before-after 截图路径。

## 5 类模拟玩家（明确标【模拟推断】，不是真人试玩）
| 画像 | 分 | 理由 |
| --- | ---: | --- |
| 硬核 / 轻中度 / 新人 / 品类老玩家 / 美术向 | | |

## 客观证据核对
- QA（PASS/P0/P1/smoke）· 美术复评（分/verdict）· 性能（avg/P95/dc）。

## 是否正反馈（按 §4.3）
- gates_pass / perceivable / Δ → auto_verdict（positive / flat / negative）；用户裁定可覆盖。

## 下版 backlog（≥3 条）与下一版假设
- [ ] …；next_hypothesis：…

## 未评估项
- …

```json
{
  "stage": "S7_player_review", "version": "v0.1.0", "task_id": "T-...", "generated_at": "...",
  "status": "pass",
  "gate": {"name": "G8_player_review", "pass": true,
           "checks": [{"id": "dims_evidence", "pass": true, "value": "6/6"},
                      {"id": "backlog", "pass": true, "value": "3"},
                      {"id": "simulated_marked", "pass": true, "value": "5/5 【模拟推断】"}],
           "notes": ""},
  "artifacts": ["<project>/docs/team/<version>/S7_player_review.md"],
  "experience": {"total": 6.8, "dims": {"fun": 7, "clarity": 6, "novelty": 7, "depth": 6, "polish": 7, "replay": 6},
                 "delta_vs_prev": 0.9, "baseline_experience": {"total": 5.9, "dims": {}}},
  "perceivable_delta": true,
  "one_line_change": "背包里的物品现在真的会挡子弹",
  "evidence": [], "simulated_personas": [], "replay_intent": "",
  "next_backlog": ["…"], "next_hypothesis": "v0.2.0：…",
  "baseline_experience": {"total": 5.9, "dims": {}}
}
```

`version-metrics.json`（finalize 聚合用，最小字段）：
`{version, experience{total,dims,delta_vs_prev}, perceivable_delta, one_line_change, next_hypothesis, next_backlog, perf{fps_avg,p95_ms,dc_max,loadavg}, smoke_checks}`
