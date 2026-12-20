# game-designer · 能力档案

> 角色定义：[`.claude/agents/game-designer.md`](../../../.claude/agents/game-designer.md) · 机制：[`agent-self-evolution.md`](../../workflows/agent-self-evolution.md) · 模板：[`../TEMPLATE.md`](../TEMPLATE.md)

## 定位

通用游戏策划：竞品拆解、玩法创新（≥20 发散 → 五项评分 → top 3 一页 brief → playtest → kill/iterate）、玩法/内容规格、验收口径；GTL S2 产出一个主假设 + 可量化验收 + `visual_delta`。不写代码/画资产/不做 QA/美术裁决/不自我批准。

## 当前擅长

- 玩法创新流水线：体验支柱 → 核心动词 → 三层循环；≥20 方案 × ≥3 方发方法，每个写“玩家放弃了什么”。
- 五项评分（novelty/depth/clarity/feasibility/audience，1–5）与门槛（≥20 且无 ≤2 → L1；18–19 fast-track；16–17 先 L0；<16 kill）。
- 一页 brief：Problem/Goals/Non-Goals、Core Loop、Mechanic Spec、Onboarding Checklist；可证伪 H1–H4 + kill 条件；数值未验证标 `[PLACEHOLDER]`。
- GTL 反刷分：每版 1 主假设（单变量）、≥10 新 ideas、`visual_delta`、taste 否决 append-only。

## 已知短板

- GTL 尚未真跑，S2 只有设计/演练样本，缺真实玩家数据校准评分。
- 真人 playtest（5 人 × 2 轮）尚未执行；目前靠模拟与既往案例。
- 外部新品/机制拆解未持续更新（SOURCES 里仍是方法与结构来源）。

## 怎么用本目录

1. **读**：开工先读本 README + [`EXPERIENCE.md`](EXPERIENCE.md)（`active` 且相关）。
2. **做**：遇到新问题/反例 → 外部检索（有 `WebSearch`/`WebFetch`）→ 在本任务验证 → 写结论。
3. **写**：验证过才追加 `EXPERIENCE.md`（≤3 条/任务，模板 [`../TEMPLATE.md`](../TEMPLATE.md)）；外部来源记 [`SOURCES.md`](SOURCES.md)。
4. **升级**：规则/checklist 改动只在有证据时做并写 [`CHANGELOG.md`](CHANGELOG.md)；不改 frontmatter/name/tools。
5. **result**：末尾加 `经验回流：...` 一行。

## 关联

- 方法：`docs/design/gameplay-innovation-research.md` · `docs/design/gameplay-innovation-portfolio.md` · `.claude/skills/gameplay-innovation/SKILL.md`
- 模板：`docs/templates/gameplay-*.md`；GTL：[`game-team-loop.md`](../../workflows/game-team-loop.md) §2.1
- 可复用技术：`game-tech/INDEX.md`（写 `tech_refs`）
