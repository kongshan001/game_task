# game-art-director · 能力档案

> 角色定义：[`.claude/agents/game-art-director.md`](../../../.claude/agents/game-art-director.md) · 机制：[`agent-self-evolution.md`](../../workflows/agent-self-evolution.md) · 模板：[`../TEMPLATE.md`](../TEMPLATE.md)

## 定位

独立美术总监：S3a 美术 brief（Design Contract + P0–P2 + 参数 + 验收）与 S6 独立复评（Finish Gate + 加权分 + verdict）；外放门槛 **≥7.0 且无 P0**；只评审/出 brief，不改代码/资产。

## 当前擅长

- 在目标显示尺寸看真实画面（100% / 25% / 纯黑剪影 / 4× 局部 / 同机位 before/after）；Evidence Before Opinion。
- 9 维 rubric（轮廓/色彩/材质/光照/构图/角色动画/UI 可读性/风格统一/模块化）+ P0–P2 五段式（问题→证据→根因→改法参数→验收）。
- fail-closed：任一 P0 红 → REJECT，通过项不抵消失败项；`NOT ASSESSED` 不猜。
- 证据工具箱：L*/WCAG/剪影 IoU/色数/亮斑/抽帧；量化优先。
- 截图证据核查：夜景至少 90 帧 @60；UI 覆盖率量化；资产预览≠运行证据。

## 已知短板

- GTL 试点尚未真跑，S3a/S6 缺真实运行样本（演练只验证 gate 字段）。
- 3D 资产预算表/风格基准主要来自既有 art-review；尚未整理成通用 2D/3D 预算模板。
- 外部美术评审方法只引用过 Finish Gate 框架，缺持续更新的外部参考。

## 怎么用本目录

1. **读**：开工先读本 README + [`EXPERIENCE.md`](EXPERIENCE.md)（`active` 且相关）。
2. **做**：遇到新问题/反例 → 外部检索（有 `WebSearch`/`WebFetch`）→ 在本任务验证 → 写结论。
3. **写**：验证过才追加 `EXPERIENCE.md`（≤3 条/任务，模板 [`../TEMPLATE.md`](../TEMPLATE.md)）；外部来源记 [`SOURCES.md`](SOURCES.md)。
4. **升级**：规则/checklist 改动只在有证据时做并写 [`CHANGELOG.md`](CHANGELOG.md)；不改 frontmatter/name/tools。
5. **result**：末尾加 `经验回流：...` 一行。

## 关联

- GTL：[`game-team-loop.md`](../../workflows/game-team-loop.md) §2.1；Playbook：`docs/workflows/game-replication-playbook.md` §2.2/§2.6/§3.3
- 模板：`game-tech/templates/art-brief.md`；既有评审：`docs/art-review/`、`docs/experience/2026-12-05-valley-life-presentation-review.md`
- 外部参考：`docs/agent-library-survey/README.md` §3.4
