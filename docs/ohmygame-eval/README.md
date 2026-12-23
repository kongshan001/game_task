# 开源 AI 游戏工作室 OhMyGame（WhiteTowerAI/ohmygame）拆解与评估

> **一句话结论**：OhMyGame 是 **Apache-2.0、TypeScript+个别 Rust 的单机「AI 游戏工作台」**——本机一个引擎 + 桌面/web/CLI(`omg`)/MCP 四个平等前端，把「和编程 Agent 对话 → 写设计文档/代码/美术 → 实时预览 → `omg play` 无头试玩 → 发布成公开链接（含联机/登录/存档/排行榜）」做成一条龙。**微头条的 8 条说法基本属实（2 条需加限定）**；**Intel Mac / Linux 已不是 roadmap——`0.0.0-beta.6`（2026-12-17）起官方支持，我们已在本机 Intel Mac（x86_64, macOS 12.7.6）实测跑通官方 x64 构建、引擎、Web UI、插件/技能市场与无头自动试玩**（下载 55 MB，sha256 与 GitHub release 一致）。**但它解决不了 GTL 的「质变」问题**：它的循环是「能跑、没报错」（构建-校验），没有角色分工、独立评审、体验分、版本门禁、盲测或用户裁定——它是**更快产「能跑小游戏」的生产工具**，不是**质变机制**。**建议：借鉴（不替换）**——最值得借的是 `omg play` 的试玩协议（step DSL + `__OHMYGAME_PLAYTEST__` 状态钩子 + `report.json`）、Agent Skills 生态（与我们 `awesome-gamedev-agent-skills` 同一标准）、「发布链接 + 真人反馈」这一补 GTL 短板的渠道；`0.0.0-beta.*` 仍在高频重写，不建议押注。
>
> **来源**：今日头条微头条 [玩趣乐园 · 1885352945264843](https://m.toutiao.com/w/1885352945264843/)（2026-12-23 抓取，页面显示「4小时前」）；GitHub [`WhiteTowerAI/ohmygame`](https://github.com/WhiteTowerAI/ohmygame)（GitHub API + raw + `main` 分支）；官网 <https://ohmygame.ai/> 与 [docs](https://ohmygame.ai/docs/)；官方 release `v0.0.0-beta.6.3`（2026-12-22T17:18:10Z）x64 构建。**访问/抓取日期：2026-12-23（CST）**。源码浅稀疏克隆于 `/tmp/omg_src`（只读、未入库）；测试安装于 `/tmp/ohmygame_test`（`OMG_HOME` 隔离、未入库）。
> **取证方式**：GitHub API（repo 元数据、languages、releases、contributors、recursive tree 1004 项）；raw 读 README / docs/engine.md / docs/skills.md / docs/plugins.md / docs/decisions.md / sdk/*.md / 关键源码（`preview/play.ts`、`share/cloud.ts`、`core/telemetry.ts`、`core/config.ts`、`server/src` 路由、locale 文案）；官网 docs（intro / install / first-run / models / cli / external-agents）；**实测**：下载官方 macOS x64 构建（55 MB）→ 本机 `omg` CLI → 引擎 → Playwright 打开 Web UI → 新建模板项目 → `omg play` 无头试玩，截 9 张图 + 录 GIF。
> **标注约定**：【事实】= 仓库文本 / API / 本机命令输出可直接复核；【文档】= 官方文档/README 写法（未被我们独立复现）；【推断】= 本文分析；【宣传】= 与代码/构建事实有出入或营销口径。
> **边界**：未注册/未付费/未登录；未连 Agent 跑 chat（避免消耗用户额度）；未跑桌面 Tauri 窗口（同包内 CLI+Web UI 已跑）；未买订阅、未实测付费媒体生成；不整段复制项目代码（短引用注明 Apache-2.0）。
> **交互版**：[index.html](index.html)（单文件、无外部 CDN；可筛微头条说法核实、点架构模块、勾可借鉴清单、看实测时间线）。

---

## 效果展示

![本机 Intel Mac 实测：官方 x64 构建的引擎 + Web UI（新建项目首页）](shots/rel-04-main-home.png)

![插件「发现」页（实测拉到 37 个插件：引擎与平台 10 / Agent 4 / AI 模型 12 / 创作工具 6 / 测试与发布 5）](shots/rel-05-plugins.png)

![技能「发现」页（实测拉到中文技能市场：游戏工作室 3 / 网页游戏工作室 10 / 打击感与手感系统 …）](shots/rel-06-skills.png)

![实测 GIF：onboarding → 首页 → 插件 → 技能 → 项目工作区 → 画布 → `omg play` 试玩截图](shots/demo.gif)

> 更多实测截图：[rel-01-home.png](shots/rel-01-home.png)（首次引导 1/3 外观）、[rel-02-onboarding-agent.png](shots/rel-02-onboarding-agent.png)（连接 AI：Claude Code / Codex / OpenCode 已就绪）、[rel-03-after-onboarding.png](shots/rel-03-after-onboarding.png)（素材生成）、[rel-08-project-workspace.png](shots/rel-08-project-workspace.png)（项目工作区：左聊天 + 右游戏/画布 tab + 发布按钮）、[rel-09-canvas-tab.png](shots/rel-09-canvas-tab.png)（画布 tab）、[rel-07-playtest-shot2.jpg](shots/rel-07-playtest-shot2.jpg)（`omg play` 产出的截图）。
> 交互版自检：[verification.json](shots/verification.json)（console 0 error / 0 warning、0 外部请求、1440 与 390 均无横向溢出；交互截图 [html-01-hero-1440.png](shots/html-01-hero-1440.png) · [html-02-claims-1440.png](shots/html-02-claims-1440.png) · [html-03-arch-1440.png](shots/html-03-arch-1440.png) · [html-04-us-1440.png](shots/html-04-us-1440.png) · [html-05-mobile-390.png](shots/html-05-mobile-390.png)）。

---

## 0. 结论先行（TL;DR）

1. **它是什么【事实】**：一个**本机引擎**（TypeScript，`packages/engine/src` 约 150 文件 3.84 MB）+ 四个平等前端：**Tauri v2 桌面壳**（`apps/desktop`，Rust，2026-12-17 的 beta.6 取代了旧 Electron 版）、**Web UI**（React + React Flow，`apps/web` 223 文件）、**Rust CLI `omg`**（`crates/omg`，别名 `ohmygame`，1.6 ms 冷启动）、**MCP 服务**（`omg mcp`，stdio）；再加**同 Wi-Fi 手机**。协议是本机 `127.0.0.1` 上的纯 HTTP+JSON（`/v1/catalog`、`/v1/call/<entry>`、`/v1/jobs`、`/v1/events` SSE），每次调用都是 job。**不是 Electron，不是纯 Web。**
2. **微头条 8 条说法核实**：**属实 5 条**（开源 AI 游戏工作室；6,600+★ 今日实测 6,752★；策划/代码/图片/视频/3D/音效同一工作台；实时预览；接入自己的 Agent）；**属实但需限定 3 条**（「自动试玩」= Agent 调 `omg play` 无头浏览器按步骤操作并回传截图/报错/状态，不是自主判「好不好玩」；「发布链接」需登录且强制公开进 Community；「联机/登录/存档/排行榜自带」= 仅 Web 游戏、走官方 `games.ohmygame.ai` 服务与 `@ohmygame/game-sdk`，自定义联机规则在浏览器跑、非服务端权威）。**宣传与代码有出入 1 条**：README 写「不作任何使用数据/崩溃报告」→ 但 `telemetry.enabled` 默认 **on**，release 构建内置 PostHog key 与 Sentry DSN，可关（`telemetry.enabled=off` / `OMG_NO_TELEMETRY=1` / `DO_NOT_TRACK=1`）。
3. **平台限制已过时【事实】**：任务线索里的「Intel Mac / Linux 在 roadmap」是 beta.6 之前的信息。现官方文档与 release 资产：**macOS Apple silicon + Intel（x64 .dmg/.app.tar.gz）、Windows x64、Linux x64/arm64（`install.sh` + 浏览器 `omg open`，无桌面壳）**。我们已在**本机 Intel Mac（x86_64，macOS 12.7.6，Node 22.19.0，无 Bun）**用官方 `OhMyGame-0.0.0-beta.6.3-x64.app.tar.gz`（官方镜像 55,328,039 B，sha256 `a1b37443…e975e` 与 GitHub release 一致）跑通：`omg --version`、`omg doctor` 全绿、引擎 0.79 s 起来、Web UI 完整加载、插件 37 / 技能市场加载、`omg new` 模板、`omg play` 无头试玩（2 张截图 + `state {"score":0,"player":{"x":648,"y":308}}`）。
4. **架构一句话【事实】**：**engine-first**——引擎是产品；「聊天/Agent」「统一画布」「生成」「预览+试玩」「分享/发布」「插件」「Skills」「账号/网关」「MCP」「浏览器」「搜索」都是引擎模块（catalog 条目），前端只做展示。**Agent**：原生驱动 Pi（内置，50 个 provider 可选）/ Claude Code / Codex + 通用 ACP（Antigravity、OpenCode、CodeBuddy Code、Command Code）；**一个 chat 一个子进程，引擎只中继**；chat 存 `<项目>/.ohmygame/chats/`，每轮可 undo/redo。**画布**：React Flow，数据在 `.ohmygame/canvas/`，节点可直接引用项目 Markdown 设计文档与媒体资产（`.ohmygame/media/` 不随分享上传）。**发布**：`omg share publish`（public 动作，要登录 + `--yes`）→ `https://ohmygame.ai/g/<slug>`，**强制公开进 Community**（设计上不做 unlisted 链接），100 MB 上限，上传副本内把 `manifest.json` 改写指向 `cloud.ohmygame.ai` 与 `games.ohmygame.ai`。
5. **收费【事实】**：**BYOK 免费**（自带 Agent 或 API key，桌面版开源免费）；可选订阅 **Plus $20/月（4 模型）/ Pro $50/月（7）/ Max $100/月（7）**（`omg account plans` 实测输出；走引擎 loopback `/gateway/v1/*` → 云端 relay，Agent 看不到 relay key）。**发布只需要账号**（`omg account login`，Supabase 登录），文档未提发布收费。
6. **对我们（结合 GTL 用户差评复盘）**：**能直接用（平台 OK，但它是聊天式单 Agent 工作台，网页游戏优先；Godot 走插件 + web export）**；**最值得借鉴**：① `omg play` 的试玩协议（step DSL、状态钩子、`report.json`、`--players N`、`--record`）；② Agent Skills 标准与治理（description token 预算、`on-demand` 零 token、Skill Studio + clean-room Sandbox Lab、市场签名）；③ 把「发布链接 + 联机/存档/排行榜」当成**真人反馈渠道**，补 GTL 的 R8 短板（5 个【模拟】玩家自评、`user_verdict: null`）；④ 统一画布 + CLI-first catalog/risk/confirm；**不能解决「质变」**——它没有任何「质变门」（无对标差距、无盲测、无用户裁定、无版本假设、无独立角色）；**建议：借鉴不替换，先做 2 个低成本试点（发布 1 个 web 原型拿真人反馈；用 OhMyGame 跑 1 次「同题」快速原型对照 GTL）**。
7. **风险**：`0.0.0-beta.6.3` 极早期且高频焕新（beta.6 刚整体重写）；主开发者一人（2,871 commits / 共 5 位贡献者）；**telemetry 默认开启**；发布强制公开；自定义联机规则在客户端跑（非服务端权威）；云账号/云服务是单点；名字/logo 不在 Apache-2.0 内。

---

## 1. 项目速览（核实数据，2026-12-23 CST）

### 1.1 GitHub 元数据（GitHub API，2026-12-23 20:0x CST 快照）

| 项 | 值 | 来源 |
| --- | --- | --- |
| 仓库 | `WhiteTowerAI/ohmygame` · <https://github.com/WhiteTowerAI/ohmygame> · 官网 <https://ohmygame.ai/> | GitHub API |
| 创建 / 最后推送 | `created_at` **2026-08-11T02:24:24Z** · `pushed_at` 2026-12-23T11:17:10Z · `main` 最新 commit `de82439`（12-22 16:18 UTC，release merge #2015） | API / API commits |
| Stars / Forks / Watchers / Open issues | **6,752★** · 785 forks · 28 watchers · 45 open（含 PR） | API `/repos` |
| 许可 | **Apache-2.0**；README 注明 **OhMyGame 名称与 logo 不在许可内** | API license / README |
| 语言构成 | TypeScript 9.33 MB（~90%）、JavaScript 0.68 MB、CSS 0.50 MB、Rust 0.43 MB、HTML 0.05 MB、PowerShell/Shell/NSIS、Python 4 KB、GDScript 392 B | API `/languages` |
| 仓库体量 | API `size` 169,049 KB（~169 MB）；git tree **1,004 项 / 834 blob / 源码文本 16.3 MB**（`packages/engine` 153 文件 3.84 MB；`apps/web` 223 文件 3.53 MB；`docs` 19 文件 2.60 MB；`test` 43；`plugins` 29 目录 154 文件 0.92 MB；`apps/desktop` 46 文件 0.66 MB；`sdk/*`；`crates/omg` 14 文件 0.16 MB） | API recursive tree 统计 |
| 最新 release | **`v0.0.0-beta.6.3`**（2026-12-22T17:18:10Z）· 23 个资产 · ≥30 个 release（分页第一页 30 条，最早可见 `0.0.0-beta.4.6` 2026-10-12） | API `/releases` |
| 贡献者 | dogxii 2,871 · dihuangdh 987 · xinyang6879 480 · ShiYioo 105 · 82228 55（前 5） | API `/contributors` |
| 维护方式 | `decisions.md`：「Ongoing maintenance delegated to Claude (2026-12-03)」——日常技术决策/长期维护交给 Claude，重大架构由 maintainer 审 | `docs/decisions.md` |
| 导航文档 | `README.md`（英/中/日/韩）、`docs/engine.md`（运行/打包/协议）、`docs/decisions.md`（123 KB 决策记录）、`docs/plugins.md`（71 KB）、`docs/skills.md`、`docs/compatibility.md`、`docs/foundation.md`；`sdk/multiplayer.md`（54 KB）、`sdk/cloud-saves.md`、`sdk/game-sign-in.md`；官网 `ohmygame.ai/docs/` | 仓库 / 官网 |

### 1.2 微头条说法核实表（逐条）

来源：微头条正文（抓取自 `m.toutiao.com/w/1885352945264843/`，作者「玩趣乐园」，页面显示「4小时前」；正文含 8 个话题标签）。

| # | 微头条说法 | 判定 | 核实依据 |
| --- | --- | --- | --- |
| 1 | 「开源 AI 游戏工作室 OhMyGame」 | **属实** | GitHub `WhiteTowerAI/ohmygame`，Apache-2.0；官网 `ohmygame.ai`；README「open-source studio for making games with AI」 |
| 2 | 「这周刚冲破 6600+ 星」 | **基本属实** | 今日（12-23）API：**6,752★**（≥6,600）；官网头部缓存显示 6.5K/6.8K。无法逐日验证「本周破 6600」的时间点（GitHub stargazers 分页 API 返回 404） |
| 3 | 「把游戏策划、代码、图片、视频、3D 模型、音效整合到同一个工作台」 | **属实** | 设计文档 = 项目 Markdown（`ohmygame.json.design`）；代码 = chat + code 面板；媒体生成 provider：图（OpenAI/Gemini/Codex CLI/OpenRouter/fal/Seedream）、视频（Seedance/OpenRouter/fal/MiniMax）、3D（Meshy/Tripo/Hyper3D Rodin/fal）、音频（ElevenLabs/Fish Audio/fal/Doubao Speech/Seed Audio）——官网 models 文档 + `omg provider list` 实测 49 个 provider |
| 4 | 「实时预览」 | **属实** | 项目工作区右栏「游戏」tab 是 iframe 实时预览（实测：新建 canvas 模板后直接渲染出游戏画面）；`omg preview` 打印地址 |
| 5 | 「自动试玩」 | **属实·需限定** | `omg play`：无头 Chromium 按 step DSL 操作（press/hold/click/type/expect/shot），回传截图 + console/page error + failed requests + 游戏状态（`window.__OHMYGAME_PLAYTEST__`）；`--players N`（≤4 个独立浏览器）、`--record`（WebM+音频）。UI 的 **「AI 试玩」按钮** = 给当前 chat Agent 发提示让它跑 `omg play` 并汇报——**不是自主判「好不好玩」** |
| 6 | 「支持接入自己的 Agent 工具」 | **属实** | 原生驱动：Pi（内置）、Claude Code、Codex；ACP 插件：Antigravity CLI、OpenCode、CodeBuddy Code、Command Code；本机实测 onboarding 直接识别到 **Claude Code / Codex / OpenCode「已就绪」**。反向也通：`omg setup`（给 Claude Code/Codex 装 Skill）/ `omg mcp`（任意 MCP 客户端） |
| 7 | 「做好的网页游戏可以发布成链接，让朋友直接试玩」 | **属实·需限定** | `omg share publish` → `https://ohmygame.ai/g/<slug>`（每游戏独立源 `https://g-<gameId>.<play domain>/`）；**需登录**（`omg account login`）；**强制公开**进 Community（decisions 2026-12-09：不做 unlisted 链接，防免费托管）；分享上限 **100 MB** |
| 8 | 「连联机、登录、存档和排行榜都是自带的」 | **属实·需限定** | `@ohmygame/game-sdk`（npm）：`multiplayer`（Colyseus 房间、房间码、重连、`--players` 本地联测）、`game.auth.signIn()`（OhMyGame 账号 → 每游戏 ES256 game token）、`game.storage`（云存档；先 localStorage 后云）、`game.leaderboard`（排行榜）；生产服务 `games.ohmygame.ai`，存档/榜单用 Postgres；**仅 Web 游戏**；**自定义联机规则在玩家浏览器跑（host / lockstep），非服务端权威**；内置规则（gomoku/stones/arena/roam）才在服务端跑 |

**附带核实（任务线索里的已知信息）**

| 线索 | 核实（2026-12-23） |
| --- | --- |
| 「桌面端 macOS (Apple silicon) + Windows x64；Intel Mac / Linux 在 roadmap」 | **已过时**。beta.6（2026-12-17）重写后官方支持 **macOS Apple silicon + Intel、Windows x64、Linux x64/arm64**（Linux 无桌面壳：`install.sh` + `omg open` 用浏览器；CHANGELOG beta.6 原文「macOS on Apple silicon and Intel」）。release 里有 `OhMyGame-…-x64.dmg/.app.tar.gz`、`omg-linux-x64/arm64.tar.gz`、`omg-darwin-x64.version` |
| 「源码构建要 Bun 1.4.5+ 与 Node 22.19+」 | README/官网写 **Bun 1.4.5+、Node.js 22.18+、Rust**（`package.json` `engines.node >=22.18.0`）。本机 Node 22.19.0 ✓、rustc/cargo 1.98.0（`~/.cargo/bin`，不在 PATH）、**无 Bun** |
| 「支持 40+ 模型供应商」 | 官方 docs「more than 40 providers」；实测 `omg provider list` = **49 个可配 key 的 provider** + 1 行 OhMyGame 官方模型（需登录） |
| 「插件/skills 含 Godot/Unity/Unreal/Blender/微信小游戏/抖音小游戏等」 | 属实。仓库 `plugins/` 29 个目录：godot、unity、unreal、blender、aseprite、tiled、cocos-creator、taptap-maker、wechat-minigame、douyin-minigame、bilibili-minigame、bilibili-toy、xiaohongshu、pixel-sprites、sketchfab + Agent 插件（antigravity-cli/opencode/codebuddy-code/command-code）+ 媒体 provider 12 个；实测「发现」页拉到 **37 个插件**（含第三方 Dora SSR、Cua Driver、iuiu、TapTap Play 等） |
| 「README 说 OhMyGame sends no usage data or crash reports」 | **与构建事实有出入【宣传】**：`core/config.ts` 的 `telemetry.enabled` 默认值描述为「**on (the default)**: send anonymous usage data and redacted crash reports when this build is configured for them」；实测 release 构建的默认配置里有 `telemetry.posthogKey` 与 `telemetry.sentryDsn`；UI 有开关「Send usage data and crash reports」；可用 `OMG_NO_TELEMETRY=1` / `DO_NOT_TRACK=1` 关。发送内容不含 prompt/文件/密钥，登录时按账号 id 关联 |

---

## 2. 功能与架构拆解

### 2.1 总览：一个本机引擎 + 五个平等前端（engine-first）

```text
┌──────────────── 公开命令目录（catalog：每个 entry 有 命令 / 参数 schema / risk 级别）────────────────┐
│  Desktop（Tauri v2, Rust, apps/desktop）  Web UI（React+React Flow, apps/web）  CLI omg（Rust, crates/omg）│
│  MCP 服务（omg mcp, stdio）               手机（同 Wi-Fi 配对）                                             │
└──────────────────────────────────────────────┬──────────────────────────────────────────────────────────┘
                                               ▼  127.0.0.1 HTTP+JSON（bearer token 在 <home>/run/endpoint.json）
                                   ┌────────────────────────────┐
                                   │  Engine（TS, Node, ~/.ohmygame）│  /v1/catalog · /v1/call/<entry> · /v1/jobs · /v1/events(SSE) · /v1/files
                                   └───┬───────┬───────┬───────┬───┘
      ┌────────────────────────────────┘       │       │       └─────────────────────────────────┐
      ▼                                        ▼       ▼                                                 ▼
  chat/（Claude Code / Codex / Pi / ACP）   canvas/  generate/ + providers/     preview/（play · record · bridge · browser）
  project/（普通文件夹）                     skills/  plugins/                   share/ → cloud.ohmygame.ai · games.ohmygame.ai
  account/ · gateway/（订阅 relay） · mcp/ · browser/ · search/ · image/ · github/ · update/ · lan/ · core/
```

- **协议【事实】**：`GET /v1/health`（免 token）、`GET /v1/catalog`（所有 entry：命令/风险/输入 schema）、`POST /v1/call/<entry>?wait=<ms>&yes=1`、`GET /v1/jobs/<id>`、`POST /v1/jobs/<id>/cancel`、`GET /v1/events?since=<id>`（SSE）、`GET /v1/files`、`POST /v1/login`、`POST /v1/pair`、`/gateway/v1/…`。**每次调用都是 job**；`omg` 等 45 s 还没完就退出码 5 并打印 job id（`omg job wait`）。退出码 0–7 固定（0 成功 / 3 引擎不可用 / 4 需登录 / 5 还在跑 / 6 结果未知 / 7 需要 `--yes`）。
- **风险分级 + 确认【事实】**：entry 有 risk（read / write / paid / public）；`--yes` 在聊天里不等于绕过确认——`paid`、`public`、带 preview 的写操作仍走 chat 里的 confirm（SSE 事件 `confirm` → `chat_answer`，最先回答的生效）；「always allow」按 chat + 精确 payload 记。
- **前端平等**：引擎「不知道自己是桌面还是浏览器」；`decisions.md` ：「engine is the product; CLI, web UI, desktop shell, and MCP are equal frontends of one command catalog」；`apps/desktop` 是 Tauri v2（`tauri.conf.json` + `src/main.rs` 140 KB），**取代旧 Electron 版**（旧版到 `beta.5.14`，2026-12-04；数据由旧版最后版本迁移）。实测 Web UI 与桌面版同源（`omg open` 给的 127.0.0.1 地址）。

### 2.2 「统一画布」是什么【事实】

- 一个项目 = **一个普通文件夹**：`ohmygame.json`、`docs/`（设计文档 = Markdown，`ohmygame.json.design` 指向主设计文档）、`.ohmygame/canvas/`（画板/节点/引用）、`.ohmygame/media/`（生成的原始媒体，**不随分享上传**）、`.ohmygame/chats/`（聊天记录，不入 git/分享）、`.ohmygame/playtest/`（试玩记录）。
- 画布 = **React Flow 白板**（`decisions.md`「Web canvas uses React Flow」）；节点可以是文档（指向项目 Markdown）、图片/视频/3D/音频、生成记录；**节点互相引用**（「一张角色草图 → 更多美术 / 视频 / 带骨骼 3D」），下游**不标「过期」**，`Run from here` 按需级联，设置面板从模型 JSON Schema 渲染。
- CLI：`omg canvas read|boards|edit|gen`、`omg canvas import`、`omg project design <path>`；`omg gen image/audio/video/3d` 结果默认落到画板（`--save-as` 拷到游戏用的路径）。实测工作区右栏有「游戏 / 画布」两个 tab；新项目 canvas tab 是空画板（未命名画板）。
- **实测**：`omg new games/demo-canvas --template canvas` 生成 `index.html + game.js + ohmygame.json + .gitignore`，游戏 tab 即时渲染出画面；画布生成动作未实测（需 provider key）。

### 2.3 Agent 工作流（它如何 orchestrate：设计 → 美术 → 代码 → 试玩 → 发布）【事实 + 推断】

- **不是多角色流水线**。OhMyGame 是 **一个 chat（可切 Agent/模型）**：用户说一句 → Agent 写设计文档（Markdown）、写代码、跑实时预览、**自己调用 `omg play` 试玩**、看到截图/报错后修、再 `omg share publish` 发布。**没有**角色分工、独立 QA、独立美术评审、版本看板、体验分、人类裁定门。
- **Chat 模块**：`chat/` 有原生驱动 `claude.ts`（66 KB）、`codex.ts`（145 KB）、`pi.ts`（55 KB）、通用 `acp.ts`（66 KB）。一个活跃 chat 一个子进程，引擎只中继；`chat send/list/show/stop/answer/diff/undo/redo`；`chat commands` 列 Agent 的 `/` 命令（Skills + 内置）；`@<plugin>`/`@<Skill>` 提及；`--images`（≤4 张，5 MB/张）；跨 Agent 切 chat 时只告诉「离开后发生了什么」；每轮前后拍文件清单快照 → `chat undo`；权限模式 `ask / accept-edits / auto / bypass`（新 chat 默认 `auto`；**发布永远要问**，除非 bypass）。
- **设计文档**：`omg project design <path>` 设主设计文档；Agent 只在「新指定/切换/被编辑」时收到**路径**（不内联全文），用户点「Reference in chat」才内联。Canvas 文档节点直接引用它。
- **试玩闭环**：见 §2.6。UI 的 **AI 试玩** 按钮 → 给当前 chat Agent 发一句「按玩家视角 playtest，用 `omg play`（含 `--record`），汇报发现」；旁边还有 Agent 无关的 **Quick check**。
- **发布**：`omg share publish` 是 `public` entry，预览文件/总大小/账号，需 `--yes`。
- 【推断】它真正的「orchestration」= 一份内置 `ohmygame` Skill（约 150 token，教 Agent 用 `omg` 全套命令：生成、画布、playtest、插件、`--yes` 规则、退出码）+ 一个 chat + 一堆工具。**工作流质量取决于你选的 Agent 与模型**（Claude Code / Codex / Pi 自己的 agent loop）。

### 2.4 「接入自己的 Agent 工具」具体怎么接【事实】

| 接入方式 | 做法 | 备注 |
| --- | --- | --- |
| 内置 Pi Agent | 在 Settings → Providers 填任一 provider key（或 OAuth 登录 ChatGPT/Copilot 等订阅） | 官方自带 `@earendil-works/pi-coding-agent 1.9.0`；`--agent pi`，`pi --mode rpc` |
| Claude Code | 本机已装即被识别（`--agent claude`，PATH / `~/.local/bin` / `OMG_CLAUDE`）；用你自己的设置与登录 | 在 chat 权限模式里跑（默认 auto），`omg` 被允许；发布仍会问 |
| Codex | `codex app-server`（`--agent codex`）；用你自己的设置，`workspace-write` 沙箱 | 沙箱够不到引擎 → 引擎给它 `omg mcp`；审批在 chat 里回答 |
| ACP 系 | Antigravity CLI、OpenCode 内置；CodeBuddy Code、Command Code 从插件装（`--agent antigravity/opencode/codebuddy/command-code`） | Agent Client Protocol；每个用自己的登录；`omg mcp` + 你的 MCP 服务器 |
| 反向：外部 Agent 用 OhMyGame | `omg setup claude|codex|agy|opencode|pi`（给 Claude Code/Codex 装 Skill；Codex 另得 MCP）；`omg mcp` 给任意 MCP 客户端 | 把 OhMyGame 的画布/媒体生成/试玩变成外部 Agent 的工具（MCP 工具名 = `omg` 子命令下划线连接，如 `gen_image`） |

- 本机实测：`omg doctor` → `✓ Agents: OhMyGame, Claude Code, Codex, OpenCode (not installed: Antigravity CLI; one is enough)`；onboarding 第二步直接显示 Claude Code / Codex / OpenCode「已就绪」。**没有连接任何账号就能识别本机已登录的 Agent。**

### 2.5 素材生成（图片/视频/3D/音频）【事实】

- 内置媒体 provider 插件（`plugins/` 里捆绑为离线种子，同时经签名的 v3 市场单独更新）：**ElevenLabs、fal、Fish Audio、Gemini（Nano Banana）、Hyper3D Rodin、Meshy、MiniMax、OpenAI（GPT Image）、OpenRouter、Sketchfab、Tripo、Volcengine Ark（Seedream 图像 / Seedance 视频 / Seed Audio / 豆包语音）**。
- 官网 models 文档的表格：图像 = OpenAI、Gemini、Codex CLI（用本地 Codex 登录，**我们实测「Codex Image 已就绪」**）、OpenRouter、fal、Seedream；视频 = Seedance、OpenRouter、fal、MiniMax；3D = Meshy、Tripo、Hyper3D Rodin、fal；音频 = ElevenLabs、Fish Audio、fal、豆包语音、Seed Audio。
- 自定义 provider：`omg provider add <name> <url> [models...] --api openai-completions|openai-responses|anthropic-messages|openai-images --key …`；本地端点也行。
- 密钥：存引擎的 OS keychain（或仅本人可读文件）；**永不进入 Agent 工作区/游戏/UI**；插件代码看不到引擎 key（`secrets` 绑定到 host）。
- 本地免费图像工具：`omg image crop`、`omg image grid`（切精灵表）。
- 生成是 job（`--wait 0` 并发，`omg job wait <id…>`）；付费操作有确认卡。
- 实测：`omg models` 在未配 key 时只列出 `codex/codex-image (default)`（因检测到本机 Codex）；未实测实际生成（不花用户额度）。

### 2.6 自动试玩（`omg play`）【事实】

- 实现：`packages/engine/src/preview/play.ts`（38 KB）+ `record.ts`（28 KB）+ `bridge.ts` + `browser.ts`；用 `playwright-core` 起**系统 Chromium**（`OMG_BROWSER` → Playwright headless shell → 已装 Chrome/Chromium/Edge/Brave），macOS 加 `--use-angle=metal`（决策记录：Three.js 场景 63 fps vs 软件渲染 2.6 fps）；每次新开、跑完关闭；保留最近 10 次。
- **step DSL**：`wait <ms|selector>`、`press <key>`、`hold <key>[+<key>] <ms>`、`click <x> <y | selector>`、`type <text>`、`expect visible|focused|text …`、`shot`；超时 60 s；最后一定截一张。
- **多玩家**：`--players N`（**上限 4**，每个玩家独立浏览器 = 独立 guest/存储）；步骤可写 `2: click text=Join`、`type {{1:#code}}`。
- **状态钩子**：游戏自己定义 `window.__OHMYGAME_PLAYTEST__ = () => ({ scene, score })` → `omg play` 结束打印 `Game state: …` 并写进 `report.json`。
- **report.json**（我们实测：`screenshots`、`errors`、`console`、`failedRequests`、`state` 字段）；`--record` 存 Chromium WebM（默认录游戏音频，`--no-audio` 关）；`omg playtests` 读历史。
- 本地联机：引擎起 `packages/game-server`（= `sdk/server` + `sdk/games`）在回环 `127.0.0.1:43139`（被占则换端口），`multiplayer_setup` 写 `src/ohmygame/*`、`public/manifest.json`、`multiplayer.json`；`--players 2` 可测两玩家进同一房间；playtest 桥 `__OHMYGAME_PLAYTEST__.snapshot()` 可读到房间快照。
- 实测（本机）：`omg play --step "press Enter" --step "hold ArrowRight 800" --step shot` → `Played "demo-canvas" with 3 steps; 2 screenshots. No errors. Game state: {"score":0,"player":{"x":648,"y":308}}`（玩家确实被 ArrowRight 推动了）。

### 2.7 发布链接 + 联机 / 登录 / 存档 / 排行榜【事实】

**发布（`packages/engine/src/share/` + `cloud.ts`）**

- 流程：`omg share publish`（`public`）→ 打包（静态项目打根目录；有 `package.json` build 脚本则先构建，打 `dist|build|out`；**排除** dotfiles、`node_modules`、symlink、根目录 `*.md`/`ohmygame.json`、`docs/`、design 文件；**≤100 MB**）→ 上传到 `cloud.ohmygame.ai` → 部署 → 得到链接 `https://ohmygame.ai/g/<slug>`（每游戏独立源 `https://g-<gameId>.<play domain>/`）。
- **强制公开**：decisions 2026-12-09「Sharing always publishes publicly to Community；unlisted links turn cloud storage into free general hosting」→ 没有私密链接；**重新发布更新同一链接**；`share rename/edit/list/remove`；「我的游戏」在社区页。
- 只在上传副本里改写 `manifest.json`：写 `cloud`（gameId + 游戏服务 URL）、`account.issuer`、必要时 `multiplayer` 部署；本地文件不动。
- 账号：`omg account login`（浏览器 PKCE 回环或邮箱 OTP）→ `auth.url` 实测默认是 Supabase（`https://bxrkwxorrudhyoggwcrt.supabase.co`）；`cloud.url` = `https://cloud.ohmygame.ai`。**没账号不能发布**（我们未登录，未实测发布）。
- 实测社区规模：`ohmygame.ai/community` 页面 HTML 里 **408 个 `/g/` 链接**（快照，可能分页）；`omg community` 可列最新发布。

**联机（`sdk/multiplayer.md`，54 KB；`@ohmygame/game-sdk`）**

- Colyseus 房间 over WebSocket；SDK：`init({ allowLocalhost })`、`createMultiplayerClient(game, callbacks)`、`createRoom` / `joinRoom({ roomCode })` / `reconnect`；16 位十六进制房间码；命令只提交意图（`onCommandResult`），不提交客户端算的棋盘/胜负；15 s 断连超时、10 s HTTP 超时、稳定错误码（`timeout`、`room_limit`、`sign_in_required`、`not_connected`…）。
- 规则模式：`gomoku` / `stones` / `arena` / `roam`（内置适配器，**服务端跑**）；`custom`（`server/rules.ts` 用 `defineGame` / `defineRealtimeGame`）→ **在玩家浏览器里跑**：有 `playerView` 的回合制/实时用 `host` 模式，否则 `lockstep` 确定性锁步；`owner` 房间（可另选 p2p/WebRTC，可选）。文档明说：**「browser-owned results are not server-authoritative」**。
- 生产：`https://games.ohmygame.ai`（`POST /v1/games/:gameId/deployments` 注册部署，每游戏最多 50 个；`guest-or-account`）；**服务端代码开源**（`sdk/server` + `sdk/games`，Railway 部署说明、SQLite + Postgres 环境变量），可自托管。
- 实测本地：`omg doctor` 用本机已有 Playwright chromium headless shell；未实测多玩家联机（需两台浏览器会话，未跑 `--players 2`）。

**登录 / 存档 / 排行榜（`sdk/game-sign-in.md`、`sdk/cloud-saves.md`）**

- 登录：`game.auth.signIn()` → OhMyGame 账号（Supabase user id）签发**每游戏专用短时 game token**（ES256 JWT）——游戏拿不到用户会话；发布页在每游戏独立子域名，靠 `redirect_uri` 识别游戏；本地有「任意名字登录」的测试玩家。
- 存档：`game.storage`（先写 localStorage，再同步到游戏服务；离线未发的存档保留并下次重试；按玩家隔离：账号 / 自定义 identity / guest；游客登录后 `merge-guest` 合并）；服务端 Postgres（`GAME_DATA_DATABASE_URL`，Route：`sdk/server/src/game-data-routes.ts`）。
- 排行榜：`game.leaderboard`，条目带 `playerId` + 显示名；有 `ifVersion`（SDK 还没用）。
- 本地：`game_sdk_setup`/`multiplayer_setup` 把 `cloud`/`account` 指向引擎本机游戏服务（内存存储，退出即失），`http://127.0.0.1:<port>/dev/games/<gameId>` 可看所有榜单与存档。

### 2.8 插件与 Skills（和我们 awesome-gamedev-agent-skills / gamedev-router 的关系）【事实】

**插件（`docs/plugins.md` 71 KB）**

- 一个插件 = 带 `omg-plugin.json` 的文件夹：`name/version/description/secrets{apiKey:{hosts}}/entries/programs/templates/pages/skills/web…`；入口模块导出 entries（和引擎自己的命令同列 catalog：CLI、MCP、Web UI、Agent 看到的是同一套，并受同一 risk/confirm 管）。可加**面板、Agent（ACP）、模型服务商**。
- 隔离：插件代码**看不到**引擎 key、宿主文件、环境变量；密钥按 host 绑定；本地二进制必须在 `programs` 声明并由引擎拉起；市场索引 v3 带签名；`minAppVersion` 兼容门槛。
- 官方插件（仓库 `plugins/`）：**引擎** godot（Godot 4.3+；无头跑、抓 `SCRIPT ERROR|ERROR|Parse Error|USER ERROR` 行、导出 web build 到 `.ohmygame/build/web`、缺 web export 模板时按 range 从官方 1 GB 包抓 ~18 MB）、unity、unreal、cocos-creator、taptap-maker；**工具** blender（.blend→glTF，跑 Blender Python）、aseprite（精灵表、Lua）、tiled（Phaser 模板、.tmx→JSON）、sketchfab、pixel-sprites（140 万 CC0 16×16 精灵）、pixel-effects（244 像素特效）；**平台** wechat-minigame（微信开发者工具）、douyin-minigame（tmg）、bilibili-minigame（bili-sgame-cli）、bilibili-toy、xiaohongshu；**Agent** antigravity-cli、opencode、codebuddy-code、command-code；**模型** 12 个。
- 实测「发现」页 = **37 个**（引擎与平台 10 / Agent 4 / AI 模型 12 / 创作工具 6 / 测试与发布 5），还含第三方（Dora SSR、Cua Driver、iuiu 联机后端、TapTap Play）。
- 发布：作者自己的 GitHub 仓库（不是 npm）。

**Skills（`docs/skills.md`）**

- **就是 Agent Skills 标准**（`SKILL.md` + `name`/`description` frontmatter，<https://agentskills.io>）——**与我们 `.claude/skills/` 的 27 个 active 技能（来自 `awesome-gamedev-agent-skills` v3.0.1，含 `gamedev-router`）同一格式，理论上可直接互通**（放 `<项目>/.agents/skills/<name>/` 或 `omg skill add <folder|owner/repo|zip|市场 id>`）。
- 五层作用域：内置 `ohmygame`（~150 token 教 Agent 用 `omg`）→ 插件 Skill → 全局 `<home>/skills/`（`always` 或 **`on-demand`：默认 0 token，`@<name>` 或项目 `ohmygame.json` 里启用才加载**）→ 项目 `.agents/skills/`（入 git、进项目导出）→ Skill Studio（`<home>/skill-projects/<slug>/skills/`）。
- 怎么发给各家 Agent：Claude Code 打包成 per-chat 插件 `ohmygame`（`/ohmygame:<name>`）；Codex 拷到暂存目录 + `skills/extraRoots/set`；Pi `--skill <folder>`；ACP 放 `additionalDirectories` + 开场摘要。
- **token 预算（写明实测）**：每个 active Skill 的 name+description 每步都进上下文（~50 token vs 1000 字符 ~300 token）→ 要求 description 一两句 <300 字符，正文按需读。**这与我们 `gamedev-router` 的「一次 2–3 个 active skills、禁止 bulk-load 82 个」是同一思路**。
- 对话里 **Save as Skill**：给 Agent 追加指令写 `<proj>/.agents/skills/<name>/SKILL.md`；轮次结束引擎 diff 前后 → 提示「Saved Skill X」。
- **Skill Studio + clean-room Sandbox Lab**：`omg new --kind skill` 建独立「技能工作室」，Lab 里跑**隔离沙箱**做 A/B（候选 Skill vs 无 Skill 基线），检测是否触发；可存 `skill-lab.json` 回归用例。
- 市场：`skills.ohmygame.ai`（内容寻址索引 + SHA-256 + 签名；`skills.url=off` 可关）；发布 Skill 走 GitHub 设备流（`public_repo`）→ 推到你自己 GitHub 同名仓库 + `ohmygame-skill` topic + 按内容 hash 打 release。
- 实测「发现」页拉到中文技能市场（如：游戏工作室 3、网页游戏工作室 10、二次元 2D 角色美术、方舟像素字体、盲测试玩与界面巡检、镜头与多端操控、卡牌与构筑游戏、2D 批量资产制作、第一人称射击、游戏封面工坊、打击感与手感系统、单页游戏策划文档、灰盒快速原型、玩法数值与平衡测试（500 局蒙特卡洛）、3D 模型清理优化、立体纸艺风格、像素美术风格、程序化游戏音效、肉鸽与幸存者设计、塔防游戏设计、网页发布前自检 …）。**注意：其中有与我们仓库同名/同类的条目（如「立体纸艺风格」「盲测试玩」「打击感与手感系统」），来源未核实，未安装、未下载其内容。**

### 2.9 账号与收费【事实】

| 项 | 内容 | 实测/来源 |
| --- | --- | --- |
| 免费 | 开源桌面应用 + **自带 Agent / API key（BYOK）**；本地做游戏**无需账号** | 官网 first-run：`Making games locally needs no account. Sign in only when you want to publish.`；`omg account status` → Not signed in |
| 订阅（官方托管模型） | **Plus $20/月（4 模型）· Pro $50/月（7 模型）· Max $100/月（7 模型）**；按月 quota（含 $20/$50/$100 用量） | `omg account plans` 实测输出；`docs/decisions.md`「Subscription routes through the engine's loopback gateway to the cloud relay」 |
| 发布 | 需要账号；文档未提单独收费；强制公开到 Community | `docs/decisions.md`；官网 first-run |
| 媒体生成 | 走你自己的 provider key（或订阅 relay 提供的模型）；按 provider 计费 | 官网 models；`omg provider list` |
| 账号体系 | Supabase（`auth.url` 默认 `https://bxrkwxorrudhyoggwcrt.supabase.co`）；cloud `https://cloud.ohmygame.ai`；`ohmygame.ai` 的 `g-<gameId>.<play domain>` | 实测 `omg config list` + `sdk/game-sign-in.md` |

### 2.10 数据本地性 / 隐私 / telemetry【事实 + 宣传】

- 项目、canvas、chats、媒体都在本机；密钥在 OS keychain / 仅本人可读文件；`OMG_HOME` 可换数据目录；空闲 30 分钟引擎自停；`omg doctor --bundle report.zip` 打脱敏日志。
- **Telemetry（与 README 口径有出入）**：`packages/engine/src/core/telemetry.ts` 用 **PostHog `/capture/`（匿名使用数据）+ Sentry Envelope（脱敏崩溃报告）**；`core/config.ts` 中 `telemetry.enabled` 的默认说明为 **「on (the default)」**；release workflow 注入 `OMG_DEFAULT_POSTHOG_KEY/HOST`、`OMG_DEFAULT_SENTRY_DSN`；**实测 release 构建的 `omg config list` 里确实有这两个默认值**（PostHog key `phc_p94H…`、Sentry DSN `…ingest.us.sentry.io/…`）；可关：`omg config set telemetry.enabled off` / `OMG_NO_TELEMETRY=1` / `DO_NOT_TRACK=1`；UI 有开关。README 原文「OhMyGame sends no usage data or crash reports」与上述不符——**应视为【宣传】与实现不一致**（或指「未配置时」/旧版口径）。
- 其它外联：`cloud.ohmygame.ai`（账号/发布）、`games.ohmygame.ai`（联机/存档/榜单）、`skills.ohmygame.ai`（技能市场）、插件市场、`updates.ohmygame.ai`（更新镜像）、各 provider API、`api.ohmygame.ai`（订阅 relay）。

---

## 3. 本机实测（Intel Mac x64 · macOS 12.7.6）

### 3.1 本机环境（实测）

| 项 | 值 |
| --- | --- |
| 架构 / OS | `x86_64` · Darwin 21.6.0 · macOS 12.7.6（21H1320）**Intel Mac** |
| Node / Bun | **Node v22.19.0**（OK：要求 ≥22.18）；**bun：未安装**（`command not found`） |
| Rust | cargo 1.98.0 / rustc 1.98.0（在 `~/.cargo/bin`，**不在 PATH**） |
| 其它 | Python 3.13.2 · ffmpeg · git/gh/curl/jq · cc-connect · Playwright chromium headless shell（`~/Library/Caches/ms-playwright/chromium_headless_shell-1228/chrome-headless-shell-mac-x64`） |
| 磁盘 | 12 GiB 可用；实测目录 `/tmp/ohmygame_test` 共 227 MB（app 解包 174 MB + tar.gz 55 MB） |

### 3.2 做了什么、结果（按时间顺序，全部在 `/tmp/ohmygame_test`，`OMG_HOME` 隔离）

| # | 动作 | 结果 |
| --- | --- | --- |
| 1 | 官方镜像下载 `OhMyGame-0.0.0-beta.6.3-x64.app.tar.gz` | **55,328,039 B**；sha256 `a1b37443…e975e` = 镜像 `.sha256` = GitHub release `.sha256` ✅ |
| 2 | 解包 | `OhMyGame.app` 174 MB；`Contents/MacOS/omg` 为 Mach-O **x86_64**、`ohmygame-desktop` |
| 3 | `omg --version` | `omg 0.0.0-beta.6.3 (protocol 1)` |
| 4 | `omg status`（首次，`OMG_HOME=/tmp/.../omg_home OMG_NO_BROWSER=1 OMG_KEYCHAIN=file`） | 引擎拉起：`Engine 0.0.0-beta.6.3 · pid 40588 · up 0s`，**0.79 s** 完成 |
| 5 | `omg doctor` | **全绿**：`✓ Engine: 0.0.0-beta.6.3 on darwin-x64 (Node 24.24.0)`；`✓ Agents: OhMyGame, Claude Code, Codex, OpenCode (not installed: Antigravity CLI)`；`✓ Playtests: chromium_headless_shell…-mac-x64`；`✓ Plugins: none`；`✓ Local network`；`✓ Account: not signed in`；`✓ Updates` |
| 6 | `omg open --no-browser` → Playwright 打开 | `http://127.0.0.1:64788/login#<一次性code>` → 登录进 Web UI（中文） |
| 7 | 首次引导（3 步） | ① 外观（简中/跟随系统/中性配色）→ ② **连接 AI**：Claude Code / Codex / OpenCode 均「✓ 已就绪」、API 密钥入口 → ③ **素材生成**：Codex Image「✓ 已就绪」（沿用 Codex 登录）、Volcengine Ark / fal / Gemini Image「填写密钥」、更多媒体服务商 (9) → 「开始创作」 |
| 8 | 首页 | 新建项目 3 类（网页游戏 / 通用游戏 / 素材画布）+ 8 个模板卡（Operation Ironhold、Voxel Vanguard、Cloud Step Farm、Toy Lanes、Circuit Craftsman、Tidal Workshop、Ember Route、Wetland Birdwatching，可试玩/改编） |
| 9 | 插件「发现」页 | **37** 个插件（引擎与平台 10 / Agent 4 / AI 模型 12 / 创作工具 6 / 测试与发布 5），含 抖音/微信/B站小游戏、虚幻引擎、Cocos Creator、Dora SSR、Antigravity CLI、CodeBuddy Code、Command Code、OpenCode、ElevenLabs、fal、Fish Audio、Gemini、Hyper3D Rodin、Meshy、像素精灵、像素特效、Aseprite、Blender、Sketchfab、Tiled、小红书小工具、B站 Toy、Cua Driver、iuiu、TapTap Play |
| 10 | 技能「发现」页 | 中文市场加载成功（见 §2.8 列表） |
| 11 | `omg templates` | `canvas`（Canvas 2D 默认）/ `phaser`（Phaser 4）/ `three`（three.js） |
| 12 | `omg new games/demo-canvas --template canvas` | 生成 `.gitignore / game.js / index.html / ohmygame.json` |
| 13 | `cd games/demo-canvas && omg play --step "press Enter" --step "hold ArrowRight 800" --step shot` | **成功**：`Played "demo-canvas" with 3 steps; 2 screenshots. No errors. Game state: {"score":0,"player":{"x":648,"y":308}}`；截图 `rel-07-playtest-shot2.jpg`；`report.json` 含 `screenshots/errors/console/failedRequests/state` |
| 14 | Web UI 项目页 | 左「新对话 + 输入框（Agent 选择器 Claude Code）」；右 tab「游戏 / 画布」；右上「发布」；游戏 tab 实时渲染模板；画布 tab = React Flow 空画板（添加/撤销/重做/选择/平移/缩放 100%） |
| 15 | `omg provider list` | **49 个可配 key 的 provider** + 1 行「OhMyGame's models（需登录）」 |
| 16 | `omg models` | 无 key 时仅 `codex/codex-image (default)`（因检测到 Codex） |
| 17 | `omg account plans` | `Plus $20/月 · 4 模型`；`Pro $50/月 · 7 模型`；`Max $100/月 · 7 模型`；`https://account.ohmygame.ai/plans` |
| 18 | `omg community` | 列出社区游戏与链接（`ohmygame.ai/g/<slug>`） |
| 19 | `omg config list`（telemetry/云） | `cloud.url=https://cloud.ohmygame.ai (default)`；`auth.url=https://bxrkwxorrudhyoggwcrt.supabase.co (default)`；`telemetry.posthogKey/posthogHost/sentryDsn` 均带默认值；`telemetry.enabled = (unset)` |
| 20 | `omg stop` | 引擎停止 |

### 3.3 没测 / 不能测（如实记录）

- **未登录、未注册** → 发布（`omg share publish`）、社区上传、云存档/排行榜线上、多人联机发布均**未实测**（只读文档与源码）。
- **未连 Agent 跑 chat**：未让 Claude Code/Codex 在 OhMyGame 里实际写游戏（会消耗用户已有登录额度）。
- **未启动桌面 Tauri 窗口**（`.app` GUI）——同包内 CLI + Web UI 已跑通（`omg open` 给的 Web UI 与桌面版同源）。
- **未实测付费/任何媒体生成**（无 key；Codex Image 虽「已就绪」但未调用）。
- **未实测 Godot 插件**（需装 Godot 4.3+ 与 ~18 MB web 导出模板；本机有无 Godot 未查）。
- **未实测源码构建**（见 §3.4）。
- `omg play --players 2`（多人试玩）未跑；`--record` 未跑。

### 3.4 源码构建可行性（需求 vs 本机）

| 需求（README/官网） | 本机 | 结论 |
| --- | --- | --- |
| Bun **1.4.5+** | 未安装 | ❌ **阻塞**（README `bun install --frozen-lockfile && bun run dev`；未安装以免改动用户环境/大依赖） |
| Node **≥22.18**（`engines.node`） | v22.19.0 | ✅ |
| Rust（`crates/omg` CLI） | cargo 1.98.0（`~/.cargo/bin`，不在 PATH） | ✅（加 PATH 可用） |
| 浅克隆 | `git clone --depth 1 --filter=blob:none --sparse` + sparse `docs packages/engine/src crates/omg sdk/game-sdk plugins skills apps/web/src/locales` → **16 MB**，可读全部关键源码 | ✅ |
| 结论 | — | 源码构建**未实测**（Bun 缺）；**官方 x64 预构建已实测可用**，因此未强行装 Bun。若要走源码：装 Bun 1.4.5+ → `bun install --frozen-lockfile`（依赖含 phaser/three/playwright-core/pi-coding-agent 等，未评估体积）→ `bun run dev` |

---

## 4. 对我们（结合 GTL 用户差评复盘 `docs/game-team/retro/2026-12-20-user-critique.md`）

### 4.1 能不能直接用？

| 问题 | 结论 |
| --- | --- |
| 平台/本机限制 | **已无限制**：Intel Mac x64 官方构建实测跑通（§3）。macOS 12.7.6 亦可。 |
| 它和我们 GTL 是什么关系 | **不是替代品**。GTL = 7 角色 + 独立评审 + 版本看板 + 反刷分 + 止损的**流程层**（`docs/workflows/game-team-loop.md`）；OhMyGame = 单 chat 的**生产工具层**（对话→代码/美术→预览→试玩→发布）。 |
| 拿它做我们的两个项目 | 可以「打开已有文件夹」（`omg init`）；但它是**网页游戏优先**：预览/试玩/发布都走 web 构建（Godot 要走 godot 插件 web export + 本机装 Godot 4.3+）。`godot-extraction-raid`（Godot 4.6）可试但**未实测**；`web-papercraft-town` 天然适配。 |
| 发布/保密 | 发布必须 OhMyGame 账号，且**强制公开到 Community**（不能 unlisted）→ 未发布原型不宜发；发布前需用户点头（public 动作）。 |
| 许可 | Apache-2.0（可商用/可改），名称/logo 不可用；我们的资产/游戏是我们自己的。 |

### 4.2 可借鉴的设计（按价值排序；对照 GTL retro 的根因 R1–R15）

| 借鉴点 | OhMyGame 的做法 | 能治 GTL 哪个问题 | 落地成本 |
| --- | --- | --- | --- |
| **① 自动试玩协议** | `omg play`：step DSL（press/hold/click/type/expect/shot）+ `window.__OHMYGAME_PLAYTEST__` 状态钩子 + `report.json`（screenshots/errors/console/failedRequests/state）+ `--players N`（≤4 独立浏览器/独立 guest）+ `--record`（WebM+音频）+ 保留 10 次 | 治 **R8**（5 个【模拟推断】玩家自评、`user_verdict: null`）：把「试玩」变成可复现、有状态断言的客观证据，而不是文字打分 | 低：我们有 `web-game-playtest` skill（Playwright 回放）与 Godot smoke/autoplay；可加：状态钩子约定、report.json 字段、多玩家独立上下文 |
| **② 「AI 试玩」= 交给当前 Agent 跑工具** | UI 按钮只是给 Agent 发提示：「用 `omg play`（含 `--record`）试玩并汇报」；引擎不做「好不好玩」判定；旁边有 Agent 无关的 Quick check | 提醒：**别把「自动化」误当「独立评审」**。OhMyGame 是 agent 自玩自修（无独立 QA）——GTL 的「实现者不自审」必须保留 | 零成本（认知） |
| **③ Skills 生态（同一标准）** | Agent Skills 标准；五层作用域；description token 预算（~50 vs ~300）；**`on-demand` 0 token**；对话内 Save as Skill；Skill Studio + clean-room Sandbox Lab A/B；市场签名 | 我们的 `awesome-gamedev-agent-skills` v3.0.1（27 active + `gamedev-router`）**同格式可直接投喂**；可借 `on-demand`、A/B lab、Skill 发布流；市场里的「盲测试玩与界面巡检」「玩法数值与平衡测试（500 局蒙特卡洛）」「打击感与手感系统」等可抽查（未下载核实） | 低：加一个 `on-demand`/lab 机制；抽查若干市场 Skill |
| **④ 发布链接 + 联机/存档/排行榜** | `omg share publish` → `ohmygame.ai/g/<slug>`；`@ohmygame/game-sdk` 送 Colyseus 联机、账号登录、云存档、排行榜；社区 408 个游戏 | 直接补 **R8 的「真人」一环**：把 `web-papercraft-town` 这类 web 原型给 2–3 个真人朋友玩 → 真人 `user_verdict`（GTL v2.0 §10.3 唯一 positive 出口就是 user_verdict / 真人盲测） | 中：需用户同意注册账号 + 接受**强制公开**；或只借「给真人一个链接」方法自己做静态托管 |
| **⑤ 统一画布（节点互引）** | `canvas` 节点 = 文档（项目 Markdown）/图/视频/3D/音频，互相引用；`Run from here` 级联；数据在 `.ohmygame/canvas/` 不污染游戏文件；`.ohmygame/media/` 原始件不随分享 | 治 retro 的**产出结构失真**（v0.1.0：45 文件 + 57 图 = 102 文件 / 667 KB，md+json 5,021 行 vs 运行时新代码 884 行 = 5.6:1）：把「证据/资产」放在可视节点图上而不是文件堆 | 中：GTL 的 `docs/team/<ver>/shots` 可加一个「节点式」索引页/看板 |
| **⑥ engine-first + catalog + risk + confirm** | 一个 catalog（`/v1/catalog`）列所有 entry；risk=read/write/paid/public；`public`/`paid` 先预览再 `--yes`，chat 里走 confirm 事件；`omg` 退出码 0–7 | 我们的 `task_dispatcher.py` 已有 `commit_paths`/`exec`/`depends_on`/`notify`；可借「entry 带 schema + risk + preview + confirm」让每类动作有统一审计 | 中：仅设计层借鉴 |
| **⑦ 本机 Agent 零配置接入 + BYOK** | 检测本机 Claude Code / Codex / OpenCode，直接用你已有登录；provider 49 个；火山方舟（Seedream/Seedance/Seed Audio）已在其中 | 我们已有 `game-asset-gen`（火山方舟 Seedream/Seedance 2D 美术）与 CC 链；可用同一 key 接 OhMyGame（或借 `omg provider add` 自定义） | 低 |

**不建议借的**：把 Agent 自玩自修当 QA；「单 agent 一把梭」替代 GTL 角色分工；把「订阅 $20–100/月」当默认；把 beta 工具嵌入 CI；「自动试玩」当「质变证明」。

### 4.3 它能解决「质变」问题吗？——**不能（客观）**

1. **它的循环是「构建-校验」，不是「质变-验证」**：描述 → Agent 写设计/代码/美术 → 实时预览 → `omg play` 查错 → 修 → 发布。目标是**能跑、无报错、能分享**；没有任何一项检查「比上一版好多少」「离品类 top 多远」「盲测是不是另一个游戏」「用户认不认可」。GTL 回溯里最致命的三条根因——R1 单变量锁、R2 低门槛 Δ≥+0.5、R3 无质变门——在 OhMyGame 里对应「**根本没有版本假设/体验分/门禁**」，不是被治好了。
2. **单 Agent 无独立评审**：一个 chat 可切 Claude Code/Codex/Pi/ACP，但没有角色（策划/美术总监/美术/程序/QA/红队）分工，没有「实现者不自审」。
3. **它能帮的只有间接两环**：**真人分发**（发布链接/联机/榜单 → 真 feedback，补 R8）+ **更快的构建-试玩-修**（缩短 major 的迭代成本，治 R15 的节拍瓶颈）。另外它的 Skill 市场可能有可借的「盲测试玩」「数值平衡 500 局蒙特卡洛」等现成方法论。
4. **结论**：把 GTL 的「质变」押在换成 OhMyGame 上 = 换工具不换规则，仍不会出质变。**GTL v2.0 的 major gate / user_verdict / 红队前置（retro §6）仍需在我们自己的流程里落地**；OhMyGame 是「执行更快 + 能拿到真人链接」的**外挂**，不是答案。

### 4.4 建议与试点最小步骤

**建议：借鉴（Adopt ideas, not the workflow）· 不替换 GTL · 不付费 · 观望 beta。**

| 优先级 | 试点（最小步骤） | 验收 / kill 条件 |
| --- | --- | --- |
| P0（0 元、当天可做） | 参考 `omg play` 的 `report.json` 与 `__OHMYGAME_PLAYTEST__` 状态钩子，给我们的 `web-game-playtest` / Godot autoplay 报告加字段：`state` 快照、`failedRequests`、`console/page errors` 分类、多玩家隔离说明 | 下一次 GTL 版本（任意 web 项目）的 S5 QA 报告里能贴出 `state` 断言；若 QA 仍只靠「模拟玩家打分」→ 没落地 |
| P0 | 抽查 OhMyGame 技能市场 3–5 个与我们相关条目（盲测试玩与界面巡检 / 玩法数值与平衡测试 / 打击感与手感系统）→ 与我们 27 个 active skills 做差异表 | 有 ≥1 条可 vendor（带 Apache 兼容许可）或明确「我们已有更好」；不下载来源不明 Skill 进仓库 |
| P1（需用户点头） | 用 OhMyGame 发布 **1 个 web 原型**（`web-papercraft-town` 或新做 W1 灰盒）：`omg account login` → `omg share publish` → 把链接给 2–3 个真人朋友玩 → 拿回「是否是另一个游戏 / 想不想再玩」的原话 | 拿到 ≥1 条真人反馈进入 `user_verdict`；若没人愿意玩 / 无反馈 → 不是分发渠道问题，回到 GTL v2.0 |
| P1（需用户点头） | 「同题对照」：用 OhMyGame（Claude Code 已就绪，零额外费用）对同一句需求做 1 次快速原型（≤1 小时），与 GTL 的 v0.1.0 并排看 | 若 1 小时产出的「可玩 + 不一样」明显强于 GTL 9-stage 一天 → 值得把 OhMyGame 当 major 原型工具；否则只借机制不借工具 |
| 观望 | 订阅（$20/$50/$100）、Community 分发运营、Tauri 桌面壳、插件市场（微信/抖音/B站小游戏、TapTap） | 等 ≥1.0 或用户明确要做国内小游戏渠道时再评 |

**明确不做**：① 不用 OhMyGame 代替 GTL 的角色/门禁/看板/反刷分；② 不在未告知用户的情况下用 public 发布（`share publish` 强制进 Community）；③ 不装 beta 进 `tools/` 关键链路；④ 不把「自动试玩」写成「质变证明」。

---

## 5. 风险与边界

| 风险 | 说明 | 依据 |
| --- | --- | --- |
| 早期 beta + 高频重写 | `0.0.0-beta.6.3`；**beta.6（12-17）整体重写**（换引擎、换 Tauri 壳、数据从旧 Electron 版迁移）；~10 周 ≥30 个 release；接口/数据格式可能变 | CHANGELOG / decisions |
| Bus factor | 前 5 贡献者：dogxii 2,871、dihuangdh 987、xinyang6879 480、ShiYioo 105、82228 55；「Ongoing maintenance delegated to Claude」 | API contributors / decisions |
| **Telemetry 默认开** | README 说「不发送使用数据/崩溃报告」，但默认配置是 on + 内置 PostHog/Sentry 端点；需手动关 | `core/config.ts`、`core/telemetry.ts`、实测 `omg config list` |
| 发布强制公开 + 账号 | 不能 unlisted；需 OhMyGame 账号（Supabase）；100 MB 上限；发布后进入 Community | decisions 2026-12-09；sdk docs |
| 联机信任模型 | 自定义规则在玩家浏览器（host/lockstep）执行，**非服务端权威**；排行榜可被作弊（文档自述）——只适合朋友局/原型，不适合竞技榜 | `sdk/multiplayer.md` |
| 云依赖 | `cloud.ohmygame.ai`、`games.ohmygame.ai`、`skills.ohmygame.ai`、`updates.ohmygame.ai`；游戏服务可自托管（`sdk/server`），账号/云 API 是否开源未核实 | docs / 实测 config |
| 成本 | BYOK 花 provider 钱；订阅 $20–100/月；媒体生成按 provider 计费；我们未实测任何生成 | 实测 `account plans` |
| 平台边界 | Linux 无桌面壳（浏览器 `omg open`）；Windows 未签名（SmartScreen）；macOS 12.7.6 实测 OK；未实测 Tauri 窗口 | 官网 install 文档 / 实测 |
| 供应链 | 插件/Skill 市场有签名索引（SHA-256 + 签名）；第三方插件仍在；官方捆绑 provider 插件与市场版本混装 | `skills.md` / `plugins.md` |
| 许可 | Apache-2.0；**名称/logo 不在许可内**；不改名直接用其 logo/品牌有风险 | LICENSE / README |
| 宣传口径 | 「一个人开游戏工作室的时代真的要来了」是观点；实际输出质量取决于模型、无自主质变评审；`omg play` 是脚本化试玩不是自主判好玩 | §1.2 / §4.3 |

---

## 6. 来源与访问日期（2026-12-23 CST）

- **微头条**：<https://m.toutiao.com/w/1885352945264843/>（作者 玩趣乐园；页面显示「4小时前」；8 条话题标签）
- **GitHub API**：`/repos/WhiteTowerAI/ohmygame`（6,752★ / 785 forks / 45 open / Apache-2.0 / TypeScript / created 2026-08-11 / pushed 2026-12-23T11:17:10Z）、`/languages`、`/releases?per_page=30`、`/releases/latest`（body）、`/contributors`、`/commits?per_page=1`、`/git/trees/main?recursive=1`（1004 项）、`/issues`、`/tags`
- **raw 文档**：`README.md` / `README.zh-CN.md`、`CHANGELOG.md`、`AGENTS.md`、`package.json`、`install.sh`、`docs/engine.md`、`docs/decisions.md`、`docs/skills.md`、`docs/plugins.md`、`docs/compatibility.md`、`docs/foundation.md`、`sdk/README.md`、`sdk/multiplayer.md`、`sdk/cloud-saves.md`、`sdk/game-sign-in.md`、`plugins/market.json`、`plugins/godot/omg-plugin.json`、`plugins/godot/entries.mjs`、`skills/ohmygame/SKILL.md`、`apps/web/src/locales/en.ts`、`.github/workflows/release.yml`
- **raw 源码**：`packages/engine/src/preview/play.ts`、`record.ts`、`bridge.ts`、`core/telemetry.ts`、`core/consent.ts`、`core/config.ts`、`share/cloud.ts`、`share/module.ts`、`account/module.ts`
- **官网**：<https://ohmygame.ai/>、<https://ohmygame.ai/docs/>（Introduction / install / first-run / models / cli / external-agents）、<https://ohmygame.ai/pricing/>（实为落地页，无价格条款）、<https://ohmygame.ai/community/>、`ohmygame.ai/g/<slug>`（未逐一访问）
- **本机实测产物**：`/tmp/ohmygame_test/`（`OhMyGame.app`、`open_url.txt`、`providers.txt`、`games/demo-canvas/.ohmygame/playtest/.../report.json`）；截图见 `shots/`

---

## 7. 三档速查（事实 / 推断 / 宣传）

| 档位 | 内容 |
| --- | --- |
| **【事实】**（可复核） | 6,752★ / 785 forks / Apache-2.0 / TypeScript / 创建 2026-08-11 / beta.6.3（12-22）；macOS arm64+Intel、Windows x64、Linux x64/arm64 支持；一个本机引擎 + Tauri 桌面 + Web + Rust CLI + MCP；`omg play` 试玩 DSL/`__OHMYGAME_PLAYTEST__`/report.json/`--players`/`--record`；49 个 BYOK provider；插件 37（市场）；技能市场；发布→`ohmygame.ai/g/<slug>` 且强制公开；`@ohmygame/game-sdk` 联机/登录/存档/榜；`omg account plans` $20/$50/$100；telemetry 默认 on、内置 PostHog/Sentry、可关；本机 Intel Mac 实测全通（下载 sha256 一致、doctor 全绿、引擎 0.79 s、模板+playtest 成功） |
| **【推断】** | 它不能治「质变」；它的循环是构建-校验不是质变验证；`omg play` + 发布链接可以补 GTL 的「真人证据」短板；beta.6 重写说明 API 还会变；「一人工作室」更多是营销叙事；Skill 市场里与我们同名的条目来源不明 |
| **【宣传 / 有出入】** | README「不发送使用数据/崩溃报告」（实测默认 on）；「自动试玩」若被理解为自主判好玩（实为 agent 调脚本化试玩）；「联机/存档/排行榜自带」（仅 Web 游戏、自定义规则客户端跑、非服务端权威）；微头条「一个人开游戏工作室的时代真的要来了」（观点） |

---

*本文档由 T-20261223-001 调研 worker 产出；所有引用/截图均为实测或仓库/文档原文，短引用遵循 Apache-2.0；参考克隆与测试安装只在 `/tmp`，未入库。*
