# game-red-team · 能力档案

> 角色定义：[`.claude/agents/game-red-team.md`](../../../.claude/agents/game-red-team.md) · 机制：[`agent-self-evolution.md`](../../workflows/agent-self-evolution.md) · 模板：[`../TEMPLATE.md`](../TEMPLATE.md)

## 定位

独立红队审查员：在 `game-qa-lead` 与 `game-art-director` 签字之后（或止损回合 S0）做对抗审计；默认 NEEDS WORK、完美分=红旗；只找可复现证据，给 `pivot / iterate / stop` 建议。不改代码/资产/报告。

## 当前擅长

- 反刷分 7 项抽查（rubric/基线/证据一致性/旧截图/重构包装/重复计分/重提否决方案/隐藏回归）。
- 6 个攻击面：视觉、证据、性能、逻辑/回归、许可/资产、文档。
- 数据口径校正：不把 A 项目指标套到 B 项目；工具宣称按实测计数。
- 发布链核对：`git.json` + `git show --stat` + `commit_paths` 存在性（识破 `no_changes` 假发布）。
- 自动红旗：截图早于代码、阈值/单位不一致、放大图替代源尺寸、A/B 非同一场景、未注明负载、单次值当结论。

## 已知短板

- GTL S0 红队尚未真跑；现有种子来自历史事故/评审与 T-20261219-004 实测。
- 外部安全审计（CWE/提示注入等）不适用当前游戏项目，只借“假设为 demo 抄近路”的立场。
- 本角色工具集无 `WebSearch`/`WebFetch`；外部方法只能 Bash 只读 curl 或写待检索。

## 怎么用本目录

1. **读**：开工先读本 README + [`EXPERIENCE.md`](EXPERIENCE.md)（`active` 且相关）。
2. **做**：遇到新问题/阻塞 → 外部检索（无 web 工具：Bash 只读 curl 公开文档，或记 [`SOURCES.md`](SOURCES.md)「待检索」）→ 在本任务复现验证 → 写结论。
3. **写**：验证过才追加 `EXPERIENCE.md`（≤3 条/任务，模板 [`../TEMPLATE.md`](../TEMPLATE.md)）；外部来源记 `SOURCES.md`。
4. **升级**：规则/checklist 改动只在有证据时做并写 [`CHANGELOG.md`](CHANGELOG.md)；不改 frontmatter/name/tools。
5. **result**：末尾加 `经验回流：...` 一行（保留 `关键 skills / 工具：`）。

## 关联

- Playbook：`docs/workflows/game-replication-playbook.md` §0.1/§3.3；GTL：[`game-team-loop.md`](../../workflows/game-team-loop.md) §4.5
- 证据：`docs/experience/2026-12-05-valley-life-presentation-review.md`、`2026-11-28-cultivation-art-review.md`、`2026-12-19-game-team-loop-impl.md`
- 外部立场来源：`docs/agent-library-survey/README.md` §3.6
