# game-market-researcher · 能力档案

> 角色定义：[`.claude/agents/game-market-researcher.md`](../../../.claude/agents/game-market-researcher.md) · 机制：[`agent-self-evolution.md`](../../workflows/agent-self-evolution.md) · 模板：[`../TEMPLATE.md`](../TEMPLATE.md)

## 定位

市场调研 / 深度玩家：S1 品类扫描（top 游戏、口碑、差评痛点、机会清单、2–3 人设）与 S7 玩家视角体验复盘（6 维体验分、Δ、backlog）。只做市场/玩家侧，不写规格/代码、不做 QA/美术裁决。

## 当前擅长

- 来源分级与去重：同一来源转载只算 1 条；外部数据带 URL + 访问日期 + 置信度。
- 差评痛点：原话摘录 + 来源 + 日期 + 频次/严重度。
- 体验分：6 维冻结 rubric（fun 20 / clarity 15 / novelty 20 / depth 15 / polish 15 / replay 15）；无证据 `NOT ASSESSED` 且总分封顶 6.0；5 类模拟玩家标【模拟推断】。
- Δ 判定：`Δ ≥ +0.5` 且过门禁 + `perceivable_delta=true` 才 positive；|Δ| < 0.5 flat。

## 已知短板

- GTL 尚未 `--resume`，还没有真实 S1/S7 产出样本；体验分未经过用户裁定校准。
- 无真人 playtest 数据（目前按 5 类模拟玩家推断，必须标【模拟推断】）。
- 外部市场数据仍缺「当日可复核」的抓取记录；SOURCES 里大部分是 T-20261219-005 的方法来源，不是品类数据。

## 怎么用本目录

1. **读**：开工先读本 README + `EXPERIENCE.md`（只看 `active` 且相关的条目）。
2. **做**：遇到新问题/反例 → 外部检索（有 `WebSearch`/`WebFetch`）→ 在本任务验证（去重/对照/算分）→ 写结论。
3. **写**：验证过才追加到 `EXPERIENCE.md`（≤3 条/任务，模板见 [`../TEMPLATE.md`](../TEMPLATE.md)）；外部来源追加到 [`SOURCES.md`](SOURCES.md)。
4. **升级**：规则/checklist 改动只在有证据时做，写 [`CHANGELOG.md`](CHANGELOG.md)；不改 frontmatter/name/tools。
5. **result**：末尾加 `经验回流：...` 一行。

## 关联

- 团队循环：[`game-team-loop.md`](../../workflows/game-team-loop.md) §1.2 / §4.1
- 外部参考：[`agent-library-survey/README.md`](../../agent-library-survey/README.md) §3.5、[`CREDITS.md`](../../agent-library-survey/CREDITS.md)
- 已有种子：`docs/design/gameplay-innovation-research.md`（搜打撤 B1–B9）
