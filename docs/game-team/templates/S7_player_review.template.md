# S7 玩家体验复盘模板（`game-market-researcher` · G8_player_review）

> 输出：`<project>/docs/team/<version>/S7_player_review.md` + `S7_player_review.json` + `version-metrics.json`
> **GTL v2.0（§10.3）去模拟自评**：
> - **S7 不再产出 verdict**（只给证据与 `candidate_verdict` 依据）；`effective_verdict=positive` 只能由 `user_verdict`（或真人盲测达标）写入，finalize 在无 user_verdict 时记 `pending_user`。
> - **baseline 冻结**：`baseline_experience` 必须在版本开始前已存在（`--set-baseline-experience` 用户确认）；禁止 S7 同轮补算基线；缺 → `verdict=unverified`（不计 positive）。
> - **simulated_personas 只作证据 / 假设，不产出 verdict**。
> - 每维给三个数：**上一版 / 本版 / 品类 top 基准（S1 表）**；没有 top 基准的维度 → `NOT ASSESSED`，不得分。
> - 评分口径：v1 `experience_weights`；v2 `experience_weights_v2`（含 boldness .10，见 `state.config`）。

## 体验分表
| 维度 | 权重 | 上一版 | 本版（0–10） | 品类 top 基准 | 证据（链接/命令/文件） |
| --- | ---: | ---: | ---: | ---: | --- |
| 核心乐趣 fun | | | | | |
| 清晰可教 clarity | | | | | |
| 新鲜差异 novelty | | | | | |
| 决策深度 depth | | | | | |
| 完成度 polish | | | | | |
| 再玩意愿 replay | | | | | |
| **总分** | | 上一版 x.x | **x.x** | top x.x | **Δ ±x.x**（对冻结基线） |

> 缺证据的维度标 `NOT ASSESSED`，总分封顶 6.0；没有 top 基准 → `NOT ASSESSED` 不得分。
> v1 minor 首版可同 rubric 补算 v0.0.0 基线；v2 major / 已冻结 baseline 时不得同轮补算。

## 用户可感知 delta
- `perceivable_delta`：是 / 否；一句话变更（≤40 字，玩家语言，禁止「重构/优化」）：…
- 媒体证据：GIF / before-after 截图路径；major 需同机位 before/after + **10s 并排 GIF**（文件名含 `side_by_side` / `compare` / `vs`）。

## 5 类模拟玩家（明确标【模拟推断】，不是真人试玩）
| 画像 | 分 | 理由 |
| --- | ---: | --- |
| 硬核 / 轻中度 / 新人 / 品类老玩家 / 美术向 | | |

> 模拟玩家只作证据 / 假设，**不产出 verdict**；真人盲测（S5 QA 记录 `blindtest{n,different,real_people}`）与 `user_verdict` 才是裁定依据。

## 客观证据核对
- QA（PASS/P0/P1/smoke）· 美术复评（分/verdict）· 性能（avg/P95/dc）。

## G10_major_gate 输入（major track 必填）
- `blindtest`：`{n, different, real_people}`（引用 S5_qa.json，QA 执行：n≥5、real_people≥2、different≥3）。
- `gap_closed`：`[{"dim": "depth", "prev_gap": 2.4, "new_gap": 1.2}]`（S1 top3×6 维差距表，≥1 维收窄 ≥1.0）。
- `loop_delta`：核心动词变化（非空）。
- 体验分 Δ ≥ +2.0 或跨档（总分 ≥8.0 / 任一核心维 ≥8.0）；`boldness` ≥4。

## 是否正反馈（按 §4.3 / v2 §10.3）
- v1：gates_pass / perceivable / Δ → auto_verdict；用户裁定可覆盖。
- v2：只给 `candidate_verdict`（positive 候选）证据；finalize 写 `pending_user`，等 `--user-verdict <ver> positive|negative`。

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
                      {"id": "top_benchmark", "pass": true, "value": "6/6"},
                      {"id": "backlog", "pass": true, "value": "3"},
                      {"id": "simulated_marked", "pass": true, "value": "5/5 【模拟推断】"}],
           "notes": ""},
  "artifacts": ["<project>/docs/team/<version>/S7_player_review.md"],
  "experience": {"total": 6.8, "dims": {"fun": 7, "clarity": 6, "novelty": 7, "depth": 6, "polish": 7, "replay": 6},
                 "delta_vs_prev": 0.9, "top_benchmark": {"fun": 8.5}, "prev": {"fun": 6}},
  "perceivable_delta": true,
  "one_line_change": "背包里的物品现在真的会挡子弹",
  "evidence": [], "simulated_personas": [], "replay_intent": "",
  "gap_closed": [{"dim": "depth", "prev_gap": 2.4, "new_gap": 1.2}],
  "loop_delta": "…（major）",
  "next_backlog": ["…"], "next_hypothesis": "v0.2.0：…",
  "baseline_experience": {"total": 5.9, "dims": {}}
}
```

`version-metrics.json`（finalize 聚合用，最小字段）：
`{version, experience{total,dims,delta_vs_prev}, perceivable_delta, one_line_change, next_hypothesis, next_backlog, perf{fps_avg,p95_ms,dc_max,loadavg}, smoke_checks}`
（major 另加：`gap_closed[]`, `loop_delta`；`blindtest` 由 S5_qa.json 带）
