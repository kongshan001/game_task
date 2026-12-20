# 角色自迭代机制（Self-Evolving Agents）v1.0

> 任务：T-20261219-007（follow-up of T-20261219-004；root T-20261219-003）· 2026-12-19
> 用户原话（2026-12-19）：“游戏开发团队里，每个角色本身都应该可以持续迭代、持续吸收外部经验。开发过程中遇到问题→网上查资料→借鉴好方法→沉淀为自己的经验或提升自己的能力——要做成一个持续迭代的过程。”
> 一句话：**把「问题 → 外部检索 → 本任务验证 → 经验条目 → 能力升级」变成每个角色的固定动作：任务内即时沉淀 ≤3 条；周期性 evolve 复盘近期版本/失败 → 外部检索 → 更新知识库与规则；经验只认来源+日期+证据，不刷经验、不阻塞主循环。**
> 配套：知识库 [`docs/agent-knowledge/`](../agent-knowledge/README.md)（7 角色 + [`TEMPLATE.md`](../agent-knowledge/TEMPLATE.md)）· agent 定义 `.claude/agents/game-*.md` §11 · 工具 [`tools/agent_evolve.py`](../../tools/agent_evolve.py) · GTL 衔接见 [`game-team-loop.md`](game-team-loop.md) §8.2
> 标注：【事实】可复核；【推断】经验外推；【提案】待实测。

---

## 0. 结论先行

1. **三层循环**：① **任务内即时**（每个角色任务默认）——遇到新问题/阻塞 → 外部检索 → 本任务内验证 → 写 ≤3 条经验；② **周期 evolve**（角色复盘任务）——读知识库 + 最近失败/反馈 + 版本 verdict → 外部检索 → 更新经验库 / agent 规则 / checklist；③ **能力升级**——只有证据支持的规则改动才改 `.claude/agents/<role>.md` 并记 CHANGELOG。
2. **每个角色一个知识库** `docs/agent-knowledge/<role>/`：`README.md`（能力档案：定位/擅长/短板/用法）、`EXPERIENCE.md`（经验 log：`## E-YYYYMMDD-NNN · 标题` + 6 字段）、`SOURCES.md`（外部来源 URL/许可/日期 + 待检索）、`CHANGELOG.md`（能力升级历史）。7 个角色共 24 条真实种子经验（全部可追溯到 `docs/` 或 task id）。
3. **来源与证据门槛**：每条经验必须有 `场景/问题`、`做法`、`效果/证据`、`来源`（task id 或 URL+访问日期，或仓库路径）、`适用范围/限制`、`状态`（`active` / `superseded`）；`--lint` 强制校验。没验证过的不写；0 条合法；每任务 ≤3 条，禁止刷经验。
4. **冲突不删除**：旧条目被推翻 → `状态：superseded → 见 E-...`（append-only 语义）；新条目说明为什么取代。外部资料只借抽象结构/参数，短引用标许可+日期，不整段复制。
5. **agent 定义最小增量**：7 个 `game-*.md` 只加 §11「自迭代与经验循环」（开工读知识库、任务内循环、能力升级约束、result 末尾 `经验回流：` 行）；**frontmatter（name/description/tools）、文件名、role 边界不变**；每文件 ≤12 KB（现 8.0–10.8 KB）。
6. **工具** `tools/agent_evolve.py`：`--status`（各角色经验条数/最近更新/到期/lint）、`--lint`（模板+链接+agent 体积/§11）、`--plan <role|due>`（默认 dry-run：打印并写 `/tmp/agent_evolve_*.json`）、`--enqueue` 必须显式加（走 `task_dispatcher.py`，入队后往 `docs/task-plans/infra.md` 追加 `## T-...` 块）。**默认不自动、不装 cron**。
7. **与 GTL 衔接不阻塞主循环**：`game_team_loop.py` 不改状态机、不新增必需字段；S1–S7 的 worker 只是按 §11 读写自己知识库；evolve 是普通 `infra` 任务（`agent=<role>`、`category=infra`、`plan_file=docs/task-plans/infra.md`、`evolve{...}`），不带 `team` 字段 → GTL tick 不会碰它；建议在版本 `finalize` 之后或每周手动/半自动触发、一次 ≤1 个 evolve 任务。
8. **共享边界**：角色经验只在各自库；通用技术方案 → `game-tech/`（G7 抽取）；跨项目事故/流程 → `docs/experience/` + playbook；知识库只引用不复制大段。别的角色的知识库只读。
9. **不越界与体积**：agent 不改别人的角色/项目；知识库软上限 README ≤6 KB、EXPERIENCE ≤32 KB、SOURCES ≤16 KB（超了合并/归档 superseded）；agent 文件硬上限 12 KB。
10. **成本可控**：角色任务内不额外起 worker（只是多读 ≤6 KB + 多写 ≤3 条）；evolve 任务是独立 worker（deepseek-flash，`context_paths=6`），默认只在 `--plan` dry-run 或显式 `--enqueue` 时产生 token 消耗；没有默认 cron。

---

## 1. 背景与目标

- **现状**：T-20261219-006 已把 7 个 `game-*` agent 升级为 10 节模板（身份/使命/边界/上下文/规则/工作流/交付物/成功指标/沟通风格/自检交接），T-20261219-004 已落地 GTL 状态机与 `task_dispatcher` 异步 worker。但 agent 的「记忆」只指向共享文档（`docs/experience/`、`game-tech/`、playbook），**没有角色自己的经验池/来源/升级史**；遇到新问题时，经验靠 worker 临时发挥，任务间无法累计。
- **目标**：让每个角色在「干活中」和「周期复盘」时都能：① 先调用自己已有的经验；② 遇到新问题去外部查资料；③ 在本任务内验证；④ 沉淀成可追溯经验；⑤ 周期性地把多条经验升级成规则/checklist（能力升级）。
- **非目标**：
  - 不做自动在线学习/参数微调（模型权重不变）；
  - 不改 `tools/task_dispatcher.py`、`tools/git_publisher.py`、`tools/game_team_loop.py` 的行为；
  - 不默认开长期 cron / 不默认自动 enqueue evolve（避免烧 token）；
  - 不另建平行任务线程（evolve 记录在 `docs/task-plans/infra.md`，属 T-20261219-007 线程的机制产物）；
  - 不复制外部 agent 全文/受版权保护内容。

---

## 2. 知识库结构与模板

### 2.1 目录

```text
docs/agent-knowledge/
├── README.md            # 总索引 + 规则 + 命令
├── TEMPLATE.md          # 4 类文件模板 + lint 硬规则 + result 末尾两行
├── game-market-researcher/  {README, EXPERIENCE, SOURCES, CHANGELOG}.md
├── game-designer/           …
├── game-art-director/       …
├── game-artist/             …
├── game-engineer/           …
├── game-qa-lead/            …
└── game-red-team/           …
```

### 2.2 经验条目模板（`EXPERIENCE.md`）

```markdown
## E-YYYYMMDD-NNN · 标题（≤40 字，一句话说清结论）
- 场景/问题：在什么任务/什么情况下会遇到；问题是什么（带数字/现象）。
- 做法：可复用的步骤、参数或命令。
- 效果/证据：改前→改后 / 检查数 / 性能 / 文件路径 / 命令输出。
- 来源：T-YYYYMMDD-NNN / docs/... 或 URL（访问日期 YYYY-MM-DD，许可）。
- 适用范围/限制：适用什么引擎/项目/条件；不适用什么。
- 状态：active | superseded（被推翻时写 `superseded → 见 E-...`）
```

**lint 硬规则**（`python3 tools/agent_evolve.py --lint`）：
- 标题行匹配 `^## E-YYYYMMDD-NNN · 标题`，日期合法，同角色内 ID 唯一；
- 六个字段都非空；`状态` ∈ `{active, superseded}`；
- `来源` 至少含一项：task id（`T-YYYYMMDD-NNN`）、URL（`http(s)://` + `YYYY-MM-DD` 日期）、仓库路径（`docs/`、`game-tech/` 等）；
- 每角色 ≥2 条种子（本任务已种 3–4 条）；
- 链接检查：知识库内 / `docs/workflows/agent-self-evolution.md` / `.claude/agents/game-*.md` 的相对链接必须存在；
- agent 文件：`name == 文件名`、含 `## 11.` 自迭代段、体积 ≤12 KB（12288 B）。

### 2.3 四个文件各自的职责与上限

| 文件 | 内容 | 写入时机 | 软上限 |
| --- | --- | --- | --- |
| `README.md` | 定位 / 当前擅长 / 已知短板 / 怎么用本目录 / 关联 | 初始 + evolve 更新 | ≤6 KB |
| `EXPERIENCE.md` | 经验条目 log（append-only，superseded 不删） | 任务内（≤3 条/任务）+ evolve（≤3 条/次） | ≤32 KB |
| `SOURCES.md` | 外部来源表（URL/许可/访问日期/用在哪）+「待检索」 | 任务 / evolve | ≤16 KB |
| `CHANGELOG.md` | 角色能力升级历史（日期/改了什么/依据/风险） | 初始 + evolve 改规则时 | 追加式 |

---

## 3. 触发机制

### 3.1 任务内即时循环（默认，每个角色任务）

```text
开工 ──► 读自己的 README + EXPERIENCE(active 且相关)
  │
  ├─ 遇到新问题/阻塞/反例 ──► 外部检索
  │     · 有 WebSearch/WebFetch（market-researcher / designer / art-director / artist）：直接查
  │     · 无 web 工具（engineer / qa-lead / red-team，tools 冻结）：Bash 只读 curl 公开官方文档，
  │       或写入 SOURCES.md「待检索」交 evolve / 有 web 工具的角色补查
  │     └─► 在本任务内验证（命令/数字/截图/对照）
  │           ├─ 通过 → 写 EXPERIENCE.md（≤3 条；来源+日期+证据；模板）
  │           └─ 未验证/失败 → 不写（或只记 SOURCES「待检索/反例」）
  └─ 正常完成任务 ──► result 末尾加：经验回流：<新增/更新 N 条 E-... + 依据；或 无>
                      + 保留：关键 skills / 工具：...
```

- 工作方式：**不新增 worker、不阻塞主流程**；只是每个角色任务多读自己的知识库、多写 ≤3 条经验。
- 约束：不改 `frontmatter`/文件名/别人的文件/别的项目；agent 文件 ≤12 KB（任务内默认不改 agent 规则，规则升级留给 evolve 或必须带证据并记 CHANGELOG）。
- `经验回流：` 行与 `关键 skills / 工具：` 行互不干扰：dispatcher 的 skills 正则只抓后者；两者都在 result 末尾。

### 3.2 周期 evolve（角色复盘任务）

**触发**（三选一，默认手动）：
1. **每 N 版**：建议每 2 个发布版本（`versions.json` 中 ≥2 个非 baseline 版本晚于知识库最近更新日）→ `agent_evolve.py --status` 会标到期；
2. **每周**：知识库最近更新超过 7 天（`--days 7`，可调）；
3. **手动**：用户/主 Agent/任何角色点名某角色，`--reason manual`。

**流程**（一个 evolve 任务 = 一个角色 = 一个 worker）：
1. 读：本角色 `README.md` / `EXPERIENCE.md` / `SOURCES.md` / `CHANGELOG.md`、`docs/agent-knowledge/README.md`、`TEMPLATE.md`、`docs/workflows/agent-self-evolution.md`；
2. 读工具生成的上下文摘要（嵌入 prompt）：本角色近 ≤5 条失败任务（含 result 摘要）、近 ≤5 条完成任务（含 `经验回流` 行）、GTL 状态（`state.json`：status/current_version/streak/last_error）、最近 ≤3 个版本 verdict/next_hypothesis、近期 `docs/experience/` 文件名；
3. 复盘出 1–3 个具体问题 → 按 `SEARCH_HINTS` 做 1–3 次外部检索（记录 URL+访问日期+许可到 `SOURCES.md`）；
4. 写 `EXPERIENCE.md`（≤3 条新增/更新；冲突旧条目改 `superseded`；0 条合法）；
5. 可选能力升级：≤2–3 条具体、可检验的规则/checklist 改动写入 `.claude/agents/<role>.md`（frontmatter/name/tools/文件名不变、≤12 KB、不重写整份 agent），并写 `CHANGELOG.md`；
6. 自检 `python3 tools/agent_evolve.py --lint` = 0 issue；result 末尾两行（`经验回流：...` + `关键 skills / 工具：...`）。

**evolve 任务 JSON 关键字段**（`tools/agent_evolve.py --plan <role>` 生成）：
- `id`：`T-YYYYMMDD-NNN`（扫 `docs/task-plans/*.md` + 队列目录取最大 +1）；
- `title`：`[角色自迭代 · evolve] <role>：复盘经验/失败 → 外部检索 → 更新知识库`；
- `category: "infra"`、`plan_file: "docs/task-plans/infra.md"`、`agent: "<role>"`、`model: "deepseek-flash"`、`notify: true`、`tech_refs: ["GT-T01"]`、`asset_ids: []`；
- `context_paths`（6 个）：`docs/agent-knowledge/README.md`、`TEMPLATE.md`、`<role>/README.md`、`<role>/EXPERIENCE.md`、`<role>/SOURCES.md`、`docs/workflows/agent-self-evolution.md`；
- `commit_paths`：`docs/agent-knowledge/<role>/`、`.claude/agents/<role>.md`、`docs/task-plans/infra.md`；
- `evolve: {role, trigger, generated_at, due_reasons[], last_update, active_entries, context_summary}`（dispatcher 原样保留未知字段，类似 GTL 的 `team` 字段）；
- `prompt`：自包含上述步骤 + 上下文摘要 + 外部检索方向 + 质量门槛 + result 末尾要求。

### 3.3 触发矩阵

| 触发 | 频率 | 谁执行 | 阻塞主循环？ | 成本 | 默认开？ |
| --- | --- | --- | --- | --- | --- |
| 任务内即时沉淀 | 每个角色任务 | 该角色 worker | 否（同任务内） | 读 ≤6 KB + 写 ≤3 条 | ✅ 是（§11 + 任务 prompt） |
| 周期 evolve（手动） | 按需 / 每 2 版 / 每周 | `agent_evolve.py --plan <role> --enqueue` → dispatcher worker | 否（独立 infra 任务） | 1 个 worker（deepseek-flash） | ✅ 手动默认 |
| 周期 evolve（定时） | 可选（如每周一） | cron 调 `--plan due --enqueue --limit 1` | 否 | 每周 ≤1 个 worker | ❌ 不默认（见 §7.4） |
| 能力升级（改 agent 规则） | 仅 evolve 且有证据 | 该角色 evolve worker | 否 | 含在 evolve 内 | 仅 evolve |

---

## 4. 质量门槛（反刷经验 / 反漂移）

1. **有来源+日期+证据才 `active`**：无证据的“观察”不入 EXPERIENCE（写 SOURCES「待检索」或任务 notes）；来源为 URL 时必须带访问日期；为 task id 时必须能回到对应 result/docs。
2. **验证边界**：外部做法必须在**本任务**里复现/对照过（命令输出/数字/截图/对照）才升级为经验；只“读到”不算。
3. **限量**：每任务 ≤3 条新增/更新；evolve 每次 ≤3 条；**0 条合法**（`经验回流：无（未发现可验证新经验）`），不允许为了凑数写“常识条”。
4. **去重与冲突**：与既有 `active` 条目重复的不新增（可补充证据到旧条目）；冲突/过时 → 旧条目 `superseded → 见 E-...`（不删），新条目写清取代原因。
5. **可证伪的适用范围**：每条必须写 `适用范围/限制`；跨项目参数不照搬（如 A 项目 FPS/阈值）。
6. **许可/署名**：外部资料只借抽象结构/方法；短引用标注 `URL + 访问日期 + 许可`（优先 MIT/CC0/OFL/公共领域）；不整段复制受版权保护文本；参考帧只放 `/tmp`；`agent-library-survey/CREDITS.md` 风格记来源。
7. **不越界**：只写本角色知识库；不改别的角色/别的项目/`frontmatter`；不自签（角色边界仍受原 §3 约束）。
8. **能力升级门槛**：规则/checklist 改动必须满足 ① 有 ≥1 条新的 `active` 经验支撑（或既有经验+本任务复现）；② 改动 ≤2–3 条、具体可检验（不写“要更认真”）；③ 记 `CHANGELOG.md`（日期/改了什么/依据）；④ agent 文件 ≤12 KB 且 frontmatter/name/tools 不变；⑤ `--lint` 通过。改后可由 `game-red-team` 或主 Agent 抽查。
9. **体积上限**：agent 文件 ≤12 KB（硬）；README ≤6 KB、EXPERIENCE ≤32 KB、SOURCES ≤16 KB（软，超限先合并重复/归档 superseded，而不是继续膨胀）。
10. **反刷经验抽查**（建议随红队/人工）：`--status` 看条数增长是否异常；抽 1–2 条核来源链接/证据是否真实；`superseded` 是否正确；`CHANGELOG` 改动是否真被 agent 文件体现。

---

## 5. 与 Game Team Loop 的衔接

**原则：不阻塞主循环、不改状态机。** T-20261219-004 的 `tools/game_team_loop.py`、`state.json`、任务 JSON 契约保持不变。

1. **决策：不改 `state.json` 字段**（v1）。
   - evolve 是否到期由 `agent_evolve.py --status` 从知识库日期 + `docs/game-team/versions.json` 推导，不需要写 state。
   - 避免改 `state.json` 造成 GTL 演练/看板/旧 state 兼容风险；将来若需要自动 tick，再加可选字段（如 `state.evolve = {last_run_at, pending_role}`，缺省兼容）。【提案】
2. **任务内沉淀**：S1–S7、S0 各 stage worker 的 prompt 由 `game_team_loop.build_task_prompt` 生成，读的是 agent 定义（`claude -p --agent <role>`），因此自动获得 §11 的自迭代规则；stage 产物的 `<stage>.json` 不变，只是 result 末尾多一行 `经验回流：...`。
3. **evolve 与 GTL 的隔离**：
   - evolve 任务 `category=infra`、`plan_file=docs/task-plans/infra.md`、**没有 `team` 字段**；GTL tick 只认 `team.loop == loop_id` 的任务，因此不会把 evolve 当成 stage 或 in-flight；
   - evolve 任务不改 `<proj>/docs/team/<ver>/`、不改 `state.json`/`versions.json`；只写本角色知识库 +（有证据时）`.claude/agents/<role>.md` + `CHANGELOG.md`；
   - 与 GTL 共享 dispatcher（`MAX_WORKERS=3`），建议任意时刻最多 1 个 evolve 在跑（`--plan due --limit 1`）。
4. **触发时机建议**：
   - **版本 finalize 之后**：S8 `finalize` 完成（版本已发布、verdict 已算）是天然复盘边界——此时人工/主 Agent 看 `--status`，对到期角色执行 `--plan <role> --enqueue`；
   - **独立 tick**：可选手工/周计划（见 §7.4）；不要塞进 `game_team_loop.py tick`（保持 tick 秒级、只做 GTL 状态推进）。
5. **反馈来源**：
   - `agent_evolve.py` 读 `~/.cc-connect/tasks/{failed,done}` 中该角色的近期任务（含 `经验回流`）、`docs/game-team/state.json`（status/current_version/streak/last_error/incidents）、`docs/game-team/versions.json`（最近 verdict/next_hypothesis）、近期 `docs/experience/*.md` 文件名；
   - GTL 的 S0 红队 / S5 QA REJECT / 连续非 positive 等反馈都会通过 `versions.json`/`state.json`/失败任务进入 evolve 上下文。
6. **GTL 文档衔接**：见 [`game-team-loop.md`](game-team-loop.md) §8.2（新增「角色自迭代」小节，不修改原状态机/阈值/模板）。

---

## 6. 角色之间如何共享经验

| 内容类型 | 写在哪 | 谁写 | 其他角色怎么用 |
| --- | --- | --- | --- |
| 角色专属经验（打法、门槛、事故、参数） | `docs/agent-knowledge/<role>/EXPERIENCE.md` | 仅该角色 | 自己的任务先读；别的角色**只读**、可引用（不改） |
| 外部来源 | `<role>/SOURCES.md` | 该角色（或引用者补记） | 只读；`CREDITS.md` 管外部许可总账 |
| 能力升级史 | `<role>/CHANGELOG.md` | 该角色 evolve | 审计/复核用 |
| 通用技术方案（引擎/渲染/性能参数） | `game-tech/SOLUTIONS/...` + `INDEX.md`（G7 抽取） | 实现角色按既有 G7 流程 | 所有人先查 `game-tech/INDEX.md` 写 `tech_refs`；知识库条目可引用 GT-编号 |
| 跨项目事故/流程/工作流 | `docs/experience/YYYY-MM-DD-*.md` + playbook | 任务 worker / infra | 所有人读；角色经验可引用其中条目 |
| 共享资产 | `game-assets/MANIFEST.json` | 资产任务 | 用 `asset_ids` 复用 |

**规则**：知识库不复制大段共享文档，只写“结论 + 参数 + 路径引用”；同一经验若对多角色通用（如“夜景等 90 帧”），每个相关角色可各有各的条目但都引用同一来源（task id/experience 文件），不互相复制粘贴整段。

---

## 7. 工具：`tools/agent_evolve.py`

### 7.1 命令

```bash
python3 tools/agent_evolve.py --status            # 表格：角色 / active / superseded / 最近更新 / 是否到期 / agent 体积 / issues
python3 tools/agent_evolve.py --status --json     # 机读（含 due_reasons、versions_since、age_days、totals）
python3 tools/agent_evolve.py --lint              # 模板 lint + 链接 + agent 体积/§11（有错 exit 1）
python3 tools/agent_evolve.py --lint --json
python3 tools/agent_evolve.py --plan game-engineer              # dry-run：stdout 打印任务 JSON + 写 /tmp/agent_evolve_game-engineer_YYYYMMDD.json（不入队）
python3 tools/agent_evolve.py --plan game-engineer --out /tmp/x.json
python3 tools/agent_evolve.py --plan game-engineer --enqueue     # 显式入队：task_dispatcher enqueue --file，并追加 docs/task-plans/infra.md 记录块
python3 tools/agent_evolve.py --plan due --enqueue --limit 1     # 只给到期角色排 1 个（可选定时/手动批处理）
python3 tools/agent_evolve.py --plan game-engineer --reason manual
```

### 7.2 行为约束

- `--status`：只读；到期规则 = 最近更新（`EXPERIENCE` 最大 E 日期 / `CHANGELOG` 日期）距今 ≥`--days`（默认 7）**或** `versions.json` 中晚于最近更新的非 baseline 版本 ≥`--max-versions`（默认 2）；同时显示 lint issue 数（不因 issue 非零而失败）。
- `--lint`：模板/链接/agent 检查，有错 exit 1。
- `--plan <role>`：**默认 dry-run**——只生成 JSON 并写 `/tmp`，不调 dispatcher、不改 `docs/task-plans/infra.md`、不碰真实队列；`--out` 指定路径。
- `--plan due`：只取 `due=true` 的角色，按 `--limit`（默认 1）截断；`--enqueue` 时逐个入队并追加 plan 块；无到期角色时 stderr 提示、exit 0、不产生任务。
- `--enqueue`：唯一会写队列的入口；调用 `python3 tools/task_dispatcher.py enqueue --file <out.json>`（复用 dispatcher 的 daemon/git_publisher 保证）；入队成功后向 `docs/task-plans/infra.md` 的 `## 队列` 之前插入 `## <id> · ...` 块（dispatcher `update_plan` 会按此更新 running/done）。
- 环境变量（隔离演练/测试）：`AE_ROOT`、`AE_TASKS_DIR`、`AE_ENQUEUE=file`（只写 `<tasks>/pending/<id>.json`，不启动 dispatcher）、`AE_TODAY=YYYY-MM-DD`、`AE_DUE_DAYS`、`AE_DUE_VERSIONS`。
- 退出码：0 成功；1 lint 失败或入队失败；2 参数/角色错误。

### 7.3 为什么不改 `game_team_loop.py`

- GTL 状态机已经过 106 项隔离演练；把 evolve 塞进 tick 会让 tick 变慢/增加状态字段/影响 in-flight 语义。
- evolve 独立工具天然解耦：既可由用户/主 Agent 手动调用，也可在需要时被 cron 或 future hook 调用（见 §7.4）。

### 7.4 可选定时（默认不安装）

**不默认开 cron**——evolve 是 LLM worker，自动化会持续消耗 token。若确需周级提醒，可由用户手动安装一条「只生成计划/最多 1 个到期角色」的 cron（先 dry-run 验证）：

```bash
# 建议：先手动跑 --status、--plan due 看输出，再决定是否加 cron（默认未安装）
cc-connect cron add --cron "23 10 * * 1" \
  --exec "cd /Users/ks_128/Documents/modelfw_demo && python3 /Users/ks_128/Documents/modelfw_demo/tools/agent_evolve.py --plan due --enqueue --limit 1" \
  --desc "角色自迭代：每周一给到期角色排最多 1 个 evolve 任务（默认未安装）" \
  --timeout-mins 2 --silent
```

- 更保守的做法：cron 只执行 `--status` 并把结果发飞书，由用户决定是否 `--plan <role> --enqueue`。
- GTL 衔接建议：版本 `finalize` 之后（S8 完成、verdict 已出）是复盘的最佳时点；可人工执行 `--status` → 对到期角色 `--plan <role> --enqueue`。

---

## 8. 落地内容（T-20261219-007，2026-12-19）

| 交付 | 路径 | 说明 |
| --- | --- | --- |
| 知识库索引/模板 | `docs/agent-knowledge/README.md`、`TEMPLATE.md` | 目录、规则、命令；4 类文件模板 + lint 规则 + result 末尾两行 |
| 7 角色知识库 | `docs/agent-knowledge/<role>/{README,EXPERIENCE,SOURCES,CHANGELOG}.md` | 每角色 3–4 条真实种子经验（合计 24 条）；外部来源来自 T-20261219-005（访问日期 2026-12-19，MIT 署名） |
| agent 定义 | `.claude/agents/game-*.md` §11 | 7 个文件追加「自迭代与经验循环」；frontmatter/name/tools/文件名不变；体积 8.0–10.8 KB（≤12 KB） |
| 机制文档 | `docs/workflows/agent-self-evolution.md`（本文） | 触发/门槛/GTL 衔接/共享/工具/风险 |
| GTL 衔接 | `docs/workflows/game-team-loop.md` §8.2 | 短节说明；状态机/字段/阈值不变 |
| 工具 | `tools/agent_evolve.py` | `--status` / `--lint` / `--plan <role|due>` / `--enqueue` / `--json` |
| 经验沉淀 | `docs/experience/2026-12-19-agent-self-evolution.md` | 本任务可复用结论 |
| 计划回填 | `docs/task-plans/infra.md` T-20261219-007 | 状态 done + 产出/结果/验证 |

### 8.1 7 角色种子经验一览（全部可追溯）

| 角色 | 条数 | 种子 E 编号（来源摘要） |
| --- | ---: | --- |
| `game-market-researcher` | 3 | E-20261219-001 来源去重（T-20261219-005）；E-20261219-002 体验分 6 维/Δ（T-20261219-003/004）；E-20261219-003 先核来源性质与许可（T-20261219-005） |
| `game-designer` | 3 | E-20261121-001 玩法创新流水线（T-20261121-033）；E-20261219-001 单主假设/visual_delta（T-20261219-003/004）；E-20261128-001 brief 当合同（T-20261128-001） |
| `game-art-director` | 3 | E-20261205-001 夜景 90 帧（T-20261205-005）；E-20261205-002 UI 覆盖率量化（同上）；E-20261128-001 fail-closed/运行证据（T-20261128-005） |
| `game-artist` | 4 | E-20261204-001 像素弹簧链（T-20261204-006）；E-20261201-001 GL 2D SubViewport HDR（T-20261201-012）；E-20261128-001 Godot UI 属性顺序/chibi（T-20261128-002）；E-20261205-001 sun/spec uniform（T-20261205-005） |
| `game-engineer` | 4 | E-20261128-001 压测口径（T-20261127-023）；E-20261128-002 对象池（T-20261128-004）；E-20261219-001 GDScript/GL 坑（T-20261205-001/playbook）；E-20261219-002 git pathspec 假发布（T-20261219-004） |
| `game-qa-lead` | 3 | E-20261128-001 小探针/对象池 ttl（T-20261128-004）；E-20261204-001 性能 fresh/loadavg（T-20261204-006）；E-20261205-001 截图晚于代码/夜景（T-20261205-005） |
| `game-red-team` | 4 | E-20261205-001 夜景/`sun_on` 事故（T-20261205-005）；E-20261219-001 数据口径校正（playbook §0.1，T-20261126-009/013/023 等）；E-20261219-002 git 假发布（T-20261219-004）；E-20261219-003 外部不可验证指标/许可（T-20261219-005） |

---

## 9. 验收与验证

```bash
# 1) frontmatter / 名称 / tools / 体积 / §11（PyYAML）
python3 - <<'PY'
import yaml, pathlib, re
for p in sorted(pathlib.Path('.claude/agents').glob('game-*.md')):
    t = p.read_text(encoding='utf-8')
    fm = yaml.safe_load(t.split('---', 2)[1])
    assert fm['name'] == p.stem, (p, fm.get('name'))
    assert fm.get('description') and fm.get('tools')
    assert p.stat().st_size <= 12 * 1024, (p, p.stat().st_size)
    assert '## 11. 自迭代与经验循环' in t
print('frontmatter ok')
PY

# 2) 知识库 lint（模板/链接/agent 体积/§11）
python3 tools/agent_evolve.py --lint

# 3) 状态 / dry-run plan / 入队演练（隔离，不碰真实队列）
python3 tools/agent_evolve.py --status
python3 tools/agent_evolve.py --plan game-engineer > /tmp/ae_plan.json
python3 -c "import json; d=json.load(open('/tmp/ae_plan.json')); print(d['id'], d['agent'], d['evolve'])"
AE_ROOT=/tmp/ae_root AE_TASKS_DIR=/tmp/ae_tasks AE_ENQUEUE=file \
  python3 tools/agent_evolve.py --plan game-engineer --enqueue

# 4) 语法
python3 -m py_compile tools/agent_evolve.py
```

（本次实际验证结果见 `docs/task-plans/infra.md` T-20261219-007 与 `docs/experience/2026-12-19-agent-self-evolution.md`。）

---

## 10. 已知风险与未做

| # | 风险 | 缓解 |
| --- | --- | --- |
| R1 | **经验膨胀/刷条数** | 每任务 ≤3 条、0 条合法、lint 强制字段/来源、体积软上限、红队/人工抽查；`--status` 可看条数 |
| R2 | **错误经验被固化** | 只认本任务验证过的证据；来源 traceable；冲突写 `superseded` 而不删；能力升级需 ≥1 条新 active 经验 + CHANGELOG |
| R3 | **外部来源错误/许可** | SOURCES 记 URL/许可/访问日期；只借结构/参数；`CREDITS.md` 管外部总账；不整段复制 |
| R4 | **agent 文件膨胀/风格漂移** | 硬上限 12 KB（lint）；evolve 只允许 ≤2–3 条规则改动，不重写整份 agent；§11 只引用知识库路径 |
| R5 | **越界/自审** | 各角色只写自己的库；角色边界/签字规则（§3/§10）不变；evolve 不改游戏代码/资产 |
| R6 | **token 失控** | 默认不自动、不装 cron；`--plan` 默认 dry-run；`--plan due --limit 1` 限流；evolve `context_paths=6`、deepseek-flash |
| R7 | **无 web 工具的 3 个角色** | tools 冻结（任务约束）；用 Bash 只读 curl 或写 `SOURCES.md`「待检索」，由 evolve/有 web 工具的角色补查 |
| R8 | **GTL 未真跑** | 目前种子经验来自历史项目 + 设计/演练；真实 S1–S7 运行后由任务内循环/evolve 补真实经验 |
| R9 | **种子经验的时效** | 外部来源为 2026-12-19 快照（T-20261219-005）；后续 evolve 用新检索覆盖/补充 |

**未做**：
- 未改 `tools/game_team_loop.py` / `tools/task_dispatcher.py` / `tools/git_publisher.py` / `state.json` / `versions.json`；
- 未安装任何 cron、未自动入队任何 evolve 任务；
- 未改任何游戏项目代码/资产；
- 未做 HTML 交互版（本任务为机制/知识库/工具，无视觉交付；如需要可后续追加）。

---

## 11. 来源

- 需求：用户 2026-12-19 飞书澄清；`docs/task-plans/infra.md` T-20261219-007。
- 上游设计：[`game-team-loop.md`](game-team-loop.md)（T-20261219-003/004）、[`game-replication-playbook.md`](game-replication-playbook.md)、[`docs/agent-library-survey/README.md`](../agent-library-survey/README.md)（T-20261219-005）、[`CREDITS.md`](../agent-library-survey/CREDITS.md)。
- 种子来源：`docs/experience/`（2026-11-28 / 2026-12-01 / 2026-12-04 / 2026-12-05 / 2026-12-19）、`game-tech/INDEX.md`（R15/R17 等）、`docs/design/gameplay-innovation-research.md`/`gameplay-innovation-portfolio.md`。
- 外部来源（访问日期 2026-12-19，MIT）：`msitarzewski/agency-agents` `@dca2ec4dfad6`、`jnMetaCode/agency-agents-zh` `@4a84e211b225`、`wshobson/agents` `@ec7a90c03fcb`、`VoltAgent/awesome-claude-code-subagents` `@d58092ecba03`（仅方法与结构参考，详见各角色 `SOURCES.md` 与 `CREDITS.md`）。
