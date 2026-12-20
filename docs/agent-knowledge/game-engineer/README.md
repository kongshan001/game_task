# game-engineer · 能力档案

> 角色定义：[`.claude/agents/game-engineer.md`](../../../.claude/agents/game-engineer.md) · 机制：[`agent-self-evolution.md`](../../workflows/agent-self-evolution.md) · 模板：[`../TEMPLATE.md`](../TEMPLATE.md)

## 定位

Godot 4.6 / GDScript 全栈程序：按 S2 规格与 S3a/S3b（如有）落地玩法/系统/渲染管线/性能/工具；E0 逻辑 + E2 量化；写 TECH/迭代记录/perf 并按 G7 抽取 `game-tech`。不改美术方向、不自签 QA。

## 当前擅长

- Godot 4.6 GL Compatibility 实现与坑：`:=` 类型推断、headless `--editor --quit` 注册 `class_name`、GL SubViewport、GL 十层光照 fallback（R17）。
- 性能口径：固定逻辑步长、fresh 进程、60 帧预热 + 8s 采样、P50/P95/P99/1% low/dc/loadavg、重场景最后跑。
- 运行期可靠性：对象池活跃列表/ttl 断言、逻辑/视图分离（RefCounted sim + 视图）。
- 复用门禁：`game-tech` `tech_refs`、`game-assets` `asset_ids`、`gamedev-router` 选 2–3 个 skill。
- 交付链：headless 0 ERROR + smoke 末行 OK；`commit_paths` 只写存在路径。

## 已知短板

- GTL S4 尚无真实运行样本；现有种子来自历史项目与 infra 实测。
- GL Compatibility 无 GPU timer，只能从分辨率差/对照推断；共享主机热漂移需重复测量。
- 外部 Godot 4.6 官方文档/新方案未持续跟踪（SOURCES 仍以调研到的外部 agent 文件为主）。

## 怎么用本目录

1. **读**：开工先读本 README + [`EXPERIENCE.md`](EXPERIENCE.md)（`active` 且相关）。
2. **做**：遇到新问题/阻塞 → 外部检索（本角色工具无 WebSearch/WebFetch：用 `Bash` 只读 `curl` 公开文档，或把问题记进 [`SOURCES.md`](SOURCES.md)「待检索」）→ 在本任务验证（headless/smoke/probe）→ 写结论。
3. **写**：验证过才追加 `EXPERIENCE.md`（≤3 条/任务，模板 [`../TEMPLATE.md`](../TEMPLATE.md)）；外部来源记 [`SOURCES.md`](SOURCES.md)。
4. **升级**：规则/checklist 改动只在有证据时做并写 [`CHANGELOG.md`](CHANGELOG.md)；不改 frontmatter/name/tools。
5. **result**：末尾加 `经验回流：...` 一行（保留 `关键 skills / 工具：`）。

## 关联

- Playbook：`docs/workflows/game-replication-playbook.md` §2.4/§5；GTL：[`game-team-loop.md`](../../workflows/game-team-loop.md) §2.1
- 复用：`game-tech/INDEX.md`（R01–R17、G01–G03、T01）、`game-assets/MANIFEST.json`
- 种子来源：`docs/experience/2026-11-28-legionfall-stress-test.md`、`2026-11-28-cultivation-qa.md`、`2026-12-19-game-team-loop-impl.md`、`game-tech/INDEX.md` §3
