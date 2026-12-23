# 持续迭代游戏团队工作流 · Game Team Loop（GTL）v2.0

> 任务：T-20261219-003（只设计，不实现；落地见 follow-up T-20261219-004）· 2026-12-19
> 落地：T-20261219-004 已按本设计实现（差异见 §8.1；使用说明见 [`docs/game-team/README.md`](../game-team/README.md)）
> **v2.0（2026-12-23 · T-20261223-003）：新增 §10「质变迭代模型」**（依据 [`retro/2026-12-20-user-critique.md`](../game-team/retro/2026-12-20-user-critique.md) §6）：
> 双轨 minor/major、G10_major_gate、去模拟自评、红队前置（S2.5/S7.5）、`--decide rebuild` / `--promote-major`、schema 增量。
> 文中 §3.1 版本号、§4.3 单版判定、§4.5-1 单一主假设、§2.1 stage 表等旧条款对 **v2 track 已被 §10 取代（superseded）**，对 v1 track 继续有效。
> 适用：`modelfw_demo` 仓库内围绕**某一个游戏品类 + 一个基线项目**持续迭代的自动化游戏团队
> 标注：**【事实】** = 仓库/本机可复核；**【推断】** = 经验外推；**【提案】** = 本设计给的目标值，待试点实测
> 交互版：[`game-team-loop.html`](game-team-loop.html) · 效果图/自检：[`docs/game-team/shots/`](../game-team/shots/)

---

## 0. 结论先行（先读）

**一句话：把「做过很多复刻」变成一台按小时 tick、按版本交付、能被用户一眼判断是否正反馈的迭代机器——每个版本只赌 1 个玩家能感知的假设，连续 2 版没改进就触发红队 + 人工 pivot/停。**

10 条硬结论：

1. **团队 = 7 个角色 agent + 1 个确定性调度脚本 + 用户（最终裁判）。** 复用现有 6 个 agent（`game-designer` / `game-art-director` / `game-artist` / `game-engineer` / `game-qa-lead` / `game-red-team`），**新增 1 个 `game-market-researcher`**（市场/深度玩家侧，负责品类扫描 + 每版玩家视角复盘）。主 Agent 只路由；一任务一角色；禁止实现者自审。
2. **8 个阶段、9 个 stage（美术拆 brief/实现），状态机固定为**：`S1 市场调研 → S2 策划 → S3a 美术 brief → S3b 美术 → S4 程序 → S5 QA → S6 独立美术复评 → S7 玩家体验复盘 → S8 版本发布`。纯逻辑/数值版本可走「美术跳过 waiver」；QA/美术复评 FAIL 只回退到实现/美术，最多 2 轮；红队只在止损或大版本时插入。
3. **版本号 `v0.x.y`，无用户可感知 delta 不算版本。** 每个 `v0.x.0` 必须包含：一句话玩家语言变更 + 同机位 before/after 图或 10s GIF + 至少 1 个指标 before→after + 体验分 delta + QA/美术签字 + 下一版假设；只有工程改动 → 记 `v0.x.y` 内部构建并计入「无改进」。
4. **正反馈 = 过门禁 + 有可感知 delta + 体验分 Δ ≥ +0.5（0–10）。** 体验分由 `game-market-researcher` 按 6 维固定权重打分（乐趣 20% / 清晰 15% / 新鲜 20% / 深度 15% / 完成度 15% / 再玩 15%），每维必须有证据；`Δ` 在 ±0.5 之间为「持平」；用户在看板上的「认可/不认可」可覆盖自动判定。
5. **止损硬规则：连续 2 版无显著改进（streak ≥ 2）→ 自动暂停新版本 + 红队审计 → 用户三选一 `pivot / iterate / stop`。** `iterate` 只允许 1 次且必须换主假设；再失败强制 `pivot` 或 `stop`。任何一版有 P0 或 QA REJECT → 不发布。另设硬停：连续 3 次任务失败、阶段重试耗尽、磁盘不足、预算耗尽。
6. **节拍 = cc-connect cron 每小时 tick（`7 * * * *`）→ 秒级检查 `state.json` → 最多 enqueue 一个阶段任务 → 立即退出。** 真正干活的是 `task_dispatcher` 拉起的 detached `claude -p --agent <role>` worker；cron turn 约 2 分钟被 SIGKILL 也不影响。**同一时刻最多 1 个 team 任务 in-flight**（串行、单文件所有权），每小时 1 步 × 约 9 步 ≈ **每天 1 个版本**。`task_dispatcher MAX_WORKERS=3` 不改，剩下 2 个槽位仍给飞书用户任务。
7. **默认安全状态是「装而先停」**：`--init` 后 `state.json` 为 `paused: true`；先人工演练验证链路，再 `--resume`。`--pause` 随时可停；停用开关 = `state.paused` + `docs/game-team/PAUSED` 哨兵文件。
8. **预算 guard（写入 `state.config`，可调）**：每日最多 12 个 stage 任务、每日最多 1 个发布版本、每周最多 5 版、活跃时段 08:00–23:00、每阶段最多 2 次尝试、审核回退最多 2 轮、单阶段 45 分钟（exec 10 分钟）告警、`context_paths ≤ 6`。超限就停，不自动重试。
9. **首个试点：品类 = 2D 俯视角「搜打撤」，基线 = `godot-extraction-raid`（残响中继站）。** 理由：已有 2 轮迭代与完整证据链（smoke 286、真实 GPU 性能 P95 28.46ms、21 张 1280×720 截图 + GIF/MP4）、纯 GDScript 零外部资产、已有现成的搜打撤创新池（B2 背包即护甲 19 分 / B9 假声源 19 分 / B1 声音即地图 18 分 / B7 敌人也在撤离 18 分）。首个三版：`v0.1 B2 背包即护甲 → v0.2 可读化+可构筑（或失败则 pivot 到 B9）→ v0.3 第二条创新线 + 真人/用户试玩`。
10. **失败的团队要能被发现**：看板只展示「一句话变更 + 前后对比 + 分维度 delta + 客观指标 + 用户裁定」；历史版本 append-only 不可改；rubric 冻结；红队抽查刷分（换基线、改口径、把工程改动包装成体验改进、重复计分）；连续无改进就是团队本身有问题的信号 → 止损而不是继续烧。

### 0.1 关键设计参数速查

| 项 | 值 | 类型 |
| --- | --- | --- |
| 角色数 | 7 个 agent（6 现有 + 1 新增 `game-market-researcher`）+ 主 Agent（只路由）+ 用户（A） | 提案 |
| stage 数 / 每版任务数 | 9 个 stage（含 `S8_release` 确定性 exec，不耗 LLM） | 提案 |
| tick 频率 | cron `7 * * * *`（每小时第 7 分钟；避开 `*/15` 巡检的 :00/:15/:30/:45） | 提案 |
| in-flight 上限 | 1 个 team 任务（`max_in_flight=1`） | 提案 |
| 版本号 | `v0.0.0` 基线 → `v0.1.0`、`v0.2.0`…；`v1.0.0` 需用户手动升级 | 提案 |
| 体验分 | 0–10，6 维加权；Δ ≥ +0.5 为正反馈，\|Δ\| < 0.5 持平，≤ −0.5 负反馈 | 提案 |
| 止损阈值 | 连续 2 版非正反馈 → 红队 + 用户 `pivot/iterate/stop`；`iterate` 最多 1 次 | 提案 |
| 门禁 | QA PASS + P0=0 + P95 ≤ 33.33ms + avg ≥ 30 FPS；有视觉改动时美术复评 ≥ 7.0 且无 P0 | 沿用 playbook |
| 日预算 | ≤ 12 stage 任务 / ≤ 1 发布版本 / 活跃 08:00–23:00 / 单阶段告警 45 min | 提案 |
| 试点 | `godot-extraction-raid` · 2D 俯视角搜打撤 · v0.1→v0.3 | 提案 |
| 状态文件 | `docs/game-team/state.json`（原子写）；看板 `docs/game-team/versions.json` + `versions.html` | 提案 |
| 计划文件 | 新建 `docs/task-plans/game-team.md` 专放 GTL 任务 | 提案 |

---

## 1. 角色与职责（一任务一角色）

### 1.1 角色总表

| 角色 | agent | 一句话职责 | 不做什么 |
| --- | --- | --- | --- |
| 市场调研 / 深度玩家 | `game-market-researcher`（**新**） | 品类扫描（top 游戏、口碑/评论、差评痛点）、机会清单、目标用户画像；每版玩家视角体验复盘与体验分 | 不做策划规格、不做 20+ 发散/评分/裁决、不做 QA/美术/代码 |
| 游戏策划 | `game-designer`（现有） | 吸引力拆解 → ≥20 创新发散 → 五项评分 → top brief → 本版 1 个主假设 + 可测验收 + kill 条件 | 写代码、画资产、做 QA/美术评审/自批 |
| 美术总监 | `game-art-director`（现有） | 每版视觉 brief（P0–P2 + 参数 + 验收）；QA 通过后的**独立**美术复评与分数 | 改代码/资产；做实现 |
| 游戏美术 | `game-artist`（现有） | 按 brief 落地色板/线/材质/角色/UI/VFX/展示物料；before/after | 改玩法逻辑；做独立评审/QA |
| 全栈程序 | `game-engineer`（现有） | 玩法/系统/性能/工具落地；自测 smoke + 性能；技术文档 | 兼做美术方向/独立评审/QA |
| QA 测试 | `game-qa-lead`（现有） | 独立验收、回归、E0/E1/E2 证据、PASS/REJECT、bug 清单 | 改美术方向/实现；自签 |
| 红队 | `game-red-team`（现有） | 止损触发时对抗审计：指标真实性、刷分、证据、回归、文档；给 pivot/iterate/stop 建议 | 做实现；替代 QA/美术 |
| 主 Agent（飞书入口） | cc-connect 主会话 | 只负责：路由用户消息、转达 `--pause/--resume/--decide` 等 1 秒状态命令、把用户裁定写入 | 不实现、不在 turn 内等 worker |
| 用户（Owner） | 人 | 最终裁判：看 `versions.html` 给认可/不认可；pivot/iterate/stop 决策；调预算/改 rubric | — |

**「一任务一角色」**：每个 stage 任务是一个独立 `claude -p --agent <role>` worker（dispatcher 机制，【事实】见 `tools/task_dispatcher.py:292-299`）；同一 worker 不得改自己签名的那份产物，不代签。

### 1.2 新 agent：`game-market-researcher` vs `game-designer`

**建议 frontmatter**（T-20261219-004 落地时按此写）：

```yaml
---
name: game-market-researcher
description: 市场调研 / 深度玩家 agent：品类扫描（top 游戏、玩家口碑与评论挖掘、差评痛点）、创新机会清单、目标用户画像；版本发布后的玩家视角体验复盘与体验分（含相对上一版 delta、下版 backlog 建议）。只做市场/玩家侧，不做策划规格、实现或 QA/美术裁决。
tools: Read, Grep, Glob, WebSearch, WebFetch, Write
---
```

**分工边界（谁回答哪个问题）**：

| 问题 | `game-market-researcher`（市场/玩家侧） | `game-designer`（设计侧） |
| --- | --- | --- |
| 品类里玩家在玩什么 | ✅ top 游戏、玩法标签、口碑/评论挖掘、来源+日期 | 参考其结论做竞品拆解（可复核） |
| 玩家为什么烦 / 为什么离开 | ✅ 差评痛点 Top N（原话摘录 + 来源 + 日期） | 把痛点翻成设计约束/体验支柱 |
| 该给谁做 | ✅ 目标用户画像（2–3 人设 + 场景 + 动机） | 定目标玩家/场景/成功一句话 |
| 做什么机制、怎么差异化 | ❌ 只提「机会方向」候选，不给最终机制 | ✅ 体验支柱 → ≥20 发散 → 五项评分 → top brief |
| 做到什么算达标 | ❌（版本级体验评分口径由 rubric 固定） | ✅ 功能/体验验收口径、H1–H4、kill 条件 |
| 这一版玩家觉得怎么样 | ✅ S7 玩家视角复盘：6 维体验分 + delta + 原话式证据 + 下版 backlog | 只读，用于下一版设计 |
| 这版能不能放行 | ❌（QA/美术总监签字，用户最终裁定） | ❌ |
| 参考是否可抄 | 记录「只借抽象结构、不复制素材/角色/UI/商标」 | 复核 IP 边界 |

**为什么必须新增而不是塞给 `game-designer`**：现有 6 角色中没有任何一个负责「外部市场/玩家声音 + 版本体验分」。让策划给自己打的分数背书会破坏「实现者不自审」；让市场侧独立打分（且只看证据、可被用户覆盖）才能形成正反馈闭环。**同时防止市场侧越界**：它不能改设计规格、不能给 QA/美术放行。

**输入**（S1 / S7 两用）：
- S1：`state.json`（品类/项目/上版 backlog）、`docs/design/gameplay-innovation-research.md`（复用 B1–B9 等已有 seed，避免重复调研）、基线项目 `README/TECH`、已否方案清单 `docs/game-team/taste-rejections.md`；外部来源只做公开检索。
- S7：本版全部产物 `S2_design.*` / `S3a_art_brief.md` / `S5_qa.*` / `S6_art_review.*`、本版截图/GIF（`<proj>/docs/team/<ver>/shots/`）、`docs/perf.json`、上一版 `docs/game-team/versions/<prev>/VERSION.md` + `metrics.json`。

**输出**：
- `S1_market.md` + `S1_market.json`（含 `opportunities[]`（≥5 条，每条：痛点/来源/日期/玩家感知变化/只借抽象结构的说明）、`top_games[]`、`profile[]`（2–3 人设）、`pain_points[]`（≥5 条带来源）、`backlog_suggestions[]`）。
- `S7_player_review.md` + `S7_player_review.json`（含 `experience {total, dims, delta_vs_prev}`、`perceivable_delta`、`one_line_change`、`evidence[]`、`simulated_personas[]`（5 类玩家，明确标【模拟】）、`user_like_verdict`（除 `user_verdict` 外）、`next_backlog[]` ≥3 条、`replay_intent`）。

**不做什么**：不写设计规格/评分裁决；不写代码/改资产；不做 QA PASS/REJECT、不做美术评分；不伪造真人试玩数据（无真人时标【模拟推断】）；不复制竞品素材/界面/文案/数值表达。

**文件所有权**：`<proj>/docs/team/<ver>/S1_market.*`、`S7_player_review.*`；只读其他所有文件。**交接契约**：产物写入固定路径 + `<stage>.json` 含 `gate.pass`、`artifacts[]`；result 末尾 `关键 skills / 工具：...`。

**输出结构（S1）**：结论 → 品类版图（top 游戏表）→ 口碑/差评痛点（原话+来源+日期）→ 机会清单（≥5，映射到现有 seed 或新增）→ 目标用户画像 → 下版 backlog 建议 → 来源与边界。
**输出结构（S7）**：体验分表（6 维 + 总分 + Δ）→ 用户可感知 delta 判定（是/否 + 一句话）→ 5 类模拟玩家 1–10 分与理由 → 客观证据核对（QA/美术/性能）→ 是否正反馈（按 §4.3 规则）→ 下版 backlog ≥3 条 → 未评估项。

### 1.3 各角色 输入 / 输出 / 文件所有权 / 交接契约

| 角色 | 关键输入 | 关键输出 | 文件所有权（R/W） | 交接给下一棒 |
| --- | --- | --- | --- | --- |
| `game-market-researcher` | 品类+上版+外部来源 / 本版证据 | `S1_market.*` / `S7_player_review.*` | W：`<proj>/docs/team/<ver>/S1_*`、`S7_*`；其余只读 | 机会清单+画像 → 策划；体验分+delta+backlog → 看板/下一版 |
| `game-designer` | S1、上版 VERSION、TECH、taste 否决清单 | `S2_design.md/.json`（≥20 ideas、五项评分、1 个主假设、验收、kill、`visual_delta`、`tech_refs`） | W：`<proj>/docs/team/<ver>/S2_*`、`<proj>/docs/design/`（如需）；其余只读 | 规格合同 → 美术 brief/程序/QA；`visual_delta` → tick 跳过美术 |
| `game-art-director` | S2 + 当前 build 真实截图 + 目标尺寸 | `S3a_art_brief.md/.json`（P0–P2+参数+验收）；`S6_art_review.md/.json`（加权分+verdict） | W：`<proj>/docs/team/<ver>/S3a_*`、`S6_*`；只读工程 | brief → 美术；复评分数/verdict → 看板/是否发布 |
| `game-artist` | S3a brief、现有视觉代码 | 视觉代码/资产 + before/after 图 + GIF + `S3b_art.md/.json` | W：`<proj>/scripts/` 视觉脚本（如 `item_art.gd`/`ui_theme.gd`）、`shaders/` 视觉参数、`assets/`、`docs/team/<ver>/S3b_*` + `shots/` | 视觉改动 + 证据 → engineer/QA/AD |
| `game-engineer` | S2、S3a/S3b（若有）、tech_refs | 可运行代码 + smoke/perf + `S4_engineer.md/.json` + 技术文档更新 | W：`<proj>/scripts/` 玩法/系统、`tools/`、`docs/TECH.md`、`docs/迭代记录.md`、`docs/perf.json`、`docs/team/<ver>/S4_*` | 可运行构建 → QA |
| `game-qa-lead` | S4 构建、S2 验收口径、S3a brief | `S5_qa.md/.json`（PASS/REJECT、用例表、E0/E1/E2、bug 分级） | W：`<proj>/docs/team/<ver>/S5_*`、`docs/verification.txt`；可加测试脚本并注明；只读游戏代码 | PASS → AD 复评 / 市场复盘；REJECT → engineer 修复 |
| `game-red-team` | 全部产物 + 评审报告 + 代码 | `S0_red_team.md/.json`（问题清单、对指标/评分的质疑、pivot/iterate/stop 建议） | W：`<proj>/docs/team/<ver>/S0_red_team.*`；只读 | 审计结论 → 用户决策 |
| `game_team_loop.py`（脚本，不是 agent） | `state.json` + 任务队列目录 | 下一阶段 task JSON、`state.json`、`S8_release` 产物、看板数据 | W：`docs/game-team/*`、`docs/task-plans/game-team.md`（追加）、`<proj>/docs/team/<ver>/VERSION.md` | — |
| 主 Agent | 飞书消息 | 路由/转达 1 秒命令/回执 | 只读/命令 | — |

> 文件所有权与现有规则一致：视觉文件归 `game-artist`，玩法/性能/工具归 `game-engineer`，QA/AD/红队只读【事实：CLAUDE.md / playbook §1.4】。同一时刻只有 1 个 team worker，天然避免并行写冲突。

### 1.4 RACI 表

> 图例：**A** = 最终负责（每行唯一）；**R** = 执行；**C** = 被咨询；**I** = 被通知。
> 列：MR=`game-market-researcher`，DS=`game-designer`，AD=`game-art-director`，AR=`game-artist`，EN=`game-engineer`，QA=`game-qa-lead`，RT=`game-red-team`，MA=主 Agent，U=用户，GTL=`game_team_loop.py`（确定性脚本）。

| 活动 | MR | DS | AD | AR | EN | QA | RT | MA | U | GTL |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S1 品类扫描 / 痛点 / 机会清单 / 画像 | **A/R** | C | I | — | — | — | — | I | I | C |
| S2 玩法发散（≥20）/ 五项评分 / 选主假设 / 规格 | C | **A/R** | C | C | C | C | — | — | I | I |
| S3a 美术 brief（P0–P2 + 参数 + 验收） | I | C | **A/R** | C | C | I | — | — | — | I |
| S3b 美术实现 / 视觉代码与资产 | — | I | C | **A/R** | C | I | — | — | — | I |
| S4 程序实现 / 性能 / 技术文档 | I | C | C | C | **A/R** | C | — | — | — | I |
| S5 QA 独立验收 / 回归 / 放行 | I | C | I | C | C | **A/R** | — | — | — | I |
| S6 独立美术复评（分数 + verdict） | I | I | **A/R** | I | I | C | — | — | — | I |
| S7 玩家/市场体验复盘 + 体验分 + delta | **A/R** | C | C | I | I | C | — | I | I | I |
| S8 版本发布 / 看板 / backlog 更新 | C | C | C | I | I | C | I | I | I | **A/R** |
| 是否正反馈（最终裁定） | C | I | C | — | — | C | C | I | **A** | R（汇总） |
| 红队审计 / 止损复盘 | C | C | C | I | I | C | **A/R** | I | I | R（插入任务） |
| pivot / iterate / stop 决策 | C | C | — | — | — | — | C | R（转达命令） | **A** | R（执行） |
| 预算 / 暂停 / 恢复 / 改 rubric | I | I | I | I | I | I | C | R | **A** | R |

**硬约束**：一行只有一个 A；同一版里 `game-engineer` 不给自己签 QA，`game-artist` 不给自己签美术复评，`game-designer` 不能给自己选中的假设打体验分。

### 1.5 交接契约（每棒都必须遵守）

1. **读**：任务 JSON prompt（含上一步 `result.md` + `context_paths`，由 `task_dispatcher.context_block` 自动注入【事实：`task_dispatcher.py:217-242`】）→ `docs/workflows/game-team-loop.md` → `docs/game-team/state.json` → 上一 stage 的 `<stage>.md`/`.json`。
2. **写**：本 stage 在 `<proj>/docs/team/<ver>/` 下的 `<stage>.md`（人读）与 `<stage>.json`（机读 gate）；**禁止**改 `state.json` / `versions.json` / `versions.html` / `VERSIONS.md` / 别的 stage 的 `.json` / 已发布版本目录。发现上一步有错 → 写进自己的 `.json.notes` 与 `result`，不要直接改。
3. **gate json 最小字段**（所有 stage 通用）：

```json
{
  "stage": "S5_qa",
  "version": "v0.1.0",
  "task_id": "T-20261220-014",
  "generated_at": "2026-12-20T10:15:00",
  "status": "pass",
  "gate": {
    "name": "G5_qa",
    "pass": true,
    "checks": [
      {"id": "headless", "pass": true, "value": "0 ERROR / 0 WARNING"},
      {"id": "smoke", "pass": true, "value": "EXTRACTION_SMOKE_OK checks=320 failures=0"},
      {"id": "autoplay", "pass": true, "value": "EXTRACTION_AUTOPLAY_OK 20/20"},
      {"id": "perf", "pass": true, "value": "avg 49.8 / P95 29.1ms / dc max 236"}
    ],
    "notes": ""
  },
  "artifacts": ["godot-extraction-raid/docs/team/v0.1.0/S5_qa.md"],
  "next": "S6_art_review"
}
```

  - `status` ∈ `pass | fail | blocked | skipped`；`gate.pass` 布尔；`gate.checks[]` 每项有 `id/pass/value`。
  - 若 JSON 缺失或字段不全 → tick 视为 `fail`（`needs_review`），写入 `state.last_error` 并暂停等人工，**不猜**。
4. **媒体与展示**：所有视觉/版本证据写入 `<proj>/docs/team/<ver>/shots/`，用**版本内唯一文件名**（`before_*.png` / `after_*.png` / `demo.gif` ≤8MB），不覆盖旧版本证据；`cc-connect send --image/--video` 发 1–3 个代表性附件；项目 `README.md`「效果展示」按现有规范更新（1–3 图 + GIF + MP4 相对链接）。
5. **result 格式**：worker 的 `result` 末尾带 `关键 skills / 工具：...` 一行（dispatcher 会提取并回传飞书【事实：`task_dispatcher.py:121-150`】）；由 dispatcher 自动 `cc-connect send` 摘要 + `notify: true`；tick 不重复发。
6. **提交**：`commit_paths` 已在任务 JSON 声明；`git_publisher` 在任务 done 后本地 commit 当前分支 `feat/ai-slice`（`git.json` = `local_committed` + `pending_sync: true`【事实：`git_publisher.py`】）；`depends_on` 就绪判定 = done + `git.json` ∈ `{local_committed, published, no_changes, skipped}`【事实：`task_dispatcher.py:69-86`】。**tick 只有在 git 已发布后才推进下一阶段。**

---

## 2. 阶段流程与状态机

### 2.1 8 阶段 / 9 stage 总表

> **v2.0 追加（§10.4）**：major track 共 **11 stage**：`S1 → S2 → S2.5_red_team_challenge → S3a → S3b → S4 → S5 → S6 → S7 → S7.5_red_team_audit → S8`（`game-red-team` 前置挑战 + G10 独立裁判）；minor 每 3 个盲抽 1 个带 `S7.5_red_team_audit`。

> `depends_on` 指 dispatcher 的 `depends_on`（上一 stage 的 task id）；`plan_file` 统一为 `docs/task-plans/game-team.md`（新建，专放 GTL 任务）。`<proj>` 在试点 = `godot-extraction-raid`；`<ver>` = 如 `v0.1.0`。
> 每个任务 JSON 另带 `team: {"loop": "GTL-...", "version": "<ver>", "stage": "<stage>", "attempt": N}`（dispatcher 原样保留未知字段，tick 用它幂等识别）。

| # | stage key | 名称 | agent | depends_on | 输入 | 产物路径 | commit_paths | Gate（不过就回退） |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ① | `S1_market` | 市场/品类调研 | `game-market-researcher` | —（上一版 S8） | 品类定义、上版 `VERSION.md`、`docs/design/gameplay-innovation-research.md`、taste 否决清单 | `<proj>/docs/team/<ver>/S1_market.md` + `S1_market.json`（≥5 top 游戏、≥5 差评痛点带来源/日期、≥5 机会、2–3 人设） | `<proj>/docs/team/<ver>/`、`docs/task-plans/game-team.md` | **G1**：痛点/机会有来源+日期+玩家感知变化；无 IP 复制；否则重试 1 次 |
| ② | `S2_design` | 策划：吸引力拆解 → ≥20 发散 → 五项评分 → 本版 1 个主假设 + 验收 | `game-designer` | S1 | S1_market、上版 VERSION、TECH、game-tech INDEX | `<proj>/docs/team/<ver>/S2_design.md` + `.json`（`ideas≥20`、`top_idea` 五项分、`main_hypothesis`、`acceptance[]`、`kill_criteria[]`、`visual_delta`、`tech_refs`、`file_ownership`） | 同上 | **G2**：≥20 ideas、五项评分、1 个主假设（单变量）、验收可量化、kill 条件、非换皮；否则重试 |
| ③a | `S3a_art_brief` | 美术 brief（条件：`visual_delta=true`） | `game-art-director` | S2 | S2_design、当前 build 真实截图、目标尺寸 | `<proj>/docs/team/<ver>/S3a_art_brief.md` + `.json`（P0–P2 + 参数 + 验收矩阵 + 评分维度） | 同上 | **G3**：每个 P0 有指标+阈值+复现命令；无「更精致」；否则重试。`visual_delta=false` → `skipped`（waiver 记入 state） |
| ③b | `S3b_art` | 美术实现（条件同上） | `game-artist` | S3a | S3a brief、现有视觉代码 | 视觉代码/资产 + `<proj>/docs/team/<ver>/shots/after_*.png`、`demo.gif` + `S3b_art.md/.json` | `<proj>/scripts/`（视觉）、`shaders/`、`assets/`、`docs/team/<ver>/`、`README.md`、`docs/task-plans/game-team.md` | **G4**：P0 逐条 before/after 自测；不改玩法逻辑；否则重试 |
| ④ | `S4_engineer` | 程序实现（玩法/系统/性能/工具） | `game-engineer` | S2（+S3a/S3b 如有） | S2 design、S3a/S3b（如有）、tech_refs | 可运行改动 + `tools/` + `<proj>/docs/team/<ver>/S4_engineer.md/.json` + 更新 `docs/TECH.md`/`docs/迭代记录.md` | `<proj>/scripts/`、`tools/`、`docs/`（TECH/迭代记录/perf.json）、`docs/team/<ver>/`、`docs/task-plans/game-team.md` | **G5**：headless 0 ERROR + smoke 末行 OK + 固定种子可复现 + 性能预算；否则修复回合 |
| ⑤ | `S5_qa` | QA 独立验收 | `game-qa-lead` | S4 | S4 构建、S2 验收、S3a brief（如有） | `<proj>/docs/team/<ver>/S5_qa.md/.json` + `shots/qa_*.png` + 更新 `docs/verification.txt`；自动化证据可附 `playtest_report.json`（按 [`playtest-protocol.md`](playtest-protocol.md) + [`PLAYTEST_STEPS.template.md`](../game-team/templates/PLAYTEST_STEPS.template.md) / [`PLAYTEST_REPORT.template.json`](../game-team/templates/PLAYTEST_REPORT.template.json)，`verdict=pass` 必要非充分、不替代 G6） | `<proj>/docs/team/<ver>/`、`docs/verification.txt`、`docs/task-plans/game-team.md` | **G6 fail-closed**：QA PASS + P0=0 + 无回归 + 0 console ERROR + P95 ≤ 33.33ms + avg ≥ 30 + 性能相对上版退化 ≤10%（否则需说明且 QA 认定）；试玩报告 `failedRequests=0 / consoleErrors=0 / pageErrors=0` 可作 0 console ERROR 证据 → 否则回 S4（fix_round+1，≤2） |
| ⑥ | `S6_art_review` | 独立美术复评（条件同 ③） | `game-art-director` | S5（QA PASS） | QA 后构建、S3a brief | `<proj>/docs/team/<ver>/S6_art_review.md/.json`（维度分、加权分、P0–P2、verdict） | `<proj>/docs/team/<ver>/`、`docs/task-plans/game-team.md` | **G7**：外放 ≥ 7.0 且无 P0 → APPROVE；否则 REJECT → 回 S3b/S4（fix_round+1，≤2）；2 轮仍不过 → 本版 blocked/abandoned |
| ⑦ | `S7_player_review` | 市场/玩家向体验复盘（试玩报告） | `game-market-researcher` | S6（无视觉时 S5） | 本版全部产物 + 截图/GIF + perf + 上版 metrics | `<proj>/docs/team/<ver>/S7_player_review.md/.json` + `version-metrics.json`（体验分 6 维 + Δ、perceivable_delta、one_line_change、5 类模拟玩家、next_backlog ≥3）；可引用 `playtest_report.json` 的 `stateSnapshots` 作「新动词真的发生」的客观证据（按 [`playtest-protocol.md`](playtest-protocol.md)；**不得**当真人试玩/体验分依据） | `<proj>/docs/team/<ver>/`、`docs/task-plans/game-team.md` | **G8**：6 维分数各有证据；Δ 与判定符合 §4.3；≥3 条下版 backlog；标【模拟】；否则重试 |
| ⑧ | `S8_release` | 版本发布 + 下一轮 backlog（确定性 exec，不耗 LLM） | `exec`: `python3 tools/game_team_loop.py finalize --version <ver>` | S7 | 全部 gate json + 媒体 + 上版 versions.json | `docs/game-team/versions/<ver>/VERSION.md`、`metrics.json`；更新 `docs/game-team/versions.json`、`versions.html` 内嵌数据、`VERSIONS.md`、`backlog.md`；`state.json` 切下一版并进 `S1_market` | `docs/game-team/`、`<proj>/docs/team/<ver>/`、`docs/task-plans/game-team.md` | **G9**：`perceivable_delta=true` 且有 before/after 媒体 → 发布并计 streak；否则记 `v0.x.y` 内部构建/不计 minor 且计 streak=+1；输出 1 段中文摘要（exec task 的 stdout 会自动成为 result + 飞书摘要） |

**「美术跳过 waiver」规则**：`S2_design.json.visual_delta=false` 时，tick 把 `S3a/S3b/S6` 标 `skipped`（写 `state.flags` + `S2_design.notes`）；QA 必须用 `git diff --stat` 复核本版未触碰视觉文件（`shaders/*`、`ui_theme.gd`、`item_art.gd`、`*_view.gd`、`assets/`、`README` 媒体），否则判 `visual_delta_mismatch` → 回 S2 重开视觉链。

### 2.2 状态机（ASCII）

```text
                         ┌────────────── tick (每小时 :07, 秒级退出) ──────────────┐
                         │  读 state.json → 有 in-flight? → 轮询 done/failed/git.js │
                         └───────────────┬────────────────────────────────────────┘
                                         ▼
  init(paused) ──resume──► [S1_market] ──► [S2_design] ──┬─ visual_delta=false ─────────────┐
                            ▲                           └─ true ─► [S3a_art_brief] → [S3b_art] ┤
                            │                                                                    ▼
                            │                                                             [S4_engineer]
                            │                                                              ▲          │
                            │                                     fix (≤2) ┌──────────────┘          ▼
                            │                                               │   gate fail        [S5_qa]
                            │                                               └──────────────────────┤ PASS
                            │                                                                      ▼
                            │                                   (无视觉)              [S6_art_review] ──APPROVE──► [S7_player_review]
                            │                                      │                        │ REJECT (≤2) → S3b/S4
                            │                                      └────────────────────────┘
                            │                                                                      │
                            │                                                                      ▼
                            │                                                          [S8_release (exec finalize)]
                            │                                                              │              │
                            │                                               positive? ─────┤              │ flat/negative
                            └──────────── 下一版 v0.(x+1).0 的 S1 ◄── streak=0 ───────────┤              │ streak+1
                                                                                           │              ▼
                                                                              streak ≥ 2 ──┴──► [S0_red_team] → awaiting_user
                                                                                                    ├─ pivot   → 新方向/项目，streak=0
                                                                                                    ├─ iterate → 必须换主假设（最多 1 次）
                                                                                                    └─ stop    → status=stopped（归档看板）
```

### 2.3 分支与回退规则

| 情形 | tick 动作 | 计数/上限 | 超限后 |
| --- | --- | --- | --- |
| 正常通过 | 推进下一 stage，`attempt=0` | — | — |
| gate json 缺失/字段不全 | 视为 `fail` | `attempt+1` | attempt ≥ 2 → `blocked` + `paused` + 飞书通知 |
| stage 任务 `failed`（API 断连/超时/rc≠0） | 新 task id 重试，context 注入失败 `result.md` | `attempt+1`（≤2） | `blocked` + `paused` |
| QA REJECT（G6 fail） | 回 S4 修复任务（`fix_round+1`，把 `S5_qa.md` 作为 context） | `fix_round` ≤ 2 | 本版 `abandoned`，`paused`，等用户 |
| 美术复评 REJECT（G7 fail） | 回 S3b（或 S4）修复，`fix_round+1` | ≤ 2 | 本版 `abandoned` |
| `visual_delta=false` 但 QA 发现动了视觉文件 | 标 `visual_delta_mismatch`，回 S2 重开视觉链 | `mismatch+1` ≤ 1 | `blocked` |
| 连续 2 版 `effective_verdict ≠ positive` | 暂停开新版本；enqueue `S0_red_team`（一次） | streak ≥ 2 | `awaiting_user` 三选一 |
| 用户选 `iterate` | 下一版必须换主假设；`iterate_count+1` | ≤ 1 | 再非正反馈 → 强制 `pivot`/`stop`（不再允许 iterate） |
| 用户选 `pivot` | 改 `project`/`category`/`backlog` 焦点，`streak=0`，`pivot_count+1` | 无 | — |
| 用户选 `stop` | `status=stopped`，tick 永久 no-op；看板保留 | — | — |
| 单任务 running 超 `stage_timeout_min`（45；exec 10） | 记 `stalled` + 通知 1 次（不自动杀、不重复 enqueue；由 `task_monitor` 120min 告警人工处理） | — | 人工 |
| 连续 3 个 stage 任务 failed | `paused` + 通知 | `consecutive_task_failures ≥ 3` | 人工 |
| 磁盘可用 < 3 GiB | tick 不 enqueue + 通知 | — | 清理后 `--resume` |
| 日预算/周预算超限 | tick 静默跳过（次日/下周恢复）；发 1 次提醒 | — | 自动恢复 |

### 2.4 任务 JSON 模板（`game_team_loop.py tick` 生成）

```json
{
  "id": "T-20261220-010",
  "title": "[GTL v0.1.0 · S2] 策划：≥20 发散→评分→主假设 B2 背包即护甲",
  "category": "game-demo",
  "cwd": "/Users/ks_128/Documents/modelfw_demo",
  "plan_file": "docs/task-plans/game-team.md",
  "agent": "game-designer",
  "model": "deepseek-flash",
  "notify": true,
  "parent": "T-20261220-005",
  "root_task": "T-20261220-005",
  "depends_on": ["T-20261220-005"],
  "context_paths": [
    "docs/workflows/game-team-loop.md",
    "docs/game-team/state.json",
    "docs/game-team/backlog.md",
    "godot-extraction-raid/docs/team/v0.1.0/S1_market.md",
    "godot-extraction-raid/docs/team/v0.1.0/S1_market.json",
    "godot-extraction-raid/docs/TECH.md"
  ],
  "commit_paths": [
    "godot-extraction-raid/docs/team/v0.1.0/",
    "docs/task-plans/game-team.md"
  ],
  "team": {"loop": "GTL-20261219-001", "version": "v0.1.0", "stage": "S2_design", "attempt": 1},
  "prompt": "按 docs/workflows/game-team-loop.md §2 的 S2_design 契约执行……（自包含：上一棒 result 路径、gate 阈值、产物路径、只读约束、禁止改 state/versions、result 末尾关键 skills 行）"
}
```

- `id` 规则沿用 `T-YYYYMMDD-NNN`；tick 用「当天全部 `docs/task-plans/*.md` + `~/.cc-connect/tasks/{pending,running,done,failed}` 里最大序号 +1」分配，并**先写进 `state.json` 再 enqueue**（幂等）。
- `S8_release` 任务用 `exec` 形式（`task_dispatcher.run_task` 对 `exec` 任务不调 LLM、直接 `subprocess.run`，stdout 即 result 文本【事实：`task_dispatcher.py:258-265`】）：
  ```json
  {"id": "T-20261220-021", "title": "[GTL v0.1.0 · S8] 版本发布 + 看板", "exec": "python3 tools/game_team_loop.py finalize --version v0.1.0", "notify": true, "commit_paths": ["docs/game-team/", "godot-extraction-raid/docs/team/v0.1.0/", "docs/task-plans/game-team.md"], "team": {"loop": "GTL-20261219-001", "version": "v0.1.0", "stage": "S8_release", "attempt": 1}}
  ```

---

## 3. 版本化与用户视角版本看板

### 3.1 版本号规则（`v0.x.y`）

> **superseded by §10.1（v2.0）**：v2 track 新增 **major**（主版本 +1：v0.3.0 → v1.0.0；v1.0.0 → v2.0.0）与双轨 minor/major；连续 2 个 minor 强制 major。v1 track 仍按下表。

| 形态 | 含义 | 触发 | 是否进主看板 | 是否计止损 |
| --- | --- | --- | --- | --- |
| `v0.0.0` | 基线快照（现有项目 HEAD，不发布） | `--init` | 作为「之前」列 + 趋势起点 | 否 |
| `v0.x.0`（x≥1） | 一个完整 GTL 版本周期；**必须有用户可感知 delta** | S8 发布 | ✅ 主卡 | ✅ positive/flat/negative |
| `v0.x.y`（y≥1） | patch / 内部工程构建：缺陷修复、性能、文档；无新假设 | S8 且 `perceivable_delta=false` 或 纯修复 | 折叠在对应 minor 下，不占主序号 | ✅ 计为「非正反馈」（无改进） |
| `v1.0.0` | 里程碑：连续 3 版 positive + 5 人真人 playtest 通过 + 用户认可 | **仅用户手动** | ✅ 置顶 | 重置 streak |

- 每版只允许 **1 个主假设（单变量）**；组合创新放到下一版。
- `x` 递增不代表必须不同方向：在止损规则允许内可同一方向深化（如 v0.1 B2 L1 → v0.2 B2 可读化）。
- 历史版本条目 **append-only**：已发布版本的 `VERSION.md` / `metrics.json` / `versions.json` 条目不可修改；纠错只能发新 patch 版并在条目里写 `supersedes: v0.1.1`。

### 3.2 「无用户可感知 delta 不算版本」硬规则（G9）

`S8_release` 的 `finalize` 强制校验（任一不满足 → 不能按 `v0.x.0` 发布）：

1. `S7_player_review.json` 的 `perceivable_delta == true` 且 `one_line_change` 非空（≤40 字，**玩家语言**，不得写「重构/优化/修复若干问题」）；
2. ≥1 组 before/after 证据：同机位截图对 或 10s GIF（`<proj>/docs/team/<ver>/shots/` 下文件真实存在、非空）；
3. ≥1 个指标 before → after（体验分 dims 或客观指标：FPS/P95/dc/smoke checks/bug 数/新动词可演示）；
4. QA PASS + 美术复评 APPROVE（有视觉改动时）都在 gate json 里；
5. `next_hypothesis` 非空（下一版要验证什么）。
不满足 → `v0.x.y` 内部构建（`kind: "patch"`/`"internal"`，不进主序列，计 streak+1），并在看板标灰「工程构建（无体验 delta）」。

### 3.3 每版产物模板

`docs/game-team/versions/<ver>/VERSION.md`（`finalize` 从 gate json 自动组装，人可读）+ `metrics.json`（机读）：

```markdown
# v0.1.0 · 背包即护甲（L1）

- 日期：2026-12-20 · 上一版：v0.0.0（基线） · 主假设：B2 背包即护甲（N5 D4 C3 F3 A4 = 19）
- 一句话变更（玩家语言）：背包里的物品现在真的会挡子弹——装什么、放哪格，决定你哪里中弹。
- 用户可感知 delta：是 · 判定：positive（体验分 5.9 → 6.8，Δ +0.9；streak → 0）
- 耗时/成本：9 个 stage 任务 + 0 次修复 / 墙钟 9.2 h / 模型 deepseek-flash【示例字段，实测后填】

## 效果对比（同机位 / 同场景）
| v0.0.0（之前） | v0.1.0（之后） |
| --- | --- |
| ![before](shots/before_raid_1280x720.png) | ![after](shots/after_raid_1280x720.png) |
- 10s GIF：`shots/demo.gif`（≤8MB） · MP4：`shots/demo.mp4`
- 一句话看点：子弹打在背包格上并显示耐久/受击高亮。

## 指标 before → after
| 指标 | v0.0.0 | v0.1.0 | Δ | 来源 |
| --- | ---: | ---: | ---: | --- |
| 体验分（0–10） | 5.9 | 6.8 | +0.9 | S7_player_review.json |
| 乐趣/清晰/新鲜/深度/完成度/再玩 | … | … | … | S7 |
| idea 五项 N/D/C/F/A | — | 5/4/3/3/4 = 19 | — | S2_design.json |
| FPS avg / P95 / dc max | 51.04 / 28.46ms / 230 | … | … | perf.json |
| smoke checks / P0 / P1 | 286 / 0 / 0 | … | … | S5_qa.json |
| 美术复评（加权 / verdict） | NOT ASSESSED | … / APPROVE | — | S6_art_review.json |
| 用户裁定 | — | 认可/不认可/未评 | — | user_verdict |

## 主要改动（按角色）
- 策划：… · 美术：… · 程序：… · QA：PASS … · 美术复评：APPROVE … · 玩家复盘：…

## 下一版假设
- v0.2.0：…（可证伪 H1 + 验收阈值）

## 证据与链接
- QA：`godot-extraction-raid/docs/team/v0.1.0/S5_qa.md` · 美术复评：`S6_art_review.md` · 调研：`S1_market.md` · commit：`<sha>`
```

`docs/game-team/versions/<ver>/metrics.json` 最小字段：`version, kind, date, one_line, perceivable_delta, verdict, effective_verdict, experience {total, dims{6}, delta_vs_prev}, idea {id, novelty, depth, clarity, feasibility, audience, total}, perf {fps_avg, p95_ms, dc_max, loadavg}, qa {verdict, p0, p1, smoke_checks}, art_review {score, verdict}, media {before[], after[], gif}, next_hypothesis, user_verdict, commit`。

### 3.4 用户视角版本看板 `versions.html`

**文件**：`docs/game-team/versions.html`（模板）+ `docs/game-team/versions.json`（唯一数据源）+ `docs/game-team/VERSIONS.md`（纯文本表）。

**数据加载**：`finalize` 把 `versions.json` **内联**写进 `versions.html` 的 `<script type="application/json" id="gtl-versions-data">…</script>`（**不用 fetch**：`file://` 下 fetch 会失败；文件双击可开；0 外部请求）；`versions.json` 仍独立存在供脚本/审计读。数据缺失/空数组时显示占位（「尚未发布任何版本 · 当前 v0.1.0 S1」）。

**一眼看正反馈的信息架构（自上而下）**：

1. **头部**：项目/品类、当前版本、loop 状态徽标（active/paused/stop_loss_review/stopped）、`连续无改进 streak: n/2`、最后更新时间。
2. **趋势条**：每版一个点/柱的体验分折线（内联 SVG，无库）+ 每版 Δ 徽标（`+0.9 正反馈` 绿 / `±0.2 持平` 灰 / `−0.6 负反馈` 红 / `基线`）+ 用户裁定标记。
3. **版本卡片（最新在上）**：版本号+日期+verdict 徽标 → **一句话变更**（大字，玩家语言）→ **before/after 截图对**（相对路径，缺失显示「待补图」占位）→ 指标 delta 表（体验分 6 维、idea 分、FPS/P95/dc、smoke/P0/P1、美术分、用户裁定）→ 主要改动 3–5 条 → 下一版假设 → 链接（`VERSION.md`、QA、美术复评、调研、GIF）。
4. **底部**：当前 backlog Top 5、已否决清单链接、止损/红队状态、操作提示（如何 `--pause`、如何写 user verdict）。
5. **用户裁定**：卡片上的「认可 / 不认可」按钮不写文件，点击后在页面显示对应命令（`python3 tools/game_team_loop.py --user-verdict v0.1.0 positive --note "…"`）；用户飞书回复或主 Agent 执行该 1 秒命令 → `versions.json` + 看板重生成。

**数据 schema（`versions.json`）**：

```json
{
  "schema": 1,
  "loop_id": "GTL-20261219-001",
  "project": "godot-extraction-raid",
  "category_label": "2D 俯视角搜打撤",
  "updated_at": "2026-12-20T22:05:00",
  "stop_loss": {"no_improve_streak": 0, "threshold": 2, "status": "ok", "iterate_count": 0},
  "versions": [
    {
      "version": "v0.1.0", "kind": "minor", "date": "2026-12-20",
      "one_line": "背包里的物品现在真的会挡子弹", "perceivable_delta": true,
      "verdict": "positive", "effective_verdict": "positive",
      "experience": {"total": 6.8, "dims": {"fun": 7, "clarity": 6, "novelty": 7, "depth": 6, "polish": 7, "replay": 6}, "delta_vs_prev": 0.9},
      "idea": {"id": "B2", "novelty": 5, "depth": 4, "clarity": 3, "feasibility": 3, "audience": 4, "total": 19},
      "perf": {"fps_avg": 49.8, "p95_ms": 29.1, "dc_max": 236, "loadavg": "…"},
      "qa": {"verdict": "PASS", "p0": 0, "p1": 1, "smoke_checks": 320},
      "art_review": {"score": 7.1, "verdict": "APPROVE"},
      "media": {"before": ["../../godot-extraction-raid/docs/team/v0.1.0/shots/before_raid.png"], "after": ["../../godot-extraction-raid/docs/team/v0.1.0/shots/after_raid.png"], "gif": "…/demo.gif"},
      "next_hypothesis": "v0.2.0：受击方向可读 + 布局策略",
      "user_verdict": null, "commit": "abc1234"
    }
  ]
}
```

> `versions.html` 中的媒体路径以 `docs/game-team/versions.html` 为基准写**相对路径**（如 `../../godot-extraction-raid/docs/team/v0.1.0/shots/after_raid.png`），由 `finalize` 计算生成。

---

## 4. 「正反馈」的度量与止损

### 4.1 体验分（0–10，由 `game-market-researcher` 在 S7 打分）

| 维度 | 权重 | 看什么（1–10 锚点） | 证据要求 |
| --- | ---: | --- | --- |
| 核心乐趣 fun | 20% | 1–2 无聊；5–6 能玩；7–8 首 60 秒想继续；9–10 主动想再开 | 10s GIF/30s 实机、首 60 秒体验描述、模拟玩家原话 |
| 清晰可教 clarity | 15% | 1–2 需读文档；5–6 试一局懂；8–10 30 秒内懂核心动词与下一步 | 首操作时长、教程/UI 截图、迷路点 |
| 新鲜差异 novelty | 20% | 1–2 换皮；5–6 有效组合；8–10 新动词/新约束 10 秒可感知 | 与 S1 品类抽象对比（灰盒仍不同） |
| 决策深度 depth | 15% | 1–2 无选择；5–6 每局 3–5 个取舍；8–10 多层组合/流派 | 机制/布局/资源取舍说明 |
| 完成度 polish | 15% | 1–2 不可玩；5–6 可玩 demo；8–10 无 P0、反馈可读、无回归 | QA 结论、美术分、bug 数、回归 |
| 再玩意愿 replay | 15% | 1–2 不想再开；5–6 可能；8–10 想马上再来/试别的构筑 | 5 类模拟玩家（标【模拟】）；有真人时优先真人 |

- **总分** = Σ(权重 × 维度分)，保留 1 位小数；**每维必须写证据链接**；无证据的维度标 `NOT ASSESSED` 且总分封顶 6.0。
- **模拟 ≠ 真人**：日常版本用「5 类目标玩家画像模拟（硬核 / 轻中度 / 新人 / 品类老玩家 / 美术向）」并明确标【模拟推断】；真人 playtest 至少 v0.3 与 v1.0 前各一轮（沿用 `docs/templates/gameplay-playtest-plan.md` 5 人×2 轮口径）；有用户本人试玩/裁定优先于模拟。
- **评分口径冻结**：rubric/权重随 loop 初始化写入 `state.config`，版本进行中不得改；要改必须用户批准并在 `docs/game-team/CHANGELOG-rubric.md` 记一笔（改后只影响后续版本，并在看板标注「口径 vN」）。

### 4.2 客观指标（硬门禁，QA/工程给数；不靠打分）

| 类别 | 指标 | 门禁/阈值 | 来源 |
| --- | --- | --- | --- |
| 逻辑 | headless `--quit-after 600` | 0 ERROR / 0 WARNING | `S4/S5` |
| 逻辑 | smoke `*_SMOKE_OK checks=N failures=0` | failures=0；旧检查全过 + 本版新逻辑检查 ≥ 20 | `S5_qa.json` |
| 逻辑 | 自动通关/自动演示（如 `autoplay_*`） | 全过（基线 `EXTRACTION_AUTOPLAY_OK 20/20`） | `S5_qa.json` |
| 逻辑 | 试玩协议 `playtest.steps` / `playtest_report.json`（可选，按 [`playtest-protocol.md`](playtest-protocol.md)） | `verdict=pass`：全步骤 + 全 `expect`（含 `expect state`）+ 0 `consoleErrors/pageErrors/failedRequests` + ≥1 截图；**必要非充分**，只证明能跑/状态对 | `S5_qa.json` / `S7` |
| 性能 | avg FPS / P95 / 1% low / dc max（Intel HD 6000 · 1280×720 · vsync off · 记录 loadavg） | **avg ≥ 30 且 P95 ≤ 33.33ms**（playbook G3）；相对上一版退化 ≤ 10%（退化需 engineer 说明且 QA 认可） | `perf.json` + `S5_qa.json` |
| 回归 | 核心循环 / 输入 / 重开 / 存档 / 旧机制 | 无回归；P0 = 0；P1 不增加（除非已修） | `S5_qa.json` |
| 可玩性 checklist | 首操作 ≤ 60s；核心循环完整走通；无卡死；重开/存档正常 | 全过（QA 记录逐项） | `S5_qa.json` |
| 视觉（有视觉改动时） | 25% / 灰阶 / 纯黑剪影 / 同机位 before-after / 量化 | 美术复评加权 ≥ 7.0 且无 P0（playbook G5/G6） | `S6_art_review.json` |
| 创新性 | `new_verb_or_constraint` 是否落地且有 10 秒 GIF 证据；是否换皮/堆数值 | 是=1；红队抽查 = 非换皮 | `S2_design.json` / `S7` |

> 基线事实参考（试点 `godot-extraction-raid`，T-20261215-004）：smoke 286；P95 28.46ms / avg 51.04 / 1% low 25.93 / dc max 230（loadavg 6.57）；基地 avg 68.09 / P95 35.96ms。注意基线 1% low 已低于 30 → 门禁用「P95 + avg」而不是 1% low【事实：`godot-extraction-raid/docs/perf.json`】。

### 4.3 单版判定规则（`finalize` 自动算，用户可覆盖）

> **superseded by §10.3（v2.0）**：v2 track 下 `auto_verdict` 改名 `candidate_verdict`；`user_verdict` 是唯一 positive 出口（无 user_verdict → `pending_user`）；baseline 冻结、禁止同轮补算；`simulated_personas` 只作证据。本节规则仍适用于 v1 track。

```text
gates_pass = S5_qa.status == pass && P0 == 0 && P95 <= 33.33ms && avg >= 30
             && (有视觉改动 ? (S6_art_review.verdict in (APPROVE, CONCERNS) && score >= 7.0 && P0 == 0) : waived)
             && !regression_violation
perceivable = perceivable_delta == true && one_line_change != "" && has_before_after_media
delta       = experience.total(v_n) − experience.total(v_{n-1})        # v0.0.0 基线分在 v0.1 S7 同 rubric 补算

auto_verdict = negative  if (!gates_pass) or (delta <= -0.5)
               positive  if gates_pass and perceivable and delta >= +0.5
               flat      otherwise                      # 含：过了门禁但 |delta| < 0.5，或无可感知 delta

effective_verdict = 用户 user_verdict（positive / negative）若已给，否则 auto_verdict
streak = streak + 1  if effective_verdict != positive  else 0
```

- 说明：`flat` 不是「失败」——它意味着**这版没让玩家更好**，按用户原话的标准「效果没什么差异 → 团队本身有问题」，它计入止损 streak。
- 一次 `negative`（如 QA 修复后勉强放行但体验退回）同样计 streak+1；`gates_pass=false` 的版本**不发布**（回退/阻塞），不写进看板主序列，但记入 `state.incidents`。

### 4.4 止损与硬规则

| 规则 | 触发 | 动作 |
| --- | --- | --- |
| **止损回合（核心）** | 连续 `no_improve_threshold = 2` 个发布版本 `effective_verdict != positive` | ① `state.status = "stop_loss_review"`，tick 不再开新版本；② 自动 enqueue `S0_red_team`（红队审计当前版本链：指标/评分/证据/刷分/方向/执行）；③ 红队完成 → `awaiting_user`；④ 飞书通知用户三选一：`pivot`（换品类/换项目/换方向，streak=0）/ `iterate`（同方向但**必须换主假设**，最多 1 次）/ `stop`（停线归档） |
| **iterate 上限** | 用户已选过一次 `iterate` 后再次 streak ≥ 2 | 只允许 `pivot` 或 `stop`（不允许无限「再试一次」） |
| **版本阻塞** | 阶段重试/修复轮次耗尽（`blocked` / `abandoned`） | `paused` + 通知；版本不进看板；用户决定 abandon 或重开 |
| **连续失败** | `consecutive_task_failures ≥ 3` | `paused` + 通知 |
| **预算** | 日 stage 任务 > 12 / 日发布 > 1 / 周发布 > 5 / 活跃时段外 | 当日/当周静默停；不累积成下日额度 |
| **磁盘** | `shutil.disk_usage(repo).free < 3 GiB` | 不 enqueue + 通知（注意：2026-12-19 本机空闲约 13 GiB，sync 门槛 8 GiB【事实：`df` / `game_task_autosync.py`】） |
| **手工** | `--pause` 或 `docs/game-team/PAUSED` 文件存在 | tick 直接退出；`--resume` 才恢复；`--init` 默认 paused |

### 4.5 反刷分 / 反「为改而改」/ 反无效迭代

1. **单一主假设**：每版 S2 只能选 1 个主假设（单变量）；禁止一版塞 3 个不相关功能凑 delta（红队抽查）。**（v2.0 superseded：minor 保留；major 允许 2–3 变量，须 `loop_delta` + `boldness≥4` —— 见 §10.1/§10.3）**
2. **证据绑定**：体验分每维必须挂证据（GIF/截图/QA 数据/机制对比）；缺证据该维 `NOT ASSESSED` 且总分封顶 6.0；`perceivable_delta` 必须挂媒体，不接受「重构/优化」当变更。
3. **固定对比基线**：永远对比**上一版**（不是更早的版本），同一 rubric、同一机位/画幅/设置；看板自动展示 `delta_vs_prev`。
4. **append-only**：已发布版本条目不可改；发现虚高只能发新 patch 更正并在看板标注。
5. **红队抽查**（止损时必做；平时每 3 版或用户点名）：  
   (a) 是否改过 rubric/权重/对比基线；(b) 体验分证据与实物是否一致；(c) 是否把 P2/P1 说成 P0 修完或用旧截图；(d) 是否把工程重构包装成玩家可感知 delta；(e) 是否重复计同一改进；(f) 是否重提已否决方案（查 `taste-rejections.md`）；(g) 性能/回归是否被隐藏。
6. **用户裁定覆盖**：看板每个版本展示用户 `认可/不认可`；`不认可` → `effective_verdict = flat`（计 streak）。
7. **新鲜度要求**：S2 每版 ≥20 个 ideas 中至少 10 个是本版新产（不得复用已否决/已 kill 的），并更新 append-only 的 `docs/game-team/taste-rejections.md`。
8. **禁止事项**：不得编造真人试玩/评分；不得改历史版本媒体；不得绕过 QA/AD 门禁发布；不得为了让 streak 好看而把 flat 标 positive。

---

## 5. 节拍与调度（cc-connect cron + task_dispatcher）

### 5.1 为什么是「cron 快速 tick → dispatcher detached worker」

- **事实**：cc-connect cron 的 turn 结束约 2 分钟后被 SIGKILL（`game_task_autosync.py` 注释与 T-20261218-001 实测）；因此 cron 入口脚本**只能做「检查 + enqueue + 退出」**，真正长活必须交给 `task_dispatcher` 的 detached runner（`start_new_session`，不受 cron 生命周期影响）。
- **事实**：`task_dispatcher.py` 已有 `exec` 任务（不调 LLM）、`depends_on`（done + git 已发布）、`notify`（自动 `cc-connect send`）、`context_block`（自动注入父任务 result + context_paths）、`update_plan`（更新 `docs/task-plans/*.md` 状态）；默认 `MAX_WORKERS=3`（`CC_TASK_WORKERS`），`DEFAULT_MODEL=deepseek-flash`。
- **事实（现有 cron，不得动）**：`911eeb15` `*/15 * * * *` 任务巡检；`07e5d0de` `17 9 * * *` game_task 每日 autosync。**新增**：每小时 tick（避开 `*/15` 的整刻，选 `7 * * * *`）。

**安装命令（T-20261219-004 执行/或写入文档由用户确认）**：

```bash
cc-connect cron add --cron "7 * * * *" \
  --exec "cd /Users/ks_128/Documents/modelfw_demo && python3 tools/game_team_loop.py tick" \
  --desc "Game Team Loop tick：每小时检查 state→最多入队 1 个阶段任务→秒级退出" \
  --timeout-mins 2 --silent
```

- 可选每日摘要（也可不装，用 `--status` 手查）：`cc-connect cron add --cron "43 9 * * *" --exec "cd /Users/ks_128/Documents/modelfw_demo && python3 tools/game_team_loop.py digest" --desc "Game Team Loop 每日摘要" --timeout-mins 2 --silent`
- 频率与节拍：tick 之间不重叠（flock）；每小时 1 步 × 9 stage ≈ **每天 1 个版本**（若某 stage 跨小时，顺延）；把 cron 改成 `*/30` 即翻倍，代码无需改（`tick_interval_min` 仅作文档字段）。
- **装而先停**：`--init` → `paused: true`。T-004 装完 cron 后保持 paused，等人工 `--resume` 才真正跑。

### 5.2 tick 算法（秒级退出；不打网络、不调 LLM、不跑 git 命令）

```text
tick(dry_run=False):
  lock = fcntl.flock(docs/game-team/.tick.lock, LOCK_EX|LOCK_NB)   # 拿不到 → exit 0
  state = read_json(state.json)（失败 → 尝试 state.json.bak；再失败 → 写日志 exit 0，不新建）
  if state.paused or state.status in ("paused","stopped"): log & return
  if docs/game-team/PAUSED exists: return
  if now 不在 active_hours: return
  if date != state.budget.day: reset 日预算（tasks=0, versions=0, failures 不清）
  if free_disk < 3GiB: notify_once & return

  # 1) 对账 in-flight（state.inflight 或扫描 pending/running 里 team.loop == loop_id 的任务）
  if inflight:
     st = locate_task(id)   # pending/*.json | running/<id> | done/<id> | failed/<id> | None
     if st in (pending, running):
        if running 时长 > stage_timeout_min 且未告警: 记 stalled + notify_once
        return
     if st == done:
        if not git_published(done/<id>/git.json): return       # 等 git_publisher 提交完
        gate = read_json(<stage gate json>) 或 fail
        update state（stage.status / gate_pass / finished_at / inflight=None; 可能 streak/block/pause）
        advance_stage_pointer()        # 依据 gate + 规则决定下一 stage（或 waiting_user）
     elif st == failed:
        attempts+1 → 若 < max_attempts: enqueue_retry(same stage, new id)
                     否则: block_version() + pause + notify
     elif st is None:
        if state.stage[id].status == "enqueued": 再 enqueue 同一 task JSON（幂等补发）
        else: inflight = None

  # 2) 没有 in-flight → 看当前 stage 是否该入队
  if state.status == "awaiting_user": return
  if stop_loss.review_active and not enqueued: enqueue S0_red_team; return
  next = next_stage_to_enqueue(state)     # 含 S3a/S3b/S6 跳过、修复回合、止损触发
  if not next or next == "S8_release" 已 enqueued/完成: return
  if budget_blocked(state): notify_once & return
  allocate_task_id(); build_task_json(next)   # 写 plan 记录块 + 先写 state（task_id, status=enqueued, inflight）原子落盘
  subprocess.run([python3, tools/task_dispatcher.py, "enqueue", "--json", json])   # 立即返回
  state.last_tick = {...}; save state 原子写
  return (exit 0, 总耗时目标 < 2s)
```

**关键幂等/并发点**：
- `docs/game-team/.tick.lock` `flock(LOCK_NB)`：两个 cron/手动 tick 重叠时后者直接退出；
- **先落盘 state（含 task_id）再 enqueue**；若中途崩：下次 tick 见 `enqueued` 但任务目录不存在 → 用同一 id 重新 enqueue（`enqueue` 写 `pending/<id>.json`，幂等覆盖）；
- 只有在 `done` + `git.json` 已发布后才推进（与 dispatcher `dep_ready` 口径一致【事实：`task_dispatcher.py:69-86`】）；
- `state.json` / `versions.json` 一律 `tmp + os.replace` 原子写；保留 `state.json.bak`；
- tick 不做任何 git/Godot/网络操作；`task_dispatcher.enqueue` 自身会确保 daemon 与 git_publisher daemon 在跑。

### 5.3 `docs/game-team/state.json` schema

```json
{
  "schema": 1,
  "loop_id": "GTL-20261219-001",
  "project": "godot-extraction-raid",
  "category": "2d-extraction-raid",
  "category_label": "2D 俯视角搜打撤",
  "status": "paused",
  "paused": true,
  "pause_reason": "init：待人工 --resume 启动",
  "created_at": "2026-12-19T18:00:00",
  "updated_at": "2026-12-19T18:00:00",
  "baseline_version": "v0.0.0",
  "current_version": "v0.1.0",
  "version_kind": "minor",
  "version_state": "in_progress",
  "stage_order": ["S1_market", "S2_design", "S3a_art_brief", "S3b_art", "S4_engineer", "S5_qa", "S6_art_review", "S7_player_review", "S8_release"],
  "current_stage": "S1_market",
  "stages": {
    "S1_market": {"status": "pending", "task_id": null, "attempt": 0, "fix_round": 0,
                  "enqueued_at": null, "finished_at": null, "gate_pass": null,
                  "gate_file": "godot-extraction-raid/docs/team/v0.1.0/S1_market.json",
                  "artifact_dir": "godot-extraction-raid/docs/team/v0.1.0"}
  },
  "hypothesis": {"id": "B2-backpack-armor", "one_line": "背包物品真实阻挡子弹", "acceptance": [], "kill_criteria": []},
  "flags": {"visual_delta": null, "art_skipped": false, "needs_human": false},
  "red_team": {"active": false, "task_id": null, "last_version": null},
  "backlog": [{"id": "B2", "title": "背包即护甲", "score": 19, "status": "open"}],
  "metrics": {
    "baseline": {"experience": null, "perf": {"fps_avg": 51.04, "p95_ms": 28.46, "dc_max": 230}, "smoke_checks": 286},
    "versions": {}
  },
  "stop_loss": {"no_improve_streak": 0, "threshold": 2, "status": "ok",
                "iterate_count": 0, "pivot_count": 0, "awaiting_user": false},
  "budget": {"day": "2026-12-19", "tasks_enqueued_today": 0, "versions_released_today": 0,
             "week": "2026-W51", "versions_released_week": 0,
             "consecutive_task_failures": 0, "wall_min_today": 0},
  "inflight": null,
  "incidents": [],
  "last_tick": {"at": null, "action": "none", "note": ""},
  "config": {
    "tick_interval_min": 60, "active_hours": [8, 23], "max_in_flight": 1,
    "max_attempts_per_stage": 2, "max_fix_rounds_per_review": 2, "stage_timeout_min": 45,
    "exec_timeout_min": 10, "daily_max_stage_tasks": 12, "daily_max_versions": 1,
    "weekly_max_versions": 5, "daily_time_budget_min": 360,
    "no_improve_threshold": 2, "experience_delta_threshold": 0.5,
    "perf_p95_limit_ms": 33.33, "perf_avg_min": 30.0, "perf_regression_max_pct": 10,
    "art_score_min": 7.0, "min_free_disk_gb": 3,
    "model": "deepseek-flash", "plan_file": "docs/task-plans/game-team.md",
    "rubric_version": 1,
    "experience_weights": {"fun": 0.20, "clarity": 0.15, "novelty": 0.20, "depth": 0.15, "polish": 0.15, "replay": 0.15}
  }
}
```

### 5.4 预算、重试、超时、暂停、人工命令

| 开关/命令 | 作用 |
| --- | --- |
| `python3 tools/game_team_loop.py --init --project <proj> --category <cat> [--version v0.1.0]` | 写初始 `state.json`（**`paused: true`**）、`versions.json`（空）、`VERSIONS.md`、`backlog.md`、`docs/task-plans/game-team.md`（如缺） |
| `... --status [--json]` | 打印当前版本/stage/in-flight/streak/预算/最近 tick |
| `... tick [--dry-run]` | cron 入口；`--dry-run` 只打印将要做的事，不写盘不入队 |
| `... --pause [--reason "..."]` / `--resume` | 暂停/恢复（写 state + PAUSED 哨兵增删） |
| `... --decide pivot\|iterate\|stop [--note "..."]` | 止损回合的用户决策；`iterate` 需 `--hypothesis "新主假设"` |
| `... --user-verdict <ver> positive\|negative [--note "..."]` | 写用户裁定到 `versions.json` 并重生成看板；影响 `effective_verdict` |
| `... --abandon-version [--reason "..."]` | 放弃当前阻塞版本，开下一版（或暂停） |
| `... --reset-budget` | 手动重置当日预算计数 |
| `... finalize --version <ver>` | 仅由 S8 exec 任务调用：聚合 gates → 写 VERSION/metrics → 校验 G9 → 更新 versions.json/VERSIONS.md/versions.html 内嵌数据 → 切下一版 → 更新 streak → 更新 backlog → 输出中文摘要 |
| `... digest` | 可选：每日摘要（当前版本、streak、昨日任务数、下一步） |

- **主 Agent 在飞书侧只做**：把用户的「暂停/继续/认可不认可/pivot」转成上述 1 秒命令（或派一个 infra 小任务）；不实现、不等 worker。
- **超时**：tick 只告警不杀；既有 `task_monitor.py`（`--max-run-min 120`、`--cpu-stall-min 30`、`--blocked-min 180`）继续兜底僵尸进程与依赖阻塞；两者都异常只发通知，不自动重派。

### 5.5 成本模型与「不死循环」不变量

**事实基线**（`docs/cost-analysis/2026-12-deepseek-usage.md`）：16 天 179 个 worker 会话合计 ≈ 11.12B tokens（**98% 以上是上下文/缓存读取**，输出很少）；单任务 100–254M tokens 常见；最重的雾气线程 12 任务 858M tokens；曾因余额不足 402 失败。**token ≠ 人民币**，但量级必须设上限。

**本设计的成本控制**：
1. `context_paths ≤ 6`（tick 生成时截断）：`game-team-loop.md` + `state.json` + 上一 stage `md/json` + 至多 2 个项目文档；**不把全量 TECH/历史 result/多张图塞进去**；prompt 要求「截图只在验收时读必要 1–2 张，数值优先」。
2. 每版固定 9 个 stage，其中 `S8_release` 是 exec（**0 LLM**）；最多 2 轮修复 + 每 stage 2 次尝试。
3. 单 in-flight + 每小时 tick + 日 12 任务 + 日 1 版 + 周 5 版 + 活跃时段 08:00–23:00 → 硬上限 ≈ 每天 ≤ 1 版 / ≤ 12 worker（实际 ≈ 9）；按每 worker 20–60M tokens 估算 **≈ 0.2–0.5B tokens/版【推断】**（= 成本分析中一个偏重的单任务量级）。
4. 模型默认 `deepseek-flash`（与现有 dispatch 一致）；重美术/渲染任务不额外起并行 worker。
5. 现有 dispatcher 不统计 token（result.json 无 usage【事实】）→ 以「任务数 + 墙钟」为代理预算；每周可用 transcript 扫描脚本（成本分析文档 §7 的方法）抽查一次。

**不死循环不变量**（实现必须满足并用测试断言）：
- ① 任一时刻至多 1 个 team 任务 in-flight；② 状态只能前进或按固定表回退（fix≤2、attempt≤2、iterate≤1）；③ 同 `(loop, version, stage, attempt)` 只分配一个 task id 且幂等；④ 预算/磁盘/暂停任一命中 → tick 不 enqueue；⑤ 无自动 `--resume`、无自动 `pivot`、无自动 `--reset-budget`；⑥ `status ∈ {stopped}` 后 tick 永不动作。

---

## 6. 首个试点建议

### 6.1 品类 + 基线项目

**选：品类 = 2D 俯视角「搜打撤」(extraction raid)；基线项目 = `godot-extraction-raid`（残响中继站 / Afterwave Relay）。**

| 候选 | 状态/事实 | 为什么不是首选 |
| --- | --- | --- |
| **`godot-extraction-raid`** ✅ | Godot 4.6 / GL Compatibility / 1280×720；5 分钟局、6×4 背包、9 类战利品、3 敌人 FSM、3 项升级、存档、小地图、SDF 手电潜行（T-20261214-002 → T-20261215-004）；smoke **286**；P95 **28.46ms** / avg **51.04** / dc max 230；21 张 1280×720 截图 + 2 组 GIF/MP4；纯 GDScript 零外部资产；纯逻辑脚本可 headless 直测 + ~30 个 demo API | — |
| `godot-fog-harbor` | 同品类更早的搜打撤版本，有 TECH/媒体 | 作为同品类参考/备选，不重复开第二条同品类线 |
| `godot-building-puzzle` | T-20261218-003，cozy 3D 建筑拼接，96.7–125.5 FPS，证据链完整 | 刚立项 1 天、创新池/研究积累少；可作第 2 个项目的 pivot 选项 |
| `godot-card-roguelite` | 卡牌 roguelite 代码与 sim 工具 | 缺 README/TECH 基线文档，QA/美术证据链不全 |
| `godot-creek-water-lab` | 8 种 2D 水面做法 | 技术展示 lab，不是「游戏循环」，体验分难定义 delta |
| `web-papercraft-town` | Three.js 例外项目，纸艺小镇 | 引擎是 Web 例外、更偏展示/走游，不是持续玩法迭代载体 |

**选它的 6 个理由**：
1. **已有创新池可直接开工**：`docs/design/gameplay-innovation-research.md` §5.2 + `gameplay-innovation-portfolio.md` 已给搜打撤 10 个 seed（B1 声音即地图 18、B2 背包即护甲 **19**、B7 敌人也在撤离 18、B8 单局契约 19、B9 假声源 19）和 B2 一页 brief（H1–H4 + kill 条件）→ **v0.1 免冷启动**，直接进入 S2 复核评分。
2. **证据工具链现成**：`tools/smoke_extraction.gd`（286）、`perf_extraction.gd`（`docs/perf.json`）、`autoplay_extraction.gd`（20/20）、`screenshot_stealth.gd`（12 张）、`capture_stealth.gd`（10s 视频）→ 每版可低成本产出 E0/E1/E2。【事实】
3. **纯逻辑可测**：`game_state.gd` / `raid_rules.gd` / `inventory.gd` / `items.gd` 不依赖场景树，headless 可直测（【事实】TECH §1）→ 「背包即护甲」是纯逻辑+表现，QA 便宜。
4. **已有两轮真实 delta 范例**：T-20261214-002 → T-20261215-004 引入了 SDF 手电潜行（12 张新截图 + 10s 视频 + 性能复测 42.77 → 51.04 FPS）→ 团队一开始就有「before/after」习惯。
5. **零外部资产/第三方依赖**：原创程序化 + 自绘 UI（`ui_theme.gd`/`item_art.gd`）→ IP/许可风险低、无 `.import`/磁盘膨胀（本机只剩 ~13 GiB【事实】）。
6. **品类有可感知的创新语言**：搜打撤的「风险-回报 / 背包取舍 / 信息与声音」在体验分 6 维上容易写出有证据的 delta（10s GIF 可展示「子弹被背包物品挡住」）。

**基线事实（写进 `state.metrics.baseline`，v0.0.0）**：

| 指标 | 值 | 来源 |
| --- | --- | --- |
| smoke | `EXTRACTION_SMOKE_OK checks=286 failures=0` | `docs/迭代记录.md` §7.3 |
| headless | 0 ERROR / 0 WARNING | 同上 |
| perf（raid，1280×720，Intel HD 6000，vsync off，loadavg 6.57） | avg 51.04 FPS · P95 28.46ms · P99 36.82ms · 1% low 25.93 · dc avg 200.2 / max 230 | `docs/perf.json` |
| perf（base） | avg 68.09 FPS · P95 35.96ms · dc 402 | `docs/perf.json` |
| 自动演示 | `EXTRACTION_AUTOPLAY_OK` 20/20 | `docs/迭代记录.md` §7.3 |
| 媒体 | 21 张 1280×720 截图；`stealth_demo.mp4` 10.0s + `stealth_demo.gif` 5.87MB；`extraction_demo.*` | `docs/shots/`、README |
| 体验分基线 | **未评**（在 v0.1 S7 用同 rubric 从 v0.0.0 截图/QA/性能补算并写入 `versions/v0.0.0/metrics.json`） | 本设计【提案】 |

### 6.2 首个 3 版（v0.1 → v0.3）假设与验收【提案，待实测】

> 所有分数目标为**假设/目标**，不是结果；体验分按 §4.1 rubric。

#### v0.1.0 ·「背包即护甲」L1（B2）

- **主假设（唯一）**：把 6×4 背包从容量变成**真实受击体积**（物品挡子弹/决定受击部位）能产生玩家可感知的新取舍。
- **范围（只做）**：2 种弹道方向（正面/侧面）+ 物品耐久 + 简化 2D 投影命中判定（不做全物理）+ 受击格子高亮 + 结算「挡下的子弹/丢失物品」；复用现有 6×4 背包/弹道/1 敌人/撤离/6 分钟→5 分钟局。**不做**：新枪/新敌人/新地图/全物理/多人/新美术风格。
- **S2 要点**：复核 B2 评分（N5 D4 C3 F3 A4 = 19 → fast-track L1）；在 S1 里补搜打撤品类扫描；`visual_delta=true`（受击高亮/结算 UI 有视觉改动）。
- **验收（G2→G9）**：
  - S2 产出 ≥20 ideas（其中 ≥10 新）、1 个主假设、H1–H4（沿用 portfolio §3.2）：H1 ≥4/5 玩家首局至少一次为挡弹调整背包；H2 ≥3/5 说得出装包策略；H3 ≥3/5 想再来一局；H4 装包 <30s 且无「不知道哪格中弹」；
  - S5 QA：smoke 旧 286 全过 + 新逻辑/场景检查 ≥30；headless 0 ERROR；`avg ≥ 30`、`P95 ≤ 33.33ms`、相对 v0.0.0 退化 ≤10%；P0=0；
  - S6 美术复评 ≥ 7.0 且无 P0（新受击反馈/UI 可读）；
  - S7：`perceivable_delta=true`（一句话「背包里的物品现在真的会挡子弹」+ 10s GIF）；**体验分 Δ ≥ +0.5**（基线 v0.0.0 由同一次 S7 补算）。
- **预期学习**：B2 是否真产生取舍；若无 → 触发 kill 条件（见 portfolio：最优解永远是清空背包 / 判定不可读 / 装包比战斗久）。

#### v0.2.0 · 分支预注册（先写死规则，发布时不许事后改）

- **Branch A（v0.1 positive，Δ≥+0.5）：「B2 可读化 + 可构筑」**
  - 主假设：把 B2 从「能用」推进到「能读、能构筑」：方向性命中提示 + 物品耐久条 + 1 件「防弹板」类新物品 + 1 件风险物品；玩家能说出「带什么 / 放哪格 / 怎么站」并主动改变布局或站位。
  - 新 H1：≥4/5 模拟/真人玩家能说出 ≥1 条装包/站位策略；受击归因可读率 ≥90%（QA 记录 + 模拟访谈）；体验分 Δ ≥ +0.5（相对 v0.1.0）。
  - 验收：同 v0.1 门槛（smoke 新增 ≥20、P95/avg、P0=0、美术 ≥7.0、GIF）；`visual_delta=true`。
- **Branch B（v0.1 非 positive）：「kill B2 → pivot 到 B9 假声源」**
  - 触发：v0.1 `effective_verdict != positive`（streak=1，还没到止损）。
  - 主假设（B9，portfolio 19 分）：可投掷空罐/关灯制造假声源，引开敌人（复用现有 3 敌人 FSM + SDF 手电潜行 + 地图）；H1 ≥4/5 在 10 分钟内至少一次主动用假声源引开敌人；H2 ≥3/5 说得出「声音 vs 风险」取舍；H3 想再来一局 ≥3/5；H4 不比 v0.1 差（体验分 Δ ≥ +0.5 相对 v0.1）。
  - 验收：同门槛；`visual_delta=true`（声源提示/敌人反应视觉）。
  - Taste 记录：把 B2 的失败理由写进 `docs/game-team/taste-rejections.md`（含重审条件）。
- **若 v0.2 仍非 positive → streak=2 → 自动进入止损回合（红队审计 + 用户 pivot/iterate/stop）。**

#### v0.3.0 · 第二条创新线 + 真人/用户试玩

- **前提**：v0.2 positive（streak=0）。否则先走止损决策；`iterate` 时本版必须是**新主假设**。
- **主假设（候选，S2 在 S1 调研后二选一，由策划评分定）**：
  - B9 假声源（19 分，复用 3 敌人 FSM + 潜行/手电；与 B2 组合成「背包=防御 × 声音=信息」双创新），或
  - B1 声音即地图（18 分，脚步/枪声/搜箱声传播 + 图标化可读；注意无音频时用可视化噪声环）。
- **目标与验收**：
  - 体验分 ≥ 基线 + 1.5（累计），且 v0.3 Δ ≥ +0.5；
  - **首次真人 5 人 playtest**（按 `docs/templates/gameplay-playtest-plan.md` 5 人×2 轮，或用户本人 + 至少 3 名真人）——通过线沿用：首操作 ≤60s ≥4/5、说得出核心动词 ≥4/5、至少一次有意义取舍 ≥4/5、想再来 ≥3/5、卡住 >30s = 0；
  - 用户在 `versions.html` 给出「认可/不认可」；
  - 若全部通过 + 连续 3 版 positive → 提醒用户可手动评审是否升 `v1.0.0`（不由脚本自动升）。
- **v0.3 仍非 positive → streak 触发止损回合（红队 + 用户三选一）。**

### 6.3 试点启动与 kill 条件

```bash
# T-20261219-004 落地后，人工确认再跑（默认 paused）
python3 tools/game_team_loop.py --init --project godot-extraction-raid --category 2d-extraction-raid
python3 tools/game_team_loop.py tick --dry-run          # 看将 enqueue 的 S1 task
python3 tools/game_team_loop.py --resume                # 真正启动（用户/主 Agent 执行）
python3 tools/game_team_loop.py --status                # 随时查
```

**试点 kill 条件（任一命中就停整个 loop 复盘）**：
- 连续 2 版无显著改进（触发止损回合且用户选 stop 或 pivot 到别的项目）；
- 单版 QA/美术修复轮次耗尽（`abandoned`）或连续 3 个任务失败；
- 单周消耗 > 5 版预算仍无 positive；
- 看板连续 3 版只能给出「重构/优化」类无玩家语言变更；
- 预算/磁盘/模型余额（402）等基础设施不可用。

---

## 7. 风险与治理

| # | 风险 | 症状/证据 | 缓解（设计内） | 责任 |
| --- | --- | --- | --- | --- |
| R1 | **角色自审/互签** | engineer 改美术、artist 自评、designer 给自己的假设打体验分 | 一任务一角色；QA/美术/玩家复盘三角独立；红队抽查；RACI 每行唯一 A | tick 强制 `--agent`；QA/AD |
| R2 | **规格漂移** | 实现超出 S2 brief / 做多假设 / 改验收口径 | S2 `gate.json` 固定 `acceptance`/`kill_criteria`；后续 stage 只读；QA 逐条对照；prompt 注入 `state.hypothesis` | 策划 + QA |
| R3 | **风格不一致** | 每版视觉像换了个游戏 | AD 每版 brief + 复评；调色板/UI 主题归 `game-artist`；`game-art-director` 全权视觉方向；`S3a_art_brief` 必读上版 VERSION/主题 | 美术总监 |
| R4 | **成本失控 / 烧 token** | 长上下文+重试叠加（历史：16 天 11.12B tokens，98% 缓存读） | 单 in-flight、每小时 tick、日 12 任务/日 1 版/周 5 版、`context_paths ≤ 6`、attempt≤2、fix≤2、exec release 0 LLM、预算代理+周抽查、默认 paused | GTL + 用户 |
| R5 | **cron 被 SIGKILL** | cron turn 结束后 ~2 分钟被杀（历史实测） | tick 只读 state + 至多 1 次 enqueue 后秒退；长活全在 dispatcher detached runner；`--timeout-mins 2` | 设计保证 |
| R6 | **磁盘 / 归档 sync** | 仓库只余 ~13 GiB；全量 sync 需 ≥8 GiB 且约 47 min；版本媒体越攒越多 | 版本媒体放 `<proj>/docs/team/<ver>/shots/` 并设每版 ≤15 MB、GIF ≤8 MB；不复制旧媒体；sync 仍由每日 cron + 预检接管；磁盘 <3 GiB tick 暂停；不把 sync 纳入 tick | 用户/GTL |
| R7 | **掉队列 / 依赖卡死** | enqueue 后 pending 丢失、`depends_on` 永不满足、dispatcher daemon 挂 | tick 幂等补发；只在 done+git 发布后推进；`task_monitor` 已有检查（daemon/依赖/阻塞/pending）；异常通知人工 | GTL + task_monitor |
| R8 | **tick 自身异常 / 重复** | 两个 cron 重叠、state.json 写坏、崩溃在 enqueue 前后 | `flock` 非阻塞；tmp+replace 原子写 + `.bak`；先写 state 后 enqueue 幂等；`PAUSED` 哨兵文件；`--dry-run` | GTL |
| R9 | **刷分 / 自嗨 / 为改而改** | 改口径、换旧基线、把重构当体验改进、一版塞多变量 | rubric 冻结+改动留痕、append-only、永远对比上一版、perceivable_delta 必须挂媒体、单一主假设、红队抽查 7 项、用户裁定覆盖、streak 计 flat | 红队 + 用户 |
| R10 | **模拟≠真人** | 体验分只来自 LLM 画像模拟 | 明标【模拟推断】；缺证据封顶 6.0；v0.3 与 v1.0 前强制真人 playtest；用户本人裁定优先 | 市场调研 + 用户 |
| R11 | **止损不执行 / 无限 iterate** | streak 归零重来、用户总选 iterate | streak 只在 positive 归零；iterate 最多 1 次且必须换主假设；再触发只许 pivot/stop | tick 硬规则 + 用户 |
| R12 | **调度与用户任务争资源** | 3 worker 槽位被占、飞书消息排队 | team 只用 1 槽位；dispatcher MAX_WORKERS=3 不改；主 Agent 不等待 | 设计保证 |
| R13 | **性能/回归退化** | 新机制拖慢 P95 或破坏旧循环 | G6 硬门禁（P95 ≤33.33ms、avg ≥30、退化 ≤10%、旧 smoke 全过、autoplay/回归）；不合格回 S4 | QA |
| R14 | **IP/许可** | 抄竞品角色/UI/数值 | 只借抽象结构；原创程序化资产；参考帧只放 `/tmp`；`CREDITS.md` / `复刻来源与效果对照.md` 持续更新；S1 来源记录 | 全队 |
| R15 | **看板误导 / 用户看不懂** | 图表多、全是工程术语 | 看板每版只突出：一句话玩家语言 + before/after 图 + 分维 delta + 判定徽标 + 用户裁定；数据缺失显示占位；`file://` 可开、0 外部请求 | GTL finalize |
| R16 | **状态机回退死循环** | QA↔engineer 来回无限修 | fix_round ≤2 后 `blocked/abandoned` + 暂停等人工；attempt ≤2；超时只告警不重派 | tick 硬上限 |

---

## 8. 交给 T-20261219-004 的实现清单与验收

| # | 交付物 | 验收 |
| --- | --- | --- |
| 1 | `.claude/agents/game-market-researcher.md`（按 §1.2：frontmatter `name/description/tools`，职责/输入输出/不做什么/文件所有权/交接/Gate/自检） | 文件存在；与现有 6 个 agent 风格一致；不含项目硬绑定 |
| 2 | `tools/game_team_loop.py`（`--init` / `--status` / `tick [--dry-run]` / `--pause` / `--resume` / `--decide` / `--user-verdict` / `--abandon-version` / `--reset-budget` / `finalize --version` / `digest`） | `python3 -m py_compile` 通过；tick `--dry-run` 幂等、秒级返回；pause/resume/budget/attempt/streak 断言通过；in-flight 时重复 tick 不二次 enqueue |
| 3 | `docs/game-team/`：`README.md`、`state.json`（初始 **paused**）、`versions.json`（空/基线）、`VERSIONS.md`、`versions.html`（内嵌数据/占位/无外链）、`backlog.md`、`templates/`（S1–S8 gate+md 模板、VERSION 模板、taste-rejections 模板）、`versions/.gitkeep` | Playwright：0 console error、0 page error、0 外部请求；1440 与 390 无横向溢出；空数据占位可见；有数据（mock）时版本卡/趋势/裁定渲染 |
| 4 | 计划文件 `docs/task-plans/game-team.md`（如缺则建，含 `进行中/队列/已完成`） | dispatcher `update_plan` 能定位 `## T-...` 块并更新状态 |
| 5 | crons：新增 `7 * * * *` tick（`--timeout-mins 2 --silent`）；**不动** `911eeb15`、`07e5d0de` | `cc-connect cron list` 核对 3 条；`--exec` 路径正确；state 仍 paused |
| 6 | **最小演练**（不长期跑、不耗大量 token）：init → `tick --dry-run` → 断言生成 S1 task JSON（字段/commit_paths/agent/team/plan 块）→ 可 enqueue 1 个轻量验证任务或 mock task 验证状态流转/幂等/pause/resume/budget guard → 保持 `paused: true` 收尾 | 演练记录写入 result 与 `docs/game-team/README.md`；无残留 running team 任务 |
| 7 | 文档回填：`docs/task-plans/infra.md` T-20261219-004 done + 产出；与设计差异（如有）逐条记录 | 与设计文档一致或写明裁剪理由 |

**范围外（本轮不做）**：不改 `tools/task_dispatcher.py` / `tools/git_publisher.py` / `CLAUDE.md` / `docs/task-routing.md` 的核心行为（除非实现中发现必要且记录）；不启动长期循环；不改试点项目 `godot-extraction-raid` 代码。

### 8.1 落地记录与设计差异（T-20261219-004，2026-12-19）

已落地：`.claude/agents/game-market-researcher.md`；`tools/game_team_loop.py`（`--init/--status/--pause/--resume/--decide/--user-verdict/--abandon-version/--reset-budget/tick [--dry-run]/finalize/digest`）；`docs/game-team/`（`state.json` 初始 paused、`versions.json`、`versions.html` + `versions.template.html`、`VERSIONS.md`、`backlog.md`、`taste-rejections.md`、`templates/` 12 份、`tools/drill_game_team_loop.py`、`tools/verify_versions_html.js`）；`docs/task-plans/game-team.md`；cron `a98047d2`（`7 * * * *`，`--timeout-mins 2 --silent`，原 `911eeb15`/`07e5d0de` 未动）。演练 `106/106` checks、Playwright `pass: true`（详见 `docs/game-team/README.md`）。

与本文设计的差异（均已在 `docs/game-team/README.md` 记录）：

| # | 设计原文 | 落地做法 | 理由 |
| --- | --- | --- | --- |
| D1 | G9 不满足 → 记 `v0.x.y` patch/internal，不占主序号 | 仍按当前版本号记 `kind="internal"`（看板灰卡、计 streak），下一版仍递增 minor `v0.(x+1).0` | 任务/产物目录已按 `<ver>` 生成，改名 patch 会与既有 `docs/team/<ver>/` 冲突 |
| D2 | 用户 `不认可` → `effective_verdict = flat` | `--user-verdict negative` 记 `effective_verdict="negative"`（≠positive，同样计 streak） | 保留「不认可」语义，判定与 streak 计算等价 |
| D3 | `iterate` 后 streak 归零？未明 | `iterate` **不重置** streak（versions 重算 trailing 非正反馈）；`pivot` 用 `versions.json.stop_loss.streak_reset_index` 排除旧历史 | 保证「iterate 只 1 次、再非正反馈只许 pivot/stop」；pivot 才真正开新方向重算 |
| D4 | `commit_paths` 按设计表原样写 | tick 只写入「当前已存在路径」+ 版本产物目录（`<proj>/docs/team/<ver>/`） | 实测 `git add --ignore-errors` 遇不存在 pathspec 返回 128 且不暂存任何文件 → `no_changes` 假发布 |
| D5 | `--init` 默认 `paused: true`；cron 装而先停 | 同设计；cron `a98047d2` 已装，`state.json` 保持 `paused: true`，`cron exec` 手动触发实测 skip | 安全 |
| D6 | 日 ≤1 发布版本 | 在「开新版本（S1 且所有 stage pending）」时检查当日/当周版本预算；`kind=internal` 不计发布时间预算；跨天/跨周 tick 自动 rollover | 避免同一日连开多个版本；预算不累积 |
| D7 | 超时 `stalled` 告警 1 次；连续 3 个任务失败暂停 | 同设计；另：`gate` 缺失/字段不全按 fail → 重试（attempt≤2）→ 耗尽 `blocked+paused` | 与 §1.5/§2.3 一致 |
| D8 | S8 由 tick 推进下一版 | `finalize` 自身推进 `current_version`/重置 stages/写 `last_finalize`；tick 在 S8 done+git 已发布后只清 `inflight` 再按状态入队（下一版 S1 或 `S0_red_team`） | 与「等 git 发布后才推进」不冲突 |
| D9 | 看板数据内联进 `versions.html` | 模板 `versions.template.html` + `__GTL_DATA__` 占位，`finalize`/`init`/`--user-verdict`/`--decide pivot` 重生成；数据含 `versions.json` + `loop_state` 摘要 | 可重复生成、可审计 |
| D10 | 任务 JSON 的 `parent/root_task` | `parent = last_done_task_id`（上一个已 done+git 发布的任务）；`depends_on=[parent]`；`root_task = version_root_task`（本版 S1 任务 id） | 失败/重试任务不作为依赖；`context_block` 自动注入上一棒 result.md |
| D11 | S2 `S2_design.json.visual_delta` | 兼容顶层 `visual_delta` 或 `gate.visual_delta`；缺省按 `true` | 保守：宁可跑美术链 |

### 8.2 角色自迭代衔接（T-20261219-007，2026-12-19）

> 完整机制：[`agent-self-evolution.md`](agent-self-evolution.md) · 知识库：[`docs/agent-knowledge/`](../agent-knowledge/README.md) · 工具：`tools/agent_evolve.py`

- **每个角色有自己的知识库** `docs/agent-knowledge/<role>/{README,EXPERIENCE,SOURCES,CHANGELOG}.md`；7 个 `game-*.md` 新增 §11「自迭代与经验循环」：开工读自己的知识库 → 遇到新问题/阻塞 → 外部检索（无 web 工具的角色用 Bash 只读 curl 或写 `SOURCES.md` 待检索）→ 本任务内验证 → 写 ≤3 条经验（来源+证据+适用范围；无则 0 条）→ result 末尾加 `经验回流：...` 行（保留 `关键 skills / 工具：` 行）。
- **不阻塞主循环 / 不改状态机**：`tools/game_team_loop.py`、`state.json`、stage 任务契约均不变；S1–S7/S0 worker 因加载 `--agent <role>` 自动获得 §11 规则；evolve 是普通 `infra` 任务（`category=infra`、`plan_file=docs/task-plans/infra.md`、`agent=<role>`、无 `team` 字段 → GTL tick 不把它当 stage/in-flight）。
- **周期 evolve（默认手动、不装 cron）**：`python3 tools/agent_evolve.py --status` 看到期（≥7 天或 ≥2 个已发布版本晚于知识库最近更新）→ `--plan <role>`（dry-run 写 `/tmp`）→ 加 `--enqueue` 才经 `task_dispatcher` 入队（`--plan due --enqueue --limit 1` 限流 1 个）；建议在版本 `finalize` 之后触发。evolve 任务读本角色知识库 + 近期失败/反馈 + 版本 verdict → 外部检索 → 更新 `EXPERIENCE/SOURCES/CHANGELOG`，有证据时 ≤2–3 条规则改动写入自己的 agent 文件（frontmatter/name/tools/文件名不变、≤12 KB）。
- **共享边界**：角色经验只在各自库；通用技术 → `game-tech/`（G7）；跨项目事故/流程 → `docs/experience/` + playbook；别的角色库只读。

### 8.3 借鉴 OhMyGame（采纳 / 不采纳）（T-20261223-002，2026-12-23）

> 来源：[`docs/ohmygame-eval/README.md`](../ohmygame-eval/README.md)（`WhiteTowerAI/ohmygame`，Apache-2.0，2026-12-23 拆解与实测）· 经验：[`docs/experience/2026-12-23-ohmygame-adopt.md`](../experience/2026-12-23-ohmygame-adopt.md)
> **结论：借鉴想法，不替换 GTL，不登录 / 不付费 / 不 public 发布 / 不把 beta 工具并入关键链路；`state.json` 仍 paused。**

**采纳（已落地）**：

| 借鉴点 | 落地 | 用在哪 |
| --- | --- | --- |
| ① `omg play` 试玩协议（step DSL + 状态钩子 + `report.json` + `--players ≤4` + `--record`） | **试玩协议 v1** [`playtest-protocol.md`](playtest-protocol.md)：`press/hold/click/type/wait/expect/shot/snapshot`、Web `window.__GAME_PLAYTEST__` / Godot `PLAYTEST_STATE` 行、`playtest_report.json`（`steps/expects/stateSnapshots/screenshots/consoleErrors/pageErrors/failedRequests/players/durationMs/verdict`） | S5 QA 自动化证据（G6 必要非充分）；S7 只读引用 `stateSnapshots`（**不当真人试玩**） |
| ② 统一画布（节点互引） | [`PROJECT_CANVAS.template.md`](../game-team/templates/PROJECT_CANVAS.template.md)：一页串起 设计 / 图 / 视频 / 3D / 音频 / 代码 / 链接 / 版本（轻量 md，不引 React Flow） | 项目级索引；不替代 README 效果展示 / VERSION |
| ③ Agent Skills 同标准（`SKILL.md`） | 与 `.claude/skills/` 27 active 同格式，可互通/对照 | 抽市场同题 Skill 只借抽象结构 + Apache-2.0 记账；不下载来源不明 Skill |
| ④ catalog + risk + confirm 概念 | 动作分级 `risk = read / write / paid / public`；`paid`/`public` 先预览再确认 | 仅规范概念（文档/任务 JSON 标注）；不改 `task_dispatcher.py` 行为 |
| ⑤ 本机 Agent 零配置 + BYOK | 已有 CC worker + `game-asset-gen`（火山方舟 Seedream/Seedance）；同 key 可接外部工具 | 不默认订阅（Plus $20 / Pro $50 / Max $100 不采纳） |

**不采纳（明确不做）**：

- 用 OhMyGame 替代 GTL 的角色分工 / 独立评审 / 版本门禁 / 看板 / 反刷分 / 止损；
- 把自动试玩当「质变证明」或真人试玩（R8 未治；体验分 / 质变仍需 major gate 盲测 + `user_verdict`）；
- 擅自 public 发布（`omg share publish` 需账号且**强制公开**进 Community，无 unlisted）——任何公开动作需用户点头；
- 把 beta 工具（`omg` CLI / Tauri 壳 / 插件与技能市场）并入关键链路 / CI / GTL tick；不 `omg account login`、不注册、不付费、不装订阅。

---

## 9. 来源与事实核对

- 现有角色定义：`.claude/agents/game-{designer,art-director,artist,engineer,qa-lead,red-team}.md`
- 调度/发布/巡检/同步：`tools/task_dispatcher.py`（`MAX_WORKERS=3`、`dep_ready`、`exec`、`context_block`、`notify`、`update_plan`）、`tools/git_publisher.py`（本地 commit + `pending_sync`）、`tools/task_monitor.py`（阈值 30/120/180）、`tools/game_task_autosync.py`（cron 快退范式、`MIN_FREE_GB=8`）
- 既有 cron：`cc-connect cron list` → `911eeb15`（`*/15` 巡检）、`07e5d0de`（每日 09:17 autosync）（2026-12-19 查）
- 流程/门禁/证据：`docs/workflows/game-replication-playbook.md`（8 阶段、E0/E1/E2、P0–P2、≥7.0 外放、P95 ≤33.33ms）、`docs/task-routing.md`、`docs/workflows/agent-routing.md`
- 玩法创新方法/种子：`docs/design/gameplay-innovation-research.md`（五项评分、kill 条件、搜打撤 B1–B8）、`docs/design/gameplay-innovation-portfolio.md`（B2/B9 一页 brief、H1–H4、kill、8 条否决）、`docs/templates/gameplay-*.md`
- 试点基线事实：`godot-extraction-raid/README.md`、`docs/TECH.md`、`docs/迭代记录.md` §7.3、`docs/perf.json`、`docs/shots/`（21 张）、`docs/stealth_demo.mp4/.gif`、`docs/extraction_demo.mp4/.gif`
- 成本事实：`docs/cost-analysis/2026-12-deepseek-usage.md`（16 天 179 worker 会话 11.12B tokens、98% 缓存读、单任务 100–254M 常见）
- 环境事实：2026-12-19 本机 `df` 可用 ≈ 13 GiB（97% 已用）；home 现有 2 条 cron；`~/.cc-connect/tasks/pending` 有 10 个历史 pending 任务（GTL 实现时不要动它们）
- 本设计不含任何游戏代码/资产改动；未复制任何第三方素材/角色/UI/商标；评分/版本目标均标【提案/待验证】。

---

## 10. GTL v2.0「质变迭代模型」（已落地 · 2026-12-23 · T-20261223-003）

> 依据：[`docs/game-team/retro/2026-12-20-user-critique.md`](../game-team/retro/2026-12-20-user-critique.md) §6 条款草案（用户 2026-12-20 差评：「只是微调、没有质变」）。
> 落地：`tools/game_team_loop.py`（`config.tracks.enabled=true` 时启用 v2 语义；旧 state 缺省按 v1 兼容）；模板 `docs/game-team/templates/`；drill `docs/game-team/tools/drill_game_team_loop.py`（v2 用例）。
> 设计原则：**minor 照旧小步快跑；major 明文允许「大改」；只有用户/真人能说「positive」；红队前置；对标有锚。**
> 本节条款对 v2 track 生效；与旧条款冲突处以本节为准（旧条款已标 superseded）。相对草案的裁剪/差异见 §10.8。

### §10.1 双轨版本（major / minor）

- 每个版本声明 track：`minor`（打磨）| `major`（质变）。state：`track` / `version_kind` / `next_version_kind`。
- **minor**：只允许「在既有核心循环 / 核心动词 / 美术方向内」的改动（反馈、可读、数值、小约束）。
- **major**：必须改 ≥1 项 —— 核心动词 / 核心循环的一环 / 美术方向 / 世界（新场景或新叙事）。
- **硬节奏**：连续 2 个 minor 后 `major_due=true`，下一版必须是 major；minor 不得 3 连（`config.tracks.major_every_minors=2`）。
- **预算**：major 可跨 tick，最多 **2 个工作日**（自然日近似）/ **≤24 个 stage 任务**（`major_budget_days` / `major_budget_tasks`）；**不占「日 ≤1 版」额度**（不扣 `versions_released_today/week`）。
- **版本号**：minor = `vX.(y+1).0`；major = 主版本 +1（`v0.3.0 → v1.0.0`；`v1.0.0 → v2.0.0`）。major 起跑时即用主版本号（避免 `docs/team/<ver>/` 目录改名，见 §10.8 D-v2-1）。
- major 的 stage 集合 = 11 stage：`S1 → S2 → S2.5_red_team_challenge → S3a → S3b → S4 → S5 → S6 → S7 → S7.5_red_team_audit → S8`。

### §10.2 G10_major_gate（fail-closed，全满足才通过）

1. **盲测**：≥5 名受试者（≥2 名真人，可含用户）看「上一版 10s 录屏 → 本版 10s 录屏」，回答「这是同一个游戏 / 续作 / 另一个游戏」——
   ≥3/5 说「不一样 / 续作 / 另一个游戏」。记录 `blindtest {n, different, real_people}`（由 QA 执行，写进 `S5_qa.json`）。
2. **体验分**：Δ ≥ +2.0，或跨档（总分 ≥8.0，或任一核心维 ≥8.0）。Δ 相对**冻结基线**计算。
3. **对标缺口**：S1「top3 × 6 维差距表」里 ≥1 维 gap 收窄 ≥1.0（`gap_closed[{dim, prev_gap, new_gap}]`）。
4. **loop_delta 非空**：写明「上一版核心动词 → 本版核心动词」或「核心循环新增的一环」。
5. **媒体**：同机位 before / after + **10s 并排 GIF**（文件命中 `side_by_side` / `compare` / `parallel` / `vs` / `并排`），无字幕也能看出不同。
6. **反伪装（§10.4）**：S2 `boldness` ≥4（≤3 或无新系统 → G10 直接 fail）。
任一条不满足 → major **不能**标 positive：finalize 记 `kind=major_failed`、`major_gate.pass=false`、`candidate_verdict=flat|negative`；
或 S2.5/S7.5 gate 不过 → 打回 S2（`fix_round+1 ≤2`）。

### §10.3 评分：去模拟自评

- **baseline 冻结**：`baseline_experience` 必须在版本开始前已存在（`--set-baseline-experience`，用户确认）；**禁止 S7 同轮补算基线**；缺 → `verdict=unverified`（不计 positive，finalize 暂停等人工）。
- `simulated_personas` 只作证据 / 假设，**不产出 verdict**。
- **唯一能写 `effective_verdict=positive` 的是 `user_verdict`**（`--user-verdict <ver> positive`）；finalize 的自动判定改叫 `candidate_verdict`；
  没有 user_verdict → `pending_user`（不算 positive，也不算 negative）→ state `awaiting_user`；**48h 无回复 → 不进入下一版**。
- S2 评分新增 `boldness`（1–5）：「如果做成，玩家会不会说『完全不一样』」；**权重 ≥25%**（`experience_weights_v2.boldness=0.10` 之外由 S2 评分口径约束）、
  `feasibility` 权重压到 ≤10%；fast-track L1 / major 要求 `boldness ≥4`；`bold_bet` + `loop_delta` 必填。
- 六维体验分每维给三个数：上一版 / 本版 / **品类 top 基准**（S1 表）；没有 top 基准的维度 → `NOT ASSESSED`，不得分。
- S7 不再产出 verdict；S1 出 top3 × 6 维对标差距表（附 URL）；S3a 新增 `direction_delta`（是否沿用上部视觉语言 + 理由 / direction overhaul 提案）。

### §10.4 门禁与红队前置

- G6（QA）、G7（美术复评）原样保留。
- 新增 G10_major_gate（§10.2）。
- **红队前置**：major 的 S2 后插 `S2.5_red_team_challenge`（攻击 idea：是不是伪质变？给 kill 条件）；
  S7 后 / S8 前插 `S7.5_red_team_audit`（G10 独立裁判）；minor **每 3 个**（第 3/6/9… 个）的 stage_order 带 1 次 `S7.5_red_team_audit` 审计（不再只在 streak≥2 触发）。
- **反伪装**：S2 自称 major 但 `boldness ≤3` 或 scope 没有新系统 → G10 直接 fail。
- **streak**：minor 的 positive 不清零 streak（只记 `polished`）；streak 只在 **major positive** 时归零；minor negative/flat 与 major_failed → streak+1；
  streak ≥2 → 强制 major 或 pivot（`major_due=true`）。

### §10.5 分支

- `--decide rebuild --direction "..."`：保留项目，允许换核心循环 / 换美术方向；streak 不变；预算同 major（→ major 版本从 S1 起跑）。
- `--promote-major <idea_id> [--brief "..."] [--start-now] [--target-version vX.0.0]`（别名 `--major`）：
  把 S2 里 boldness 最高的 idea 直接提升为下个 major（跳过 minor 队列）；当前版本未开始（或 `--start-now`）时立即切为 major。
- `--decide pivot` / `stop` 原样。
- `--user-verdict vX.Y.0 negative` → `major_due=true` → 下一版强制 major。
- `--set-baseline-experience <total> [--baseline-dims "..."]`：用户确认冻结 baseline（只在首个版本开始前可写）。

### §10.6 角色分工改动

| 角色 | v1.0 现在 | v2.0 增加 |
| --- | --- | --- |
| `game-designer` | 20 ideas → 选最便宜可行的 | 必须含 1 个 `bold_bet`（不看 feasibility）+ `loop_delta` 字段 +「上一版核心动词→本版」；`boldness` 权重 ≥25%、feasibility ≤10%；`direction_delta` |
| `game-art-director` | P0–P2 修正清单 | S3a 必须回答「是否沿用上部视觉语言；若是，为什么」；每个 major 提交 1 个 direction overhaul 提案；新增 `direction_delta` |
| `game-market-researcher` | 6 维自评 | S1 出 top3 × 6 维「对标差距表」（附 URL）；S7 不再产出 verdict（每维给上一版/本版/top 基准三个数；无基准标 NOT ASSESSED） |
| `game-engineer` | 只加不改 | major 可改旧系统；回归口径从「旧 smoke 100%」改为「旧核心循环可玩路径 + 旧 P0 不回归」 |
| `game-qa-lead` | 无回归 | 增「10 秒盲测」执行与记录（`S5_qa.json.blindtest{n,different,real_people}`） |
| `game-red-team` | 只在止损 | 每个 major（S2.5 挑战 + S7.5 审计）+ 每 3 minor 盲抽审计必做 |

### §10.7 state / versions schema 增量（已落地）

```json
"config": {
  "tracks": {"enabled": true, "major_every_minors": 2, "major_min_delta": 2.0,
             "major_requires_blindtest": true, "baseline_frozen": true,
             "major_budget_days": 2, "major_budget_tasks": 24, "minor_audit_every": 3},
  "experience_weights_v2": {"fun": 0.18, "clarity": 0.12, "novelty": 0.22,
                            "depth": 0.16, "polish": 0.10, "replay": 0.12, "boldness": 0.10}
},
"versions": [{
  "track": "major|minor", "blindtest": {"n": 5, "different": 3, "real_people": 2},
  "gap_closed": [{"dim": "depth", "prev_gap": 2.4, "new_gap": 1.2}],
  "loop_delta": "…", "boldness": 4, "user_verdict": "positive|negative|null",
  "candidate_verdict": "…", "major_gate": {"pass": true, "checks": []}
}],
"state": {"track": "major|minor", "next_version_kind": "minor|major", "major_due": false,
          "minors_since_major": 0, "minor_release_count": 0, "rebuild_count": 0,
          "pending_major": null, "major_brief": null,
          "major_budget": {"days": 2, "max_tasks": 24, "tasks_used": 0, "started_at": null},
          "pending_user_verdict": null}
```

### §10.8 落地记录与相对草案的差异（T-20261223-003）

| # | 草案 | 落地做法 | 理由 |
| --- | --- | --- | --- |
| D-v2-1 | major = 主版本 +1，「由 G10 通过后 finalize 升级」 | major 在开始时即用主版本号（`--promote-major` / `--decide rebuild` 时 `bump_major`）；G10 未过记 `kind=major_failed`（不标 positive） | 任务/产物目录按 `<ver>` 生成；避免 finalize 改名与 `docs/team/<ver>/` 冲突（同 D1） |
| D-v2-2 | v2 语义覆盖全部版本 | `state.config.tracks.enabled=true` 才启用 v2；旧 state 缺省 v1 兼容（`--init --v2` / `--promote-major` / `--decide rebuild` 开启） | 旧 state（paused）与 114 条 v1 drill 全部无回归 |
| D-v2-3 | 48h 无 user_verdict 不进入下一版 | finalize 在 `candidate_verdict=positive` 时写 `effective_verdict=pending_user` + `state.status=awaiting_user` + `pending_user_verdict{since,deadline_hours:48}`；tick 不再开新版本；`--user-verdict` 解锁 | 用状态机硬停实现，未加真实计时器（48h 只是记录值，由人工/用户裁定推进） |
| D-v2-4 | 「major 可跨 2 个工作日」 | 以自然日近似工作日（`major_budget_days=2`，`used_days=(now.date - started_at.date)+1`）；`tasks_used` 按 enqueue 计，达到 24 或超天 → tick skip | 无节假日日历依赖；guard 可测 |
| D-v2-5 | baseline 冻结「上一版 S7 + 用户确认」 | 新增 `--set-baseline-experience` 命令（写 `versions.json` baseline 条目，仅首个版本开始前可写）；v2 finalize 只读冻结值，不再用 S7 `baseline_experience` 回填 | 明确「用户确认」的可执行入口；缺基线 → `unverified`（暂停等人工） |
| D-v2-6 | minor 每 3 个盲抽 1 个 red-team audit | 以 `minor_release_count` 计数：第 3、6、9… 个 minor 版本的 stage_order 自动带 `S7.5_red_team_audit`（确定性，非随机「盲抽」） | 确定性可测；且 2 minor 即强制 major 的节奏下仍覆盖长线 minor 累积 |
| D-v2-7 | G10 媒体「10s 并排 GIF」 | 以文件名含 `side_by_side` / `compare` / `parallel` / `vs` / `并排` 的 GIF 认定（`media.side_by_side`）；同时要求 before+after 截图 | 0 视频分析依赖、可复现、fail-closed |
| D-v2-8 | S2 boldness 权重 ≥25% / feasibility ≤10% | 写进 `S2_design` 模板与 prompt 约束；`experience_weights_v2` 记录 7 维权重（含 boldness .10，sum=1.0，rubric v2）；自动化只校验 `boldness ≥4`（G10 反伪装） | 评分是策划自评文本产物；机器只校硬门槛，权重口径写入模板/rubric |
| D-v2-9 | `--promote-major <idea_id>` 提升下个 major | 支持两种模式：版本未开始 → 直接切当前版本为 major（立即 `bump_major`）；进行中 → 写 `pending_major`，finalize 后生效；`--start-now` 强制立即切；别名 `--major` | 兼容 T-20261223-004 从 paused/S4 中途直接起 major 的用法 |
| D-v2-10 | G9 不满足 → patch 编号 | 同 v1（v2 也记 `internal`，不另起 patch 号） | 同 D1 |
| D-v2-11 | 回归口径「旧核心循环可玩路径 + 旧 P0 不回归」 | 写入 S4 prompt/模板说明（G6 的机器门禁不变） | 自动校验仍由 QA gate json 承载 |
