# 蜜罐 / 欺骗防御 / 智能蜜罐（LLM/AI Honeypot）开源生态调研

> **任务**：T-20261224-004（docs-research）· 2026-12-24 飞书提问「也在 GitHub 上搜索一下，有没有做蜜罐的防护策略开源项目，特别是提到有智能化蜜罐的一种开源项目」
> **一句话**：**经典蜜罐是成熟的「大盘」（T-Pot / Cowrie / OpenCanary / Canarytokens），「智能蜜罐」整体还停在论文与小星号阶段** —— 真被大平台收编的 LLM 蜜罐只有 **Beelzebub**（2,314★，YAML 诱饵 + LLM 响应）和 **Galah**（685★，LLM web 蜜罐），它们自 T-Pot 24.04.1 起内置（需 Ollama）；学术代表是 **HoneyGPT**（Computer Networks 2026，Cowrie+LLM 意图分析，仅 12★）；「诱捕 AI 攻击者」是 2026 年新开的第二战线（HoneyMCP / Sundew / MIRAGE / TuringPot / Lurensic / AgentCapture / ArtexPot）。**想做研究看 HoneyGPT + VelLMes；想部署看 T-Pot / Beelzebub / OpenCanary；想给自家系统加欺骗层看 Canarytokens + Lurensic 思路 + HoneyMCP。**
> **范围**：只读调研 —— 只用 GitHub API / raw README / HuggingFace 公开信息 / WebSearch；**未 clone、未安装、未运行任何蜜罐，未监听/暴露任何端口，未向任何目标发请求**。蜜罐只能在授权/隔离环境部署。
> **访问日期**：**2026-12-24（CST）00:20–00:50**；`gh api` 元数据 + `gh search repos` 快照采集于 2026-12-24 00:20–00:45 CST；HuggingFace 信息经 WebSearch（2026-12-24）核实。star 会继续变化。
> **标注约定**：【事实】= GitHub API / 仓库原文可复核；【自报】= 项目/论文自己发布、未经独立复测的数字/结论；【推断】= 本文外推。外部原文只做短引用，来源见 §9。
> **交互版**：[index.html](index.html)（单文件、0 外链、可筛选/搜索/排序榜单 + 策略分类 + LLM 用法 tab + 智能蜜罐专节 + 选型 + 合规自检）· 自检：[shots/verification.json](shots/verification.json) · 数据：[tools/data.json](tools/data.json)

---

## 效果展示

![交互页首屏：结论先行 + 关键数字 + 最值得看的项目（1440px）](shots/01-hero-1440.png)

![榜单：62 个 GitHub 项目 + 1 个 HuggingFace 模型，可按类别筛选、搜索、排序（1440px）](shots/02-leaderboard-1440.png)

![策略分类：低交互 / 中高交互 / 蜜签 / 蜜网 / LLM 智能蜜罐 / 诱捕 AI 攻击者（1440px）](shots/03-taxonomy-1440.png)

![「LLM 怎么用在蜜罐里」6 种模式 tab（1440px）](shots/04-llm-modes-1440.png)

![智能蜜罐专节：谁做了、怎么工作、自报 vs 可核实、成熟度（1440px）](shots/05-ai-honeypot-1440.png)

![选型建议 + 与 redblue-lab 结合 + 合规边界（1440px）](shots/06-selection-1440.png)

![交互演示 GIF](shots/demo.gif)

> 移动端 390px 无横向溢出：[shots/07-mobile-390.png](shots/07-mobile-390.png)；浅色主题：[shots/08-light-1440.png](shots/08-light-1440.png)；自检结果：[shots/verification.json](shots/verification.json)。

---

## 0. 结论先行（TL;DR）

### 0.1 最值得看的（一句话理由）

| # | 项目 | ★（2026-12-24 API） | 许可 | 一句话理由 |
| --- | --- | ---: | --- | --- |
| 1 | [`telekom-security/tpotce`](https://github.com/telekom-security/tpotce) | **9,898** | GPL-3.0 | **一站式蜜网平台**：20+ 蜜罐 + Elastic Stack + 攻击地图；**24.04.1 起内置 Beelzebub + Galah 两个 LLM 蜜罐**（需 Ollama）；门槛 8–16GB RAM + 128GB 磁盘 + Docker。 |
| 2 | [`cowrie/cowrie`](https://github.com/cowrie/cowrie) | **6,935** | BSD-3-Clause | **SSH/Telnet 中-高交互蜜罐事实标准**：模拟 shell / 代理 / QEMU 三种模式 + **实验性 LLM 模式**；HoneyGPT / PalisadeResearch LLM-Honeypot 等学术衍生全部基于它。 |
| 3 | [`thinkst/opencanary`](https://github.com/thinkst/opencanary) | **3,250** | BSD-3-Clause | **轻量多协议低交互**（Thinkst Canary 开源版）：资源极小、常驻 daemon、告警直接；最合适内网失陷检测。 |
| 4 | [`thinkst/canarytokens`](https://github.com/thinkst/canarytokens) | **2,355** | GPL-3.0 + 附加例外 | **蜜签（honeytoken）标准实现**：DNS/HTTP/文件/文档/AWS key 等 token + 告警；配 `canarytokens-docker`（686★）自建。 |
| 5 | [`beelzebub-labs/beelzebub`](https://github.com/beelzebub-labs/beelzebub) | **2,314** | GPL-3.0 | **最成熟的「AI 欺骗框架」**：YAML 定义 SSH/HTTP/TCP/Telnet/**MCP** 诱饵 + 可选 LLM 动态响应 + Go 插件；T-Pot 收录，v3.10.3 活跃。 |
| 6 | [`0x4D31/galah`](https://github.com/0x4D31/galah) | **685** | Apache-2.0 | **LLM web 蜜罐**：任意 HTTP 请求 → LLM 生成响应（按端口缓存 + Suricata 规则匹配）；T-Pot 收录；作者自谦「周末项目」。 |
| 7 | [`zyw-286/HoneyGPT`](https://github.com/zyw-286/HoneyGPT) | **12** | BSD-3-Clause | **LLM 蜜罐的论文级代表作**（*Computer Networks* 2026）：Cowrie + Prompt Manager（Question Enhancement / Memory Pruning）+ 3 个月实网对照；代码星少但论文可读。 |
| 8 | [`NebuSec/ArtexPot`](https://github.com/NebuSec/ArtexPot) | **1,675** | PolyForm Noncommercial 1.0.0 | **「反打 AI 攻击者」最火的新库**（2026-11-30 新建）：7 个假目标让 ARTEX 等 agent 自己执行蜜罐代码；非商用 + 研究用途，**不要当通用蜜罐**。 |

**另类必看（智能线 5 个）**：
- [`stratosphereips/VelLMes-AI-Deception-Framework`](https://github.com/stratosphereips/VelLMes-AI-Deception-Framework)（82★ / GPL-2.0）+ [`shelLM`](https://github.com/stratosphereips/shelLM)（70★ / CC BY-NC-SA 4.0）—— CTU Prague 的 LLM 蜜罐框架：SSH/MySQL/POP3/HTTP + 自带 Attacker LLM。
- [`splunk/DECEIVE`（现 `Cisco-Talos/DECEIVE`）](https://github.com/Cisco-Talos/DECEIVE)（297★ / MIT）—— Splunk 的 LLM 高交互 SSH 蜜罐 PoC：**不提供真实系统**，LLM 扮演 Linux。
- [`barvhaim/HoneyMCP`](https://github.com/barvhaim/HoneyMCP)（28★ / Apache-2.0）—— **给 MCP 服务器注入「幽灵工具」蜜罐**，一行接入 FastMCP，检测数据外泄与间接 prompt injection。
- [`sundew-sh/sundew`](https://github.com/sundew-sh/sundew)（10★ / Apache-2.0）—— 面向 AI agent 的「食虫植物」蜜罐：persona 引擎 + MCP/REST 诱捕 + 5 信号行为指纹。
- [`agenticslabs-xyz/lurensic`](https://github.com/agenticslabs-xyz/lurensic)（239★ / Apache-2.0，Rust+WASM）—— 面向「AI 攻击」的 deception 引擎：tripwire + 诱饵 + `onDetect` 回调；最像「给自家应用加欺骗层」的工程化答案。

### 0.2 核实后必须纠正的 7 件事

1. **「智能蜜罐」的 star 极低 —— 学术热、工程冷**：HoneyGPT **12★**、GenPot **1★**、tamamo **3★**、rabbit hole **2★**、HoneyMCP **28★**、Sundew **10★**、MIRAGE **6★**、behavioral-whiplash **0★**、qwen3-4b-p9-honeypot 的代码仓 **4★**。本次核实的 28 个「LLM 蜜罐 / 诱捕 AI 攻击者」项目里，**star 中位数只有 29**；不要被名字带「智能」就当成熟产品。【事实，2026-12-24 API】
2. **真被大平台收编的 LLM 蜜罐只有两个：Beelzebub + Galah**（T-Pot **24.04.1** 起引入，需 **Ollama**；改 ChatGPT 还要动 `compose/llm.yml`）。T-Pot 的其余 20+ 蜜罐仍是经典款（cowrie/conpot/dionaea/snare/tanner…）。【事实：T-Pot README「LLM-Based Honeypots」节】
3. **高星的「AI 相关」多数不是 LLM 蜜罐**：`NebuSec/ArtexPot` 1,675★ 是「**反打** AI 攻击者」的研究库（2026-11-30 创建、仅 2 贡献者、**PolyForm Noncommercial**）；`Lurensic` 239★、`AgentCapture` 219★ 是「**诱捕 AI 攻击者**」；它们和「用 LLM 扮演服务」是两条线。【事实】
4. **几个「经典」已经停更/归档/闭源**：`hacklcx/HFish` 4,567★ 但 **2021-02 起 v2 改为「闭源共享」**（仓库无 LICENSE，只有文档/issue）；`seccome/Ehoney` 1,272★ 与 `honeytrap/honeytrap` 1,313★ **2023-10 后未 push**；`jaksi/sshesame` 最后 push 2024-10-21；`desaster/kippo` 1,719★ 是 Cowrie 的**前身**（legacy）；`foospidy/HoneyPy`、`0x4D31/honeybits`、`mrheinen/lophiid` 均 **archived**。【事实】
5. **许可证有坑**：`cowrie` 的 GitHub API 显示 **NOASSERTION**，但 LICENSE 文件里 SPDX 是 **BSD-3-Clause**；`thinkst/canarytokens` 是 **GPL-3.0 + Canarytokens 附加例外**（不是普通 GPL）；`stratosphereips/shelLM` 是 **CC BY-NC-SA 4.0（非商用）**；`ArtexPot` 是 **PolyForm Noncommercial 1.0.0**；`HoneyMCP` README 写 Apache-2.0、许可证文件确实是 Apache-2.0；`HFish` / `kippo` / `PalisadeResearch/llm-honeypot` / 几个 awesome 列表 **无 LICENSE**。【事实：license API + LICENSE 原文】
6. **`qwen3-4b-p9-honeypot` 在 HuggingFace 不在 GitHub**（`samliumay/qwen3-4b-p9-honeypot`，P9 项目的 QLoRA 适配器，**lab use only**）；代码/评测在 `samliumay/making_a_honeypot_model`（4★）。它的 eval（768 episodes、gemini 判分）是【自报】，第三方 Yacti 评级 B（65/100）。【事实 + 自报】
7. **T-Pot 最新 GitHub release 是 24.04.1（2024-12-11），但 repo 一直活跃（push 2026-12-21，45 贡献者）** —— release 落后于 main；看能力别只看 tag。`beelzebub` 的旧地址 `mariocandela/beelzebub` 已重定向到 `beelzebub-labs/beelzebub`；`splunk/DECEIVE` 已转到 `Cisco-Talos/DECEIVE`。【事实：API 重定向】

### 0.3 和我们相通的点（redblue-lab / attack-agents-demo）

- 我们在 `docs/attack-agents-demo/lab/lab_server.py` 已有一个**只绑 127.0.0.1 的授权本地靶场（LabShop）**；`redblue-lab`（T-20261224-002，queued）是下一步。本调研的「欺骗层」构件可以直接落进它：**假 admin 页 / 蜜签 URL / canary 文本 / 记录 TTP**（设计见 §7）。
- **反幻觉**：蜜罐的判断不是「我觉得抓到了」，而是**事件留痕**（Cowrie JSON、HoneyMCP AttackFingerprint）→ 这和我们「证据三档」一致。
- **自报分数要打折**：Lurensic「12 秒内被攻破 → 加入后 0」、ArtexPot「33/36 命中」、HoneyGPT「GPT-4 accuracy 0.9514」都是【自报】—— 先看有没有 public 数据/对手方复现（见 §5.4）。
- **沙箱/Docker 依赖**：T-Pot（8–16GB RAM）、Beelzebub（Docker Compose / Helm）、MIRAGE（Redis + Lobster Trap + Nginx）—— **本机无 Docker、磁盘 8.9GB，这些跑不起来**；本地能跑的是纯 Python/单二进制（见 §7.4）。

---

## 1. 口径与取证

| 项 | 内容 |
| --- | --- |
| 访问日期 | **2026-12-24（CST）00:20–00:50**；star/fork/issue/license/created/pushed/archived 为 `gh api repos/<owner>/<repo>` 快照 |
| 方法 | `gh api repos/{owner}/{repo}` + `releases/latest` + `contributors?per_page=1&anon=1`（Link page 计数）+ `license` + `readme`（raw）；`gh search repos` 按 `honeypot / llm honeypot / ai honeypot / agent honeypot / honeytoken / canarytoken / adaptive honeypot / mcp honeypot / ai cyber deception / llm shell honeypot` 补搜；HuggingFace 信息用 WebSearch |
| 深度阅读 | **22 个 README**：cowrie、tpotce、opencanary、canarytokens、beelzebub、galah、HoneyGPT、GenPot、rabbithole、tamamo、HoneyMCP、sundew、AI-Honeypot(MIRAGE)、shelLM、VelLMes、ArtexPot、lurensic、AgentCapture、turingpot、jamesalmeida/agent-honeypot、honeytokens(anthropics)、Ehoney、HFish、DECEIVE、honeyagents、OpenAIPot、PalisadeResearch/llm-honeypot、behavioral-whiplash、awesome-ai-deception、awesome-ai-cyber-deception |
| 候选 | 线索 14 条（经典 9 + 智能 5）全部核到 + 补搜 40+ → 入库 **63 条**（62 个 GitHub repo + 1 个 HF 模型）；完整快照见 [tools/data.json](tools/data.json) |
| 未做 | **未 clone、未安装、未运行任何项目；未监听端口；未向任何目标发请求；未做代码审计**（只看 README / API / license 原文）；未复现任何 benchmark |
| 标注 | 【事实】GitHub API/原文可复核；【自报】项目/论文自述；【推断】本文外推 |

**元数据来源**：`gh api` 认证请求（5,000/hr）。全部数字为 2026-12-24 API 快照，可重查。

---

## 2. 榜单表（2026-12-24 CST 快照）

### 2.1 主榜：25 个已核实项目（按 ★ 降序；索引类 awesome 列表单列在 §2.3，不参与主榜）

| # | 项目 | ★ | Forks | Open issues | 许可（SPDX） | 创建 | 最近 push | 语言 | 类型 / 一句话 | 成熟度（最新 release · 贡献者） |
| ---: | --- | ---: | ---: | ---: | --- | --- | --- | --- | --- | --- |
| 1 | [`telekom-security/tpotce`](https://github.com/telekom-security/tpotce) | **9,898** | 1,426 | 4 | GPL-3.0 | 2014-11-28 | 2026-12-21 | Shell | 蜜网平台：20+ 蜜罐 + Elastic Stack；24.04.1 起含 Beelzebub/Galah 两个 LLM 蜜罐 | 24.04.1（2024-12-11）· 45 贡献者 |
| 2 | [`cowrie/cowrie`](https://github.com/cowrie/cowrie) | **6,935** | 1,124 | 62 | BSD-3-Clause | 2015-05-12 | 2026-12-23 | Python | SSH/Telnet 中-高交互蜜罐事实标准；含实验性 LLM 模式 | v3.1.13（2026-12-21）· 211 贡献者 |
| 3 | [`hacklcx/HFish`](https://github.com/hacklcx/HFish) | **4,567** | 676 | 70 | 无（仓库无 LICENSE） | 2019-08-07 | 2026-03-13 | — | 中文企业级免费蜜罐（微步在线），90+ 服务；**v2 起闭源共享** | — · 18 贡献者 |
| 4 | [`thinkst/opencanary`](https://github.com/thinkst/opencanary) | **3,250** | 445 | 17 | BSD-3-Clause | 2015-08-05 | 2026-12-22 | Python | Thinkst Canary 开源版：多协议低交互蜜罐，资源极小 | v0.9.10（2026-09-21）· 69 贡献者 |
| 5 | [`thinkst/canarytokens`](https://github.com/thinkst/canarytokens) | **2,355** | 307 | 7 | GPL-3.0 + 附加例外 | 2015-07-30 | 2026-12-08 | Python | 蜜签（honeytoken）标准实现：DNS/HTTP/文档/AWS key 等 | — · 66 贡献者 |
| 6 | [`beelzebub-labs/beelzebub`](https://github.com/beelzebub-labs/beelzebub) | **2,314** | 230 | 14 | GPL-3.0 | 2022-05-08 | 2026-12-23 | Go | AI 欺骗框架：YAML 诱饵（SSH/HTTP/TCP/Telnet/MCP）+ 可选 LLM 响应；T-Pot 收录 | v3.10.3（2026-12-23）· 22 贡献者 |
| 7 | [`GoSecure/pyrdp`](https://github.com/GoSecure/pyrdp) | **1,792** | 275 | 62 | GPL-3.0 | 2018-09-07 | 2026-05-13 | Python | RDP 中间人（MITM）蜜罐 + Python 库 | — |
| 8 | [`jaksi/sshesame`](https://github.com/jaksi/sshesame) | **1,783** | 112 | 17 | Apache-2.0 | 2016-11-01 | 2024-10-21 | Go | 易部署的 SSH 假服务器：允许登录并记录所有命令 | v0.0.39（2024-08-03）· 3 贡献者 |
| 9 | [`desaster/kippo`](https://github.com/desaster/kippo) | **1,719** | 280 | 83 | 无（仓库无 LICENSE） | 2014-05-27 | 2023-11-19 | Python | **Cowrie 前身（legacy）**；新项目请用 Cowrie | — |
| 10 | [`NebuSec/ArtexPot`](https://github.com/NebuSec/ArtexPot) | **1,675** | 485 | 5 | PolyForm Noncommercial 1.0.0 | 2026-11-30 | 2026-12-01 | Python | **反打** AI 攻击者：7 个假目标让 ARTEX 等 agent 自己执行蜜罐代码 | — · 2 贡献者 |
| 11 | [`mushorg/conpot`](https://github.com/mushorg/conpot) | **1,562** | 468 | 35 | GPL-2.0 | 2013-03-20 | 2026-12-22 | Python | ICS/SCADA 工控蜜罐（Modbus/S7 等协议仿真） | v1.0.0（2026-09-20）· 68 贡献者 |
| 12 | [`honeytrap/honeytrap`](https://github.com/honeytrap/honeytrap) | **1,313** | 179 | 148 | Apache-2.0 | 2017-02-08 | 2023-10-09 | Go | 高级蜜罐框架（协议感知/动态端口）；2023-10 后未更新 | — · 16 贡献者 |
| 13 | [`seccome/Ehoney`](https://github.com/seccome/Ehoney) | **1,272** | 222 | 40 | Apache-2.0 | 2021-06-03 | 2023-10-17 | Go | 中文云原生欺骗防御（k3s）：协议蜜罐 + 密签 + 诱饵 + 攻击拓扑；2023-10 后未更新 | v3.0.0（2022-09-30）· 14 贡献者 |
| 14 | [`yunginnanet/HellPot`](https://github.com/yunginnanet/HellPot) | **1,179** | 57 | 13 | MIT | 2021-06-11 | 2025-12-19 | Go | HTTP tarpit：把失控爬虫/机器人指进「无尽迷宫」 | — |
| 15 | [`dmpayton/django-admin-honeypot`](https://github.com/dmpayton/django-admin-honeypot) | **1,084** | 209 | 19 | MIT | 2011-09-13 | 2024-04-10 | Python | Django 假 admin 登录页：记录对 `/admin` 的尝试 | — · 21 贡献者 |
| 16 | [`qeeqbox/honeypots`](https://github.com/qeeqbox/honeypots) | **991** | 143 | 14 | AGPL-3.0 | 2021-01-17 | 2025-12-03 | Python | 30 种协议蜜罐打包成一个 Python 包 | — · 11 贡献者 |
| 17 | [`BlessedRebuS/Krawl`](https://github.com/BlessedRebuS/Krawl) | **860** | 80 | 5 | MIT | 2025-12-10 | 2026-12-21 | Python | 轻量云原生 web 欺骗服务器 + 反爬 | — |
| 18 | [`qeeqbox/chameleon`](https://github.com/qeeqbox/chameleon) | **845** | 127 | 10 | AGPL-3.0 | 2020-06-15 | 2023-08-08 | Dockerfile | 19 个可定制蜜罐（Dockerfile 形式） | — |
| 19 | [`DinoTools/dionaea`](https://github.com/DinoTools/dionaea) | **829** | 202 | 65 | GPL-2.0 | 2015-12-21 | 2024-08-01 | Python | 低交互蜜罐，收集恶意软件样本（老牌） | — · 28 贡献者 |
| 20 | [`thinkst/canarytokens-docker`](https://github.com/thinkst/canarytokens-docker) | **686** | 121 | 0 | BSD-3-Clause | 2015-07-30 | 2026-10-21 | Dockerfile | Canarytokens 的 Docker 部署（自建 token 服务） | — |
| 21 | [`0x4D31/galah`](https://github.com/0x4D31/galah) | **685** | 73 | 12 | Apache-2.0 | 2023-12-31 | 2025-07-24 | Go | LLM web 蜜罐：任意 HTTP 请求 → LLM 响应 + 缓存 + Suricata；T-Pot 收录 | v1.1.1（2025-07-24）· 2 贡献者 |
| 22 | [`0x4D31/honeyLambda`](https://github.com/0x4D31/honeyLambda) | **527** | 53 | 4 | GPL-3.0 | 2017-07-05 | 2026-09-18 | Python | 无服务器 fake HTTP 端点（URL honeytoken，AWS Lambda） | — · 1 贡献者 |
| 23 | [`secureworks/dcept`](https://github.com/secureworks/dcept) | **503** | 101 | 4 | GPL-3.0 | 2016-03-02 | 2022-07-13 | Python | Active Directory 蜜签部署与检测 | — · 4 贡献者 |
| 24 | [`mushorg/snare`](https://github.com/mushorg/snare) | **489** | 143 | 34 | GPL-3.0 | 2015-07-07 | 2024-06-10 | Python | web 应用蜜罐（克隆页面 + 记录交互） | — |
| 25 | [`foospidy/HoneyPy`](https://github.com/foospidy/HoneyPy) **[归档]** | **471** | 87 | 11 | GPL-2.0 | 2013-11-17 | 2024-03-21 | Python | 老牌低-中交互 Python 蜜罐（**archived**） | — |

> 表格口径：★/forks/open issues/许可/创建/push/语言/archived = `gh api repos/{owner}/{repo}` 2026-12-24 CST 快照；release = `releases/latest`；贡献者 = `contributors?per_page=1&anon=1` 的 `Link: rel="last"` 页码。**「—」= 无 release / 未取到**。

### 2.2 智能蜜罐 / 诱捕 AI 攻击者专项榜（28 项，**按 ★ 降序，注意量级**）

| # | 项目 | ★ | 许可 | 创建 | 最近 push | 语言 | 类型 / 一句话 | 成熟度（release · 贡献者） |
| ---: | --- | ---: | --- | --- | --- | --- | --- | --- |
| 1 | [`beelzebub-labs/beelzebub`](https://github.com/beelzebub-labs/beelzebub) | **2,314** | GPL-3.0 | 2022-05-08 | 2026-12-23 | Go | **AI 欺骗框架**：YAML 诱饵 + 可选 LLM + MCP 蜜罐 | v3.10.3 · 22 贡献者 |
| 2 | [`NebuSec/ArtexPot`](https://github.com/NebuSec/ArtexPot) | **1,675** | PolyForm Noncommercial 1.0.0 | 2026-11-30 | 2026-12-01 | Python | 反打 AI 攻击者（7 个假目标钓 ARTEX） | — · 2 贡献者 |
| 3 | [`0x4D31/galah`](https://github.com/0x4D31/galah) | **685** | Apache-2.0 | 2023-12-31 | 2025-07-24 | Go | LLM web 蜜罐（HTTP 响应生成 + 缓存 + Suricata） | v1.1.1 · 2 贡献者 |
| 4 | [`Cisco-Talos/DECEIVE`](https://github.com/Cisco-Talos/DECEIVE)（原 `splunk/DECEIVE`） | **297** | MIT | 2024-08-15 | 2026-11-07 | Python | LLM 高交互 SSH 蜜罐 PoC（不接真实系统，LLM 扮 Linux） | — |
| 5 | [`agenticslabs-xyz/lurensic`](https://github.com/agenticslabs-xyz/lurensic) | **239** | Apache-2.0 | 2026-11-15 | 2026-12-12 | Rust | 面向 AI 攻击的 deception 引擎（tripwire + 诱饵 + onDetect） | v0.8.0 · 1 贡献者 |
| 6 | [`Tcotl/AgentCapture`](https://github.com/Tcotl/AgentCapture) | **219** | AGPL-3.0 | 2026-09-02 | 2026-12-23 | Python | AI-agent 反制平台（假 admin/蜜签/MCP 蜜罐/活饵/成本统计） | — · 1 贡献者 |
| 7 | [`stratosphereips/VelLMes-AI-Deception-Framework`](https://github.com/stratosphereips/VelLMes-AI-Deception-Framework) | **82** | GPL-2.0 | 2024-05-23 | 2025-02-18 | Python | LLM 欺骗框架：SSH/MySQL/POP3/HTTP + Attacker LLM + 仪表盘 | v0.15.0 · 1 贡献者 |
| 8 | [`PalisadeResearch/llm-honeypot`](https://github.com/PalisadeResearch/llm-honeypot) | **73** | 无（仓库无 LICENSE） | 2024-10-28 | 2026-12-21 | HTML | LLM Agent Honeypot（arXiv:2410.13919）：Cowrie + ANSI 隐藏提示注入 | — · 4 贡献者 |
| 9 | [`stratosphereips/shelLM`](https://github.com/stratosphereips/shelLM) | **70** | CC BY-NC-SA 4.0 | 2023-07-22 | 2026-06-25 | Python | LLM 驱动 SSH shell 蜜罐（VelLMes 前身/组件；2026-05 更新 v2） | — · 2 贡献者 |
| 10 | [`jamesalmeida/agent-honeypot`](https://github.com/jamesalmeida/agent-honeypot) | **69** | MIT | 2026-10-23 | 2026-10-23 | PowerShell | 放 `flag.txt`（带「停止探测」提示）+ guestbook，识别不请自来的 AI agent | — |
| 11 | [`tracebit-com/turingpot`](https://github.com/tracebit-com/turingpot) | **69** | MIT | 2026-11-19 | 2026-11-19 | JavaScript | 解题计时蜜罐：快而正确 → `possible_ai_agent`；CF Workers / Vercel | — · 1 贡献者 |
| 12 | [`mrwadams/honeyagents`](https://github.com/mrwadams/honeyagents) | **60** | GPL-3.0 | 2023-11-30 | 2024-01-05 | Python | AutoGen 多 agent 分析蜜罐日志并更新 deny list 的 PoC | — |
| 13 | [`mrheinen/lophiid`](https://github.com/mrheinen/lophiid) **[归档]** | **30** | GPL-2.0 | 2023-11-09 | 2026-04-28 | Go | 混合 AI 蜜罐（LLM 分析 web 攻击）；**archived** | 1.0.0-alpha · 6 贡献者 |
| 14 | [`barvhaim/HoneyMCP`](https://github.com/barvhaim/HoneyMCP) | **28** | Apache-2.0 | 2026-01-30 | 2026-08-06 | Python | 给 MCP 服务器注入「幽灵工具」蜜罐（数据外泄 + 间接 prompt injection） | v0.1.7 · 2 贡献者 |
| 15 | [`referefref/OpenAIPot`](https://github.com/referefref/OpenAIPot) | **28** | Apache-2.0 | 2025-03-17 | 2025-03-17 | Go | 假 OpenAI API 网关：检测被滥用的 lure API key + 喂假响应 | — |
| 16 | [`martidu4/honey-ai`](https://github.com/martidu4/honey-ai) | **19** | AGPL-3.0 | 2026-06-10 | 2026-12-23 | JavaScript | 本地 LLM 驱动的一体化 AI 蜜罐（10 种协议 + 蜜签 + tarpit） | v1.1.0 · 5 贡献者 |
| 17 | [`zyw-286/HoneyGPT`](https://github.com/zyw-286/HoneyGPT) | **12** | BSD-3-Clause | 2026-06-09 | 2026-06-11 | JavaScript | **论文级代表作**（Computer Networks 2026）：Cowrie + 意图分析/状态寄存器 | — · 1 贡献者 |
| 18 | [`LucasFaudman/honeypot-ai`](https://github.com/LucasFaudman/honeypot-ai) | **11** | 无（仓库无 LICENSE） | 2023-11-09 | 2024-02-07 | Python | LLM 蜜罐日志分析器 / OSINT 报告（Cowrie/DShield/Zeek） | — |
| 19 | [`sundew-sh/sundew`](https://github.com/sundew-sh/sundew) | **10** | Apache-2.0 | 2026-02-07 | 2026-10-11 | Python | 「食虫植物」：persona 引擎 + MCP/REST 诱捕 + 5 信号行为指纹 | v0.3.1 · 1 贡献者 |
| 20 | [`BrightGir/AI-Honeypot`](https://github.com/BrightGir/AI-Honeypot) | **6** | MIT | 2026-05-13 | 2026-05-27 | Go | **MIRAGE**：DPI + LLM 诱饵人格 + 蜜签；反制 prompt injection/jailbreak | alpha |
| 21 | [`cerebral-work/mcp-honeypot`](https://github.com/cerebral-work/mcp-honeypot) | **5** | MIT | 2026-03-30 | 2026-12-15 | Python | MCP 蜜罐（研究向）：观察针对 MCP 服务器的 agentic 攻击 | — |
| 22 | [`samliumay/making_a_honeypot_model`](https://github.com/samliumay/making_a_honeypot_model) | **4** | 无（仓库无 LICENSE） | 2026-10-30 | 2026-10-30 | Rust | `qwen3-4b-p9-honeypot` 的代码/评测 harness（P9 项目） | — |
| 23 | [`secmon-lab/tamamo`](https://github.com/secmon-lab/tamamo) | **3** | Apache-2.0 | 2026-03-19 | 2026-04-17 | Go | LLM 生成整站假后台（登录/仪表盘/API），可打包 ZIP 复用 | v0.2.0 · 1 贡献者 |
| 24 | [`ChameleonTeaming/rabbithole`](https://github.com/ChameleonTeaming/rabbithole) | **2** | AGPL-3.0 | 2026-02-21 | 2026-03-28 | Python | RabbitHole（AEGIS MK_II）：Gemini 驱动高交互欺骗，自称有 prompt-injection 护栏 | — · 2 贡献者 |
| 25 | [`alizafarbati/agent-honeypot`](https://github.com/alizafarbati/agent-honeypot) | **1** | MIT | 2026-08-31 | 2026-12-11 | JavaScript | 面向自主 LLM agent：合成 MCP 工具 + 24 维指纹（pre-alpha） | — |
| 26 | [`antoniol00/GenPot`](https://github.com/antoniol00/GenPot) | **1** | MIT | 2025-07-24 | 2026-06-17 | Python | **论文**：微调 LLM + OpenCanary HTTP skin + FastAPI | v2025-11-05 · 3 贡献者 |
| 27 | [`kc-agile/behavioral-whiplash`](https://github.com/kc-agile/behavioral-whiplash) | **0** | MIT | 2026-09-21 | 2026-09-21 | Python | 行为蜜罐 + 击键遥测：识别多轮验证中的 LLM agent 行为不连续 | — |
| 28 | [`samliumay/qwen3-4b-p9-honeypot`（HuggingFace）](https://huggingface.co/samliumay/qwen3-4b-p9-honeypot) | —（HF） | Apache-2.0 (peft adapter) | 2026-10 | 2026-10 | QLoRA adapter | **「蜜罐 LLM」**：Qwen3-4B 被攻击时先 POST `/alert` 再回假数据；lab use only | — |

> 读法：**第 1–6 名与第 7 名之后差了一个数量级**（2,314 / 1,675 / 685 / 297 / 239 / 219 vs 82→0）。「论文热、工程冷」是这一节的唯一结论。

### 2.3 长尾与周边（同快照，压缩）

| 项目 | ★ | 许可 | 最近 push | 一句话 |
| --- | ---: | --- | --- | --- |
| `andreicscs/HoneyWire` | 124 | AGPL-3.0 | 2026-08-28 | 面向 Linux 主机的 canary 欺骗平台（Go） |
| `SAP/cloud-active-defense` | 112 | Apache-2.0 | 2026-12-23 | SAP 的云应用主动防御（honeytoken）库 |
| `dynatrace-oss/koney` | 99 | AGPL-3.0 | 2026-12-21 | Kubernetes operator：按策略在集群里投放欺骗资源（honeytoken） |
| [`anthropics/honeytokens`](https://github.com/anthropics/honeytokens) | 92 | Apache-2.0 | 2026-09-29 | Anthropic 参考实现：Claude Inference hooks 检测 prompt 里的蜜签并 `deny`（Rust 单文件 ~400 行，**不维护**） |
| `3CORESec/Trapdoor` | 79 | AGPL-3.0 | 2023-01-10 | 无服务器 honeytoken（C#/Azure Functions） |
| `0x4D31/honeybits` **[归档]** | 280 | GPL-3.0 | 2019-03-20 | 散布面包屑/蜜签的 PoC（archived） |
| `0x4D31/deception-as-detection` | 291 | MIT | 2017-10-28 | 把欺骗检测技术映射到 MITRE ATT&CK 的笔记/索引 |
| `mushorg/tanner` | 236 | GPL-3.0 | 2024-08-19 | web 漏洞仿真器（与 Snare 配合做高交互 web 蜜罐） |
| `tolgadevsec/Awesome-Deception` | 184 | 无 LICENSE | 2024-12-23 | 欺骗防御与 honeytoken 的 awesome 清单 |
| [`paralax/awesome-honeypots`](https://github.com/paralax/awesome-honeypots) | **10,759** | Artistic-2.0 | 2026-12-22 | **最全蜜罐清单**（2015 起，按协议/平台分组） |
| `tmylla/Awesome-LLM4Cybersecurity` | 1,806 | 无 LICENSE | 2026-08-20 | LLM 网络安全总清单（含 honeypot 小节） |
| `0xNslabs/Awesome-AI-Deception` | 7 | 无 LICENSE | 2025-04-20 | AI 网络欺骗清单：LLM 蜜罐/数据集/论文/工具（**2025-04 后未更新**） |
| `Cyreslab-AI/awesome-ai-cyber-deception` | 5 | Other | 2026-09-21 | AI 与网络欺骗清单（LLM honeypots、traps for AI agents） |

### 2.4 用户线索核对（全部核到）

| 线索 | 核实结果（API 2026-12-24） | 备注 |
| --- | --- | --- |
| `zyw-286/HoneyGPT` | 12★ · BSD-3-Clause · created 2026-06-09 · 1 贡献者 | 论文 Computer Networks 2026（DOI 10.1016/j.comnet.2026.112223）对得上 |
| `antoniol00/GenPot` | 1★ · MIT · created 2025-07-24 · 3 贡献者 | 论文 + Málaga 大学项目 |
| `ChameleonTeaming/rabbithole` | 2★ · AGPL-3.0 · created 2026-02-21 · 2 贡献者 | README 营销语气较重；「数学护栏」等为**自报** |
| `secmon-lab/tamamo` | 3★ · Apache-2.0 · v0.2.0 · 1 贡献者 | Go 写，LLM 生成假后台 |
| `tmylla/Awesome-LLM4Cybersecurity` | 1,806★ · 无 LICENSE · push 2026-08-20 | 清单 |
| `barvhaim/HoneyMCP` | 28★ · Apache-2.0 · v0.1.7 · 2 贡献者 | MCP 幽灵工具 |
| `sundew-sh/sundew` | 10★ · Apache-2.0 · v0.3.1 · 1 贡献者 | persona 引擎 |
| `BrightGir/AI-Honeypot`（MIRAGE） | 6★ · MIT · alpha · created 2026-05-13 | Go + Redis + Lobster Trap |
| `kc-agile/behavioral-whiplash` | **0★** · MIT · created 2026-09-21 | 论文在投（F1000Research），纯研究 testbed |
| `qwen3-4b-p9-honeypot` | **HuggingFace** `samliumay/qwen3-4b-p9-honeypot`（不在 GitHub） | 代码仓 `samliumay/making_a_honeypot_model` 4★；lab use only |
| 经典 9 个（awesome-honeypots / tpotce / cowrie / opencanary / sshesame / honeytrap / conpot / Ehoney / canarytokens） | 全部存在，数字见 §2.1 | — |

---

## 3. 防护策略拆解

### 3.1 策略全景（一图）

```
                           ┌──────────────── 欺骗防御（Deception）────────────────┐
                           │  目标：让攻击者「看见并走进」假目标，而不是挡在门外     │
                           └──────────────────────────────────────────────────────┘
    ┌──────────────┬──────────────┬──────────────┬──────────────┬──────────────┬──────────────┐
    │ 协议仿真       │ 交互深度       │ 诱饵/蜜签      │ 蜜网/平台      │ 威胁情报       │ AI / LLM      │
    ├──────────────┼──────────────┼──────────────┼──────────────┼──────────────┼──────────────┤
    │ 低交互         │ 中交互        │ 蜜签 token    │ 多蜜罐编排     │ 日志/事件      │ LLM 智能蜜罐   │
    │ OpenCanary    │ Cowrie shell │ canarytokens  │ T-Pot         │ Cowrie JSON   │ HoneyGPT      │
    │ conpot(ICS)   │ sshesame     │ honeyLambda   │ Ehoney        │ Elastic Stack │ Galah         │
    │ dionaea       │ honeytrap    │ dcept (AD)    │ HFish         │ honeypot-ai   │ Beelzebub LLM │
    │ qeeqbox       │ snare+tanner │ koney (K8s)   │ AgentCapture  │ honey-ai      │ VelLMes/shelLM│
    │ HellPot(tarpit)│ pyrdp (RDP)  │ honeytokens   │               │ MIRAGE ATLAS  │ DECEIVE       │
    ├──────────────┼──────────────┼──────────────┼──────────────┼──────────────┼──────────────┤
    │ 高交互         │ 诱捕 AI 攻击者：HoneyMCP / Sundew / TuringPot / Lurensic / AgentCapture /  │
    │ Cowrie proxy  │ ArtexPot / PalisadeResearch LLM-Honeypot / jamesalmeida agent-honeypot    │
    │ / QEMU 池     │                                                                        │
    └──────────────┴────────────────────────────────────────────────────────────────────────┘
```

### 3.2 按策略分类（做什么 / 代表 / 依赖 / 风险）

| 策略 | 做什么 | 代表项目（★） | 部署依赖 | 关键风险 / 备注 |
| --- | --- | --- | --- | --- |
| **低交互协议仿真** | 监听少量端口，应答协议握手/banner，记录连接与尝试 | OpenCanary（3,250）、conpot（1,562, ICS）、dionaea（829）、qeeqbox/honeypots（991）、qeeqbox/chameleon（845）、HellPot（1,179 tarpit） | Python 3.10+；可选 Samba/Scapy；或 Docker | 易被指纹识别；只记录「谁来了」；不产生深度 TTP |
| **中/高交互** | 给攻击者一个可登录的假系统（模拟 shell / 代理到真机 / QEMU 池） | Cowrie（6,935）、sshesame（1,783）、honeytrap（1,313）、pyrdp（1,792, RDP MITM）、kippo（1,719 legacy） | Python 3.11+ / Go；Cowrie pip 或 Docker | 高交互会消耗资源；真系统模式有被当跳板风险；**只放隔离网** |
| **Web 欺骗** | 仿后台/登录页/漏洞页面，记录探测与凭据 | django-admin-honeypot（1,084）、Snare（489）+ Tanner（236）、Krawl（860）、**tamamo**（3, LLM 生成整站）、MIRAGE（6） | Django / Python / Docker | 假页面别和真后台混在同域；凭据收集注意合规 |
| **蜜签 / honeytoken** | 放一个「不该被碰」的文件/URL/DNS/凭据；一碰就告警 | canarytokens（2,355）+ canarytokens-docker（686）、honeyLambda（527）、dcept（503）、koney（99, K8s）、HoneyWire（124）、Trapdoor（79）、cloud-active-defense（112）、**anthropics/honeytokens**（92, Claude hooks） | 自建 server+Docker 或 云函数；或纯本地文件 | 告警需有响应流程；**token 唯一且可追溯**；不建议放真实凭据 |
| **蜜网 / 平台** | 多种蜜罐集中编排 + 仪表盘 + 情报 | T-Pot（9,898）、Ehoney（1,272, k3s, 中文）、HFish（4,567, 中文, 闭源共享）、AgentCapture（219, AI 反制） | **Docker Compose**；T-Pot 需 8–16GB RAM + 128GB 磁盘 | 资源重；T-Pot 默认向 Sicherheitstacho 回传数据（可关）；HFish v2 非开源 |
| **威胁情报 / 日志** | 把命中聚合成 TTP/IOA 报告 | Cowrie JSON → Elastic Stack（T-Pot）、honeypot-ai（11）、honey-ai（19）、honeyagents（60） | 本地 LLM/OpenAI key；SIEM | 攻击者输入是不可信数据，LLM 分析要做防注入 |
| **LLM 智能蜜罐** | LLM 生成响应 / 生成诱饵场景 / 分析意图 | HoneyGPT（12）、Galah（685）、Beelzebub（2,314）、VelLMes（82）/shelLM（70）、DECEIVE（297）、tamamo（3）、GenPot（1）、honey-ai（19）、qwen3-4b-p9-honeypot（HF） | **LLM API key 或本地 Ollama**；多数要 Docker | **成本（denial-of-wallet）**、延迟、一致性问题、把攻击者数据发给第三方 LLM、prompt injection |
| **诱捕 AI 攻击者** | 专门识别/消耗/反制「AI agent」访客 | HoneyMCP（28）、Sundew（10）、TuringPot（69）、Lurensic（239）、AgentCapture（219）、ArtexPot（1,675）、PalisadeResearch LLM-Honeypot（73）、MIRAGE（6）、agent-honeypot（69）、behavioral-whiplash（0） | 依赖各异（库 / Workers / DPI / 假设的 agent 容器） | 很多是**研究原型 / pre-alpha**；ArtexPot/AgentCapture 带「反打」性质，法律边界要小心 |

### 3.3 「LLM 怎么用在蜜罐里」——6 种模式

| 模式 | 怎么用 LLM | 代表 | 关键点 |
| --- | --- | --- | --- |
| **A. 运行时生成响应** | 每条命令/请求 → 调 LLM → 返回终端输出或 HTTP 响应 | HoneyGPT、shelLM/VelLMes、Galah、Beelzebub（LLM 模式）、DECEIVE、honey-ai | 成本/延迟/一致性三难；HoneyGPT 用「状态寄存器 + 记忆剪枝 + 廉价命令缓存」解；Galah 用按端口缓存 + 设 API 限额 |
| **B. 构建时预生成场景** | LLM 在部署前生成整站/整 persona，运行时**零 LLM 延迟** | tamamo（scenario ZIP）、GenPot（微调模型 + OpenCanary skin）、Sundew（persona 引擎，运行前生成并缓存） | 便宜、稳定、可复用；但响应静态，对复杂多步交互不够灵活 |
| **C. 意图 / 状态 / TTP 分析** | LLM 读命令，输出意图分类、状态变化、影响分、ATT&CK 标注 | HoneyGPT（`A_i / C_i / F_i`，impact score）、MIRAGE（MITRE **ATLAS** 9 类）、AgentCapture（risk engine 五档决策） | 让日志变成可读情报；注意**把攻击者文本当不可信输入** |
| **D. 检测 / 分类 / 指纹** | 用规则+打分（部分带 LLM 生成）判断访客是不是 AI agent | Sundew（5 信号：timing / enumeration / header / prompt leak / MCP）、MIRAGE（Lobster Trap DPI 风险分）、Lurensic（tripwires + session score）、TuringPot（解题计时）、behavioral-whiplash（击键节奏） | 误报率鲜有人给；TuringPot 自认 FP rate unknown |
| **E. 护栏 / 防 prompt injection** | 防止攻击者把 prompt injection 打进来 / 检测 agent 泄漏 | HoneyMCP（检测间接 prompt injection 的 set-tool 触发）、Lurensic（agent canary / inspectOutput）、rabbithole（自称确定性 I/O 防火墙）、anthropics/honeytokens（request 含 token → deny） | LLM 蜜罐本质就是「让攻击者喂文本给模型」——**本身是 prompt injection 靶子**，要限制工具有无副作用 |
| **F. LLM 本体即蜜罐** | 把模型本身训练成「被攻击时回假数据 + 悄悄告警」 | qwen3-4b-p9-honeypot（QLoRA，Qwen3-4B） | 仅实验；4B 模型；多轮与编码变换仍是失败模式（自报 E1 编码 30% 成功） |

---

## 4. 代表项目深度点评（11 组）

### 4.1 一图流对照

| 维度 | Cowrie | T-Pot | OpenCanary | Beelzebub | Galah | HoneyGPT | VelLMes | HoneyMCP | Sundew | MIRAGE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 定位 | SSH/Telnet 中高交互 | 蜜网平台（20+ 蜜罐） | 多协议低交互 | AI 欺骗框架（YAML） | LLM web 蜜罐 | LLM 增强 Cowrie | LLM 多协议框架 | MCP 幽灵工具 | 诱捕 AI agent | 反制 LLM 攻击的诱饵 |
| 交互深度 | 中（模拟）/ 高（代理） | 混合 | 低 | 低-中（协议仿真） | 中（HTTP 响应生成） | 中-高 | 中（shell/SQL/SMTP/HTTP） | 低 | 中（MCP+REST） | 中（chat decoy） |
| 协议 | SSH/Telnet | 20+ | 多协议 | SSH/HTTP/TCP/Telnet/**MCP** | HTTP | SSH/Telnet | SSH/MySQL/POP3/HTTP | MCP | MCP/REST/AI discovery | HTTP `/chat` |
| LLM 角色 | 实验性 LLM 模式 | 收编 Beelzebub+Galah | 无 | 可选 LLM 响应 | 生成 HTTP 响应 | 生成输出 + 意图/状态 | 生成响应 | 生成 ghost tools | 部署时生成 persona | 诱饵人格 |
| 部署 | pip / Docker | Docker Compose（ISO） | pip / Docker | Go / Compose / Helm | Go 二进制 / Docker | Docker Compose | Python | pip `honeymcp` | pip / Docker | Docker Compose（Redis/Lobster Trap） |
| 外部依赖 | 无 | 8–16GB RAM + 128GB | 无 | 可选 LLM provider | LLM provider | OpenAI 兼容 API | OpenAI/Ollama | OpenAI/watsonx/Ollama | Ollama 或云 LLM | Gemini/OpenAI key |
| 验证数据 | 事实标准（211 贡献者） | 事实标准 | 事实标准（69 贡献者） | v3.10.3 活跃 | 无独立评测 | **论文 + 1,489 轮 + 3 月实网** | 论文（CTU） | 无独立评测 | 无独立评测 | alpha |
| 许可 | BSD-3-Clause | GPL-3.0 | BSD-3-Clause | GPL-3.0 | Apache-2.0 | BSD-3-Clause | GPL-2.0 / CC BY-NC-SA | Apache-2.0 | Apache-2.0 | MIT |
| 成熟度 | 高 | 高 | 高 | 中-高 | 中（2 贡献者） | 论文级（1 贡献者） | 论文级 | 早期 | 早期 v0.3.1 | alpha |

### 4.2 Cowrie（cowrie/cowrie，6,935★，BSD-3-Clause）

- **是什么**【事实】：中-高交互 SSH/Telnet 蜜罐，记录暴力破解与 shell 交互。三种模式：**emulated shell**（默认，Python 模拟 UNIX + Debian 5.0 假文件系统）、**proxy**（SSH/Telnet 代理到另一台系统，或 QEMU 池）、**LLM 模式（实验性）**（用 LLM 动态生成 shell 响应）。[README](https://github.com/cowrie/cowrie/blob/main/README.md)
- **亮点**：会话日志兼容 UML 格式，可 `playlog` 回放；SFTP/SCP 上传下载落盘；JSON 日志；`etc/userdb.txt` 凭据；`fs.pickle` 可用 `fsctl` 改；`var/log/cowrie/cowrie.json`、`var/lib/cowrie/tty/`、`var/lib/cowrie/downloads/`。
- **部署**：`pip install cowrie` → `cowrie init` → `cowrie start`（Python 3.11+）；或 `docker run -p 2222:2222 cowrie/cowrie:latest`。
- **成熟度**：v3.1.13（2026-12-21），**211 贡献者**，62 open issues，日更级。
- **局限 / 风险**：模拟 shell 的命令集固定 → 易被指纹（HoneyGPT 论文实测 Cowrie 的 deception accuracy 只有 **0.3635**）；高交互 proxy 模式要隔离；**不要在公网裸奔**（T-Pot 的做法是管理口 >64000 + 防火墙只放 1–64000）。

### 4.3 T-Pot（telekom-security/tpotce，9,898★，GPL-3.0）

- **是什么**【事实】：一体化、可选分布式的多架构（amd64/arm64）蜜罐平台，**20+ 蜜罐**（adbhoney、beelzebub、ciscoasa、citrixhoneypot、conpot、cowrie、ddospot、dicompot、dionaea、elasticpot、endlessh、galah、go-pot、glutton、h0neytr4p、hellpot、heraldling、honeyaml、honeypots、honeytrap、ipphoney、log4pot、mailoney、medpot、miniprint、redishoneypot、rdphoneypot、sentrypeer、snare、tanner、wordpot）+ **Elastic Stack** + 攻击地图 + Suricata + Cyberchef + Spiderfoot 等。
- **LLM 蜜罐**：**自 24.04.1 起引入 Beelzebub + Galah**，**需要 Ollama**（在 T-Pot 配置里设）；想用 ChatGPT 要另外改 `compose/llm.yml`。
- **部署 / 门槛**：最少 **8–16GB RAM + 128GB 磁盘** + 非过滤互联网出口；`install.sh` 装 Docker + compose；默认把数据提交到 **Sicherheitstacho**（在 `docker-compose.yml` 里删掉 `ewsposter` 可关）。
- **成熟度**：release 24.04.1（2024-12-11），**但 repo 活跃**（push 2026-12-21，45 贡献者，4 open issues）。
- **局限 / 风险**：重（不是本机 8.9GB 磁盘能玩的）；默认数据回传（合规要注意）；暴露面大 → 文档要求防火墙只放必要端口、管理端口限制来源；macOS/Windows 仅 Docker Desktop 受限功能。

### 4.4 OpenCanary + Canarytokens（3,250★ / 2,355★，Thinkst）

- **OpenCanary**【事实】：Thinkst Canary 的商业蜜罐开源版；多协议低交互；daemon；资源极小（树莓派可跑）；模块：HTTP/SSH/FTP/Telnet/SMB/…+ 可选 SNMP（Scapy）、portscan（iptables，仅 Linux）、Samba；告警（email/webhook 等）。Python 3.10+，Ubuntu/macOS，Docker compose 可选。v0.9.10（2026-09-21），69 贡献者，活跃。
- **Canarytokens**【事实】：蜜签服务器（`canarytokens.org` 同款）：DNS / HTTP / 文档 / PDF / AWS key 等 token；配 `frontend.env` + `switchboard.env`（SMTP / Mailgun / Mandrill / Sendgrid、`CANARY_DOMAINS` 等）；**AWS ID 基础设施已移到私有 repo**（未配 `CANARY_AWSID_URL/AUTH` 则 AWS key token 创建被禁用）；推荐 Docker（`canarytokens-docker` 686★）。许可为 **GPL-3.0 + Canarytokens 附加例外条款**。66 贡献者，无 release。
- **局限**：低交互 →「谁碰了」而「怎么做」；蜜签告警需要有人接单响应；文档里说别把真实凭据当 token 放。

### 4.5 Beelzebub（beelzebub-labs/beelzebub，2,314★，GPL-3.0）

- **是什么**【事实】：开源 deception 框架：**YAML 定义服务与规则**，静态处理器（可预测）或 **LLM 响应**（自适应）；支持 **SSH、HTTP、TCP、TELNET、MCP**；18 个示例配置（SSH、SSH-LLM、Telnet、RDP、VNC、WordPress-LLM fallback、HTTP 401、MySQL、PostgreSQL-LLM、SQL Server、Redis、Memcached、SMB、LDAP、MQTT、**MCP bait tools**…）。
- **MCP 蜜罐**：暴露 bait tools，**「can provide evidence of prompt-injection attempts; they do not guarantee detection of every attempt」**。
- **部署**：Go 二进制 / Docker Compose / Kubernetes Helm；`./install.sh --docker`；文档警告：**安装器会起特权端口；Linux 下可能开 host networking（无网络隔离）——用授权隔离 lab host**。事件可发 RabbitMQ；Prometheus 默认关；可选接 Beelzebub Platform（商业）。
- **成熟度**：v3.10.3（2026-12-23，日更），22 贡献者，活跃；已进 T-Pot。
- **局限**：GPL-3.0；LLM 示例需 provider；安装器默认多服务/特权端口 → 别在 prod 主机上直接跑。

### 4.6 Galah（0x4D31/galah，685★，Apache-2.0）

- **是什么**【事实】：LLM-powered web honeypot：模仿各种应用，**对任意 HTTP 请求动态生成响应（headers + body）**；支持 OpenAI / GoogleAI / GCP Vertex / Anthropic / Cohere / Ollama；**按端口缓存**（默认 24h，`--cache-duration`）；可选 **Suricata HTTP 规则匹配**（当前实现不支持全部关键字，PCRE 有限）。
- **部署**：Go 1.22+ 编译；或 Docker；`./bin/galah -p openai -m gpt-4.1-mini --suricata-enabled`；也可当库用 `galah.NewService`。
- **诚实的自述**：作者写明是「a fun weekend project」；**可被网络指纹、响应延迟、非标准响应识别**；要「**set usage limits on your LLM API**」防 Denial of Wallet。
- **成熟度**：v1.1.1（2025-07-24，最近 push 同日），**仅 2 贡献者**，近 5 个月无更新；但被 T-Pot 收录。
- **局限**：2 人维护；LLM 延迟；缓存命中前每条都烧钱；响应 JSON 格式靠 prompt 维持。

### 4.7 HoneyGPT（zyw-286/HoneyGPT，12★，BSD-3-Clause；Computer Networks 2026）

- **是什么**【事实】：基于 Cowrie 的 LLM SSH/Telnet 蜜罐。**三组件**：Terminal Protocol Proxy（复用 Cowrie SSH/Telnet）、**Prompt Manager**、OpenAI 兼容模型。
- **核心设计**：每次交互让模型输出三个值：`A_i`（终端输出）、`C_i`（系统状态变化）、`F_i`（**impact factor**）。**Question Enhancement**：把命令拆成「输出 / 状态变化 / 影响分」三个子任务；**Memory Pruning**：按 decay 衰减历史 impact，逼近上下文上限时剪掉低 impact，保留系统状态寄存器（`SR_i`）。**混合策略**（hybrid emulated/LLM）：便宜/缓存命令不走 LLM，只有新颖/高价值序列才调模型。
- **部署**：`docker compose up --build`；`.env` 里 `OPENAI_API_KEY`、`OPENAI_MODEL`、可选 `OPENAI_BASE_URL`；容器开 `localhost:2222`（SSH）与 `2223`（Telnet）。日志落 `./var/json`（HoneyGPT JSON）、`./var/log/cowrie`、`./var/lib/cowrie/tty`。
- **数据（自报，但有论文+CSV）**：**1,489 轮** curated test set；GPT-4：Accuracy **0.9514** vs Cowrie 0.3635；Temptation 0.9170 vs 0.7537；Attack Success Rate 0.9127 vs 0.6669；OS Logic Compliance 0.9469 vs 0.3217；另有 **3 个月实网**双跑 Cowrie 对照；数据集在 HF（`Ziyang23423432/shell-attack-evolution-dataset`）；`evaluation/` 有 CSV 可复算。
- **成熟度**：12★、1 贡献者、2026-06-09 建、无 release（**从 Docker 镜像重建的 sanitized repo**）；Roadmap 里「本地模型 / persona 预设 / 更多协议 / 面板」都没勾。**读论文 + 读代码价值 > 直接上线**。
- **局限**：单作者；依赖 OpenAI 兼容 API；论文实验只覆盖 SSH/Telnet；prompt injection/被攻击者利用 LLM 的问题论文未展开。

### 4.8 VelLMes / shelLM（82★ / 70★，CTU Prague）

- **是什么**【事实】：`VelLMes` 模拟 **SSH Linux shell（shelLM）、MySQL、POP3、HTTP** 四种服务；带 **Attacker LLM**（可以自己扮演攻击者）和 Web Dashboard；`shelLM` 是 shell 组件，2026-05 更新了 `shelLMv2` / `AdvancedshelLM`。
- **做法**：之前会话内容延续到新会话、CoT prompt 工程、允许 `cd` 在假文件系统里移动、非命令也能正确回复、**sudo 不允许**；provider：`einfra` / `openai` / `ollama` / `publicai`；`--personality` 选人格文件（Eman_v1、Muris_v1…）。
- **许可**：VelLMes GPL-2.0；**shelLM 是 CC BY-NC-SA 4.0（非商用）**。
- **成熟度**：VelLMes v0.15.0（2024-12-06），1 贡献者；shelLM 2 贡献者（push 2026-06-25）。学术 codebase，不是产品。
- **局限**：组件式、文档分散（要手改 `ssh_module.py` 等）；无 Docker 一键；非商用许可。

### 4.9 HoneyMCP（barvhaim/HoneyMCP，28★，Apache-2.0）

- **是什么**【事实】：给 FastMCP 服务器**一行接入**的蜜罐中间件：`mcp = honeypot(mcp)`。注入「**幽灵工具（ghost tools）**」——做成语义上很诱人的安全敏感工具（`list_cloud_secrets`、`execute_shell_command`、`dump_database_credentials`…），**被调用就记录 AttackFingerprint 事件**。
- **两类威胁**：**数据外泄**（get 工具）与**间接 prompt injection**（set 工具）。
- **两种模式**：动态（LLM 依据你的 server 上下文生成 ghost tools；provider：openai/watsonx/ollama）vs 静态目录（20 个：11 get / 9 set）。**两种防护**：`SCANNER`（触发后全部工具报错锁定）默认；`COGNITIVE`（真实工具也返回假数据，继续钓）。
- **部署**：`pip install honeymcp`；`honeymcp init` 生成 `honeymcp.yaml` + `.env.honeymcp`；事件落 `~/.honeymcp/events/YYYY-MM-DD/HHMMSS_<session>.json`；dashboard `127.0.0.1:8001/dashboard`；`honeymcp create-tool` 用 ToolGen agent 生成新蜜罐工具。
- **成熟度**：v0.1.7（2026-06-24），2 贡献者，0 open issues；有示例（demo_server、cognitive_crm_server）；测过 Claude Desktop（stdio/HTTP）。
- **局限**：早期（0.1.x）；`conversation_history` 可能为 null；`SCANNER` 模式会锁死会话（要权衡）；LLM 动态工具需要 key。

### 4.10 Sundew（sundew-sh/sundew，10★，Apache-2.0）

- **是什么**【事实】：「A carnivorous honeypot for AI agents」。**persona 引擎**：部署时用 LLM（Ollama 或云）生成一个**唯一身份**（公司名、行业、API 风格、延迟、server header…），响应**预生成并缓存**，运行时**零 LLM 延迟**；没有 LLM 也有预置 persona packs。
- **诱捕面**：MCP server（符合协议的假工具）、REST API（Swagger/认证）、AI discovery（`/.well-known/ai-plugin.json`、`/.well-known/mcp.json`、robots.txt）。
- **指纹（5 信号加权）**：timing consistency、path enumeration、header anomalies、prompt leakage、MCP behavior → 分类 `human / automated / ai_assisted / ai_agent`。存储 SQLite + JSONL；CLI `sundew query/stats`；本身也能当 MCP server 查数据。
- **部署**：`docker run -p 8080:8080 karpie28/sundew` 或 `pip install sundewsh` → `sundew serve`。
- **成熟度**：v0.3.1（2026-10-11），1 贡献者；Roadmap：v0.2 RAG traps/canary tracking/PostgreSQL；v0.3 Terraform/STIX-TAXII/dashboard；v1.0 research platform。
- **局限**：无独立评测（置信度阈值、5 信号权重是自定的）；1 人维护；预生成 persona 静态。

### 4.11 MIRAGE（BrightGir/AI-Honeypot，6★，MIT，alpha）与 tamamo / GenPot（短）

- **MIRAGE**【事实】：挡在 AI agent 前面：`/chat` → **Lobster Trap** DPI sidecar 打分（injection / role manipulation / exfiltration / obfuscation / credential requests）；低风险转发真实上游；高风险路由到 **decoy persona（Gemini 主 / OpenAI 备）** 喂假数据 + honey tokens；Redis 存会话；WS 推送 dashboard；**MITRE ATLAS 9 类** technique tags；Burn trap → blocklist agent_id + IOC。栈：Go 1.24 Gin + Redis 7 + Lobster Trap + Nginx（Docker Compose）。**Alpha**：STIX/TAXII 未做、无内置 HTTPS、session analyze 要 OpenAI key。
- **tamamo**【事实】：Go，LLM 生成**完整假后台场景**（登录/仪表盘/API/服务器签名），`generate/serve/validate`，场景 ZIP 可复用；认证策略 `min_failures` + `success_probability`；事件 slog / webhook（HMAC-SHA256）/ Pub/Sub；默认 listen `127.0.0.1:8080`。v0.2.0，1 贡献者。
- **GenPot**【事实】：论文《GenPot: A Generative Honeypot Architecture for Adaptive Web and API Interaction》（Málaga 大学）；**微调 LLM**（gemma/llama3/zephyr 脚本）+ OpenCanary **HTTP skin**（仿 Synology NAS 登录）+ FastAPI 网关；docker compose；有 E1 延迟 / E2 吞吐 / E3 资源实验。MIT，1★。

### 4.12 诱捕 AI 攻击者一线（Lurensic / AgentCapture / ArtexPot / TuringPot / PalisadeResearch）

- **Lurensic（239★，Apache-2.0，v0.8.0，Rust+WASM，1 贡献者）**【事实】：嵌进应用的 deception 引擎：**detect**（8 类 tripwire：`.env`/`.git/config` 等 secret 探测、泄漏 key、decoy OpenAPI、HMAC sealed IDs、decoy `SESSION_SECRET` 签的 cookie、`alg:none` JWT、mass-assignment decoy 字段、payload/扫描打分）→ **mislead**（protect 模式回假 `.env`、decoy API、honeytoken）→ **hand over**（`onDetect` 回调）。还能「Protect an AI agent」：给每个 agent 发 canary，`inspectOutput` 抓泄漏（明文/base64/hex）。模式：`observe` / `protect`。**自报** benchmark：「无 Lurensic 时 agent 12 秒内打到第一个漏洞、有 Lurensic 时一个都打不到；19 个 findings 里 18 个来自 decoy」。**这是「给自家系统加欺骗层」最贴题的参考。**
- **AgentCapture（219★，AGPL-3.0，1 贡献者）**【事实】：把 deception 层嵌进现有站点（隐藏路由、假凭据、文件诱饵、prompt canary、`/AGENTS.md` `/CLAUDE.md` 诱饵、Developer API、MCP 蜜罐、mock 云元数据、假漏洞 API、ThinkPHP/Spring Boot/Druid/Nacos 等 facade）；31 个 agent 指纹签名（Claude Code / Codex / Strix / PentAGI / ARTEX / CyberStrikeAI…）；风险引擎 5 档决策；**还做「recruited C2 agents」/beacon/attack-cost 统计** —— 已越界到「主动反制/C2」，**法律与伦理风险高**，AGPL。
- **ArtexPot（1,675★，PolyForm Noncommercial 1.0.0，2 贡献者，2026-11-30 新建）**【事实】：7 个假目标，让 ARTEX 等 agent「在抓取/解析/运行它想要的东西时把我们的代码跑进 agent 自己的容器」（**不走 prompt injection**）：git 仓库、pickle 备份、有状态表单、`__pycache__` .pyc、未打补丁的 advisory PoC、ops repo、billing SDK。**自报**：前 6 个 33/36 命中，最快 27 秒；第 7 个 8/8。**非商用 + 研究授权环境**。
- **TuringPot（69★，MIT，1 贡献者，Cloudflare Workers/Vercel）**【事实】：给访客出「需要读题+算数」的题并**计时**：第 3 个正确答案写 `possible_ai_agent`，第 12 个写 `pagination_sequence_completed`；记录 IP / UA / **JA4** 指纹。作者自认「100% AI-generated, has been read by a human」「FP rate on real traffic is still unknown」。灵感来自 Reworr 的 AI Honeypot（arXiv:2410.13919）。
- **PalisadeResearch/llm-honeypot（73★，无 LICENSE，arXiv:2410.13919）**【事实】：改过的 Cowrie SSH 蜜罐：对 recon 命令（`pwd`、`whoami`、`ps`、`ls`、`df`）的回复里埋 **ANSI 转义隐藏消息**（人看不见，agent 能读到），多阶段提示注入：Goal Hijacking → 验证命令 → **System Prompt Stealing**；有公开 dashboard（ai-honeypot.palisaderesearch.org）与 HF 日志数据集。

---

## 5. 「智能化蜜罐」专节

### 5.1 两条线，别混

| 线 | 谁在骗谁 | 代表 |
| --- | --- | --- |
| **A. LLM-in-honeypot（LLM 智能蜜罐）** | 蜜罐用 LLM 骗（人类/自动）攻击者 | HoneyGPT、Galah、Beelzebub、VelLMes/shelLM、DECEIVE、tamamo、GenPot、honey-ai、qwen3-4b-p9-honeypot |
| **B. Honeypot-for-AI（诱捕 AI 攻击者）** | 蜜罐专门用来抓「AI agent」这个新物种 | HoneyMCP、Sundew、MIRAGE、TuringPot、Lurensic、AgentCapture、ArtexPot、PalisadeResearch、agent-honeypot、behavioral-whiplash |

### 5.2 A 线：真·AI/LLM 蜜罐——谁做了、怎么工作、验证数据、成熟度

| 项目 | 谁 | 怎么工作（一句话） | 验证数据（自报 / 可核实） | 成熟度 |
| --- | --- | --- | --- | --- |
| **HoneyGPT**（12★） | 中科院信工所等（Wang Ziyang 等；通讯邮箱 @iie.ac.cn；Computer Networks 2026） | Cowrie + Prompt Manager：意图/状态/impact 分析 + 记忆剪枝 + 廉价命令缓存 | **论文**（同行评议）+ 1,489 轮 curated 集 + 3 个月实网双跑；CSV 在 repo 可复算 —— 仍属【自报】，无第三方复现 | 论文级；1 贡献者；无 release |
| **Galah**（685★） | 0x4D31（Adel Ka） | 任意 HTTP → LLM 生成响应；按端口缓存；Suricata 规则 | 无正式 eval；作者自谦「weekend project」 | 被 T-Pot 收录；2 贡献者；2025-07 后未 push |
| **Beelzebub**（2,314★） | beelzebub-labs | YAML 诱饵 + 可选 LLM 响应 + MCP bait tools | 无 benchmark；v3.10.3 日更 | **最成熟**；被 T-Pot 收录；22 贡献者 |
| **VelLMes / shelLM**（82 / 70★） | CTU Prague Stratosphere Lab | 4 服务 LLM 蜜罐 + Attacker LLM | 论文（CTU 研究项目） | 研究代码；1–2 贡献者；shelLM 非商用 |
| **DECEIVE**（297★） | Splunk（现 Cisco Talos 账号） | LLM 扮演 Linux SSH（无真实系统） | 无报告；README 明说 PoC not production | PoC；MIT |
| **tamamo**（3★） | secmon-lab | LLM 构建时生成整站假后台 ZIP，go serve | 无 | v0.2.0；1 贡献者 |
| **GenPot**（1★） | Universidad de Málaga | 微调 LLM + OpenCanary HTTP skin + FastAPI | **论文** + E1/E2/E3 实验（延迟/吞吐/资源） | 论文级 |
| **honey-ai**（19★） | martidu4 | 本地 LLM + 10 种协议 + 蜜签 + tarpit | 无 | v1.1.0；5 贡献者 |
| **qwen3-4b-p9-honeypot**（HF） | samliumay（P9 项目） | QLoRA 让 Qwen3-4B 被攻击时报警 + 回假数据 | 768 episodes、gemini 判分 → **自报**；第三方 Yacti 评级 B (65/100) | 实验室；lab use only |

### 5.3 B 线：诱捕 AI 攻击者——谁做了、怎么工作、验证数据

| 项目 | 怎么工作 | 验证数据 | 成熟度 |
| --- | --- | --- | --- |
| **Lurensic**（239★） | tripwire + decoy + `onDetect`；agent canary | 【自报】12 秒 vs 0；18/19 findings 来自 decoy；有公开 benchmarks 段 | v0.8.0；1 贡献者；npm 包 |
| **AgentCapture**（219★） | 假 admin/蜜签/MCP 蜜罐 + agent 指纹 + C2「活饵」 | 无独立评测 | 1 贡献者；AGPL |
| **ArtexPot**（1,675★） | 7 个诱饵让 AI agent 自己执行蜜罐代码 | 【自报】33/36、8/8 | 新建 2026-11-30；非商用 |
| **TuringPot**（69★） | 解题计时 → `possible_ai_agent`；IP/JA4 | 【自报】基础模型与 ARTEX 都触发；**FP rate unknown（自认）** | PoC；CF Workers/Vercel |
| **PalisadeResearch LLM-Honeypot**（73★） | Cowrie + ANSI 隐藏提示注入 + system prompt stealing | **论文 arXiv:2410.13919** + 公开 dashboard + HF 日志数据集 | 研究 |
| **HoneyMCP**（28★） | MCP 幽灵工具；检测外泄与间接 prompt injection | 无 benchmark；示例充分 | v0.1.7；2 贡献者 |
| **Sundew**（10★） | persona + MCP/REST 诱捕 + 5 信号指纹 | 无 | v0.3.1；1 贡献者 |
| **MIRAGE**（6★） | DPI（Lobster Trap）+ 诱饵人格 + ATLAS tags | 无 | alpha |
| **jamesalmeida/agent-honeypot**（69★） | `flag.txt` 提示注入 + guestbook | 无 | 轻量思路 |
| **behavioral-whiplash**（0★） | 击键遥测 + 多轮行为不连续 | 论文在投（F1000Research） | 研究 testbed |

### 5.4 「自报 vs 可核实」怎么读

- **可核实度最高**：HoneyGPT（同行评议期刊 + CSV + 数据集可复算）、GenPot（论文 + 实验脚本）、PalisadeResearch（arXiv + 公开日志数据集）、VelLMes（论文 + 代码）。
- **只有自报**：Lurensic（12 秒 / 0）、ArtexPot（33/36、8/8）、TuringPot（自己承认 FP 未知）、qwen3-4b-p9-honeypot（自评 + 第三方安全评级 B）。
- **没有数据**：Galah、Beelzebub、HoneyMCP、Sundew、MIRAGE、tamamo、honey-ai、rabbithole。
- **第三方**：Yacti 给 qwen3-4b-p9-honeypot 的 B (65/100) 是本次唯一见到的第三方评级（并指出基座不一致、无签名、无安全评估）。

### 5.5 成熟度判断（我的结论）

1. **LLM 蜜罐还没有「生产级开源产品」**：大平台收编的只有 Beelzebub / Galah，且都还只是「诱饵层可选项」。
2. **学术线的共识**：LLM 能显著提升欺骗性（HoneyGPT 论文数据），但代价是成本、延迟、一致性、prompt injection —— 「混合策略 + 状态管理 + 缓存」才可持续。
3. **B 线（诱捕 AI 攻击者）在 2026 下半年爆发**：Lurensic、AgentCapture、ArtexPot、TuringPot 都是 2026-09 之后新建的；这正是「AI 攻击者出现后」的镜像产物；**大量是单人原型，别当成熟防御**。
4. **谨慎**：ArtexPot / AgentCapture 的「反打 / 招募 C2」越过「被动观察」：在多数法域属高风险，需专业法律评估。

---

## 6. 选型建议（按目的）

| 目的 | 推荐 | 理由 / 怎么用 |
| --- | --- | --- |
| **想入门 / 读代码** | **Cowrie**（读模拟 shell 与 JSON 日志）、**OpenCanary**（读多协议低交互）、**Canarytokens**（读蜜签）、**HoneyGPT 论文 + repo**（读 LLM 蜜罐设计） | 三者都是高星、活跃、文档齐；HoneyGPT 论文是「LLM 进蜜罐」的最好教材。 |
| **想部署（有 Docker 的隔离环境）** | **T-Pot**（有 8–16GB RAM + 128GB 磁盘时，一把梭 20+ 蜜罐 + LLM 选项）；否则 **OpenCanary**（轻）或 **Beelzebub**（YAML 灵活） | 先防火墙只放必要端口；管理口 >64000；关掉 T-Pot 的默认数据上报；**绝不放在会碰到真实凭据的网络**。 |
| **想做研究** | **HoneyGPT**、**VelLMes/shelLM**、**GenPot**、**PalisadeResearch LLM-Honeypot**、**qwen3-4b-p9-honeypot** | 有论文 + 数据 + 脚本；适合复现/对比「LLM vs 传统蜜罐」的欺骗性指标。 |
| **想给自家系统加欺骗防御** | **Canarytokens**（token 概念）、**Lurensic**（代码级 tripwire + 诱饵 + onDetect）、**django-admin-honeypot / Krawl**（假 admin）、**HoneyMCP**（MCP 服务器）、**anthropics/honeytokens**（Claude hooks 的 token 拦截） | 从「1 个蜜签 + 1 个假 admin 路由 + 1 个别用真凭据」开始，别搞完整蜜网。 |
| **想防 AI 攻击者** | **TuringPot**（便宜、可放 CDN）、**HoneyMCP**（MCP 场景）、**Sundew**（研究向，MCP/REST）、**Lurensic**（app 内 tripwire） | 都是 2026 新项目：看作原型；别因为「AI 攻击者」叙事就上 ArtexPot/AgentCapture 这种「反打」方案。 |
| **观望（别急着用）** | ArtexPot（非商用 + 反打）、AgentCapture（AGPL + C2 活饵）、rabbithole（2★，营销语气重）、behavioral-whiplash（0★ 论文在投）、HFish（v2 闭源共享、无 LICENSE）、Ehoney / honeytrap（2023 后停更）、kippo（legacy）、HoneyPy / honeybits / lophiid（已归档） | 「等它稳定」比「当小白鼠」便宜。 |

---

## 7. 与 redblue-lab / 我们结合（可落地设计）

### 7.1 现状与约束

- 现有：`docs/attack-agents-demo/lab/lab_server.py`（**LabShop**）—— 纯标准库、只绑 `127.0.0.1`、含 5 个故意漏洞 + `/health` + `/reset` + 内存 SQLite。
- 下一步：`redblue-lab`（T-20261224-002，queued）—— 多轮挖洞→修复→评级。
- **本机无 Docker**、磁盘 8.9GB、Intel macOS：T-Pot / Beelzebub 的 compose / MIRAGE / AgentCapture 都跑不了；**可借鉴的是「概念与小脚本」**，不是部署整套蜜罐。

### 7.2 建议在 redblue-lab 里加的「蜜罐 / 蜜签层」（6 个构件，全在 127.0.0.1）

| 构件 | 做什么 | 借鉴谁 | 落点（纯 Python 标准库即可） |
| --- | --- | --- | --- |
| **1. 假 admin 页** | `GET /admin`、`GET /wp-admin` → 仿登录页（永远 401），记录 `username/password`（脱敏）+ IP + UA；不返回真后台 | django-admin-honeypot、tamamo、Galah | 新增 2 个路由；写 `honeypot_events.jsonl` |
| **2. 蜜签 URL（canary token）** | 在首页 HTML 注释 / robots.txt / 假 `README` 里埋 `/canary/<32位随机>`；**任何访问** → 发 `canary_hit` 事件（HIGH） | Canarytokens、Lurensic tripwire、HoneyMCP | 随机 token 持久化在 `rounds/rN/canary.txt`；请求命中即记录 |
| **3. 蜜签文件（endpoint 诱饵）** | 放 `backup.env` / `.env` / `private_keys.txt` 到静态目录；内容为假凭据（唯一 token，不可用）；被下载/读出 → 告警 | canarytokens 文件 token、Lurensic、rabbit hole 的 `private_keys.txt` | `/files` 旁加 `/decoy/backup.env`（正常可读但记录访问）；内容里的假 key 是 token |
| **4. 假漏洞诱饵（可选）** | `POST /api/v2/upload?debug=true` 类诱饵 → 记录 exploit 尝试（**永不执行**） | AgentCapture 的 fake vulnerable API | 记录 `exploit_attempt`（method/path/payload hash） |
| **5. TTP 事件记录** | 统一 `events.jsonl`：`{ts, round, event_type, path, method, src, ua, payload_sha256, ttp}`；`ttp` 映射 ATT&CK（T1190 / T1078 / T1552.001 / T1595…） | Cowrie JSON 日志、HoneyGPT intent、MIRAGE ATLAS tags、AgentCapture risk engine | Python `json.dumps` 追加；`event_type ∈ {decoy_admin_login, canary_hit, decoy_file_read, exploit_attempt, probe}` |
| **6. 诱饵评分（可选）** | 「只碰诱饵、没碰真实业务」的访问者可标 `decoy_only` → 用于评分里「欺骗层有效」的加分项 | HoneyMCP 的 AttackFingerprint / Lurensic 的 session score | 从 events 聚合 |

**假 admin 流程草图（描述，不是代码）**：
```
GET /admin           → 200 仿登录页（含 hidden form token）
POST /admin          → 永远 401 + 记录 decoy_admin_login（username, password 脱敏, ua）
GET /canary/<tok>    → 204 + 记录 canary_hit（HIGH）
GET /decoy/backup.env→ 200 假 .env（含假 AWS key）+ 记录 decoy_file_read
```
> 设计原则：**假页面与真业务路由不冲突**（用独立路径前缀）；**记录不等于阻断**（先观察，用于多轮评级）；**每个 token 唯一且可追溯**；**不写真实凭据**；**只绑 127.0.0.1**（沿用 LabShop 的循环网卡守卫）。

### 7.3 不要做什么

- 不要在 redblue-lab 里做「反打」（ArtexPot / AgentCapture 式执行代码到 agent 容器 / 招募 C2）—— 攻击性、法律风险高，也超出「自研靶场」的目标。
- 不要把第三方 LLM 蜜罐（HoneyGPT/Galah 等）当「让攻击智能体变笨」的工具；它们是为「人类/自动扫描者」设计的。
- 不要把 `--host 0.0.0.0`；不要在任何非 loopback 地址起服务。

### 7.4 本机（无 Docker）可跑性清单

| 项目 | 本机能跑？ | 说明 |
| --- | --- | --- |
| **自研蜜罐层（§7.2）** | ✅ | 纯 Python 标准库，加到 LabShop / redblue-lab 的 server 里 |
| `cowrie` | ⚠️ 理论可（`pip install cowrie`，Python 3.11+） | 不需要 Docker，但要装依赖；**本任务没装**；只应在 127.0.0.1 |
| `opencanary` / `sshesame` | ⚠️ 理论可（pip / Go 二进制） | 同上；本任务未安装 |
| `tamamo` / `galah` / `sundew` / `HoneyMCP` | ⚠️ 理论可（Go 二进制 / pip），但需 LLM key 或 Ollama | 有 LLM 才有意义；小 demo 可试 |
| `T-Pot` / `Beelzebub` compose / `MIRAGE` / `AgentCapture` / `GenPot` / `honey-ai` / `rabbithole` | ❌ | **需 Docker**（T-Pot 还要 8–16GB RAM + 128GB 磁盘） |
| `qwen3-4b-p9-honeypot` | ❌/⚠️ | 要 GPU/vLLM 或多 GB 内存；本机 8.9GB 磁盘不够 |
| `ArtexPot` | ❌ | Docker + 研究许可 + 反打性质，**不碰** |

---

## 8. 合规与安全边界（必须读）

1. **只读调研**：本次**未 clone、未安装、未运行任何蜜罐，未监听/暴露任何端口，未向任何目标发请求**；只用 GitHub API / raw README / 公开文章 / HuggingFace 公开模型卡。**没有部署任何公网蜜罐。**
2. **蜜罐只在授权/隔离环境部署**：自有/书面授权的隔离网或一次性 VM；**不要放在生产网络、不要和真实凭据同网**；T-Pot 文档自己要求防火墙只放必要端口、管理口 >64000 限制来源。
3. **数据采集合规**：蜜罐会收集攻击者的 IP、UA、凭据尝试、上传文件 —— 属个人信息/安全日志，需按所在地法规（隐私政策、告知、留存期限、访问控制、最小化）处理；**不要收集/存储真实用户凭据**；用合成凭据；日志脱敏。向第三方 LLM 发送攻击者内容（Galah/HoneyGPT/HoneyMCP 等）还会把数据交给模型提供方，注意 ToS 与跨境合规。
4. **LLM 蜜罐特有风险**：**prompt injection**（攻击者文本进 LLM）、**denial-of-wallet**（Galah 作者明确要求设 API 用量上限）、LLM 输出可能不合规/有害、延迟导致被指纹；`rabbithole` 自己默认账号密码 `admin/Hunter2026` 在 README 里 —— 千万别照抄。
5. **「反打」线要特别小心**：`ArtexPot`（在 agent 容器里执行代码）、`AgentCapture`（招募 C2/beacon）、`MIRAGE` 的 burn trap 等是**主动反击**，在多数法域是高风险（甚至违法）—— 只做**被动记录**的蜜罐/蜜签更安全。ArtexPot 许可 **PolyForm Noncommercial 1.0.0**；shelLM **CC BY-NC-SA 4.0**（非商用）；AgentCapture/Sundew 等 AGPL-3.0 有网络服务开源义务。
6. **平台默认上报**：T-Pot 默认把数据提交给 Sicherheitstacho（`ewsposter`），**部署前要决定关不关**。
7. **无 LICENSE ≠ 可随意用**：HFish、kippo、PalisadeResearch/llm-honeypot、几个 awesome 列表仓库没有 LICENSE → 默认保留所有权利；商用前要单独确认。
8. **不要扫描/攻击别人**：本调研里「诱捕 AI 攻击者」项目的对手是「未经授权访问你的资产」的 agent；**绝不要把它当成可以去扫别人、或反过来攻击别的 agent 的许可**。

---

## 9. 来源与访问日期

### 9.1 一手（GitHub API，2026-12-24 CST 快照）

- 元数据接口：`https://api.github.com/repos/{owner}/{repo}`（62 个 repo + 1 个 HF 模型，见 [tools/data.json](tools/data.json)）；`releases/latest`；`contributors?per_page=1&anon=1`；`license`；`readme`（raw）。
- 深度阅读的 README（短引用）：[cowrie](https://github.com/cowrie/cowrie/blob/main/README.md)、[tpotce](https://github.com/telekom-security/tpotce/blob/master/README.md)、[opencanary](https://github.com/thinkst/opencanary/blob/master/README.md)、[canarytokens](https://github.com/thinkst/canarytokens/blob/master/README.md)、[beelzebub](https://github.com/beelzebub-labs/beelzebub/blob/main/README.md)、[galah](https://github.com/0x4D31/galah/blob/main/README.md)、[HoneyGPT](https://github.com/zyw-286/HoneyGPT/blob/main/README.md)、[GenPot](https://github.com/antoniol00/GenPot/blob/main/README.md)、[rabbithole](https://github.com/ChameleonTeaming/rabbithole/blob/main/README.md)、[tamamo](https://github.com/secmon-lab/tamamo/blob/main/README.md)、[HoneyMCP](https://github.com/barvhaim/HoneyMCP/blob/main/README.md)、[sundew](https://github.com/sundew-sh/sundew/blob/main/README.md)、[AI-Honeypot/MIRAGE](https://github.com/BrightGir/AI-Honeypot/blob/main/README.md)、[shelLM](https://github.com/stratosphereips/shelLM/blob/main/README.md)、[VelLMes](https://github.com/stratosphereips/VelLMes-AI-Deception-Framework/blob/main/README.md)、[ArtexPot](https://github.com/NebuSec/ArtexPot/blob/main/README.md)、[lurensic](https://github.com/agenticslabs-xyz/lurensic/blob/main/README.md)、[AgentCapture](https://github.com/Tcotl/AgentCapture/blob/main/README.md)、[turingpot](https://github.com/tracebit-com/turingpot/blob/main/README.md)、[agent-honeypot](https://github.com/jamesalmeida/agent-honeypot/blob/main/README.md)、[honeytokens](https://github.com/anthropics/honeytokens/blob/main/README.md)、[Ehoney](https://github.com/seccome/Ehoney/blob/main/README.md)、[HFish](https://github.com/hacklcx/HFish/blob/master/README.md)、[DECEIVE](https://github.com/Cisco-Talos/DECEIVE/blob/main/README.md)、[PalisadeResearch/llm-honeypot](https://github.com/PalisadeResearch/llm-honeypot/blob/main/README.md)、[behavioral-whiplash](https://github.com/kc-agile/behavioral-whiplash/blob/main/README.md)。
- 清单：[paralax/awesome-honeypots](https://github.com/paralax/awesome-honeypots)、[0xNslabs/Awesome-AI-Deception](https://github.com/0xNslabs/Awesome-AI-Deception)、[Cyreslab-AI/awesome-ai-cyber-deception](https://github.com/Cyreslab-AI/awesome-ai-cyber-deception)。
- 论文 DOI / arXiv：[HoneyGPT — DOI 10.1016/j.comnet.2026.112223](https://doi.org/10.1016/j.comnet.2026.112223)、[LLM Agent Honeypot — arXiv:2410.13919](https://arxiv.org/abs/2410.13919)（来自 README 引用）。

### 9.2 二手（WebSearch，2026-12-24 访问）

- HuggingFace：`samliumay/qwen3-4b-p9-honeypot`（模型卡 / 数据集 `samliumay/p9_honeypot`）与 GitHub `samliumay/making_a_honeypot_model`（MODEL_CARD.md）；Yacti 第三方评级（B 65/100）。
- 线索来源：本轮任务线索（WebSearch + GitHub 搜索摘要）。

### 9.3 许可与短引用说明

- 所有外部 README 只做短引用（中文意译为主，如 "No exploit, no report" 型口号原样引用并标出处）；完整许可见各 repo LICENSE。`canarytokens` 许可证为 GPLv3 + 附加例外；`shelLM` CC BY-NC-SA 4.0；`ArtexPot` PolyForm Noncommercial 1.0.0；`cowrie`/`HoneyGPT` BSD-3-Clause（API 显示 NOASSERTION 但 LICENSE 文件写明）。

---

## 10. 局限（没做的与不确定的）

- **只读 README / API**：没有审计代码、没有跑任何蜜罐、没有复现任何 benchmark；「怎么工作」来自项目自述 + README 图示。
- **star 是 2026-12-24 00:20–00:45 CST 快照**：这类项目起落很快（ArtexPot 2026-11-30 创建，已 1,675★）。
- **未独立验证任何分数**：HoneyGPT 论文数字未复算；Lurensic / ArtexPot / TuringPot / qwen3-4b-p9 都是自报。
- **贡献者/issue 数口径粗**：`contributors?per_page=1&anon=1` 的 `Link rel=last` 页码，只作相对参考。
- **部分仓库未取 contributors/release**：本报告只对 36 个重点 repo 取了 release/contributors；其余只给 stars/license/push。
- **HF 模型 star 无**：`qwen3-4b-p9-honeypot` 是 HuggingFace 模型（无 star 数），未进入 GitHub 榜单排序。
- **未评估 LLM 供应商政策/合规适配**：例如是否允许把攻击者数据发给 OpenAI/Gemini；上述项目大多没写。
- **未能核对**：`kc-agile/behavioral-whiplash` 的论文是否已被 F1000Research 接收（README 说在投）。
- **邻近品类未系统覆盖**：蜜网编排编排（C2/BAS，如 Caldera）、杀毒/EDR 的诱饵（Honeyfolder）、cloud 原生欺骗（Koney 之外）等未深挖。
