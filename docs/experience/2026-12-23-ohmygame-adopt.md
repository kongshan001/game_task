# 2026-12-23 · 吸收 OhMyGame 的可借鉴点到 GTL + 角色知识库（T-20261223-002）

> 背景：用户看了 OhMyGame 拆解（T-20261223-001，「开源 AI 游戏工作室」`WhiteTowerAI/ohmygame`，Apache-2.0）后说「吸收下优点」。原则：**借鉴想法，不替换 GTL；不登录 / 不注册 / 不付费 / 不 public 发布；不改 paused 的 `state.json`；不把 beta 工具并入关键链路。**

## 吸收了什么（已落地）

1. **试玩协议 v1** → [`docs/workflows/playtest-protocol.md`](../workflows/playtest-protocol.md)：借鉴 `omg play` 的 step DSL + 状态钩子 + `report.json` + `--players ≤4` + `--record`，定义成 Web Playwright + Godot autoplay 共用的最小集：
   - 步骤 DSL：`[<player>:] wait / press / hold / click / type / expect / snapshot / shot`（`expect state <path> <op> <value>` 为状态断言）；
   - 状态钩子：Web `window.__GAME_PLAYTEST__`（只读 getter，已有 `window.__papercraft.getState()` 用 adapter 包一层）；Godot `PLAYTEST_STATE {...}` 单行 JSON（从 `main.demo_get_mode()` 等取值）；
   - `playtest_report.json`：`steps[]` / `expects[]` / `stateSnapshots[]` / `screenshots[]` / `consoleErrors[]` / `pageErrors[]` / `failedRequests[]` / `players[]` / `durationMs` / `verdict` / `failedStep` / `limitations`；
   - 边界：**自动试玩只证明能跑/状态对/无报错/可复现，不证明好玩/质变、不等于真人试玩**；与 S5（G6）的关系：必要非充分的自动化证据，不改门禁。
2. **3 个模板** → `docs/game-team/templates/`：`PLAYTEST_STEPS.template.md`、`PLAYTEST_REPORT.template.json`（可 `json.load`）、`PROJECT_CANVAS.template.md`（「统一画布」= 一页串起 设计/图/视频/3D/音频/代码/链接/版本，仿 OhMyGame canvas 索引思想，轻量 md 不引 React Flow）；`templates/README.md` 加 3 行。
3. **GTL 文档引用** → `docs/workflows/game-team-loop.md`（小改）：§2.1 S5_qa / S7_player_review 行、§4.2 客观指标表引用协议与模板；新增 **§8.3 借鉴 OhMyGame（采纳 / 不采纳）**（采纳：playtest 协议、统一画布、Skills 同标准、catalog+risk+confirm 概念、BYOK/本机 Agent；不采纳：替代 GTL、自动试玩当质变证明、擅自 public 发布、beta 工具并入关键链路）。
4. **角色知识库**（7 角色 × 3 文件 = 21 文件）：每个 `SOURCES.md` 加 OhMyGame 来源行（URL + 2026-12-23 + Apache-2.0）；`EXPERIENCE.md` 各加 1 条 `E-20261223-001`（qa-lead→playtest 报告/state 断言/failedRequests；engineer→state hook/`PLAYTEST_STATE`；designer→可执行验收+画布；art-director/artist→画布资产登记/BYOK provider；market-researcher→真人反馈渠道与 `user_verdict` 边界；red-team→自动试玩≠质变证明）；`CHANGELOG.md` 各记一节。未改 `.claude/agents/*.md`（frontmatter/name/tools 不变）。

## 没吸收 / 不采纳

- 不用 OhMyGame 替代 GTL 的 7 角色 / 独立评审 / 版本门禁 / 看板 / 反刷分 / 止损；
- 不把自动试玩当「质变证明」或真人试玩（retro R8 未治；仍靠 G10 盲测 + `user_verdict`）；
- 不擅自 public 发布（`omg share publish` 需账号且**强制公开**进 Community，无 unlisted；任何发布需用户点头）；
- 不登录 / 不注册 / 不订阅（$20/$50/$100）/ 不把 `omg` CLI、Tauri 壳、插件/技能市场并入 CI / GTL tick；
- 不下载 OhMyGame 技能市场里与我们有同名/同类的来源不明 Skill；无新增依赖。

## 验证

- `json.load` `PLAYTEST_REPORT.template.json` → OK（19 个顶层键：`schema/protocol/project/version/target/startedAt/durationMs/players/steps/expects/stateSnapshots/screenshots/consoleErrors/pageErrors/failedRequests/video/verdict/failedStep/limitations`）。
- 相对链接：28 个新/改文档（代码块外）共 36 条本地链接，**0 缺失**（代码块内 1 处既有 VERSION 模板示例不计）。
- `python3 tools/agent_evolve.py --lint` → `7 roles / 0 issues / 0 broken links`；经验条数 11/8/13/11/12/9/9 → **12/9/14/12/13/10/10**（各 +1）。
- `docs/game-team/state.json` md5 `1401bd5b227cf7f46e2476b24eb44430` 任务前后一致；`paused=true, status=paused`（未动）。
- 未运行任何游戏/试玩脚本（协议示例为模板示范）；未登录/未发布/未付费。

## 可复用结论

1. **借协议不借工具**：OhMyGame 的 `omg play` 真正值钱的是「步骤 DSL + 状态钩子 + 结构化报告」三件套，可以 0 依赖地写进我们自己的 Web/Godot 试玩证据链；执行器用现有的（`web-game-playtest` / `verify.cjs` / `autoplay_extraction.gd`）做适配层即可。
2. **自动化证据要防升格**：`verdict=pass` 只到「能跑/状态对/0 报错」——写进协议、模板、GTL §8.3 和 3 个角色的经验里，防止再出现「模拟自评 / 自动试玩 = 质变」的误报。
3. **索引而非文件堆**：「统一画布」用一页 md 表把设计/资产/代码/版本互引，不需要引入 React Flow / 新工具；先给模板，下个项目试点时填。
