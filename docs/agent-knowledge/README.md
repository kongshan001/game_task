# Agent 知识库 · 角色自迭代（Self-Evolving Agents）

> 任务：T-20261219-007（follow-up of T-20261219-004）· 2026-12-19
> 机制全文：[`docs/workflows/agent-self-evolution.md`](../workflows/agent-self-evolution.md) · 模板：[`TEMPLATE.md`](TEMPLATE.md) · 工具：`tools/agent_evolve.py`
> 一句话：**每个游戏团队角色都有自己的经验库、外部来源和升级史——开工前读自己的经验，干活中遇到问题就检索外部、在本任务验证，然后写回一条可追溯的经验；周期 evolve 复盘近期失败与版本反馈，再升级规则。**

## 目录

| 角色（agent 名冻结） | 知识库 | 定位 | 经验条数（种子） |
| --- | --- | --- | ---: |
| `game-market-researcher` | [`game-market-researcher/`](game-market-researcher/README.md) | 市场/品类扫描、痛点、机会、S7 体验分 | 3 |
| `game-designer` | [`game-designer/`](game-designer/README.md) | 玩法创新、规格、主假设、验收、kill | 3 |
| `game-art-director` | [`game-art-director/`](game-art-director/README.md) | 美术 brief、独立复评、fail-closed 门禁 | 3 |
| `game-artist` | [`game-artist/`](game-artist/README.md) | 视觉实现、shader/UI/VFX、资产管线 | 4 |
| `game-engineer` | [`game-engineer/`](game-engineer/README.md) | Godot/GDScript 实现、性能、工具 | 4 |
| `game-qa-lead` | [`game-qa-lead/`](game-qa-lead/README.md) | 独立验收、E0/E1/E2 证据、放行/打回 | 3 |
| `game-red-team` | [`game-red-team/`](game-red-team/README.md) | 对抗审计、反刷分、止损建议 | 4 |

每个角色目录固定 4 个文件：

| 文件 | 作用 | 谁写 | 上限（软） |
| --- | --- | --- | --- |
| `README.md` | 角色能力档案：定位 / 当前擅长 / 已知短板 / 怎么用本目录 | evolve 任务 / 人工 | ≤6 KB |
| `EXPERIENCE.md` | 经验条目 log（`## E-YYYYMMDD-NNN · 标题`，模板见 [`TEMPLATE.md`](TEMPLATE.md)） | 任意该角色任务（≤3 条/任务） | ≤32 KB（超了合并/归档 superseded） |
| `SOURCES.md` | 外部参考来源（URL / 许可 / 访问日期 / 用在哪）+「待检索」 | 任务或 evolve | ≤16 KB |
| `CHANGELOG.md` | 角色能力升级历史（日期 / 改了什么 / 依据） | evolve 任务 / 人工 | 追加式，不删旧行 |

## 规则（硬）

1. **只写自己**：角色任务只写 `docs/agent-knowledge/<自己的角色>/`；别的角色的库只读。
2. **只记验证过的**：经验必须有来源（task id 或 URL+访问日期）+ 证据（命令/数字/文件路径）+ 适用范围/限制；未验证不写，0 条也允许，**禁止刷经验**（≤3 条/任务）。
3. **冲突不删除**：过时/被推翻的旧条目状态改 `superseded → 见 E-...`，新条目说明为什么。
4. **不越界**：不改 `.claude/agents/` 的 frontmatter（`name/description/tools`）与文件名；不改别的角色或别的项目；agent 文件保持 ≤12 KB，细节放知识库。
5. **许可**：外部资料只借抽象结构/方法，短引用标来源+许可+日期，不整段复制；参考帧只放 `/tmp`。
6. **跨角色共享**：通用技术方案写 `game-tech/`（G7 抽取）；跨项目流程/事故写 `docs/experience/` + playbook；知识库只引用，不复制大段。
7. **不阻塞主循环**：角色任务内即时沉淀（≤3 条）；周期 evolve 是独立任务（`tools/agent_evolve.py`），不默认自动入队、不默认开 cron。

## 常用命令

```bash
python3 tools/agent_evolve.py --status           # 各角色经验条数 / 最近更新 / 是否到期 / lint 摘要
python3 tools/agent_evolve.py --status --json    # 机读
python3 tools/agent_evolve.py --lint             # 经验模板 + 链接 + agent 体积/§11 检查（有错 exit 1）
python3 tools/agent_evolve.py --plan game-engineer          # dry-run：打印并写 /tmp/agent_evolve_*.json（不入队）
python3 tools/agent_evolve.py --plan game-engineer --enqueue # 经 task_dispatcher 入队一个 evolve 任务
python3 tools/agent_evolve.py --plan due --enqueue --limit 1 # 只给「到期」角色排 1 个（可选 cron 用）
```

## 关联

- 机制设计：[`docs/workflows/agent-self-evolution.md`](../workflows/agent-self-evolution.md)
- 角色定义：[`.claude/agents/`](../../.claude/agents/)（7 个 `game-*.md` 的 §11「自迭代与经验循环」）
- 团队循环：[`docs/workflows/game-team-loop.md`](../workflows/game-team-loop.md) §8.2
- 外部选型：[`docs/agent-library-survey/README.md`](../agent-library-survey/README.md) · [`CREDITS.md`](../agent-library-survey/CREDITS.md)
- 全局沉淀：[`game-tech/INDEX.md`](../../game-tech/INDEX.md) · [`docs/experience/`](../experience/)
