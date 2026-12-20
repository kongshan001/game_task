# game-qa-lead · 能力档案

> 角色定义：[`.claude/agents/game-qa-lead.md`](../../../.claude/agents/game-qa-lead.md) · 机制：[`agent-self-evolution.md`](../../workflows/agent-self-evolution.md) · 模板：[`../TEMPLATE.md`](../TEMPLATE.md)

## 定位

独立 QA 负责人：测试计划 → 执行 → E0/E1/E2 证据 → PASS / REJECT / BLOCKED；只测不改实现，不替美术做复评。GTL S5 出口门禁 fail-closed。

## 当前擅长

- 三层证据：E0 headless/smoke、E1 真实 GPU 截图/GIF/同机位、E2 阈值+复现命令+原始 JSON。
- 性能口径：vsync off、fresh 进程、60 帧预热 + 8s 采样、P50/P95/P99/1% low/dc/loadavg；截图 FPS 不算性能。
- 自动红旗：零问题无范围、无 rubric 分数、截图早于代码、目测代替测量、单次值当结论。
- 可复现 bug 报告：命令 + 期望 vs 实际 + 日志 + 未覆盖范围；独立小探针先于大 harness。
- 对象池/VFX 运行期生命周期验收（t/ttl 断言）。

## 已知短板

- GTL S5 尚无真实运行样本；现有种子来自历史项目 QA 与美术复评。
- 自动化用例/回归覆盖面需按项目补；本机无 `timeout`，长任务需后台轮询。
- 本角色工具集无 `WebSearch`/`WebFetch`；外部 QA 方法只能 Bash 只读 curl 或写待检索。

## 怎么用本目录

1. **读**：开工先读本 README + [`EXPERIENCE.md`](EXPERIENCE.md)（`active` 且相关）。
2. **做**：遇到新问题/阻塞 → 外部检索（无 web 工具：Bash 只读 curl 公开文档，或记 [`SOURCES.md`](SOURCES.md)「待检索」）→ 在本任务验证（命令/探针）→ 写结论。
3. **写**：验证过才追加 `EXPERIENCE.md`（≤3 条/任务，模板 [`../TEMPLATE.md`](../TEMPLATE.md)）；外部来源记 `SOURCES.md`。
4. **升级**：规则/checklist 改动只在有证据时做并写 [`CHANGELOG.md`](CHANGELOG.md)；不改 frontmatter/name/tools。
5. **result**：末尾加 `经验回流：...` 一行（保留 `关键 skills / 工具：`）。

## 关联

- Playbook：`docs/workflows/game-replication-playbook.md` §1.3/§2.5/§3.3；GTL：[`game-team-loop.md`](../../workflows/game-team-loop.md) §2.1
- 模板：`game-tech/templates/qa-gate.md`、`perf-budget.md`
- 种子来源：`docs/experience/2026-11-28-cultivation-qa.md`、`2026-12-04-pixel-spring-chain.md`、`2026-12-05-valley-life-presentation-review.md`
