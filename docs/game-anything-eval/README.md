# 港大开源 Game-Anything（HKUDS/Game-Anything）拆解与实测

> **一句话结论**：Game-Anything 是 **HKUDS（Data Intelligence Lab @ HKU）开源的 MIT 许可「游戏创作 Harness + Skills + 验证套件 + 游戏目录」**——它本身不是模型，也不直接把教材自动变成游戏，而是**装进 Claude Code / Codex / Gemini CLI 等编程 Agent 的一套工作流**：用一句话给学习目标，Agent 按 38 个专业 Skills、`ga` CLI、MCP 试玩与本地 headless Chromium 产出**知识写进规则**的浏览器游戏，再用 `ga verify` 的六组检查（含 `groundTruth` 溯源/反事实、盲玩、首看理解）做验收。**文章说「24 款网页游戏」与仓库快照一致**（22 款第一方 + 2 款社区登记；README 的「22 款」只数第一方）；我们在本机实测了《点亮小镇》《开什么花》《拼出个字》三款，**全部 0 console/page error、均可通关、美术与反馈完成度高，知识点确实决定输赢**（保险丝熔断解释、红×白→粉花、日+青=晴的即时纠错）。**但对 GTL 它不能解决「质变」本身**：它给的是「知识→规则契约 + 独立评审 + 可执行验收 + harness A/B 方法」这几根杠杆，不是版本级体验分/用户裁定/止损循环；**建议：借鉴（不替换）**——最值得借的四件事：① `design/knowledge.json` 规则合同与 `ga verify --only groundTruth` 的消融/可追溯思路；② 概念否决清单 + 独立八项评分（防「答题换皮 / 一步步教」）；③ 盲玩 + firstlook + 同输入重放对比；④ `eval/harness_ab` 的配对盲评实验设计。**推荐最小试点**：先做 0.5–1 天的模板借鉴（改 S2/S5/QA 清单），再花 1 天用一个知识点跑一次 `npx game-anything init` 的限时对照，最后才决定是否纳入常规链路。**重要澄清**：arXiv `2611.29238`《GameAnything: From Any Inspirations to Playable Game Worlds》属于另一家 **AetherLabsAI/GameAnything**（把照片/视频/小说变成已有游戏的 mod，带 GameAnything-Bench），**不是** HKUDS 这个项目；HKUDS 仓库只有 `CITATION.cff` 软件引用，**没有找到对应的 HKUDS 论文**。
>
> **来源与日期**：今日头条文章《知识点变网页小游戏：港大开源工具 Game-Anything 实测》（[m.toutiao.com/article/7722110161552294454](https://m.toutiao.com/article/7722110161552294454/)，页面显示「14小时前」，抓取于 **2026-12-23 CST**）；GitHub [`HKUDS/Game-Anything`](https://github.com/HKUDS/Game-Anything)（GitHub API + README_zh + `main` 快照 commit `e77034eb`，2026-12-23T15:36:20+08:00）；npm [`game-anything@0.1.4`](https://www.npmjs.com/package/game-anything)；游戏子域 `https://<id>.gameanything.cc/`。**访问/抓取日期：2026-12-23（CST）**。仓库浅克隆于 `/tmp/ga_src`，实测静态服务起于本机 `127.0.0.1:8765`（均未入库）。
> **标注约定**：【事实】= 仓库文件 / API / 本机命令 / Playwright 输出可直接复核；【文档】= 官方 README/文档/第三方文章写法，未独立复现；【推断】= 本文分析；【未复现】= 官方自报数字或需要真实模型/真人才能验证的结论。
> **边界**：未付费 / 未登录 / 未注册；未跑 `npx game-anything init` 生成新游戏（只读源码 + 实测成品游戏）；未做真人盲玩或学习效果实验；不整段复制第三方代码或文章；媒体素材均取自本次实玩画面。
> **交互版**：[index.html](index.html)（单文件、无外部 CDN；可筛文章说法、看原理分层、逛实玩截图、勾选借鉴清单）。

---

## 效果展示

![《点亮小镇》22:00 保险丝熔断：界面直接解释「最后一根稻草」是洗衣店的暖气 8 安](shots/02-circuits-overload.webp)

![《开什么花》红×白杂交出 4 株粉色小苗：不完全显性写在规则里](shots/04-genetics-cross.webp)

![《拼出个字》选错部件组成「晴」：界面提示「这写的是『晴』（晴天）不是我要的」](shots/08-hanzi-wrong.webp)

![实玩 GIF：三款游戏关键画面轮播（由本次实玩截图合成）](shots/demo.gif)

> 全部 11 张 1440×900 截图见 [`shots/`](shots/)（`01`–`10` 为实玩截图，`00` 为远程直连资产未加载时的证据）。实玩过程与原始日志：[`shots/play-evidence.json`](shots/play-evidence.json)；交互页自检：[`shots/verification.json`](shots/verification.json) + 自检截图 [`html-01-hero-1440.webp`](shots/html-01-hero-1440.webp) · [`html-02-claims-1440.webp`](shots/html-02-claims-1440.webp) · [`html-03-how-1440.webp`](shots/html-03-how-1440.webp) · [`html-04-play-1440.webp`](shots/html-04-play-1440.webp) · [`html-05-pilot-1440.webp`](shots/html-05-pilot-1440.webp) · [`html-06-mobile-390.webp`](shots/html-06-mobile-390.webp)。

---

## 0. 结论先行（TL;DR）

1. **它是什么【事实】**：`HKUDS/Game-Anything`，2026-12-06 创建，**MIT**，GitHub 语言以 JavaScript 为主（约 15.0 MB JS / 0.9 MB CSS / 0.4 MB HTML / 0.4 MB Python / 少量 C#·Lua·GDScript）；npm 包 `game-anything@0.1.4`，要求 Node.js ≥ 20.10。**它不是「知识→游戏模型」**：仓库有 5,095 个文件，核心是 `harness/`（`ga` CLI、MCP、本地 Chromium 试玩、验收与 agent 环境）、`integrations/skills/`（**38 个 Skills**）、`integrations/roles/`（**31 个角色卡**）、`modes/`（Native/Guided 两种创作模式 + 模板/风格包/引擎起步）、`games/` + `gamehub/`（游戏与目录）、`eval/`（评测研究）。**真正写游戏的是宿主编程 Agent**（Codex、Claude Code、Gemini CLI、Antigravity CLI、Cursor、OpenCode、DeepSeek Harness、GitHub Copilot、nanobot、WorkBuddy）。
2. **24 款怎么数【事实】**：截至 2026-12-23 快照，GameHub 收录 = **22 款第一方**（`gamehub/catalog.config.json`）+ **2 款社区登记**（`registry.json`：`os-clinic` 2026-12-15、`ai-under-the-hood` 2026-12-17）= **24 款**。README 中文/英文正文里写的「22 款」只数第一方；文章说的「24 款」与仓库目录口径吻合。时间线：12-06 首发 16 款 → 12-14 +5 = 21 款 → 12-15 +社区 1 → 12-16 +第一方《WRECK IT!》→ 12-17 +社区 1 = 24。**这些是团队/社区用工具链制作并提交 PR 上架的静态成品，不是运行时实时生成**；文章里的「游戏工坊」即仓库所称 **GameHub**（[agx.cool/#/gamehub](https://agx.cool/#/gamehub)，`site.json` 的 `lobbyUrl`）。
3. **文章说法核实【事实/文档】**：港大团队（HKUDS 组织简介为 `Data Intelligence Lab@HKU`，Hong Kong）✅；开源 ✅（MIT）；「24 款」✅（需限定：22 第一方 + 2 社区）；三款电路/遗传/汉字游戏 ✅（《点亮小镇》《开什么花》《拼出个字》都在仓库与第一方目录）；「答错→烧保险丝/拒收/扣灯笼」✅（本次实玩复现）；`npx --yes game-anything@latest init` ✅（npm 0.1.4，Node ≥20.10）；「四阶段：规划、制作、试玩检查、上架」**是简化说法**——当前是 Native/Guided 两模式，Guided 有 9 步、概念评审、源规则核对、六组 `ga verify` 检查、PR 上架，且 `ga-start` 是 Skill 不是旧版 CLI 子命令。
4. **原理一句话【事实】**：**一条「宿主 Agent 写代码 → Skills 给方法 → `knowledge.json` 把知识写成可判定规则 → 本地 Chromium 真输入试玩/盲玩/首看 → `ga verify` 分项验收 → `ga pack`/`ga publish` → PR 上架 GameHub」的链路**；同时每款游戏可暴露与浏览器共用规则的无头环境（Gymnasium/PettingZoo 适配），可当 AI 训练场。输入是**自然语言 brief/学习目标**（可附来源/规则原文），**没有看到 PDF/图片自动解析管线**；输出是**静态浏览器游戏**（plain HTML/JS、Phaser、Three.js；另有 Godot/Unity 导出到 web 的命令），支持中英双语与单 HTML 导出。
5. **评测与 benchmark【事实】**：有 `ga verify` 的**六组检查**（可玩/新手懂/风格/好玩公平/规则决定结果/可复现可训练）及独立评审会话（`review` / `art-review` / `blind`）、firstlook 模型裁判；`eval/` 有 38 个文件，含 `harness_ab`（有无 Harness 的配对生成 + 盲评）、`comparative`（Native vs Guided 盲看）、`agents`（6 个试点导出 + 随机/知情/学习策略）、`interview` 等**可复跑协议与脚本**。**但在本快照中未见公开的评测结果文件/排行榜**；README 的「Q-learning 0%→89%（64 个未见关卡，1536 局，随机 3%）」是官方自报的小示例【未复现】。CHANGELOG 自己写着 **“Known gap · Learning through play … Learning outcomes remain unverified”**——学习效果尚未验证是官方承认的缺口。
6. **实测结论【事实】**：当前网络下 **`agx.cool` 超时**（curl 12.1 s；Playwright 20 s 导航超时），`gameanything.cc` 各游戏子域 HTML/JS 返回 200，但静态资产仅 ~15–25 KB/s（例如 418 KB 的 `street-wide.webp` 需 16.9 s，406 KB 的背景图 20 s 只下到 371 KB），远程整包加载不现实。改用仓库同版本 `games/<id>` 本地静态服务（commit `e77034eb`）在 **1440×900、Chromium headless、Playwright 1.61.1** 下实测三款：**三款均 0 console/page error、全部通关**：
   - **《点亮小镇》**（电路）：21 次真实 DOM 点击通关到 24:00（点亮 58 个半小时、熔断 1 根保险丝、心情 8/16），熔断时界面精确解释「A 线电流 20 安，保险丝只有 15 安。最后一根稻草：洗衣店的暖气 8 安」；
   - **《开什么花》**（遗传）：30 次点击，7 周完成 4/4 单、0 次交错，红×白→4 株粉花、种子线订单要测交确认；
   - **《拼出个字》**（汉字）：28 次点击，14/14 块招牌、铜钱 238、灯笼 5/5、0 次错字；另做了故意选错「日+青」→「晴」，界面立即纠错并说明「学字时段，不灭灯笼」。
   - **真相声明**：操作由仓库自带的规则感知基线策略（`agents/informed.mjs` 思路，`window.GAME_RULES.target` 映射）驱动**真实按钮点击**，不是人类盲玩；**能证明「能玩、规则成立、反馈清晰、完成度高」，不能证明「好玩/学会了」**。
7. **对我们（GTL）的价值【推断】**：这是目前看到的**与我们最同构**的开源项目——同样讲角色分工、独立评审、试玩、验证、知识可追溯；它比 OhMyGame 更接近「质量门禁」。**可借鉴（不替换）**：把知识写成「来源 + 边界（exact/simplified/fictionalised）+ 误概念 + 机制 + 验证」的 `knowledge.json` 合同；概念否决清单与独立八项评分；`groundTruth` 的「去掉这条规则结果会不会变」消融 + 盲玩/firstlook/同输入重放；`harness_ab` 的盲评实验设计。**不能照搬**：Web-first、未提供 GTL 的版本级体验分 Δ / `user_verdict` / 连续无改进止损 / 每小时 tick 循环；仓库仅 17 天、v0.1.4、单一主力贡献者（`warren618` 234 commits，其余 ≤9）、CLI/Skills 近期高频重构。
8. **能帮「质变」吗【推断】**：**不能自动带来质变，但能直接对准「只出微调」的三个病因**——(a) 主假设预注册/单变量导致只敢改反馈层 → 用它的「概念否决 + 8 项独立评分 + 先重做概念再谈模板」；(b) 学习/规则只停留在文案 → 用 `knowledge.json` + `groundTruth` 消融（规则去掉后结果必须变）；(c) 自评 + 摆拍 → 用盲玩包、firstlook 只看截图、同输入重放、配对盲评。**它不解决**「版本间用户可感知 delta」与「体验分怎么算」——那仍要靠我们的 GTL 版本环与真人/用户裁定。**建议**：P0（0.5–1 天）把 4 个清单/模板映射进我们现有 `game-designer` / `game-qa-lead` / `playtest-protocol.md`；P1（1 天）选 1 个知识点做限时 `npx game-anything init` 对照试点（接受/终止标准见 §4.4）；P2（可选）拿我们已有 `v0.1.0` 前后版本做一次盲评 A/B，验证「质变」是否可测。

---

## 1. 项目速览（2026-12-23 CST 快照）

### 1.1 基本信息

| 项 | 值 | 来源 |
| --- | --- | --- |
| 仓库 | [`HKUDS/Game-Anything`](https://github.com/HKUDS/Game-Anything) · 主页 <https://agx.cool> · 口号 “Play Games. Learn Anything” | GitHub API |
| 组织 | `HKUDS`，组织名 **✨Data Intelligence Lab@HKU✨**，Hong Kong，94 个公开仓库 | GitHub API `/orgs/HKUDS` |
| 创建 / 最后推送 / 快照 commit | `created_at` **2026-12-06T05:12:35Z** · `pushed_at` 2026-12-23T07:36:24Z · `main` HEAD `e77034eb`（2026-12-23T15:36:20+08:00） | API / 本地 clone |
| Stars / Forks / Open issues | **9,115★** · 877 forks · 13 open（含 PR）· 27 watchers | API `/repos` |
| 许可 | **MIT**（根 `LICENSE`）；各游戏包自带 MIT `LICENSE`；第三方组件/素材见 2,860 行 [`THIRD_PARTY_NOTICES.md`](https://github.com/HKUDS/Game-Anything/blob/main/THIRD_PARTY_NOTICES.md) | 仓库 |
| 语言构成 | JavaScript 15.0 MB、CSS 0.90 MB、HTML 0.40 MB、Python 0.39 MB、C# 33.7 KB、Lua 12.6 KB、GDScript 5.3 KB、Shell 3.0 KB | API `/languages` |
| 仓库体量 | API `size` 410,673 KB（~401 MiB）；git 路径 **5,095** 条（`harness/` 1,634、`modes/` 1,293、`games/` 1,280、`integrations/` 594、`gamehub/` 88、`eval/` 38） | API tree / `git ls-tree` |
| npm / 运行要求 | `game-anything@0.1.4`，MIT，Node.js **≥ 20.10.0**；依赖含 `playwright`、`esbuild`、`sharp`、`parse5`、`@gltf-transform/*`、`draco3dgltf`、`meshoptimizer` | npm registry / `package.json` |
| Releases | 最近：**v0.1.4**（2026-12-21，Harness/Skills/MCP 重构；2 资产：`game-anything-0.1.4.tgz` 11.6 MB + `SHA256SUMS`）；v0.1.3（12-14，一行 npm 安装）；v0.1.2（12-14，Native/Guided） | API `/releases` |
| 贡献者 | `warren618` 234 commits；`XAE-A-Xii` 9；`Flolu82`/`Wait-Again`/`HEOJUNFO`/`Chen17-sq`/`TAN-Yiyang` 各 5；`chaohuang-ai`/`shiwng`/`SrCortez` 各 4 | API `/contributors` |
| 文档 | `README.md`（英/中/土/巴葡/韩）、`harness/README.md`、`integrations/HOSTS.md`、`integrations/roles/README.md`、`CONTRIBUTING.md`、`CHANGELOG.md` | 仓库 |

### 1.2 一句话定位

**把主流编程 Agent 变成「游戏工作室」的 Harness**：Agent 负责想和写，`ga` 负责把「安装、规格、模板、试玩、验证、打包、上架」变成可执行的命令和证据；Skills 负责给方法，GameHub 负责展示与分发。**不是云端一键生成器，也不是替代 Godot/Unity 的引擎**。

### 1.3 文章说法逐条核实

| # | 文章说法 | 判定 | 我们的核对依据 |
| --- | --- | --- | --- |
| 1 | 港大团队开源 Game-Anything | **属实** | GitHub 组织 `HKUDS` 名称为 `Data Intelligence Lab@HKU`，Hong Kong；仓库 MIT 开源 |
| 2 | 配套「游戏工坊」收录 24 款网页游戏 | **属实，需限定** | 仓库当前 = **22 款第一方**（`gamehub/catalog.config.json`）+ **2 款社区**（`registry.json`）= 24；README 的「22 款」只数第一方；「游戏工坊」在仓库中叫 **GameHub**（`agx.cool/#/gamehub`）。因 `agx.cool` 在本网络超时，**未现场核对页面实时计数**，24 来自仓库配置与登记表 |
| 3 | 24 款全部可在浏览器直接运行 | **基本属实** | 均为静态 web 包；直连 `circuits/genetics/hanzi/sorter.gameanything.cc/...` 均返回 200；但本网络下资产 15–25 KB/s，**远程整包加载过慢**；本地同版本包 3/3 正常运行 |
| 4 | 实测了电路、遗传、汉字结构三款 | **属实** | 对应《点亮小镇》（`circuits`）、《开什么花》（`genetics`）、《拼出个字》（`hanzi`），均在第一方目录且有独立知识文件 |
| 5 | 答错导致烧保险丝 / 拒收 / 扣灯笼，界面按学科规则反馈 | **属实** | 本次实玩截图 `02`（保险丝熔断归因）、`04`（红×白→粉花）、`08`（晴≠清纠错）与文章描述一致；具体每局数值随种子/操作不同，不逐局核对文章数字 |
| 6 | 自制需 Node 20.10+ / npm；`npx --yes game-anything@latest init`；安装器配好无头浏览器、独立 Python、音频工具 | **属实** | `package.json` `engines.node >= 20.10.0`；npm 最新 0.1.4；README 快速上手与 v0.1.3 发布说明；安装中断可重跑 |
| 7 | 官方流程四阶段：规划、制作、试玩检查、上架；用 `ga-start` 提示词 + `ga verify my-game --details` | **基本属实，是简化说法** | `ga-start` 是 38 个 Skills 之一；当前分 **Native**（直接做）与 **Guided**（概念→风格→灰模→切片→人审→检查→打包→上架，共 9 步）；`ga verify --details` 存在，实际是六组检查；文章没提 38 Skills / 31 角色卡 / 独立评审会话 / `eval` |
| 8 | （文章未说）用了什么模型/框架 | **补充** | 模型无关：宿主是什么模型就用什么模型；`modes/routing.json` 默认 `guided`，仅 `gpt-6.3-astra` 别名默认 `native`；仓库自带 eval 脚本以 Codex 的 `gpt-6.3-astra` / `gpt-6.2-sol` 为实验对象（不是产品依赖） |

### 1.4 24 款游戏构成与时间线（为什么文章是 24、README 是 22）

| 日期 | 事件 | 累计上线 |
| --- | --- | ---: |
| 2026-12-06 | 首次发布：`ga` 工具链、智能体接口、16 款首发游戏 | 16 |
| 2026-12-14 | 新增 5 款《飞进梵高的画》《章鱼唱给你听》《山谷邮差》《三只玻璃瓶》《09 号中继站》 | 21 |
| 2026-12-15 | 社区游戏《门诊调度室》（`os-clinic`，Wait-Again）登记进 `registry.json` | 22 |
| 2026-12-16 | 第一方《WRECK IT!》（TAN-Yiyang）进第一方目录 | 23 |
| 2026-12-17 | 社区独立仓库《Goldfish in the Machine》（`ai-under-the-hood`，Matzo02）登记 | **24** |

- **【事实】** `gamehub/catalog.config.json.firstParty` = 22 项；`registry.json.games` = 2 项（`os-clinic`、`ai-under-the-hood`）；`games/` 目录共 24 个包（含技能示例 `sunset-run` 与 `os-clinic`，不含独立仓库的 `ai-under-the-hood`）——**目录数 ≠ 上线数，24 是「GameHub 上线数」口径**。
- **【事实】** 10 个学科领域：数学/AI/CS、交通与城市规划、物理与工程（6 款）、生命科学与医学（4 款）、化学与材料、地球科学、社会科学与心理学、语言与语言学、设计与艺术（3 款）、商业与经济。每款包里有 `ga.json`、`design/knowledge.json`、`design/levels.json`、`game/`、`agents/informed.mjs`、多语言 `i18n/`、`store/` 商店素材。
- **【推断】** 文章说「24 款」取自 GameHub 当前总数；README 正文写「22 款」是只列第一方。两者不矛盾，引用时需带口径。

### 1.5 名称混淆：HKUDS/Game-Anything ≠ AetherLabsAI/GameAnything

| 维度 | **HKUDS/Game-Anything**（本文主角） | **AetherLabsAI/GameAnything**（勿混淆） |
| --- | --- | --- |
| 做什么 | 把**学习目标/知识点**做成知识写进规则的浏览器游戏；兼做 AI 训练环境 | 把**照片/视频/小说/电影/记忆**变成已有游戏的**可玩改编/mod** |
| 仓库 | `HKUDS/Game-Anything`（9,115★，MIT，JS，2026-12-06） | `AetherLabsAI/GameAnything`（301★，Apache-2.0，Python，2026-11-23） |
| 论文 | **未找到论文**；`CITATION.cff` 仅软件元数据（title=Game-Anything, version 0.1.4, authors=Game-Anything contributors） | **arXiv [2611.29238](https://arxiv.org/abs/2611.29238)**《GameAnything: From Any Inspirations to Playable Game Worlds》（Wenyi Wu 等 8 人，2026-11-22）+ `GameAnything-Bench`（125 Construction + 80 Editing tasks / 14 games） |
| 证据 | README 无 arxiv/paper 字样；仓库树无 `paper` 目录 | 其 README 头部直接挂 arXiv 徽章，引用块 `eprint = {2611.29238}` |

> **【事实】** WebSearch 摘要曾把 arXiv 2611.29238 混到 HKUDS 头上；核对外链、作者与 README 后确认是两家项目。**引用时不要在 HKUDS 名下写这篇论文。**

---

## 2. 原理拆解：知识点如何变成网页小游戏

### 2.1 分层结构（仓库里都有什么）

| 层 | 路径 | 作用【事实】 |
| --- | --- | --- |
| 宿主 Agent | 外部 | 真正读需求、写代码、做设计决定。安装后写入 `AGENTS.md`、`CLAUDE.md`/`GEMINI.md`（一行 import）与 `.agents/skills`、`.claude/skills`、`.codebuddy/skills` 技能副本；保留已有指令 |
| 专业 Skills | `integrations/skills/`（**38** 个） | 每个一个 `SKILL.md`：`ga-start`、`ga-game-design`、`ga-domain`、`ga-review`、`ga-blind-playtest`、`ga-playtest-research`、`ga-qa`、`ga-art-direction`、`ga-art-review`、`ga-animation`、`ga-audio`、`ga-level-design`、`ga-economy-balance`、`ga-ux-flow`、`ga-engine-godot`、`ga-engine-unity`、`ga-threejs`、`ga-build`、`ga-release`、`ga-mod`、`game-anything`、`game-tools` 等 |
| 角色卡 | `integrations/roles/`（**31** 个角色） | 制作人/游戏总监/系统策划/关卡/叙事/数值/UX/领域专家/美术总监/概念美术/2D/3D/材质/绑定动画/技术美术/VFX/UI/音效/作曲/配音/玩法程序/引擎工具/RL 环境/构建发布/QA/试玩研究/无障碍/本地化/商店营销/社区经理 |
| `ga` CLI + MCP | `harness/cli/`、`harness/core/`、`harness/tools/` | 安装/初始化/推进/本地服务/试玩/截图/验证/打包/发布；MCP 提供 `play_game`（Playwright 真输入，桌面/手机模拟、点击/键盘/拖拽、返回可见文本、`data-ga-state`/`window.__GA__.state()`） |
| 创作模式 | `modes/native/`、`modes/guided/` | Native 从空目录直接做；Guided 先问清→定风格→概念评分→套模板/起步→灰模→切片→人改→`ga verify`→打包→上架。`modes/routing.json` 默认全局用 `guided` |
| 知识/规格 | 项目内 `design/knowledge.json`、`design/levels.json`、`requirements.json`、`env-card.md` | 决策规则表（带来源/边界/误概念/机制/验证）、关卡节拍与规则映射、冻结需求、智能体环境卡 |
| 素材/模板 | `modes/guided/templates/`、`style-packs/`、`starters/`；`harness/reuse/` | 2D 类型模板（每个 3 套画风）、3D 起步、84 个离线素材（13 类）、可编辑组件/复用源码（GameHub 素材库、`ga reuse`/`ga kit`） |
| 输出/目录 | `games/*/game/`、`gamehub/` | 静态 web 游戏（plain/Phaser/Three.js 等）；`gamehub` 大厅与每游戏独立源；`ga export` 单 HTML / ZIP；`ga build` 导出 Godot/Unity 到 web |
| 评测/研究 | `eval/`（38 文件） | `harness_ab/`、`comparative/`、`agents/`、`interview/`、`octave/`、`guided/`、`native/` |
| 智能体 API | `harness/agent-api/`（JS/Python） | 规则共用：`reset`/`step`、观察/动作/奖励、`train`/`held-out` split；随机、贪心、Q-learning、PPO 基线；`ga env` / `ga arena` / `ga window` / `ga runcard` |

### 2.2 输入形态：一句话 + 可选来源（没有文档解析管线）

- **主要输入【事实】**：自然语言 brief/学习目标。README：「用一句话说出你想学什么」；`ga start <dir> "<request>" --mode native|guided` 保存原话到 `requirements.json.userWords`，要求保留逐字原话。文章里的模板：`用 ga-start 做一个关于 [知识点，如「串联分压」] 的网页游戏…输赢由 [学科规则] 决定，出处写进知识文件…先玩前两分钟，按反馈改两三轮，最后跑六项检查`。
- **来源/规则【事实】**：`ga-domain` skill 要求**Agent 自行检索并引用权威来源**（教材/标准/法规/数据集），写入 `design/knowledge.json`；URL 来源要保存法典/开放许可的 UTF-8 摘录到 `design/sources/`，并登记到 `requirements.json.ruleSources`；独立 reviewer 核对版本、位置与原文（`qa/source-review.json`）。三款实测游戏的知识文件都带 `source`/`sources`/`boundary`/`misconception`/`mechanic`/`verification` 字段（例：电路遵守 OpenStax《University Physics》§9.4/10.2/10.3；汉字遵守《说文解字》《通用规范汉字表》）。
- **输入边界【推断】**：**没看到**自动读 PDF/扫描教材/图片生成游戏的专门管线、OCR 或文档切分器；宿主 Agent 可以在对话里接收用户贴的文本/链接/资料，但落地靠 Agent 自己消化并写进规则表。与「上传一本教材 → 自动出 24 关」是两回事。
- **环境要求【事实】**：Node.js ≥ 20.10 + npm；`npx --yes game-anything@latest init` 初始化工作区（Chromium、Skills、宿主配置；完整环境 `game-anything setup .` 另配 Python 音频/Gymnasium/FFmpeg，Windows 需 Git Bash/WSL）；也可以 `git clone` + `npm install` + `node harness/cli/ga.mjs`。

### 2.3 生成 pipeline（Guided 主路径）

| 阶段 | 做什么 | 关键产物/证据 |
| --- | --- | --- |
| 0. 安装 | `npx --yes game-anything@latest init` 或 `bash scripts/install.sh <workspace>` | 38 Skills、AGENTS/CLAUDE/GEMINI 指令、`ga`、MCP、Chromium；`ga doctor --require-browser` |
| 1. 问清楚 | 只问一轮：玩家核心动作、原创设定、模板、画风、设备、语言 | `requirements.json`（原话+冻结需求）、`design/knowledge.json`（决胜负的规则+出处）；`ga spec-check --lint` |
| 2. 概念（先于模板） | 7 步活动优先推导 → 22 hooks / 11 视角 → 8 项测试；≥3 个概念草稿；**独立 reviewer 按八项标准打分**；两类硬否决：**Stepper**（一步步照做/屏幕教下一步）、**Reader**（主要读文字点选项）；另有 Ablation/Outside the loop/Number go up/违背用户原话否决 | `design/concept.md`、评分过线的概念卡；owner 选一个 |
| 3. 定风格 | 先出关键画面/风格样图，按目标设备/语言看；艺术方向、UI、无障碍、本地化介入 | 主视觉 + 风格包/模板：`ga checkpoint <dir> style`；owner 确认 |
| 4. 套模板/起步 | `ga init --adopt ... --template room-management` 或 3D 起步；玩法/画风/学科可分开选（同一模板 3 套画风） | 可运行骨架、i18n、重启/暂停/触屏控制 |
| 5. 灰模（前两分钟） | 用真实输入玩前两分钟：目标能否看懂、第一步做什么、一个选择有没有可见后果 | `ga checkpoint <dir> greybox`；`ga serve` / `play_game` |
| 6. 完整切片 | 开场/中段/结局、美术、重玩理由；人机改 2–3 轮；`--try` 真实输入试玩；`--against` 同输入重放对比编辑前后 | 可玩版本、`qa/shots/*`、`qa/sessions/*` |
| 7. 独立评审 | `ga session review|art-review|blind <game> --host <host> --run --trusted-package`（新会话，builder≠reviewer）；盲玩包 `ga blind-pack`；firstlook 只看开场/首输入截图回答 about/goal/firstAction/confirmed/nextAction | `qa/review.json`、`qa/firstlook.json`、盲玩记录；证据绑定 `buildDigest`，改动即失效 |
| 8. 验收 | `ga verify <dir> --details`；社区上架用 `--profile portfolio --level basic`，公开机器检查用 `level auto`；高级 Harness 默认六组 | `qa/verification.json`（+ `qa/subsets/*`） |
| 9. 打包/上架 | `ga pack`（商店封面/GIF）、`ga export`（ZIP/单 HTML，离线完整玩通）、`ga publish` 写登记 → PR 到仓库 → GameHub 上线 | `store/*`、`gamehub` 条目、`registry.json` 或第一方目录 |

**Native 模式差异【事实】**：不强制问卷/概念阶段，从空目录直接由宿主 Agent 决定规则、引擎、画面与声音；仍共用 `ga verify` 和独立试玩。`ga start ... --mode auto` 读 `--model`/`GA_MODEL`/`CODEX_MODEL`，只有 `gpt-6.3-astra`/`6.3-astra` 走 Native，其余默认 Guided。

**宿主与评审【事实】**：README 表格列出自带自动评审的宿主：Codex、Claude Code、WorkBuddy、Gemini CLI、Antigravity CLI、DeepSeek Harness；可当模型裁判（firstlook/视觉评审）的：Codex、Claude Code、Gemini CLI、Antigravity CLI。Cursor、OpenCode、GitHub Copilot、nanobot 可做游戏但需手动评审。**注意**：模型裁判/自动评审需要相应 CLI 或 API 可用，不是零配置必然跑通；我们本次未调用任何模型评审。

### 2.4 输出形态与代码结构（以三款实测游戏为例）

| 维度 | 事实 |
| --- | --- |
| 运行时 | 纯静态浏览器包：`game/index.html` + `style.css` + `rules.js` + `ga-kernel.js` + `main.js`（+ `i18n.js`/`audio.js`/`assets`）；`engine: plain` 也支持 Phaser/Three.js，另可 `ga build` 导出 Godot/Unity 到 web |
| 规模 | 三款包在仓库中分别 20 MB / 18 MB / 25 MB（含 `store/` 商店封面、i18n、素材）；运行时代码 `main.js` 1,298 / 746 / 775 行，`rules.js` 416 行（circuits）等——**不是模板拼出的几十行 demo，是完整游戏** |
| 双语/设备 | 中英双语（`?lang=zh-CN` / `?lang=en`），目标桌面 1280×800 + 手机 390×844；截图用 1440×900 也能自适应 |
| 规则/知识绑定 | `design/knowledge.json` 的每条规则 K1… 带 `source`、`boundary`（exact/simplified/fictionalised）、`misconception`、`mechanic`、`verification`、`transfer`；`agents/informed.mjs` 是只看公开观察+合法动作的「懂规则基线」，`agents/ablated.mjs` 做规则消融；`ga.json.env` 暴露观察/动作/难度/种子，供无头训练 |
| 单 HTML | `ga export` 可导出单 HTML 或 ZIP，交付前离线完整玩通并写回执（README v0.1.4） |
| 分发 | GameHub 每款游戏独立子域 + 静态入口；`ga pack` 生成封面/商店素材；`ga mod` 还能给 Minecraft/文明 6/天际线/Stardew 等做「增强 Mod」 |

### 2.5 验收与「六项检查」到底查什么

`ga verify` 的分项（`harness/README.md`，【事实】；普通浏览器游戏可在 `ga.json` 声明 `play` 路线，不必实现智能体 API；高级 Harness 才要求 `env`/`mastery`）：

| 检查组 | 子项（证据来源） | 一句话 |
| --- | --- | --- |
| 打得开、玩得起来 | `launch`、`render`、`input`、`controls`、`restart`、`coreLoop`、`i18n`、`feel`、`a11y` | 真启动、真输入、能到结局并能重开；键盘/触屏/重开/本地化/反馈/无障碍量测 |
| 新手知道怎么玩 | `onboarding`、`readability`、`copy`、`firstlook`、`blind`、`ux`、`notext` | 开场目标、第一步、隐藏文字后的提示、触控目标、盲玩/首看回答 |
| 选定的风格好看 | `art`、`assets`、`anim`、`world`、`life` | 与美术目标/参考板比较、动画、场景/角色是否对操作有反应、素材版权 |
| 好玩也公平 | `outcome`、`difficulty`、`blind`、`dominance`、`coverage` | 结局分布、随机 vs 知情基线差距、盲玩、有没有一招通吃、声明内容是否真被用到 |
| 结果由领域规则决定 | `groundTruth` | 规则有出处；「去掉这条决定结果的规则 → 结局会不会变」消融；学习声明需 5 次可比重放 + 前测/迁移问题 |
| 能复现、智能体能训练 | `determinism`、`env`、`mastery` | 同种子同动作可复跑；环境接口可用；留出任务上胜过固定基线 |

- **严格程度【事实】**：高级 Harness 默认跑全套并报告 `NOT_RUN`；`portfolio --level basic` 是社区安全/许可/可玩性门槛；`level auto` 是公开机器检查（要求 `zh-CN` + `en`）；「公开上架需要独立需求评审、视觉评审、盲玩与维护者证据并绑定当前 `buildDigest`」。`ga verify` 通过 ≠ 好玩/学会了——它自己的文档把 `mastery`/`blind`/`firstlook` 列为需外部评审或模型宿主的项。
- **我们未跑 `ga verify`**：需装 npm 依赖与验证浏览器，不在本次只读调研范围；以上是文档/代码级核对。

### 2.6 评测 / Benchmark：有什么、没有什么

| 有【事实】 | 没有/未公开【事实/未复现】 |
| --- | --- |
| `eval/harness_ab/`：同一套冻结 Harness、同一模型（脚本默认 `gpt-6.3-astra`/`gpt-6.2-sol`）配对生成「有/无 Harness」游戏；分离 2 个 briefs（`counterweight-wharf`、`gel-booth`），自动截 9 张图、回放、环境 worker、盲评 rubric 6 项（opens/newcomer/looks/fun/domain/trains）；支持 `--prepare-only` 离线演练 | 仓库中**没有**公开的评测结果 JSON / leaderboard / 统计报告；`eval/README` 只给运行命令与协议。是否已跑过正式配对研究、结果如何，仓库未披露 |
| `eval/comparative/`：Native vs Guided 的盲评协议（`roster.json` 2 个 briefs：`tide-glider`、`pulse-garden`；`watch.py` 分有声/静音/手机观看，先看无声再看有声，解盲前记偏好/平局） | 只有 2 个 pilot 案例，官方 README 自承「pilot is a pipeline check，不代表所有品类」 |
| `eval/agents/`：冻结 `benchmark-suite.json`（6 个试点导出：`card-duel-resistance/pooling`、`action-rpg-moment/area`、`city-builder-stormwater/settling`），含随机/知情/PPO/搜索基线与留出任务；`ga arena`/`ga window`/`runcard` | 仅 6 个模板试点；多数首发游戏没有公开的 mastery 结果；README 的 Q-learning 0%→89% 只是 `market` 小例子，非 24 款游戏整体 |
| `eval/interview/`（kickoff 澄清问题案例）、`eval/octave/`（OCTAVE 裁判适配）、CI `verify-games.yml`、`.github/reviewed-policies.json` 白名单 | **没有 HKUDS 的学术论文 / 同行评审**；CHANGELOG 明确写「Learning through play … Learning outcomes remain unverified」 |

**怎么理解「24 款」的评测含义【推断】**：24 款是**经过人工/社区维护 + 仓库级验收登记**的展示集（有 `knowledge.json`、`levels.json`、i18n、store 素材、informed 策略），不是「模型一次生成 24 款都成功」的批量基准。它证明的是「这条 Harness 能稳定产出可展示作品」，不是「每款都能在 8 分钟内教会学生」。

### 2.7 开源了什么、许可证与商用条件

- **开源范围【事实】**：`ga` CLI、平台内核、38 Skills、31 角色卡、Native/Guided 工作流、类型/风格/引擎模板、84 个离线素材与复用组件、24 款游戏源码（含知识文件/关卡/测试策略/商店素材；其中 1 款为独立仓库登记）、GameHub 建站与登记脚本、评测脚本与协议、无头 agent API（JS/Python 客户端 + 基线）、`ga verify` 检查套件。
- **许可【事实】**：根 `LICENSE` 与各游戏 `LICENSE` 均为 **MIT**（Copyright 2026 Game-Anything contributors）→ 允许商用、修改、分发、闭源集成，需保留版权与许可声明。`THIRD_PARTY_NOTICES.md`（2,860 行）逐一列出随包组件条款：Three.js r187（MIT）、Earcut（ISC）、Phaser 4.2.1（MIT）、字体（OFL）、CC0 素材等；`games/*/game/assets/...` 下另有 `CC0.txt`/`OFL.txt`/`art-cc0.txt`。
- **商用要留意【推断/事实】**：
  1. MIT 只覆盖代码与仓库内明确授权的素材；**第三方素材、字体、生成服务**（Meshy、Nano Banana 3、Seedance、MiniMax 等可选 provider）各有自己的条款/Key/额度，商用前逐项核对；`THIRD_PARTY_NOTICES` 明确「组件保留各自条款；独立游戏里附许可证文本」。
  2. 24 款游戏各有 `LICENSE`（MIT）与素材 provenance；若要直接复用某游戏的美术/角色，需保留其 `CC0.txt`/`OFL.txt`/署名与上游声明。
  3. MIT 不包含「Game-Anything / AGX」名称与 logo 的商标授权（通用法务常识，仓库未单独声明【推断】）。
  4. 未看到付费墙/商业版；AGX 是公开站点，GameHub 免费、免注册。**但 `agx.cool` 可能依赖第三方托管/生成服务，长期 SLA 未知**。

---

## 3. 实测记录（Playwright 本机实玩）

### 3.1 测试环境、可达性与方法（先看局限）

- **环境【事实】**：macOS 12.7.6（x86_64）、Node v22.19.0、Playwright 1.61.1（Chromium headless）、视口 **1440×900**、`locale=zh-CN`、`?lang=zh-CN`；仓库浅克隆 `/tmp/ga_src`（commit `e77034eb`），本地 `python3 -m http.server 8765 --bind 127.0.0.1` 服务 `games/`；**不付费、不登录、不绕过**。
- **远程可达性【事实】**：
  - `https://agx.cool/#/gamehub`：curl 12.1 s 超时；Playwright `domcontentloaded` 20 s 超时；DNS `43.129.251.250`。→ **「游戏工坊」大厅本体在本次网络下打不开**，无法核对页面实时卡片数与在线状态。
  - `circuits/genetics/hanzi/sorter.gameanything.cc/game/index.html`：均 HTTP 200，HTML/JS 能返回；但静态素材慢：`circuits/.../bg-wide.jpg` 41 KB/2.80 s（14.8 KB/s）、`circuits/.../main.js` 65 KB/3.81 s（17.1 KB/s）、`hanzi/.../street-wide.webp` 418 KB/16.94 s（24.7 KB/s）、`genetics/.../bg-wide.jpg` 406 KB 在 20 s 时只收 371 KB 超时（~18.5 KB/s）。
  - 远程 `circuits` 用 `domcontentloaded` 打开等 6 s：标题/HUD 出现、控制台 0 error，但场景全空、15+ 张素材请求挂起（证据截图 [`00-remote-circuits-stalled.webp`](shots/00-remote-circuits-stalled.webp)）。→ 切到**仓库同版本游戏包本地服务**，与线上同源代码/素材，差异只在网络。
- **操作方式（透明披露）**：三款均读取公开 state/合法动作，用仓库自带**规则感知基线**（`games/<id>/agents/informed.mjs` 同思路；`hanzi` 用 `window.GAME_RULES.target()` 的目标部件映射）决定下一步，**全部通过页面真实 DOM 按钮点击**（`data-ga-action`，不含直接改状态或跳步）；页面内的 `window.__GA__.state()/legalActions()/status()` 只用于读状态与打印证据。**这是「自动代理实玩」而非人类盲玩**：用于验证可玩性、规则与反馈，不用于给「趣味性/学习效果」下真人结论。
- **证据**：原始动作日志、时间、指标见 [`play-evidence.json`](shots/play-evidence.json)；三款全程 **0 console error / 0 pageerror**。

### 3.2 《点亮小镇》（`circuits` / Light the Town）——电路

- **知识目标【事实】**：电压电流关系、串并联、守恒、保险丝选型（`knowledge.json` K1–K4，引用 OpenStax《University Physics》）；玩法是 18:00–24:00 给三路电线（A/B/C）接店铺与灯串，每半小时结算，超过保险丝额定即熔断；C 线 19:30 才开通，部分店铺有「大电器晚开」的隐藏峰值；只有电线够粗才能换大保险丝。
- **实测【事实】**：打开即看到教练提示「点『并联挂上』，把奶奶家接到 A 线」，A/B 线标识、电阻/电器时段卡片、半点的时钟、小镇心情 16/16、全镇 0/70 安。用 21 次点击（挂/串/换保险丝/修保险丝/快进）通关：**24:00 仍亮灯**，点亮 58 个半小时、**烧断 1 根保险丝**、心情 8/16、总电流 23/70 安；耗时约 16.7 s（含固定等待/截图）。截图：[`01-circuits-opening.webp`](shots/01-circuits-opening.webp)、[`02-circuits-overload.webp`](shots/02-circuits-overload.webp)、[`03-circuits-win.webp`](shots/03-circuits-win.webp)。
- **亮点【事实】**：熔断反馈不是「失败了」而是因果解释——「砰！A 线电流 20 安，保险丝只有 15 安。最后一根稻草：洗衣店的暖气 8 安。」；线缆/保险丝/店铺/人物都有清晰状态，夜 town 美术统一、中文字体与信息层级稳；B 线/ C 线容量差异、电线粗细限制保险丝都在 UI 可见；重开/下一晚可见。
- **可挑之处【推断】**：一局约 8 分钟，规则密度偏高（前 2 分钟信息量大）；对初中生是否友好需真人测试；我们按知情策略玩所以未体验「乱接会怎样」的挫败节奏（可以在下一轮做无策略/错误策略对照）；截图里 22:00 之后有些信息（如私人暖气）只在结算/气泡出现，需要玩家主动读。

### 3.3 《开什么花》（`genetics` / What Will Bloom）——孟德尔遗传

- **知识目标【事实】**：不完全显性（红花 CC × 白花 cc → 粉花 Cc）、分离、自由组合、隐藏隐性、测交、连锁与重组（K1–K6，引用 OpenStax Biology 2e / Griffiths 等）；玩法是花店接 4 单（粉花、矮株、连锁双胞胎、种子线），在周数与 3 次交错限制内培育并交付。
- **实测【事实】**：开场是温室水彩插画 + 包阿姨订单卡「粉色·平滑花瓣」+ 教练对话；点「白雪」→ 点「红宝」杂交，**第 2 周长出 4 株粉花**（「红配白，长出了四株粉色小苗！」），交付后进入第 2 单矮株（隐性纯合）、第 3 单连锁相（ada/ida 标签），第 4 单种子线（象牙白·高·后代全一样，需证明纯合）；**30 次点击、第 7 周完成 4/4 单、0 次交错、reward 1**；约 32.1 s。截图：[`04-genetics-cross.webp`](shots/04-genetics-cross.webp)、[`05-genetics-seedline.webp`](shots/05-genetics-seedline.webp)、[`06-genetics-win.webp`](shots/06-genetics-win.webp)。
- **亮点【事实】**：植物有编号/亲本/表型标签、可「自己授粉/交给客人/做堆肥/放回去」；四单从「红白→粉」一路到「测交/连锁/种子线」，规则分层非常清楚；角色表情/场景/结算群像完成度高；错误订单当场拒收且 12 粒种子里出现矮株的设定把「基因型 vs 表型」讲成了可玩后果。
- **可挑之处【推断】**：单局信息密度是三款里最高的（连锁相/测交标签需要读），对没有遗传学基础的玩家，前 2 分钟靠教练提示；我们按知情策略玩，未盲测「新手看不看得懂」；截图 `05` 中大量同色花靠标签区分，视觉上略拥挤。

### 3.4 《拼出个字》（`hanzi` / Piece by Piece）——汉字结构

- **知识目标【事实】**：形声字（形旁表义、声旁表音）、会意字（两个表意部件合成）、六书；以 2013 年《通用规范汉字表》判定是否为标准字，引《说文解字》。玩法是集市写字摊：早市/午市/黄昏/晚市四个时段，按「意思 + 读音」从部件架选两块拼字，错误或客人走掉会灭灯笼；「学徒/伙计/掌柜/名家」四档难度。
- **实测【事实】**：默认档（伙计）目标 11 块招牌、5 盏灯笼。先用**故意错误**：清茶订单点「日 + 青 → 晴」，界面显示大字「晴」与「这写的是『晴』（晴天），不是我要的！」、「日 + 青 → 晴 qíng / 晴 qíng · 晴天 / 学字时段，不灭灯笼」，随后自动清空——错误反馈与教学提示同时到位。干净重放 **28 次点击、14/14 块招牌（目标 11）、铜钱 238、灯笼 5/5、0 次错字/走客**。截图：[`07-hanzi-opening.webp`](shots/07-hanzi-opening.webp)、[`08-hanzi-wrong.webp`](shots/08-hanzi-wrong.webp)、[`09-hanzi-dusk.webp`](shots/09-hanzi-dusk.webp)、[`10-hanzi-win.webp`](shots/10-hanzi-win.webp)。
- **亮点【事实】**：水墨街景 + 角色 + 纸墨部件架 + 挂招牌进街景的成长感，是三款中最「像个完整小游戏」的；会意段（休/明/林/炎/尖）用「两个意思合成」并引《说文》，把汉字讲法变成了玩法；结算页列 14 个招牌 + 评级「神·一块都没写错」，重玩/加难度/复制战绩齐全。
- **可挑之处【推断】**：目标字表 25 个（`DATA.targets`），重玩几次后会背答案→需靠难度档/随机顾客池延寿；音旁「近似表音」的例外（工→扛）对二语学习者门槛不低；我们按目标映射通关，没测真实认字学习效果。

### 3.5 横向评估（自动代理实玩视角，非人类盲测）

| 维度 | 点亮小镇（电路） | 开什么花（遗传） | 拼出个字（汉字） |
| --- | --- | --- | --- |
| 打开 / 报错 | ✅ 本地 0 error；远程 200 但资产慢 | ✅ 0 error；远程 200 但资产慢 | ✅ 0 error；远程 200 但资产慢 |
| 玩法清晰 | 4/5（教练一句提示 + 电表/容量显示） | 4/5（订单卡 + 标签 + 教练气泡） | 5/5（「意思槽/读音槽」+ 提示直接说先点哪块） |
| 知识→规则 | 5/5（欧姆定律/串并联/保险丝决定输赢） | 5/5（显性/隐性/测交/连锁决定交付） | 5/5（形旁/声旁/会意决定能否出字） |
| 反馈与纠错 | 5/5（熔断归因到「最后一根稻草」） | 4/5（拒收/接受即时；部分原因在卡片里） | 5/5（错字直接指出写成了什么 + 是否扣灯笼） |
| 美术/完成度 | 5/5（夜镇、人物、灯串、结算） | 5/5（水彩温室、群像、立绘） | 5/5（水墨市井、招牌入景、结算印章） |
| 难度/重玩 | 中高，约 8 分钟；有重开/下一晚 | 高，约 8 分钟；4 单+周数/交错 | 中，约 8 分钟；4 档难度+25 字池 |
| 本次结果 | 24:00 通关，58 半小时、1 熔断、心情 8/16 | 7 周 4/4 单，0 交错 | 14/14 招牌（目标 11），0 错字 |
| 适合谁 | 初中物理电路/串并联 | 初高中生物遗传 | 汉字/语言学习者、语文课堂 |
| 总体评价【推断】 | **高完成度教育小游戏**；规则-反馈闭环好 | **高完成度**；知识密度最高、最像「专业模拟」 | **高完成度**；最易上手、最像休闲经营 |

**实测总结【事实/推断】**：三款都达到了「可以直接给用户玩」的完成度，**不是 demo 拼装**；它们共同点是把知识点变成**输赢条件**而不是答题卡，并用**教学时段/教练/错因解释**降低门槛。**未验证**：真人新手是否看得懂、是否真的学到（缺前测/后测/对照与真人样本）。

---

## 4. 与我们的游戏团队（GTL）对比、可借鉴与「质变」判断

### 4.1 同构对比：GTL v1.0 / v2.0 方向 vs Game-Anything

> GTL 侧事实来自 `docs/workflows/game-team-loop.md`、`docs/game-team/retro/2026-12-20-user-critique.md`、`docs/experience/2026-12-23-ohmygame-adopt.md`；Game-Anything 侧见上文。

| 维度 | GTL（我们） | Game-Anything【事实】 | 关系 |
| --- | --- | --- | --- |
| 目标 | **同一品类/项目持续迭代**，按小时 tick、按版本交付，用户一眼判断正反馈 | **把一个知识点/创意做成可玩、可验、可上架的 web 游戏**（批量作品集） | 互补：一个是版本环，一个是单作品生产线 |
| 流程 | S1 市场→S2 策划→S3a/b 美术→S4 程序→S5 QA→S6 美术复评→S7 玩家复盘→S8 发布；9 stage/版 | 安装→问清→概念（3 选 1、独立评分、否决项）→定风格→模板→灰模→切片→人改→独立评审/盲玩→`ga verify`→打包/PR；Native 可选 | GA 的概念阶段与独立评审比我们更细；我们的版本环/止损比 GA 完整 |
| 角色 | 7 个 role agents + 确定性调度 + 用户最终裁定；一任务一角色，实现者不自审 | 31 张角色卡 + 独立 reviewer 会话（`review`/`art-review`/`blind`）+ owner 接受；**不强绑多 Agent 并发，一人可兼多角色**（README 明说「One person or host can take several production roles」） | 我们治理更硬；GA 角色卡更全、单会话也能用 |
| 知识/规则 | 偏市场/玩法/体验；无「教材规则→可判定状态」的通用合同 | `design/knowledge.json`：来源/边界/误概念/机制/验证/迁移；`ga-domain` 源核对；`groundTruth` 消融 | **最值得直接抄的合同**（尤其做教育/机制类游戏时） |
| 独立评审 | QA + 美术复评 + 红队（止损触发）；S7 体验分由 LLM 模拟 5 类玩家 | 独立会话 review/art-review/blind、firstlook 模型裁判、盲玩包、源评审；证据绑定 buildDigest | GA 玩法层可执行检查更细；我们缺「只看截图的 newcomer 测试」和「盲玩包」 |
| 验证 | headless 0 ERROR、smoke、autoplay、GPU 性能、截图/GIF、回归；OhMyGame follow-up 加了 `playtest-protocol.md` | 六组 `ga verify` 子项 30+（launch/input/controls/restart/coreLoop/feel/a11y/onboarding/readability/copy/firstlook/blind/ux/notext/art/assets/anim/world/life/outcome/difficulty/dominance/coverage/groundTruth/determinism/env/mastery）；基本/auto 分档 | 我们强在引擎性能与真实构建；GA 强在**玩法/教学/公平性**的结构化检查 |
| 迭代机制 | 每版 1 个主假设、before/after 图/GIF、体验分 Δ≥+0.5、连续 2 版无改进止损、红队、`pivot/iterate/stop` | 无版本号/体验分 Δ/止损/tick；有 `ga next --try` 试玩、`--try again --against` 同输入重放对比、`eval/harness_ab` 配对盲评 | **GTL 的核心资产不可丢**；GA 的配对盲评可拿来验证 GTL 是否真出质变 |
| 用户裁定 | `versions.html` 认可/不认可，`user_verdict` | 无用户裁定看板；owner 在 Guided 中做风格/概念/灰模确认（本地会话） | GTL 更完整；GA 的「只看截图回答 about/goal/firstAction」值得借给 S7 |
| 引擎/形态 | Godot 4.6 GL Compatibility | Web 优先（plain/Phaser/Three.js），可导出 Godot/Unity web | 不替换我们的 Godot 默认；可做 web 原型/教育作品线 |
| 许可/成熟度 | 内部栈 | MIT、仓库 17 天、v0.1.4、主力贡献者 234 commits、API 高频改（v0.1.2→0.1.4 间隔 7 天） | 借鉴思想风险低；把 CLI 并入 CI 需等等 |

### 4.2 最值得借鉴的 4 件事（都可落到我们现有文件/角色，不另起炉灶）

1. **知识→规则合同（给 `game-designer` + `game-qa-lead`）**
   - 在 S2 规格里为「决胜规则」加一张小表（字段借用 GA 的核心理念，不照抄文件）：`规则陈述 / 来源与版本 / 边界（exact·simplified·fictionalised）/ 玩家会犯的错 / 在界面上的机制 / 验证用例 / 迁移问题`；S5 加一项「去掉这条规则，结果会不会变」的**消融证据**（状态/结局级，不是文案级）。
   - 对应我们已有的 `docs/workflows/playtest-protocol.md`：把 `expect state` 断言从「能跑」升级出 `expect outcome changedWhenRuleRemoved` 一类反事实用例（下一版试点再定字段，不急着改模板）。
2. **概念否决清单 + 独立八项评分（给 `game-designer` + `game-red-team`）**
   - 我们复盘里「只出微调」的根因之一是主假设预注册 + 只改反馈层；GA 的做法相反：先做 ≥3 个概念、独立 reviewer 打分、对「Ablation / 只在文本或答题里出现 / 数值膨胀 / Reader / Stepper」直接否决，**先过概念再谈模板与美术**。这适合放在 GTL 新版本（或 major 版本）的 S2 前置，尤其用于「质变候选」而不是每版都跑。
   - 4 条硬否决可直接映射：把规则换掉体验一样（≈换皮）→ 否决；知识只在文字/题目/奖励 → 否决；玩家只是逐步照做/屏幕告诉下一步 → 否决；大部分时间在读文字点选项 → 否决。
3. **盲玩 + firstlook + 同输入重放（给 `game-qa-lead` / `game-marketing-researcher`）**
   - firstlook：只给独立评审/模型看**开场截图**与**首输入后截图**，回答「这是什么/目标是什么/第一个动作」与「刚才变了什么/下一步」——专治「开发者自己看得懂」；不需要任何新工具，用我们已有截图就能做。
   - 盲玩包：给新会话只留可玩构建与 `RUN.md`，不给设计/代码/答案；产出「第一选择、第一惊喜、想不想再来一局」；对应 GTL R8「5 个【模拟】玩家自评」的短板。
   - 同输入重放：GA 的 `--try again --against` 是「同一串输入在改前/改后各跑一次，对比最后截图」——可直接映射进我们 `playtest-protocol.md` 的 before/after 步骤，给 S4/S5 用，避免「改完只截新图」。
4. **配对盲评实验设计（给 `game-red-team` / GTL 大版本复盘）**
   - `eval/harness_ab` + `comparative/watch` 的核心不是代码，而是**流程**：固定 brief/模型/预算 → 随机盲打包 → 先静音后有声、先看再解盲 → 记录偏好/平局/缺失 → 平局另计。我们可以用同一套办法把 `v0.1.0` 之前/之后的构建做盲评，让「质变」从自评变成可比较的证据；不必引入 GA 依赖。
   - 若要做「教育/知识类」新品类，可借鉴 `ga export` 单 HTML + 教师直接分发；若坚持 Godot，可等 `ga build` 的 web 导出成熟或仅用于原型阶段。

**不建议照搬【推断】**：把 31 角色卡/38 Skills 全量搬进来（我们 7 角色 + 领域经验更适配）；把 `ga verify` 所有子项一次上齐（会显著增加每版成本，先挑 3–5 个高价值子项）；用 GA 替代 GTL 的 S7/版本门禁/止损/看板；把 Node/Playwright 工具链并入 GTL tick 关键链路（我们已有 Godot headless/autoplay/QA 工具，且 GA 处于早期高频改动期）。

### 4.3 它能帮我们实现「质变」吗？——客观判断

**结论：能帮，但不是自动的；把它当「概念与验收的放大器」，不是「质变按钮」。**

| 复盘里的「只出微调」病因（GTL retro） | Game-Anything 提供什么 | 能否直接对症 |
| --- | --- | --- |
| 单变量 + 预注册 + 不重做美术/概念 → 最优解是 L1 反馈层 | 先概念后模板；≥3 概念 + 独立八项评分 + Stepper/Reader/Ablation 否决；Native 可完全重选玩法/引擎 | **部分对症**：能强制重开「大改」选项；但 GA 自己不比较版本，需我们把它作为 major/新版的入口 |
| 学习/规则只在文案与评分表里，玩家没法「用知识赢」 | `knowledge.json` 合同 + `groundTruth` 消融 + 来源评审 + 5 次学习声明 + `informed` 基线 | **强对症**（尤其知识/机制类游戏）；对纯体验类品类（搜打撤）只能借「消融/反事实」思路 |
| 自评 + 摆拍证据 | 盲玩、firstlook、独立 reviewer 绑定 buildDigest、同输入重放、配对盲评协议 | **强对症**：把「模拟玩家自评 7.1 分」换成可复跑的盲评/首看证据 |
| 没有对标差距、没有大版本 | 24 款游戏/模板/素材库可作对标与复用；`eval` 的 A/B 研究提供方法 | **部分对症**：提供对标池与方法，不自动给「差距指标」；仍需我们定义质变门槛 |

**它治不了的**：① 版本级「玩家可感知 delta」与体验分（GTL 的 S7 + 用户裁定仍不可少）；② 美术方向重做/生产预算（GA 也需 owner 验收与多轮 polish）；③ 真人学习效果（GA CHANGELOG 自认未验证）；④ 我们的 Godot 3D 性能/手感/主机管线（GA web-first）；⑤ 单靠模型不看方法论的「一键质变」——24 款好游戏背后仍是人工/社区多轮打磨、验证与 PR 审核。

**所以怎么用**：把 GA 的**前置概念评审 + 规则/消融合同 + 盲评协议**注入 GTL 大版本/教育品类入口，再用 GTL 的**版本实验 + 体验分 + 用户裁定**收口。若只抄「一句话生成」而保留原 GTL 单变量与预注册，结果仍会是微调。

### 4.4 建议与最小试点

**总建议：借鉴（不替换），按「先清单、再试点、后定去留」推进。**

| 优先级 | 试点 | 具体动作 | 成本 | 验收 / 终止条件 |
| --- | --- | --- | --- | --- |
| **P0（先做）** | 把 GA 的 3 个机制做成我们模板/清单（不改代码/不装依赖） | ① `game-designer` S2 模板加「知识/决胜规则合同」小表（来源/边界/误概念/机制/验证/迁移），只要求 M1 可验证的规则；② `game-qa-lead` S5 清单加 `groundTruth` 消融用例 + firstlook 两问（只看开场/首输入截图）；③ `docs/workflows/playtest-protocol.md` 加「同输入改前/改后重放对比」步骤；④ `game-red-team` 备一张「概念否决 4 条」检查单 | 0.5–1 天；0 新依赖 | 模板 JSON 可被现有 lint 通过；下一版 S2/S5 报告里至少出现 1 条消融证据 + 1 条 firstlook 记录；不打断现有 GTL |
| **P1（限时试点）** | 一个知识点的「GA vs 手工/GTL」对照 | 选 1 个适合 web 的知识点（如「串联分压」或「形声字」），在 `/tmp` 空白目录 `npx --yes game-anything@latest init` → 用本机 Claude Code 按 `ga-start` 提示词限时 60–90 分钟生成 1 款小游戏 → 跑 `ga verify --details`（能跑的子集）→ 用我们 6 维体验分 + firstlook 盲评打分；不碰生产 GTL 状态 | 1 天（含装依赖/排障）；若网络不可用则终止并记录 | 成功=能产出一个可玩且规则决定输赢的 web 原型，且 `ga verify` 至少发现 1 条我们 QA 清单会漏的问题；终止=2 小时内环境/生成跑不通，或生成结果只是答题换皮（Reader/Stepper 否决）→ 只留清单借鉴 |
| **P2（可选，价值最高）** | 用配对盲评验证「质变」是否可测 | 用 GA 的 `harness_ab`/`comparative.watch` 流程（不必用它的模型）：把 GTL 已有 `v0.1.0` 改前/改后构建或两个候选，随机盲包，找 2–3 位未参与评审的评审先静音看、再看有声，记录偏好/平局/原因；与 S7 自评对照 | 0.5–1 天（无新依赖，用我们已有 GIF/MP4/构建） | 若盲评看不出差异 → 印证「微调」批评成立，应进 major/质变模型；若看出差异 → 为后续版本建立盲评基线 |

**不做什么【推断】**：不把 `npx init`/`ga`/Playwright 并入 GTL 关键链路；不因 9,115★ 直接换栈；不把 GA 的 24 款当作「学习有效」证据；不把 `agx.cool` 当稳定依赖（本次网络已超时）；不把 arXiv 2611.29238 引到 HKUDS 名下。

---

## 5. 证据、来源与局限

### 5.1 来源清单（均访问/抓取于 2026-12-23 CST）

| 来源 | URL | 用途 |
| --- | --- | --- |
| 今日头条文章 | <https://m.toutiao.com/article/7722110161552294454/> | 文章正文、三款实测描述、安装命令、提示词模板；页面显示「14小时前」、作者「AI大模型」 |
| GitHub 仓库 | <https://github.com/HKUDS/Game-Anything> | 元数据、README_zh、tree、releases、contributors、languages、commit 历史 |
| npm | <https://www.npmjs.com/package/game-anything> · <https://registry.npmjs.org/game-anything/latest> | 版本 0.1.4、MIT、依赖、Node 引擎 |
| 官网/GameHub | <https://agx.cool/> · <https://agx.cool/#/gamehub> | 本次网络超时；`site.json` 确认 `lobbyUrl`；直连子域可用 |
| 三款游戏直链 | <https://circuits.gameanything.cc/game/index.html?lang=zh-CN> · <https://genetics.gameanything.cc/game/index.html?lang=zh-CN> · <https://hanzi.gameanything.cc/game/index.html?lang=zh-CN> | HTTP 200 与资产速度测试 |
| 仓库文档/代码 | `README_zh.md` / `harness/README.md` / `integrations/roles/README.md` / `integrations/HOSTS.md` / `integrations/skills/ga-{game-design,domain,review,blind-playtest,qa}/` / `modes/native/workflow.md` / `modes/guided/creation.md` / `gamehub/README.md` / `eval/README.md` / `eval/comparative/README.md` / `eval/harness_ab/study.py` / `registry.json` / `gamehub/catalog.config.json` / `games/{circuits,genetics,hanzi}/**` / `LICENSE` / `THIRD_PARTY_NOTICES.md` / `CITATION.cff` / `CHANGELOG.md` | 原理、验收、许可、数据来源 |
| 易混淆项目 | <https://github.com/AetherLabsAI/GameAnything> · <https://arxiv.org/abs/2611.29238> | 确认 arXiv 2611.29238 属于 AetherLabsAI（README 挂该论文与 GameAnything-Bench），与 HKUDS 无关 |
| 本地对比上下文 | `docs/workflows/game-team-loop.md` · `docs/game-team/retro/2026-12-20-user-critique.md` · `docs/experience/2026-12-23-ohmygame-adopt.md` · `docs/workflows/playtest-protocol.md` | GTL 流程、复盘、试玩协议 |

### 5.2 本地产物

- `docs/game-anything-eval/README.md`（本文）
- `docs/game-anything-eval/index.html`（交互一页；无外部 CDN）
- `docs/game-anything-eval/shots/`：`01`–`10` 实玩截图（1440×900，WebP）+ `00-remote-circuits-stalled.webp` + `demo.gif`（实玩截图轮播）+ `play-evidence.json`（动作日志/指标/远程探测）+ `verification.json`（交互页 Playwright 自检）。
- 本地临时参考（不入库）：`/tmp/ga_src`（稀疏浅克隆）、`/tmp/ga_eval`（测试脚本/中间图）、`/tmp/game-anything-article.html`（文章抓取）。

### 5.3 事实 / 文档 / 推断 / 未验证 一览

- **【事实】**：仓库元数据、文件结构、Star/许可/npm、24 款计数构成、三款游戏源码/知识文件/`informed` 策略、本地 Playwright 实玩结果与截图、远程访问超时与资产速率、README 的 38 Skills/31 角色/六组检查、CHANGELOG 的“Learning outcomes remain unverified”、CITATION 无论文、arXiv 2611.29238 属于 AetherLabsAI。
- **【文档】**（官方/第三方写法，未独立复现）：`ga verify` 各子项的完整行为与门槛、模型裁判/独立评审会话实际效果、`ga export` 单 HTML 的离线回执、Godot/Unity web 导出、`ga mod` 支持游戏、`eval` 的配对研究结果（仓库未公开结果）、文章逐局数值（如 54 个半小时、2 株矮株）。
- **【推断】**：教育价值判断、GTL 可借鉴排序、对「质变」的作用判断、试点成本与终止条件、贡献者集中度风险、商用商标注意、24 款作为对标池的价值。
- **【未验证/限制】**：① 当前网络 `agx.cool` 打不开，未核对实时大厅与 24 张卡片，也未测手机真机；② 未跑 `npx game-anything init` 生成新游戏、未跑 `ga verify`/模型评审/训练环境；③ 实玩由规则感知策略驱动，**不是人类盲玩**，不能给可玩性/学习效果定论；④ 未做真人学习实验或前测后测；⑤ 24 款中只实测 3 款（第一方、文章点名）；⑥ 未逐项审计 2,860 行第三方许可；⑦ 未复核文章所有逐局数字。

---

*关键 skills / 工具：未调用 Skill（general-purpose worker）；curl / GitHub API / npm registry、WebSearch、Playwright（Chromium headless 实玩 3 款 + 交互页自检）、Pillow（截图 WebP 压缩与 GIF 合成）、git*
