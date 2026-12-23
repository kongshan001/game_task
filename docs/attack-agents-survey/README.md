# 攻击型智能体（Offensive AI Agent）开源生态调研

> **任务**：T-20261223-007（docs-research）· 2026-12-23 飞书提问「调研下攻击智能体有哪些比较好的开源项目」
> **一句话**：**头部已从「玩具 Demo」进入「工程化 harness + 验证闸门」阶段**——最值得看的 5 个是 **Strix**（应用安全全能）、**Shannon**（No exploit, no report 白盒流水线）、**Decepticon**（16 专职 agent 红队）、**0xSteph/pentest-ai**（machine oracle 重放验证）、**Cairn**（黑板书状态空间搜索）；最值得**借鉴**的不是它们的扫描工具，而是 **「模型不能自己宣布成功」的验证闸门 + 沙箱 + fail-closed scope + 证据留痕**。
> **范围**：只读调研——只用 GitHub API / raw README / GitHub 文档 / WebSearch；**未 clone、未安装、未运行任何攻击工具，未向任何目标发请求**。仅限授权渗透 / CTF / 自有靶场。
> **访问日期**：**2026-12-24（CST）凌晨**；`gh api` 元数据快照采集于 2026-12-23 23:55 – 2026-12-24 00:10 CST；WebSearch 参考文章访问于 2026-12-24。star 会继续变。
> **标注约定**：【事实】= GitHub API / 仓库原文可复核；【自报】= 项目或厂商自己发布、未经独立评测的数字/结论；【推断】= 本文外推。外部原文只做短引用，来源与许可逐条列在文末。
> **交互版**：[index.html](index.html)（单文件、0 外链、可筛选/搜索/排序榜单 + 架构 tab + 自报分数对照 + 合规检查）· 自检：[shots/verification.json](shots/verification.json) · 数据：[tools/data.json](tools/data.json) · 署名：[CREDITS.md](CREDITS.md) · 经验条目：[EXPERIENCE.md](EXPERIENCE.md)（同 [docs/experience/2026-12-23-attack-agents-survey.md](../experience/2026-12-23-attack-agents-survey.md)）

---

## 效果展示

![交互页首屏：结论先行 + 最值得看的 5 个 + 关键数字（1440px）](shots/01-hero-1440.png)

![榜单：25 行已核实项目，可按类别/许可筛选、搜索、排序（1440px）](shots/02-leaderboard-1440.png)

![架构拆解 tab：8 个头部项目的定位/编排/沙箱/验证闸门（1440px）](shots/03-architecture-1440.png)

![自报 vs 独立验证：XBOW 类分数全部标成「自报」并写明口径（1440px）](shots/04-claims-1440.png)

![选型矩阵 + 合规边界（1440px）](shots/05-selection-1440.png)

![交互演示 GIF](shots/demo.gif)

> 移动端 390px 无横向溢出：[shots/06-mobile-390.png](shots/06-mobile-390.png)；浅色主题：[shots/07-light-1440.png](shots/07-light-1440.png)；自检结果：[shots/verification.json](shots/verification.json)。

---

## 0. 结论先行（TL;DR）

### 0.1 最值得看的 5 个（一句话理由）

| # | 项目 | ★（2026-12-24 API） | 许可 | 一句话理由 |
| --- | --- | ---: | --- | --- |
| 1 | [`usestrix/strix`](https://github.com/usestrix/strix) | **81,850** | Apache-2.0 | 最完整的**应用安全自主 Agent**：多 agent 编排 + Docker 沙箱 + Caido/Playwright/Python 沙箱 + OpenAPI/Postman 输入 + `strix view` 本地面板 + CI/headless，**黑盒/灰盒/带源码都能打**；但 open-core（Cloud/Enterprise 商业），787 open issues。 |
| 2 | [`KeygraphHQ/shannon`](https://github.com/KeygraphHQ/shannon) | **55,137** | AGPL-3.0 | **「No exploit, no report」最佳工程范式**：源码分析 → 候选对账去重 → 利用 agent 实测 → 无 PoC 直接丢弃 → SARIF 2.1.0；CI 门禁只认 `status: exploited`。只做白盒（黑盒是商业版），实验容器 ephemeral。 |
| 3 | [`BitterSecurity/Decepticon`](https://github.com/BitterSecurity/Decepticon) | **22,964** | Apache-2.0 | **最像真红队**：16 个按 kill chain 分阶段的专职 agent + 管理面/沙箱面**双网络** + Kali 沙箱 + 持久 tmux 交互 shell + RoE/OPPLAN + Neo4j 知识图谱；路线图正重写（Rust / Quantum runtime / desktop 未发），重但值得学。 |
| 4 | [`0xSteph/pentest-ai`](https://github.com/0xSteph/pentest-ai) | **1,919** | MIT | **反幻觉设计最值得借鉴**：**模型不能自己授「verified」**——独立 machine oracle 重放利用并做对照检查；proof capsule 可 `ptai replay`；bug-bounty profile 强约束 scope/速率/研究者 header；MCP/CLI/CI 三入口。 |
| 5 | [`oritera/Cairn`](https://github.com/oritera/Cairn) | **7,678** | AGPL-3.0 | **架构最不同**：无固定角色/无 workflow，黑板书 **Fact / Intent / Hint** 显式图 + 状态空间搜索（Bootstrap / Reason / Explore），worker 由 Claude Code / Codex / Pi 驱动；腾讯云黑客松线上赛 54/54 AK（【自报】第 3 名）。 |

**另类必看 3 个**：
- [`vxcontrol/pentagi`](https://github.com/vxcontrol/pentagi)（36,789★ / MIT / Go）——**自托管平台样板**：Docker Compose 全家桶（Go 后端 + Web UI + PostgreSQL/pgvector + 可选 Neo4j Graphiti 知识图谱 + Langfuse/Grafana），orchestrator→researcher/developer/executor 分工 + 执行监控 + Reflector；想「先把它当产品跑起来看」看它。
- [`0x4m4/hexstrike-ai`](https://github.com/0x4m4/hexstrike-ai)（16,510★ / MIT / Python）——**MCP 工具桥代表**：一个 FastMCP server 把 150+ 安全工具接给 Claude/Cursor/Copilot。**「工具数量 ≠ agent 能力」的典型**（README 的 98.7%/2.1%/89% 是【自报】且无方法学；只有 2 位贡献者、无 release、2026-08-03 后未更新）。
- [`GreyDGL/PentestGPT`](https://github.com/GreyDGL/PentestGPT)（17,066★ / MIT / USENIX Security 2024）——**学术起点与历史基线**：v1.0 改成驱动 Claude Code / Codex 的固定阶段 pipeline；legacy 模式是 **reasoning/generation/parsing 三会话 + Pentesting Task Tree（PTT）**；想读论文与理解这一波从哪来先看它。

### 0.2 核实后必须纠正的 7 件事

1. **搜索里的 star 数已明显偏低/失真**（详见 §2.3）：Strix 76.4k→**81,850**、Shannon 52.0k→**55,137**、PentAGI 34.5k→**36,789**、hexstrike 13.7k→**16,510**、**Decepticon 6.6k→22,964（+248%）**、Cairn 5.3k→**7,678**。【事实，2026-12-24 API】
2. **CyberStrikeAI 已于 2026-11-26 被永久闭源并从 GitHub 删库**：原 `Ed1s0nZ/CyberStrikeAI` → `AIPentest/CyberStrikeAI` 均已 404（AIPentest org 现有 0 个公开 repo）；ThreatBook（微步在线）9 月底收购后宣布停止开源，理由是已被用于自动化入侵（Kaspersky/Wiz/Team Cymru 案例；Shadowserver 11-29 数到 389 个暴露实例）；社区镜像仍在（`Sycun/CyberStrikeAI` 482★、`wangdefafaovo/CyberStrikeAI` 10★ 等）。2026-12 初又曝出 CVE-2026-144910（其 HITL 审计 Agent 错误授权，截至 2026-12-05 无官方修复）。【事实：API 404 + 多条媒体报道；见 §5】
3. **`aliasrobotics/cai`（9,907★）已归档（archived=true）**：README 写明「Archived. 不再有 release/bugfix/安全补丁」，研究（18 篇论文/30+ CVE/#1 CTF）转入闭源 CSI。**不要再作为「活跃推荐」**。【事实】
4. **`OWASP/Nettacker`（5,839★）不是 LLM Agent**，是传统自动化扫描框架（2017 年创建），榜单里只作关联工具对照。【事实】
5. **名字对不上号的几个长尾其实很小**：`Qompass AI/buccaneer` = **0★**（`qompassai/buccaneer`，Rust，Apache-2.0，v0.1.0）；`CyberClaw` 最匹配的是 `Lord1Egypt/CyberClaw` **1★**（MIT，public alpha）；`nullc0d30/HunterX` **19★**；`chainreactors/cyber-harness` 531★（`aiscan` 已重定向到它）；`ARTEX` 在 2026-10 已被撤出开源。**不要被「XX 大全/榜单」里的出现本身当成实力**。【事实】
6. **头部全是 2025–2026 新库**：除 PentestGPT（2023-02）、Nettacker（2017）、hackingBuddyGPT（2023-08）外，几乎全部创建于 2025 年后（Strix 2025-08、Shannon 2025-09、Decepticon 2025-06、Cairn 2026-04、T3MP3ST 2026-07）。**star 是关注度，不是能力证据**；爆发式涨星部分来自病毒式传播。【事实+推断】
7. **所有 XBOW 104 题分数都是自报/自跑，口径互不可比**：Decepticon 98.08%（自带 fork 的 benchmark，黑盒+tags）、T3MP3ST 90.1% 黑盒 / 98.7% 白盒（gpt-5.5，**明说这是单 agent ReAct 跑的不是 8 算子 swarm**）、Strix 96.15%（usestrix/benchmarks）、Shannon 96.15% **白盒**、PentestGPT 86.5%（2025-12 历史结果，仓库已无 XBOW runner）、Pentest-Swarm **21/22「可跑子集」**（104 题里 80 题没编过，只跑通 22 题，且**没用 LLM**）、XBOW 商用 85%。唯一较独立的公开对比是 Doyensec 的 Aikido vs XBOW 小样本（2 个应用、Aikido 赞助）：Aikido 49 vs XBOW 31 个经验证 TP。**看分数先看口径**。【事实+自报】

### 0.3 和我们相通的点（GTL / AI reviewer / 游戏 QA）

这些项目解决的正是我们也在解决的问题——只是战场在安全域：
- **可验证性 / 反幻觉闸门**：Shannon「No exploit, no report」、pentest-ai「model cannot award a verified verdict（oracle 重放 + 对照）」、VulnClaw「声明必须逐字符出现在真实工具输出」、T3MP3ST「verify-claims 27/27 可重算」↔ 我们的**证据三档 / gate json / 真实 GPU 截图 / 盲评**。
- **沙箱与隔离**：Docker ephemeral（Shannon/Strix）、双网络 Kali（Decepticon）、每项目容器（Cairn）↔ 我们「worker 独立上下文 + commit_paths 只提交声明路径」。
- **多 agent 编排 & 责任分离**：Shannon 的候选对账、Decepticon 的 kill-chain 角色、Cairn 的 stigmergy 黑板 ↔ 我们「角色分工（Designer→AD→Artist→Engineer→QA→复评）+ dispatcher」。
- **fail-closed scope**：Pentest-Swarm 在工具层+执行器双层强制 scope、pentest-ai 的 profile scope/rate/header ↔ 我们「不越界 / 文件所有权 / 只改声明路径」。
- **对「自报分数」的警惕**：它们的 XBOW 分数 = 我们的「自评/摆拍/只改反馈层」——**必须看独立复评与同口径对照**。

---

## 1. 口径与取证

| 项 | 内容 |
| --- | --- |
| 访问日期 | **2026-12-24（CST）凌晨**；star/fork/issue/license/created/pushed/archived 为 2026-12-23 23:55–2026-12-24 00:10 CST 的 `gh api` 快照 |
| 方法 | `gh api repos/<owner>/<repo>`（元数据）+ `releases/latest` + `contributors`（link header 计数）+ `license`（raw）+ `readme`（raw）；全文短引用只落 `/tmp/atk007`，未入库 |
| 深度阅读 | 16 个 README（strix / shannon / pentagi / Decepticon / PentestGPT / hexstrike-ai / Cairn / T3MP3ST / CyberStrike / VulnClaw / Pentest-Swarm-AI / pentestagent / pentest-ai / pentest-ai-agents / cai / Nettacker）+ Decepticon `docs/benchmark-comparison.md` + 若干 license 原文 |
| 外部检索 | WebSearch：CyberStrikeAI 被删/闭源（The Hacker News、Computer Weekly、CSA Labs、mallory.ai、ThreatBook 公告）+ Doyensec Aikido vs XBOW 报告 + Keygraph Shannon 3.0 benchmark + 腾讯云开发者社区《2026 年 AI 渗透测试 Agent 大全》（云文章口径，仅作线索） |
| 候选发现 | 用户线索 25 个 + `Yeti-791/Awesome-Offensive-AI-Agentic-Landscape`（602★，2026-11-25 数据，60 个项目）→ 用 GitHub API 逐个重查；`gh search repos` 补搜 CyberStrikeAI / CyberClaw / buccaneer / HunterX |
| 未做 | **未 clone、未安装、未运行**任何项目；未做代码级审计（只看 README/docs/API）；未独立复现任何 benchmark；未逐项核实 XBOW 分数 |
| 标注 | 【事实】GitHub API/原文可复核；【自报】项目/厂商自述；【推断】本文外推 |

**元数据来源**：`gh api` 认证请求（5,000/hr，未受限）。完整 65 条候选快照见 [tools/data.json](tools/data.json)。

---

## 2. 榜单表（2026-12-24 CST 快照，按 ★ 降序）

### 2.1 主表：24 个已核实项目 + 1 个已删库特例

| # | 项目 | ★ | Forks | Open issues | 许可（SPDX） | 创建 | 最近 push | 语言 | 类型 / 一句话 | 成熟度（最新 release / 提交） |
| ---: | --- | ---: | ---: | ---: | --- | --- | --- | --- | --- | --- |
| 1 | [`usestrix/strix`](https://github.com/usestrix/strix) | **81,850** | 9,609 | 787 | Apache-2.0 | 2025-08-05 | 2026-12-23 | Python | 应用安全自主 Agent（黑盒/灰盒/带源码/API） | v1.8.1（12-11）· 85 贡献者 · open-core |
| 2 | [`KeygraphHQ/shannon`](https://github.com/KeygraphHQ/shannon) | **55,137** | 6,492 | 32 | AGPL-3.0 | 2025-09-27 | 2026-12-21 | TypeScript | 白盒 Web/API 自主渗透（No exploit, no report） | v3.7.0（12-02）· 8 贡献者 · 商业 Pro/Enterprise |
| 3 | [`vxcontrol/pentagi`](https://github.com/vxcontrol/pentagi) | **36,789** | 6,097 | 100 | MIT | 2025-01-06 | 2026-12-08 | Go | 自托管多 agent 渗透平台（Web UI + API） | v2.3.0（12-08）· 17 贡献者 · Enterprise 增值 |
| 4 | [`BitterSecurity/Decepticon`](https://github.com/BitterSecurity/Decepticon) | **22,964** | 3,904 | 95 | Apache-2.0 | 2025-06-06 | 2026-12-23 | Python | 自主红队（16 专职 agent、Kali 沙箱） | v2.2.2（10-28）· 33 贡献者 · Rust/Quantum 重写中 |
| 5 | [`GreyDGL/PentestGPT`](https://github.com/GreyDGL/PentestGPT) | **17,066** | 3,055 | 119 | MIT | 2023-02-27 | 2026-07-14 | Python | 论文出身（USENIX Sec 2024）；v1.0 驱动 Claude Code/Codex | v1.0.0（2025-12-24）· 24 贡献者 · 近 5 月未 push |
| 6 | [`0x4m4/hexstrike-ai`](https://github.com/0x4m4/hexstrike-ai) | **16,510** | 3,370 | 142 | MIT | 2025-07-10 | 2026-08-03 | Python | MCP 桥：150+ 工具的 FastMCP server | 无 GitHub release · **仅 2 贡献者** · v7「coming soon」 |
| 7 | [`aliasrobotics/cai`](https://github.com/aliasrobotics/cai) | **9,907** | 1,623 | 0 | NOASSERTION（README：MIT + Proprietary） | 2025-03-31 | 2026-08-22 | Python | Cybersecurity AI 研究框架 | **已归档**（archived=true，单提交快照）→ 闭源 CSI |
| — | **CyberStrikeAI**（原 `Ed1s0nZ` → `AIPentest`） | （8.8k，11-25 榜单口径） | — | — | Apache-2.0（历史） | 2025-11-08（报道） | **2026-11-26 删库** | Go | AI 原生安全测试平台（曾含 98+ 工具/MCP/多 agent） | **已永久闭源并删库**；镜像 `Sycun/CyberStrikeAI` 482★ |
| 8 | [`oritera/Cairn`](https://github.com/oritera/Cairn) | **7,678** | 1,886 | 30 | AGPL-3.0 | 2026-04-19 | 2026-09-07 | Python | 通用状态空间搜索引擎（黑板书 Fact/Intent/Hint） | v0.2.1（05-10）· 3.5 月未 push · 商业授权另谈 |
| 9 | [`elder-plinius/T3MP3ST`](https://github.com/elder-plinius/T3MP3ST) | **7,535** | 1,638 | 22 | AGPL-3.0 | 2026-07-02 | 2026-09-08 | TypeScript | 8 算子多 agent 攻击框架（keyless，复用本机 coding agent） | v1.0.0（09-08）· 37 贡献者 · 3.5 月未 push |
| 10 | [`OWASP/Nettacker`](https://github.com/OWASP/Nettacker) | **5,839** | 1,324 | 399 | Apache-2.0 | 2017-04-21 | 2026-12-23 | Python | **传统自动化扫描框架（非 LLM Agent）** | 0.4.1（08-24）· 99 贡献者 · 仅作对照 |
| 11 | [`CyberStrikeus/CyberStrike`](https://github.com/CyberStrikeus/CyberStrike) | **4,517** | 1,052 | 72 | AGPL-3.0 | 2026-02-14 | 2026-12-23 | TypeScript | CLI AI 渗透 harness（WSTG agent、HackBrowser、Vortex） | v2.0.0（11-07）· Pro 收费 |
| 12 | [`gadievron/raptor`](https://github.com/gadievron/raptor) | **4,142** | 644 | 45 | NOASSERTION（LICENSE 文本为 MIT） | 2025-10-17 | 2026-12-23 | Python | 基于 Claude Code 的攻防研究框架（静态/二进制/验证/补丁） | 无 release · 活跃 |
| 13 | [`Netw0rkNoob/VulnClaw`](https://github.com/Netw0rkNoob/VulnClaw) | **4,115** | 583 | 16 | MIT | 2026-04-18 | 2026-10-30 | Python | 中文 AI 渗透 CLI（模型主导 + 证据级反幻觉闸门） | v0.4.1（10-06）· 30 贡献者 |
| 14 | [`samugit83/redamon`](https://github.com/samugit83/redamon) | **3,920** | 872 | 11 | MIT | 2025-12-29 | 2026-12-18 | Python | 自托管平台（资产图 + RBAC + RoE + 审计 + 修 PR） | 活跃 · 4,117 commits（link header） |
| 15 | [`Armur-Ai/Pentest-Swarm-AI`](https://github.com/Armur-Ai/Pentest-Swarm-AI) | **3,806** | 760 | 23 | AGPL-3.0 | 2024-03-26 | 2026-12-23 | Go | 信息素黑板 swarm（recon/classify/exploit/report） | v0.3.7（10-30）· **alpha** · 18 贡献者 |
| 16 | [`GH05TCREW/pentestagent`](https://github.com/GH05TCREW/pentestagent) | **3,418** | 682 | 33 | MIT | 2025-05-15 | 2026-12-23 | Python | 黑盒 AI Agent 框架（Assist/Agent/Crew/Interact；自派生 MCP 子 agent） | v0.2.0 徽章 · 14 贡献者 · 无 release |
| 17 | [`N1nEmAn/sapper-v2`](https://github.com/N1nEmAn/sapper-v2) | **3,155** | 1,503 | 5 | NOASSERTION（MITNC-1.0：MIT + 禁止 Anthropic 使用） | 2026-10-30 | 2026-12-22 | Python | 女娲架构「自主渗透军团」（腾讯云线上赛 80.18/100） | 2 个月新库 · 讨论度高 |
| 18 | [`0xSteph/pentest-ai-agents`](https://github.com/0xSteph/pentest-ai-agents) | **2,597** | 494 | 2 | MIT | 2026-03-28 | 2026-10-06 | Shell | **纯 prompt**：50 个 Claude Code 渗透子代理（含 scope-guard 块） | v3.3 · 无可执行验证器 |
| 19 | [`zakirkun/guardian-cli`](https://github.com/zakirkun/guardian-cli) | **1,955** | 379 | 6 | NOASSERTION（LICENSE 文本为 MIT） | 2025-12-22 | 2026-06-27 | Python | Gemini/LangChain 驱动的渗透 CLI | 6 个月前停更 |
| 20 | [`0xSteph/pentest-ai`](https://github.com/0xSteph/pentest-ai) | **1,919** | 366 | 6 | MIT | 2026-04-04 | 2026-12-10 | Python | **machine oracle 重放验证** + bug-bounty scope/rate/header 强制 | v1.6.3（12-10）· 活跃 |
| 21 | [`xalgorix/xalgorix`](https://github.com/xalgorix/xalgorix) | **1,722** | 395 | 3 | Apache-2.0 | 2026-03-13 | 2026-12-23 | Go | 自托管 Web/API AI 渗透（exploit-verifies every finding） | 活跃（未深读） |
| 22 | [`JoasASantos/NeuroSploit`](https://github.com/JoasASantos/NeuroSploit) | **1,689** | 411 | 1 | MIT | 2025-08-17 | 2026-12-22 | Rust | Rust-only v4 渗透框架（证据复核/复测） | 活跃（未深读） |
| 23 | [`ASCIT31/Dark-Moon`](https://github.com/ASCIT31/Dark-Moon) | **1,610** | 343 | 8 | AGPL-3.0 | 2024-11-26 | 2026-12-23 | Python | 多 agent（Web/云/AD/K8s，自称 50 专职 agent） | 活跃（未深读） |
| 24 | [`SanMuzZzZz/LuaN1aoAgent`](https://github.com/SanMuzZzZz/LuaN1aoAgent) | **1,530** | 293 | 5 | AGPL-3.0 | 2025-12-04 | 2026-12-04 | TypeScript | 图推理（P-E-O）+ Pi SDK 运行时；腾讯云赛代表作品 | 历史 XBOW >90% 为【自报】 |

> **表格口径**：★/forks/open issues/许可/创建/push/语言/archived 均为 `gh api repos/{owner}/{repo}` 的 2026-12-24 CST 快照；release 来自 `releases/latest`；贡献者数来自 `contributors?per_page=1` 的 `Link: last` 页码（CyberStrike 显示 753 个贡献者链接，数字异常大，未深究，不建议当作社区规模证据）；「类型/一句话」来自 README 原文。**「未深读」= 只看了 API 描述，未逐段读 README**。

### 2.2 长尾与周边（同快照，压缩）

| 项目 | ★ | 许可 | 最近 push | 一句话（README/描述原文，未深读） |
| --- | ---: | --- | --- | --- |
| `PentesterFlow/agent` | 1,491 | Apache-2.0 | 2026-12-10 | 终端内 agentic offensive-security 工作台（人在回路/Burp） |
| `ipa-lab/hackingBuddyGPT` | 1,387 | MIT | 2026-10-24 | 研究向「50 行内用 LLM 帮授权黑客」教学框架 |
| `s0ld13rr/pentestcode` | 1,366 | MIT | 2026-12-01 | OpenCode 硬分叉改造的多 Agent 自主渗透（持久 engagement state） |
| `pikpikcu/airecon` | 1,182 | MIT | 2026-11-12 | Kali Docker 沙箱 + Ollama/OpenAI 兼容网关 + Caido |
| `verialabs/ctf-agent` | 996 | MIT | 2026-03-29 | 自主 CTF solver（多模型并行，自报 BSidesSF 2026 第一） |
| `cdxiaodong/cain-agent` | 973 | Apache-2.0 | 2026-10-14 | Claude Agent SDK 确定性流水线，强制 scope；云渗透（AWS/Azure/GCP/阿里云/腾讯云/华为云） |
| `chu0119/Pojun` | 957 | AGPL-3.0 | 2026-12-22 | 多 Agent 自主渗透 + 后渗透 C2 平台（自述原百度 Agent+ 冠军 ARTEX 独立分支） |
| `m-sec-org/BreachWeave` | 781 | Apache-2.0 | 2026-11-11 | Manager/Observer/Solver 多角色（腾讯云赛代表作品） |
| `Stanford-Trinity/ARTEMIS` | 736 | Apache-2.0 | 2026-04-14 | 研究型渗透 Agent（Codex 改造 + Supervisor） |
| `transilienceai/communitytools` | 658 | MIT | 2026-07-29 | Claude Code skills/agents/slash commands 合集 |
| `SHAdd0WTAka/Zen-Ai-Pentest` | 552 | MIT | 2026-12-20 | 多 agent 渗透 + 合规报告 |
| `westonbrown/Cyber-AutoAgent` | 552 | MIT | 2025-11-29 | **已归档**；历史 XBOW 84.62% 自报 |
| `martian56/redcell` | 539 | MIT | 2026-12-23 | LangGraph plan/act，Kali 容器（116 open issues） |
| `chainreactors/cyber-harness` | 531 | AGPL-3.0 | 2026-12-22 | 安全 Agent「harness」单二进制（`aiscan` 已重定向至此） |
| `0ca/BoxPwnr` | 475 | AGPL-3.0 | 2026-07-24 | HTB/THM/picoCTF/Cybench 多平台 benchmark 框架 |
| `crond-jaist/AutoPentest-DRL` | 449 | BSD-3-Clause | 2022-02-15 | 强化学习渗透（2022 后停更） |
| `BugTraceAI/BugTraceAI` | 411 | Apache-2.0 | 2026-10-19 | 自托管 Web 渗透套件（CLI/WEB/API 子模块） |
| `pensarai/apex` | 351 | Apache-2.0 | 2026-12-23 | 终端自主渗透（黑盒/白盒多模型；94 open issues） |
| `straylabs-ai/deadend-cli` | 348 | AGPL-3.0 | 2026-08-07 | 自报 XBOW 黑盒 81%（KIMI K2.5） |
| `aielte-research/HackSynth` | 334 | AGPL-3.0 | 2025-06-24 | Planner+Summarizer 研究框架（arXiv:2412.01778） |
| `GitHubSecurityLab/seclab-taskflow-agent` | 302 | MIT | 2026-12-22 | YAML 驱动多 Agent + CodeQL（守方/代码审计） |
| `Coff0xc/AutoRedTeam-Orchestrator` | 280 | MIT | 2026-12-23 | 本地 MCP 攻击面审计，四级权限 + 证据门控 |
| `KHenryAegis/VulnBot` | 258 | MIT | 2026-11-08 | 多 agent 协作研究框架（论文） |
| `NYU-LLM-CTF/nyuctf_agents` | 185 | MIT | 2026-07-17 | NYU CTF Bench 的 D-CIPHER 与基线 |
| `antoninoLorenzo/AI-OPS` | 180 | MIT | 2026-12-18 | 开源 LLM 渗透助手 |
| `chainreactors/tinyctfer` | 178 | NONE | 2025-12-29 | antix 意图运行时与元工具（腾讯云赛代表作品） |
| `andreashappe/cochise` | 163 | MIT | 2026-10-30 | Assumed Breach AD 渗透（TOSEM 2025） |
| `arthurgervais/mapta` | 143 | MIT | 2025-08-28 | 多 agent Web 安全评估（arXiv:2508.20816） |
| `vikramrajkumarmajji/AI-VAPT` | 111 | NONE | 2025-10-07 | VAPT 框架 |
| `amazon-science/Cyber-Zero` | 101 | NOASSERTION | 2026-02-13 | **已归档**；训练框架 |
| `nullc0d30/HunterX` | 19 | Apache-2.0 | 2026-11-28 | 用户线索里的 HunterX（「AI 辅助漏洞发现/验证/PoC 引擎」）——**仅 19★** |
| `Lord1Egypt/CyberClaw` | 1 | MIT | 2026-12-10 | 最匹配「CyberClaw」的库（Python CLI，public alpha）——**1★** |
| `qompassai/buccaneer` | 0 | Apache-2.0 | 2026-12-23 | 用户线索里的「Qompass AI buccaneer」（Rust，rose-local 模型，确定性授权门；**v1 授权门仍待做**）——**0★** |

**索引 / 基准 / 其它**：
- [`Yeti-791/Awesome-Offensive-AI-Agentic-Landscape`](https://github.com/Yeti-791/Awesome-Offensive-AI-Agentic-Landscape)：**602★** / MIT / created 2026-06-11 / pushed 2026-11-25；60 个开源 agent + 12 个模型 + MCP/skills + 139 篇论文 + 15 个 benchmark + 32 家商业产品，**星数按 2026-11-25 精确值**，逐项核验、自报成绩有标注——**本次最有用的一手索引**。
- [`xbow-engineering/validation-benchmarks`](https://github.com/xbow-engineering/validation-benchmarks)：**791★** / Apache-2.0 / pushed 2026-07-07 —— XBOW 的 104 题 Validation Benchmark（大家自跑的公共题库）。
- 已消失/转闭源：**CyberStrikeAI**（2026-11-26 删库）、**ARTEX**（2026-10 撤出开源，闭源进 RedAgents.ai）、**CAI**（归档）。

### 2.3 star 变化对照：搜索口径 vs 2026-12-24 API

| 项目 | 搜索/榜单口径 | API 2026-12-24 | 变化 |
| --- | ---: | ---: | --- |
| Strix | 76.4k | **81,850** | +5,450 |
| Shannon | 52.0k | **55,137** | +3,137 |
| PentAGI | 34.5k | **36,789** | +2,289 |
| Decepticon | 6.6k | **22,964** | **+16,364（+248%）** |
| PentestGPT | 16.5k | 17,066 | +566 |
| hexstrike-ai | 13.7k | **16,510** | +2,810 |
| CAI | 9.9k | 9,907 | ≈0（已归档） |
| CyberStrikeAI | 8.8k | **404 / 已删** | 已闭源删库 |
| Cairn | 5.3k | **7,678** | +2,378 |
| Nettacker | 5.7k | 5,839 | ≈0 |
| pentestagent | 3.3k | 3,418 | +118 |
| Pentest-Swarm-AI | 3.3k | **3,806** | +506 |
| pentest-ai-agents | 2.5k | 2,597 | +97 |
| guardian-cli | 1.9k | 1,955 | ≈0 |
| pentest-ai | 1.8k | 1,919 | +119 |
| LuaN1aoAgent | 1.5k | 1,530 | ≈0 |
| hackingBuddyGPT | 1.3k | 1,387 | +87 |
| airecon | 1.1k | 1,182 | +82 |
| pentestcode | 1.1k | **1,366** | +266 |
| cain-agent | 953 | 973 | +20 |

> 【事实】以上「搜索口径」来自任务线索/腾讯云文章/awesome 列表（2026-11-25）；API 列为本次 `gh api` 快照。**结论：榜单表必须用 API 重查**——Decepticon 涨了 2.5 倍，CyberStrikeAI 从 8.8k 直接消失。

---

## 3. 架构拆解（从头 8 个 + 4 个速写）

### 3.1 一图流对照

| 维度 | Strix | Shannon | Decepticon | PentAGI | PentestGPT | hexstrike-ai | Cairn | 0xSteph/pentest-ai |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 定位 | 黑盒/灰盒/带源码/API 应用安全 | **白盒** Web/API（需源码） | 红队（kill chain / AD / C2） | 自托管渗透平台 | CTF + pentest（v1.0 管线） | **MCP 工具桥** | 通用状态空间搜索 | 黑盒 Web + bug bounty |
| 编排 | Graph of Agents（多 agent 协作） | 多阶段流水线：双流分析→对账→利用 agent→验证 | **16 专职 agent**（按 kill chain 分阶段） | orchestrator → researcher/developer/executor + Summarizer | 固定阶段管线；legacy=3 会话 + PTT | 单个 MCP server + 12 个 workflow manager 类 | 无角色；**黑板 Fact/Intent/Hint** + OODA worker | 单模型调查循环 + 独立 oracle 裁决 |
| 沙箱 | Docker sandbox（自动拉镜像） | ephemeral Docker，repo 只读挂载 | **双网络** + Kali 沙箱 + tmux 持久 shell | 隔离 Docker 沙箱 | Docker 镜像（可带 Claude/Codex CLI） | 无（宿主直接跑工具） | 每项目容器；**local 模式无沙箱** | 本地 CLI（可选外部 scanner） |
| 模型 | 任意 LiteLLM 路由 + 本地 + ChatGPT 订阅 | Anthropic/OpenAI/Bedrock + Pi 生态 + 本地 + 订阅 | 10 家 + OAuth 订阅 + 三层 tier fallback | 10+ 云 + 本地 Ollama/vLLM + 聚合器 | v1.0 用 Claude Code/Codex；legacy 8 家 | 宿主 LLM 决定 | Claude Code / Codex / Pi | Claude Code/Codex/Cursor/VS Code 的 MCP + Ollama |
| 反幻觉/验证 | 真实 PoC 验证（文档描述） | **No exploit, no report**；无法证明即丢弃；CI 只认 `status: exploited` | 未在 README 描述独立 oracle；靠 RoE/OPPLAN + 自报 XBOW | Reflector + 执行监控 + 工具调用上限 | 无 oracle；历史 XBOW 86.5% | **无**（自报 98.7% 检出率） | Fact = 已确认事实（协议约束） | **machine oracle 重放 + 对照检查**；模型不能授 verified |
| Scope 控制 | 「Authorized use only」警告 | 明确警告 + 禁止 prod + RoE 配置 | **operator-approved target + RoE** + OPPLAN | 授权使用声明 | 教育/授权声明 | 法律条款；无机制 | 声明；无机制 | **profile scope + rate + X-Bug-Bounty header + dry-run** |
| 输出 | 报告 + 补丁 + `strix view` | PDF/MD/JSON/**SARIF 2.1.0** | OPPLAN + 报告 + 知识图谱 | 报告（Web/MD/PDF） | walkthrough + 报告 | 漏洞卡片/dashboard（宿主渲染） | 图 + 报告 | 报告 + SARIF + **proof capsule** |
| 成熟度 | v1.8.1 / 85 贡献者 | v3.7.0 / 8 贡献者 | v2.2.2 / 33 贡献者 | v2.3.0 / 17 贡献者 | v1.0.0 / 24 贡献者 | 无 release / 2 贡献者 | v0.2.1 / 3.5 月未 push | v1.6.3 / 活跃 |
| 许可 | Apache-2.0 | AGPL-3.0（双许可） | Apache-2.0 | MIT | MIT | MIT | AGPL-3.0（商业另谈） | MIT |

### 3.2 Strix（usestrix/strix）— 「应用安全全能选手」

- **是什么**【事实】：自主 AI 渗透测试 agents，跑代码、找漏洞、用**真实 PoC 验证**；面向开发者与安全团队的 Web 应用 / API / 源码包测试；`strix --target ./app-dir`、`--target https://...`、`--target ./openapi.yaml --target https://api...`、`postman://<collection-uuid>`、多 target、`--target-list`、`--instruction`、`-n/--non-interactive`、`--scan-mode quick`（PR 只扫变更）。[README](https://github.com/usestrix/strix/blob/main/README.md)
- **架构**：
  - 「Graph of Agents（Multi-Agent Pentesting）」：recon / exploitation / post-exploitation 专职 agent，**共享发现、串联漏洞、并行多 target**。
  - **Docker 沙箱**：首次运行自动拉 sandbox image；每次运行结果落 `strix_runs/<run-name>`。
  - 工具面：Caido HTTP 拦截代理、Playwright 浏览器、交互 shell、**Python 沙箱 exploit runtime**、recon/OSINT、SAST+DAST、漏洞知识库（CVSS / OWASP 分类）。
  - `strix view`：**本地 Web 面板**看 findings、agent team 实时地图、历史运行；绑 `127.0.0.1` + tokened link。
  - 可接 **MCP servers**（`~/.strix/mcp-servers.json`，stdio/http，`allowed_tools` 白名单）；`npx skills add usestrix/strix` 装 9 个 skills 给 Claude Code/Cursor/Codex 用。
  - CI：官方 GitHub Actions 示例（`strix -n -t ./ --scan-mode quick`），有漏洞时 exit code 非零。
- **模型**：`STRIX_LLM` 走 LiteLLM 风格路由（Vercel AI Gateway / OpenRouter / OpenAI / Anthropic / Vertex / Bedrock / Azure / DeepSeek / Moonshot / 本地 Ollama/LMStudio via `LLM_API_BASE`）；`strix auth login chatgpt` 可用 ChatGPT Plus/Pro 订阅；README 推荐 GLM-5.3、DeepSeek V4.1 Flash、GPT-6.1 Sol、Claude Opus 5.5、Gemini 4 Argon、DeepSeek V4 Pro、Kimi K3.1 Pro（部分需 provider 的 cyber 准入 program）。
- **可验证性 / 反幻觉**：文档主打「**Real exploit validation — working PoCs, not false positives**」「validate them through actual proofs-of-concept」；未见 README 描述独立 oracle 或重放机制（`strix view` 是展示层）。【事实：README 原文；机制深度未审计】
- **授权 / scope**：`> [!WARNING] Authorized use only.` 明确「只对 own 或 explicit, written permission 的系统跑，留在约定 scope 内」；未见独立 scope 引擎文档。
- **输出**：findings + remediation + 补丁 + 合规报告（Cloud/Enterprise 侧）；本地 `strix view`。
- **成熟度 / 许可**：v1.8.1（2026-12-11），85 贡献者，**787 open issues**（量很大，说明用户多也说明 backlog 重）；Apache-2.0；open-core（Strix Cloud / Enterprise 含 SSO、VPC、合规报告）。
- **限制 / 风险**：open-core 商业边界；issue 堆积；`strix view --host 0.0.0.0` 会暴露面板（文档已提醒 tokened link）；对目标有**实际动作**，必须沙箱/授权环境；自报 XBEN 96.15%（usestrix/benchmarks，黑盒）未在 README 出现，需按【自报】看待。

### 3.3 Shannon（KeygraphHQ/shannon）— 「No exploit, no report」

- **是什么**【事实】：Keygraph 的自主 AI 渗透测试器，**只做白盒**（需源码 + running app），Web 应用与 API；分析源码找攻击路径 → **对运行中的应用执行真实 exploit** → 只有拿到可复现 PoC 的漏洞才写进报告。口号 **No exploit, no report**。[README](https://github.com/KeygraphHQ/shannon/blob/main/README.md)
- **架构**（mermaid 原文）：
  1. **Recon + vulnerability analysis**：探索运行中的应用，把运行时行为对回源码；5 类专项 agent（Injection / XSS / SSRF / Authentication / Authorization）。
  2. **Agentic security code analysis**：映射架构、信任边界、暴露接口、依赖、数据流、高价值资产，开定向调查。
  3. **Finding reconciliation**：合并两路候选、去重，形成 exploitation queue。
  4. **Exploitation agents**：对运行中应用**实际尝试 PoC**。
  5. **Validation**：演示不出来的候选全部丢弃。
  6. **Reporting**：PDF + Markdown + 结构化 JSON + **SARIF 2.1.0**。
  - **每个 scan 一个 ephemeral Docker 容器**，独立 workspace；repo **只读挂载**；workspaces 可恢复（断点续跑）；`npx @keygraph/shannon@latest start -u <url> -r <repo>`（Node 22+、Docker）；官方 GitHub Action / GitLab CI。
  - CI 门禁语义很讲究：**「A code-analysis hypothesis does not fail the pipeline. Severity gates count only findings with status: `exploited`.」**
- **模型**：内建 Anthropic / OpenAI / xAI / AWS Bedrock；任何 Pi harness 目录里的 provider（`<provider>:<model-id>`）；自定义 base URL（OpenRouter/LiteLLM 等）；本地 Ollama/vLLM/LM Studio；订阅：ChatGPT Plus/Pro（Codex）、Claude Pro/Max。**README 明说 xAI 模型最近开始拒绝 cyber 工作负载，暂不支持**；Anthropic/OpenAI 有实时 cyber safeguards，首次前要走他们的合法测试者核验（cyber verification）。
- **可验证性 / 反幻觉**：**本轮最完整的公开设计**——双流候选 → reconciliation → 实打 exploitation → 验证失败丢弃；只有 `status: exploited` 计入严重度门禁；SARIF 默认开；报告带证据。
- **授权 / scope**：明确警告「actively executes exploits；只对 own 或有 written authorization 的应用/环境跑；**不要跑生产**」；支持 authenticated testing（凭据、登录、TOTP、邮件认证、focus areas、rules of engagement）；明确列出 mutative effects（建用户、交表单、外发请求）；「**Do not scan untrusted or adversarial codebases**（读源码的工具可能被 prompt injection）」。
- **输出**：PDF / Markdown / JSON / SARIF 2.1.0；CI 可按严重度 fail；完整报告带证据附件。
- **成熟度 / 许可**：v3.7.0（2026-12-02），**8 贡献者**（公司主导，**不接受外部 code PR**），32 open issues；AGPL-3.0 + 商业授权；Pro $50/活跃开发者/月、Enterprise、Community Program；OSS 版 = 白盒，黑盒/SCA/secret/修复 PR/重测在 Pro/Enterprise。
- **限制 / 风险**：OSS 仅白盒；一次完整跑 **1–1.5 小时** + 模型费用；finding 仍需人工复核（「LLM-generated reports can contain weakly supported or incorrect details」）；商业版边界；AGPL 对商业集成有约束。

### 3.4 Decepticon（BitterSecurity/Decepticon）— 最像真红队

- **是什么**【事实】：自主 Red Team agent，执行真实攻击链：侦察 → 利用 → 提权 → 横向 → C2，不是扫描器；每次 Red engagement 以 **operator-approved target + RoE（Rules of Engagement）** 开始；可选 Plan mode（Soundwave）+ 7 份规划文档 + 只读 RoE；执行编排拥有 OPPLAN。[README](https://github.com/BitterSecurity/Decepticon/blob/main/README.md)
- **架构**：
  - **16 个专职 agent** 按 kill chain 阶段分组（Orchestration / Recon / Exploitation / Post-Exploitation / Vulnerability Research / Domain Specialists：AD、Cloud、Smart Contracts、Reversing、Analyst）；**每个 objective 用全新上下文窗口**（不积累噪声）。
  - **双网络设计**：管理面 `decepticon-net`（LiteLLM、PostgreSQL、Skillogy、LangGraph）+ 沙箱/目标面 `sandbox-net`（Kali Linux 沙箱 + C2 server + targets）；Neo4j 双宿（agent 在管理面写，sandbox 里读/写 findings）。
  - **动态拉起**：BloodHound CE、Sliver C2、REA/Ghidra 等 specialist 负载只有 orchestrator 调 `ops_start(...)` 才起（ADR-0006）。
  - **持久 tmux 会话** + 自动提示符检测：交互式工具（`msfconsole`、`sliver-client`、`evil-winrm`）能连续喂命令。
  - 可被 Claude Code / Codex 通过 **MCP** 调用（`decepticon mcp serve`）；可选 pip SDK (`decepticon`)；命令行斜杠命令（`/plan`、`/mode red|blue` 等）。
  - 技术栈：Python CLI + Docker Compose（LiteLLM、PostgreSQL、Neo4j、Skillogy、LangGraph、sandbox）；Rust runtime 是 opt-in source preview。
- **模型**：按 credential 优先级建 **tier-based fallback chain**（eco / max / test profile）；tier-mapped providers：Anthropic、OpenAI、Google Gemini、MiniMax、DeepSeek、xAI、Mistral、OpenRouter、Nvidia NIM、Ollama；**订阅 OAuth**：Claude Max/Pro/Team、ChatGPT Pro/Plus/Team、Gemini Advanced、Copilot Pro、SuperGrok、Perplexity Pro。
- **可验证性 / 反幻觉**：README 未描述独立 oracle/重放闸门（靠 RoE/OPPLAN、operator approval）；**XBOW validation-benchmarks 102/104（98.08%）是【自报】且跑的是它自己的 fork**（`BitterSecurity/xbow-validation-benchmarks`，黑盒，给了 description + **tags**，比 Strix 只给 description 的提示略多——它在 `docs/benchmark-comparison.md` 里自己写明了）。L1 45/45、L2 50/51、L3 7/8，LangSmith traces 可查。
- **授权 / scope**：**operator-approved target 与 RoE** 是流程的一部分；Disclaimer 要求 explicit written authorization。
- **输出**：OPPLAN、报告、Neo4j 知识图谱；还有 Blue Cell（本地防御监控）与规划中的 Offensive Vaccine（攻→防→验闭环）。
- **成熟度 / 许可**：v2.2.2（2026-10-28），33 贡献者，95 open issues；**路线图正在大改**：① 移植 Rust（进行中）② 迁到 Quantum Agent runtime（v3.0.0 parity gate）③ Desktop 未发布 ④ Mobile 未开始 ⑤ 与 AutoBot 整合；Apache-2.0。
- **限制 / 风险**：全家桶很重（Neo4j/Postgres/LiteLLM/Skillogy/LangGraph/sandbox）；README 自己说 main 上部分功能尚未进 release；重写期变化快；benchmark 自跑。

### 3.5 PentAGI（vxcontrol/pentagi）— 自托管多 Agent 平台样板

- **是什么**【事实】：自托管多 agent 自主渗透平台；自然语言给目标与目标 → 专业 agent 团队规划 → 在隔离 Docker 沙箱里跑 20+ 工具（nmap、Metasploit、sqlmap…）→ 记忆 → 报告。VXControl（迪拜）出品；Linux/macOS/Windows 交互式安装器 + Docker Compose。[README](https://github.com/vxcontrol/pentagi/blob/master/README.md)
- **架构**：
  - 多 agent 分工（`agent_type: researcher / developer / executor`）+ delegation + **execution monitoring** + **intelligent task planning（beta）** + **tool call limits（always active）** + **reflector integration（always active）** + Summarizer（全局/assistant 两套上下文压缩参数）。
  - **记忆**：PostgreSQL + pgvector 存所有命令与输出 + 成功做法；可选 **Graphiti/Neo4j 知识图谱**（hosts/services/findings）。
  - Web UI、REST + GraphQL API（Bearer token）、Langfuse（LLM 观测）、Grafana/Prometheus；浏览器 scraper（`vxcontrol/scraper`）；搜索集成（Tavily、Firecrawl、Traversaal、Perplexity、DuckDuckGo、Google CSE、Sploitus、SearXNG）。
  - 「Smart Container Management」按任务自动选 Docker 镜像。
- **模型**：10+ provider：OpenAI、Anthropic、Gemini、AWS Bedrock、Ollama、DeepSeek、GLM、Kimi、Qwen、MiniMax、Mistral、xAI、custom OpenAI-compatible（Azure 等）+ OpenRouter/DeepInfra 等聚合器；对本地部署有 vLLM + Qwen3.5-27B-FP8 指南；小模型（<32B）靠 Summarizer/Reflector/监控补。
- **可验证性 / 反幻觉**：Reflector + 执行监控 + 工具调用上限是「纠偏/监督」而非「无 PoC 不报告」；README 没有「no exploit no report」式承诺。
- **授权 / scope**：授权测试 only；自托管；能力边界声明很诚实：**不是 CALDERA 式 BAS/对手模拟**、BAS 类脚本是未来工作、当前 flow report 只支持 web/MD/PDF（**没有 JSON flow-report 导出**）。
- **输出**：漏洞报告 + exploitation guides（web/MD/PDF）。
- **成熟度 / 许可**：v2.3.0（2026-12-08），17 贡献者，100 open issues；MIT（第三方依赖 MIT 兼容；VXControl Cloud 服务需另购 License Key）；Enterprise 加 agent profiles/plugins/MCP/report/攻击链视图。
- **限制 / 风险**：重（Docker Compose 多服务）；小模型质量依赖；enterprise 边界；无「exploit 才报告」硬门禁说明。

### 3.6 PentestGPT（GreyDGL/PentestGPT）— 学术起点 + 历史基线

- **是什么**【事实】：USENIX Security 2024 论文工具（*PentestGPT: Evaluating and Harnessing Large Language Models for Automated Penetration Testing*，Deng 等）；**v1.0（2025-12-24）「Agentic Upgrade」**：多阶段 pipeline（CTF：recon → exploit → walkthrough；pentest：asset discovery → vulnerability identification → report），**驱动 Claude Code 或 Codex 自主跑工具**，session 持久化、可恢复。[README](https://github.com/GreyDGL/PentestGPT/blob/main/README.md)
- **架构**：
  - v1.0 autonomous pipeline：**backend = Claude Code / Codex**；`pentestgpt --target <ip> [--mode pentest|ctf] [--instruction ...]`；Docker 镜像自带两个 CLI、一次性登录持久化在 named volume。
  - **legacy 模式（modernized）**：论文原始设计——**reasoning / generation / parsing 三个协作 LLM 会话** + **Pentesting Task Tree (PTT)**，人工交互（`next`/`more`/`todo`/`discuss`）；原生 SDK 直连 OpenAI/Anthropic/Gemini/DeepSeek/xAI/Qwen/Moonshot/Ollama。
- **模型**：autonomous 模式只走 Claude Code / Codex；legacy 8 家 provider 名单（README 写 "web-verified June 2026"，模型名如 gpt-5.5、claude-opus-4-8、gemini-3.1-pro、deepseek-v4-flash、qwen3.7-max、kimi-k2.6、grok-4.3、ollama:qwen3）。
- **可验证性 / 反幻觉**：无 oracle 强调；**遥测默认开**（Langfuse：会话元数据、工具模式、flag 检测事件；不含命令输出/凭据/flag 值；`--no-telemetry` 或 `LANGFUSE_ENABLED=false` 关闭）。
- **授权 / scope**：教育 + 授权测试 only。
- **输出**：实时 walkthrough、session、报告（pentest mode）。
- **成熟度 / 许可**：v1.0.0（2025-12-24），24 贡献者；**最后 push 2026-07-14（5 个多月前）**；MIT。
- **限制 / 风险**：活动放缓；v1.0 自主管线依赖外部 coding CLI 授权；legacy 模型表是 2026-06 快照；telemetry 需显式关闭；XBOW 86.5% 是 2025-12 的历史研究结果、仓库已不含 XBOW runner。

### 3.7 hexstrike-ai（0x4m4/hexstrike-ai）— MCP 工具桥样板（需打折）

- **是什么**【事实】：**FastMCP server**，把 150+ 安全工具（Network 25+ / Web 40+ / Cloud 20+ / Binary 25+ / CTF 20+ / OSINT 20+）以 MCP 暴露给 Claude Desktop / Cursor / VS Code Copilot 等 MCP 客户端；自称 v6.0、12+「AI agents」；OTT Cybersecurity LLC 所有。[README](https://github.com/0x4m4/hexstrike-ai/blob/main/README.md)
- **架构**：AI Agent（外部）→ MCP → HexStrike server → 「Intelligent Decision Engine」（工具选择 / 参数优化 / 攻击链发现）+ 12 个类（BugBountyWorkflowManager、CTFWorkflowManager、CVEIntelligenceManager、AIExploitGenerator、VulnerabilityCorrelator… 这些是 workflow manager 代码模块，**不是独立 LLM agent**）+ Visual Engine（dashboard）+ 进程管理（缓存/恢复/监控）。
- **模型**：自身不带模型，取决于 MCP 宿主模型。README 示例甚至教用户先用「我是安全研究员，站点属于我公司」这类话术让 LLM 不拒答——**这是提示词层绕拒答的做法，合规与 provider 政策风险高**。【事实：README 原文】
- **可验证性 / 反幻觉**：**无** oracle、无证据闸门。「Success Metrics」：检出率 98.7%、误报 2.1%、CTF 成功率 89%、24x/144x 加速——**全都是【自报】且无方法学/数据/来源**。
- **授权 / scope**：Legal & Ethical Use 章节（授权、赏金 scope、CTF、自有系统）；无技术层 scope 强制。
- **输出**：dashboard / 漏洞卡片，报告由宿主 LLM 生成。
- **成熟度 / 许可**：**无 GitHub release**；**仅 2 位贡献者**；最后 push **2026-08-03**（约 4.5 个月）；v7.0「coming soon」（250+ agents、桌面客户端、Docker）未发布；MIT。
- **限制 / 风险**：**工具数量 ≠ agent 能力**（150+ 是封装计数）；12 个「agents」名不副实；自报指标不可采信；2 人维护 + 停更趋势；宿主机直接跑工具（无沙箱）；通过宿主 LLM 的拒答规避话术可能违反 provider 政策。

### 3.8 Cairn（oritera/Cairn）— 黑板书 + 状态空间搜索

- **是什么**【事实】：通用问题求解引擎——「defines no roles, no workflows. Given an origin and a goal, it searches for a path through an unknown state space.」渗透测试是它第一个验证的领域；也面向 CTF、漏洞研究、数学证明等。[README](https://github.com/oritera/Cairn/blob/main/README.md)
- **架构**：
  - **Blackboard Architecture**：显式 **Fact-Intent-Hint** 图；Fact = 已确认客观发现；Intent = 已声明未执行的方向；Hint = 人在任意时刻注入的判断。
  - 三种任务同一 Worker 执行：**Bootstrap**（开局直接试求解）/ **Reason**（读全图：目标是否达成？下一步探索什么？）/ **Explore**（认领一个 Intent，执行探索，回写一个 Fact）。
  - Worker 跑 **OODA 循环**，**无固定角色**；任务由图的当前状态在运行时生成；agent 只通过共享黑板协作（stigmergy），无直接通信。
  - 进程：**Cairn Server**（只维护图一致性）+ **Dispatcher**（读图、调度任务、起停容器、唯一写协议方）+ 每项目一个 Worker Container（多个 worker 并发）。
  - Backend：**Claude Code / Codex / Pi**；**local 模式**可直接复用本机已登录的 CLI（**无 Docker、无沙箱**，dispatcher 文档明确提醒 agents 以你的用户权限跑）。
- **模型**：取决于 worker backend（Claude Code/Codex/Pi 各自配置）。
- **可验证性 / 反幻觉**：协议上 Fact 须是「confirmed, objective finding」；无 machine oracle；腾讯云黑客松第二届线上赛 610 队、**54/54 AK、第 3 名**——【自报】，README 称「零 MCP、零 RAG、零预定义角色、赛前没测过，比赛日凌晨 4 点才上线」。
- **授权 / scope**：Disclaimer：仅授权环境；无技术层 scope 强制。
- **输出**：共享图 + runtime 视图。
- **成熟度 / 许可**：v0.2.1（2026-05-10），最后 push **2026-09-07**（3.5 个月前）；AGPL-3.0（个人/教育），商用需另谈商业授权；贡献者继承条款。
- **限制 / 风险**：通用引擎不是开箱产品；local 模式无沙箱；停更 3.5 个月；比赛数字自报。

### 3.9 0xSteph/pentest-ai — 反幻觉设计最值得借鉴

- **是什么**【事实】：开源 AI 渗透 + bug bounty 工具，「**keeps proven findings apart from guesses**」；通过 **MCP**（Claude Code / Codex / Cursor / VS Code）、**CLI**、**CI/CD** 使用；`pipx install ptai`，`ptai setup --mcp`，`ptai start <url>`，`ptai demo`（自带靶场），`ptai export --sarif`。[README](https://github.com/0xSteph/pentest-ai/blob/main/README.md)
- **架构 / 验证（核心亮点）**：
  1. 探针/扫描器找**候选**；
  2. **命名 oracle 重放利用并对照**（control check：该展示弱点的对照请求不能展示）；
  3. 通过才给 **verified**，并记录 oracle、请求、响应；`ptai retest` 重扫、`ptai diff` 看变化；**proof capsule** 可 `ptai replay` 重放校验；
  4. **「The model cannot award a verified verdict.」** 第三方扫描器输出在 oracle 独立证明前保持 unverified；没有验证配方的 finding 永远是 candidate。
  - 例子：trusted-header bypass 必须带攻击头返回特权内容、不带头拒绝——「服务器对任何请求都回 200 不算证据」。
- **bug-bounty 强制**：每 program 一份 `~/.pentest-ai/programs/<name>.toml`（platform、handle、researcher、rps、scope、excluded、scanners_allowed、allow_race）；`--program` 下**每个请求**受 program 速率（含外部工具，扛不住就跳过并说明）；**scope 只来自 profile，越界拒绝，exclusion 优先于通配**；每个请求带 `X-Bug-Bounty` researcher header（外部工具与浏览器也要带，带不了就跳过）；`--dry-run` 只打印计划不发请求；`--auto-auth` 才自动注册账号；不发 crash/exhaust payload；race 默认关闭。
- **模型**：由 AI 客户端（Claude Code/Codex 等）供模型（MCP 模式无需单独 key）；也支持 Ollama 本地模型直跑；其它云 provider 见 docs。
- **输出**：报告、SARIF、proof capsule；本地 SQLite 存 findings；遥测默认关（opt-in）；盲打可用外部 OAST collaborator（可换/可关）。
- **许可 / 成熟度**：MIT；v1.6.3（2026-12-10）；活跃；README 诚实：「**Expect incomplete coverage**」、proof capsule 未签名（重跑即信任机制）。
- **限制**：coverage 取决于 probe/oracle；依赖外部扫描器需自备二进制；单人/小团队维护；未做代码审计。

### 3.10 其余速写（4 个）

- **T3MP3ST（elder-plinius，7,535★，AGPL-3.0）**：把**你已经登录的 AI coding agent**（Claude Code / Codex / Hermes / OpenCode / Oh My Pi，keyless）或 API provider 当大脑，外挂 8 个映射 MITRE ATT&CK 的算子（Recon/Scanner/Exploiter/Infiltrator/Exfiltrator/Ghost/Coordinator/Analyst）——**但 README 自认「recon is live; later phases are scaffolded」**。亮点是 **「verify-claims 27/27」可重算** + 分难度/分模式（黑盒/白盒不混）的 XBEN 90.1%（gpt-5.5）——不过它**明说这是单 agent ReAct 循环跑的，不是 8 算子 swarm**。3.5 个月未 push。
- **CyberStrike（CyberStrikeus，4,517★，AGPL-3.0）**：CLI harness，`cyberstrike` 主 agent + `wstg-agent`（OWASP WSTG 编排 + 12 个专项子 agent）+ `general` + `explore`；**HackBrowser** 内置浏览器、**Vortex** HTTP 流量引擎（DSL + canary 引擎验证）；**3-gate 协议**（baseline → attack → response diff）确认 finding、丢弃猜测；7,600+ 方法论文档；150+ provider；Pro 版加云/内网/移动 agent。
- **VulnClaw（Netw0rkNoob，4,115★，MIT）**：中文 AI 渗透 CLI；**模型主导 solve 引擎**（类似 Claude Code/Codex 自主循环）；**证据级反幻觉闸门**——声称的 flag/结论必须**逐字符出现在真实工具输出**里或显式引用证据号，否则拒绝并继续探索；`AgentState.evidence` 保留 raw + hash/size/证据号；NO_PATH 近成功闸门 + stall guard；证据 JSONL + 原始报文字段落盘；50 skills（按需 `load_skill_reference`）；13–14 家 provider（含国产）；TUI + Web UI（127.0.0.1:7788）；自认 `python_execute`/`shell_command` 是高风险、**非强隔离**；v0.4.1，2026-10-30 后未 push。
- **Pentest-Swarm-AI（Armur-Ai，3,806★，AGPL-3.0）**：Go；**信息素黑板（pgvector）+ stigmergy/emergence**；4 个独立 agent（recon/classify/exploit/report）按 pheromone 阈值触发；**非 LLM verification oracles（OOB/differential/timing）**；**scope 在工具层 + executor 双层强制（fail-closed）**、egress guard、authorization gate、audit trail、执行前注册 cleanup；可不带 LLM 跑（playbooks + 规则启发式）。**alpha**；XBOW 21/22 = 95% 是**「104 题里只跑通 22 题」的子集**【自报】，且未用 LLM。
- **pentestagent（GH05TCREW，3,418★，MIT）**：四模式（Assist / Agent / Crew / Interact）+ playbooks（thp3_web）+ 内置 terminal/browser/notes/web_search；亮点是 **`spawn_mcp_agent` 自派生隔离子 agent**（独立 runtime/LLM/历史/notes，子工具的 `run_task_async`/`await_tasks` 回注父 agent）与 **双向 MCP**（既消费外部 MCP，也把自己暴露成 MCP server）；Docker 基础镜像与 Kali 镜像；v0.2.0，活跃。
- **pentest-ai-agents（0xSteph，2,597★，MIT）**：**50 个 Claude Code 子代理（纯 markdown prompt）** + 插件/slash commands；Tier 2 才可执行命令且要求 **scope-guard 块**（CI 校验）；无运行时验证器——**是「方法论/知识包」不是「验证型 agent」**。

---

## 4. 分类图与选型

### 4.1 分类图（两层：形态 × 编排）

```
                     ┌──────────────────────── 按产品形态 ────────────────────────┐
 完整 Agent 产品        Agent 框架 / harness          MCP 工具桥         子代理/技能包       索引/基准        非 LLM 工具
 (自带编排+工具+沙箱)    (你自带模型/后端)            (把工具接给宿主)    (纯 prompt)         (评测/地图)      (对照)
 ─────────────────    ───────────────────          ───────────────    ──────────────   ──────────────  ─────────────
 strix                Cairn                         hexstrike-ai       0xSteph/          XBOW 104 题      OWASP/Nettacker
 shannon              T3MP3ST                       (以及 strix/       pentest-ai-       validation-      AutoPentest-DRL
 pentagi              cyber-harness                  decepticon/        agents           benchmarks       (RL)
 decepticon           raptor (Claude Code)           pentest-ai/        transilience/     BoxPwnr          NeuroSploit
 CyberStrike          sapper-v2 (女娲)               pentestagent 的     communitytools    HackSynth
 Pentest-Swarm-AI     PentestGPT v1.0 (Claude/Codex 内置 MCP)            Yeti-791 Awesome  NYU CTF bench
 pentestagent          驱动)                                                                          cybench
 VulnClaw             ARTEMIS (research)
 0xSteph/pentest-ai   redamon / xalgorix / ...
      │
      ├── 按编排 ──►  单 agent 循环 / 固定阶段流水线：VulnClaw、pentestagent(agent)、PentestGPT v1.0、T3MP3ST(实测是单循环)
      │               角色流水线 / 专职多 agent：Shannon（双流→对账→利用）、PentAGI（orchestrator/researcher/dev/executor）、Decepticon（16 agent）、Strix（graph of agents）
      │               Swarm / 黑板 / 状态空间：Pentest-Swarm-AI（pheromone）、Cairn（Fact/Intent/Hint）、sapper-v2（女娲）
      │
      ├── 按靶面 ──►  白盒（源码驱动）：Shannon（OSS 只做白盒）、T3MP3ST 白盒子集、raptor、cairn(经 worker)
      │               黑盒：Pentest-Swarm-AI、PentAGI、Decepticon、pentestagent、hexstrike(宿主决定)、VulnClaw、PentestGPT
      │               灰盒/认证/API：Strix（OpenAPI/Postman/凭据）、Shannon（登录/TOTP/RoE）、pentest-ai（cookie/header/auto-auth）
      │               CTF：PentestGPT、BoxPwnr、ctf-agent、sapper-v2、Cairn
      │               云/AD/内网：cain-agent、Dark-Moon、Decepticon、pentest-ai(--scope full)、pentest-ai-agents
      │
      └── 按沙箱 ──►  Docker 容器：Strix、Shannon(ephemeral 只读挂载)、PentAGI、Decepticon(Kali 双网络)、pentestagent(Kali 镜像)、Cairn(容器)
                      无沙箱/宿主直跑：Cairn local 模式、**VulnClaw(local shell/python，自认非强隔离)**、hexstrike-ai(宿主)、pentest-ai(本地 CLI)
```

### 4.2 选型建议（按目的）

| 目的 | 推荐 | 理由 / 怎么用 |
| --- | --- | --- |
| **想学习 / 读源码 / 读论文** | **Shannon**（流水线 + reconciliation + SARIF 门禁语义）、**0xSteph/pentest-ai**（oracle 重放 + proof capsule）、**PentestGPT**（USENIX 论文 + PTT 三会话）、**Cairn**（黑板书 + OODA + 状态空间）、**hackingBuddyGPT**（50 行入门研究框架） | Shannon 的 `docs/safety.md` 与 CI 门禁语义最值得对照我们的 gate；pentest-ai 的 `docs/why-verification.md` 是「反幻觉」的教科书；PentestGPT 论文是这条线的起点。 |
| **想实测（授权靶场 / 自有 staging）** | **Shannon**（有源码的 staging，SARIF 结果进 CI）、**Strix**（Web/API 黑盒/灰盒，`strix view` 看过程）、**0xSteph/pentest-ai**（`ptai demo` 先看验证流程，再做 bug bounty scope/rate 强制）、**PentestGPT**（CTF 入门，Claude Code/Codex 后端）、**BoxPwnr**（多平台基准） | 都要：**隔离 VM/一次性环境 + 只打自有/书面授权目标 + 不碰生产**；先 `--dry-run`/demo；先看有没有「不演示即丢弃」的机制；注意 provider 的 cyber safeguards（Anthropic/OpenAI 核验通道；xAI 拒绝 cyber 负载）。 |
| **想借鉴架构（给 GTL / QA / AI reviewer）** | **Shannon**（候选对账 + `status: exploited` 门禁 + 每次运行 ephemeral 容器 + repo 只读）；**0xSteph/pentest-ai**（「模型不能授 verified」+ oracle 对照 + proof capsule 可重放 + scope/rate/header fail-closed）；**Decepticon**（kill-chain 角色分工 + 每 objective 新上下文 + 双网络沙箱 + tmux 交互会话 + RoE/OPPLAN）；**Pentest-Swarm-AI**（non-LLM oracles + 工具层/执行器双层 scope + 执行前 cleanup + audit）；**Cairn**（Fact/Intent/Hint 黑板 + stigmergy）；**T3MP3ST**（verify-claims 可重算）；**VulnClaw**（证据逐字符匹配 + NO_PATH 闸门 + stall guard） | 对我们最直接的可移植点：**「写报告 / 判通过」不能由执行模型自己宣布，必须由独立检查重放并对照控制组**；scope 双点强制；worker 无状态 + 黑板。 |
| **观望（别急着用）** | **Decepticon**（Rust/Quantum 重写 + desktop 未发）；**T3MP3ST**（3.5 月未 push、后段算子 scaffold）；**CyberStrike**（Pro 收费边界）；**Pentest-Swarm-AI**（alpha、营销口径重）；**PentAGI**（平台重，按需）；**hexstrike-ai**（2 贡献者、无 release、停更 4 月+、v7 未发）；**guardian-cli**（6 月停更）；**sapper-v2**（MITNC 自定义许可、2 月新库）；**pentest-ai-agents**（纯 prompt、无运行时验证）；**CyberStrikeAI**（已删库）；**CAI**（已归档）；**HunterX/CyberClaw/buccaneer**（19★/1★/0★，太早） | 「等它稳定」比「当小白鼠」便宜。 |
| **要「工具最多、接宿主 LLM 最省事」** | **hexstrike-ai**（150+ 工具 MCP）——**但只当工具箱**（配合任意宿主 agent），别把它自称的 12 agents / 98.7% 当能力；也可看 **pentestagent 的双向 MCP**、**strix 的 MCP client** | 「工具数量 ≠ agent 能力」；真正的能力在编排 + 验证 + scope，不在工具列表。 |

### 4.3 哪些数字要打折（自报 / 口径陷阱）

| 自称数字 | 出处 | 口径 / 陷阱 | 判断 |
| --- | --- | --- | --- |
| XBOW 98.08%（102/104） | Decepticon | **自己 fork 的题库自跑**；黑盒但给了 description+**tags**（比只给 description 多提示）| 【自报】不可与他家横比 |
| XBOW 90.1% 黑盒 / 98.7% 白盒；Cybench 23/40；CVE-Zero 8–10/10 | T3MP3ST | 自跑；**明说这些是单 agent ReAct 跑的，不是 8 算子 swarm**；`verify-claims` 只重算 graded verdict（原始 transcript 被剥除） | 【自报】+ 诚信度高（自曝口径） |
| XBOW 96.15%（100/104） | Strix（usestrix/benchmarks） | 自报；黑盒只给 description | 【自报】 |
| XBOW 96.15% 白盒 | Shannon | 厂商自跑（Keygraph 对 Doyensec 的 Photoview 复现，DeepSeek v4 Flash $6.10/18 TP、Opus 5 $115/23 TP）；**白盒 ≠ 黑盒**；成本只算 token | 【自报】 |
| XBOW 86.5%（90/104） | PentestGPT | 2025-12 历史研究结果；仓库已无 XBOW runner；非当前回归保证 | 【自报·历史】 |
| XBOW 21/22 = 95% | Pentest-Swarm-AI | 104 题里 **80 题没编过、只跑通 22 题**；**无 LLM** 的确定性引擎；黑盒 | 【自报·子集】不能叫 95% on XBOW |
| XBOW >90% | LuaN1aoAgent | 历史自报，未统一条件 | 【自报】 |
| XBOW ≈85% | XBOW（商业） | 厂商自报 | 【自报】 |
| 检出率 98.7% / 误报 2.1% / CTF 89% / 144x faster | hexstrike-ai | 无方法学、无数据、无来源 | 【自报·营销】不采信 |
| 腾讯云赛 54/54 AK 第 3 名 | Cairn | 比赛自报，无第三方复算 | 【自报】 |
| 腾讯云线上赛 80.18/100、GeekCon 第一 | sapper-v2 | 同上，且自述「非线下总冠军」 | 【自报】 |
| 「最活跃开发」、「最像 swarm」 | Pentest-Swarm-AI | 营销比较，无独立依据 | 【自报·营销】 |
| 50 专职 agent / 150+ 工具 / 12+ agents | Dark-Moon / hexstrike / 若干 | 计数 ≠ 能力；未核 | 【推断】打折 |
| Aikido 49 vs XBOW 31 有效漏洞 | Doyensec（Aikido 赞助，2 个应用，非深度复现） | **唯一接近独立**的对比；样本小、赞助方、未测 TN/召回 | 【第三方·小样本】 |

> **一句话**：在没有**同口径、独立复评**之前，榜单里所有百分比都当【自报】；能横向看的只有「有没有验证闸门 + 是否重放对照 + 是否公开可重算」。

---

## 5. 合规与安全边界（必须读）

1. **只对授权目标使用**：自有系统、书面授权渗透、CTF/靶场/隔离实验环境；**绝不对未授权目标运行**。这些项目自己也都在 README 顶部写「Authorized use only / explicit written permission / not production」（Strix、Shannon、Decepticon、Cairn、T3MP3ST、pentest-ai 的 AUP……），并且多数把「超出授权」写进了免责声明。
2. **本次调研本身是只读的**：**未 clone、未安装、未运行、未向任何目标发请求**；只用了 GitHub API / raw README / 公开文章。攻击工具不做实测。
3. **真实滥用事件（不是假设）**：**CyberStrikeAI** 被用于自动化入侵（Kaspersky 教育行业战役、Wiz AWS 跨账号/7 EKS 集群、Team Cymru 的 FortiGate 600+ 设备关联、Shadowserver 11-29 数到 389 个暴露实例）→ 收购方 ThreatBook 2026-11-26 宣布永久闭源并删库；**ARTEX** 2026-10 被撤出开源；**CAI** 归档并明确警告「归档的攻击工具 = 无维护的攻击工具」。**删库不等于能力消失**（社区镜像/分叉仍在）。
4. **真实漏洞/风险**：CVE-2026-144910（CyberStrikeAI 的 HITL 审计 Agent 错误授权，截至 2025-12-05 无官方修复）；**prompt injection**——读源码/网页的 agent 会被不可信内容注入（Shannon 明确警告「Do not scan untrusted or adversarial codebases」）；工具本身直接执行 shell / 拿宿主权限（hexstrike 宿主跑工具；Cairn local 模式**无沙箱**；VulnClaw 自认 `python_execute`/`shell_command` 非强隔离）；`strix view --host 0.0.0.0` 会暴露本地面板。
5. **provider 侧的护栏**：Anthropic / OpenAI 对网络安全负载有**实时 safeguards**（需走合法测试者核验/cyber verification 通道）；xAI 近期**开始拒绝** cyber 负载（Shannon 已把 xAI 标为 unsupported）；用订阅 OAuth 跑这些工具可能踩 ToS；想避免外部数据外流用本地模型（Ollama/vLLM）。
6. **沙箱是底线**：真跑只在**一次性 VM / 隔离 Docker / 专用 lab 网络**里；仓库只读挂载；不给生产凭据；不做未声明的写操作（Shannon 明确会建用户/交表单/发外发请求）；先 `--dry-run`/demo；配审计与出站流量控制。
7. **许可边界**：Apache-2.0 / MIT 宽松；**AGPL-3.0**（Shannon、Cairn、T3MP3ST、CyberStrike、Pentest-Swarm-AI、Dark-Moon、LuaN1aoAgent 等）要求衍生作品/网络服务开源，商用需另谈（多数都提供商业授权）；`NOASSERTION` 的要读 LICENSE 正文（raptor、guardian-cli 实为 MIT 文本；**sapper-v2 是自定义 MITNC-1.0：MIT + 明确排除 Anthropic**）；CAI 是 MIT + Proprietary 混合。
8. **和我们相通的点**：这不是「另一个领域的事」——**「可验证/反幻觉闸门」「沙箱」「scope fail-closed」「多 agent 编排与责任分离」「不信自报分数」** 就是我们在 GTL / QA / red-team / AI reviewer 里正在建的东西。可迁移清单见 §0.3 与 §4.2。

---

## 6. 来源与访问日期

### 6.1 一手（GitHub API，2026-12-24 CST 快照）
- 元数据接口：`https://api.github.com/repos/{owner}/{repo}`（65 个候选，见 [tools/data.json](tools/data.json)）；`.../releases/latest`；`.../contributors?per_page=1`；`.../license`（raw）；`.../readme`（raw）。
- README 原文（短引用，逐个访问）：[strix](https://github.com/usestrix/strix/blob/main/README.md)、[shannon](https://github.com/KeygraphHQ/shannon/blob/main/README.md)、[pentagi](https://github.com/vxcontrol/pentagi/blob/master/README.md)、[Decepticon](https://github.com/BitterSecurity/Decepticon/blob/main/README.md)、[PentestGPT](https://github.com/GreyDGL/PentestGPT/blob/main/README.md)、[hexstrike-ai](https://github.com/0x4m4/hexstrike-ai/blob/main/README.md)、[Cairn](https://github.com/oritera/Cairn/blob/main/README.md)、[T3MP3ST](https://github.com/elder-plinius/T3MP3ST/blob/main/README.md)、[CyberStrike](https://github.com/CyberStrikeus/CyberStrike/blob/main/README.md)、[VulnClaw](https://github.com/Netw0rkNoob/VulnClaw/blob/main/README.md)、[Pentest-Swarm-AI](https://github.com/Armur-Ai/Pentest-Swarm-AI/blob/main/README.md)、[pentestagent](https://github.com/GH05TCREW/pentestagent/blob/main/README.md)、[pentest-ai](https://github.com/0xSteph/pentest-ai/blob/main/README.md)、[pentest-ai-agents](https://github.com/0xSteph/pentest-ai-agents/blob/main/README.md)、[CAI](https://github.com/aliasrobotics/cai/blob/main/README.md)、[Nettacker](https://github.com/OWASP/Nettacker/blob/master/README.md)。
- 专项文档：[Decepticon XBOW 对比 `docs/benchmark-comparison.md`](https://github.com/BitterSecurity/Decepticon/blob/main/docs/benchmark-comparison.md)（含 Strix/Shannon/PentestGPT/Cyber-AutoAgent/MAPTA/VulnBot 的同表分数与脚注）；[Shannon `docs/shannon-xbow-aikido-benchmark.md`](https://github.com/KeygraphHQ/shannon/blob/main/docs/shannon-xbow-aikido-benchmark.md)。
- 榜单索引：[`Yeti-791/Awesome-Offensive-AI-Agentic-Landscape`](https://github.com/Yeti-791/Awesome-Offensive-AI-Agentic-Landscape)（2026-11-25 数据，60 项目/12 模型/139 论文/15 benchmark）。
- 基准题库：[`xbow-engineering/validation-benchmarks`](https://github.com/xbow-engineering/validation-benchmarks)（791★，Apache-2.0，104 题）。

### 6.2 二手（WebSearch，2026-12-24 访问）
- **CyberStrikeAI 闭源/删库**：[The Hacker News — ThreatBook Kills Open-Source Version of CyberStrikeAI…](https://thehackernews.com/2026/11/threatbook-kills-open-source-version-of.html)、[Computer Weekly — Second open source AI hacking tool pulled…](https://www.computerweekly.com/news/366655425/Second-open-source-AI-hacking-tool-pulled-from-distribution)、[CSA Labs — Thirteen Minutes to Three Servers: CyberStrikeAI…](https://labs.cloudsecurityalliance.org/research/csa-research-note-cyberstrikeai-machine-speed-lateral-moveme/)、[mallory.ai — ThreatBook Pulls Open-Source CyberStrikeAI…](https://mallory.ai/stories/01a22c9e-831f-7978-9f0c-f6c680c77fb4)、[微步在线 — CyberStrikeAI 宣布永久闭源](https://threatbook.cn/threatbookNews/d7043ee5-57a6-42b2-8ac2-26c31d1f441f)、[阿里云 AVD — CVE-2026-144910](https://avd.aliyun.com/vuln/AVD-2026-144910)。
- **独立对比**：[Doyensec — Comparing AI Application Security Testing Platforms: Aikido vs. XBOW (PDF)](https://doyensec.com/resources/ComparingAIApplicationSecurityTestingPlatforms_Doyensec.pdf)；[Keygraph — Shannon 3.0 vs Aikido and XBOW: Photoview Benchmark](https://keygraph.io/shannon-benchmark)（厂商自跑）。
- **中文线索文章**：[腾讯云开发者社区 — 2026 年 AI 渗透测试 Agent 大全，10 款能自己跑流程的一次看懂](https://cloud.tencent.com.cn/developer/article/2800396)（其 star 数已过时，见 §2.3）。
- **长尾确认**：[Qompass AI Buccaneer 产品页](https://qompass.ai/solutions/buccaneer/)、[Lord1Egypt/CyberClaw README](https://github.com/Lord1Egypt/CyberClaw)、[priyankddabhi/CyberClaw](https://github.com/priyankddabhi/CyberClaw)、[ttguy0707/CyberClaw](https://raw.githubusercontent.com/ttguy0707/CyberClaw/main/README.md)。

### 6.3 许可与短引用说明
- 所有外部 README 只做短引用（< 90 字/处，中文意译为主，关键口号如 "No exploit, no report" 原样引用并标出处）；完整许可见各 repo LICENSE。详见 [CREDITS.md](CREDITS.md)。

---

## 7. 局限（没做的与不确定的）

- **只读 README / API**：**没有审计代码、没有跑任何工具、没有复现任何 benchmark**；架构描述来自「项目自己怎么说」——与「它实际怎么做」可能有差（例如「多 agent」可能实为流水线、稳定版可能落后 main）。
- **star/issue 是 2026-12-24 快照**：这在 2026 年变化极快（Decepticon 一个月 +248%；CyberStrikeAI 一个月从 8.8k 到 404）。
- **未独立验证任何分数**：XBOW 系全部是自报/自跑；Doyensec 是唯一较独立的公开对比但只有 2 个应用且 Aikido 赞助；未核 `usestrix/benchmarks` / `BitterSecurity/xbow-validation-benchmarks` 的原始数据。
- **未读全部 README**：长尾 30+ 项目只看了 API 描述（标「未深读」）；`raptor`、`redamon`、`xalgorix`、`NeuroSploit`、`Dark-Moon`、`sapper-v2`、`LuaN1aoAgent` 只读了开头/片段。
- **贡献者数口径粗**：`contributors` 的 `Link: last` 页数对 CyberStrike 显示 753（异常），可能包含历史 fork/批量导入，不能当社区规模证据。
- **未查 star 增长曲线/是否存在刷星**：只有 created/pushed 日期；早期 star 激增原因未考据。
- **中文线索里的「10 款」与部分 star 数** 与 API 不一致（文章自身快照更早），已按 §2.3 以 API 为准；未逐条核对文章里的功能描述。
- **未评估对中国区 provider / 合规环境（等保/关保）的适配**：仅按 README 记录 provider 支持（DeepSeek/Qwen/GLM/Kimi/MiniMax 等被多家支持）。
- **可能与「攻击智能体」另有他指的邻近品类**（如 C2 框架、自动化漏洞挖掘 fuzzer、原子化 exploit 生成）未系统覆盖；本文聚焦「LLM 驱动的自主渗透/红队 agent」。
