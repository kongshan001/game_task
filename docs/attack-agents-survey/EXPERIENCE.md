# 2026-12-23 · 攻击型智能体（Offensive AI Agent）开源生态调研（T-20261223-007）

> 来源：用户飞书问「调研下攻击智能体有哪些比较好的开源项目」。
> 产出：`docs/attack-agents-survey/README.md` + `index.html`（单文件 0 外链交互页）+ `shots/`（9 图 + `demo.gif` + `verification.json`）+ `tools/data.json`（65 候选 API 快照）+ `tools/verify_survey.js` + `tools/make_gif.py` + `CREDITS.md`。
> 约束：**只读调研**——只用 GitHub API / raw README / WebSearch，未 clone、未安装、未运行、未向任何目标发请求。

## 6 条可复用结论

1. **头部 5 个（2026-12-24 CST API）**：`usestrix/strix` 81,850★（Apache-2.0，应用安全全能：多 agent 图 + Docker 沙箱 + Caido/Playwright + OpenAPI + `strix view` + CI，open-core）、`KeygraphHQ/shannon` 55,137★（AGPL-3.0，**No exploit, no report** 白盒流水线：源码双流→对账→利用 agent→无 PoC 丢弃→SARIF 2.1.0；CI 只认 `status: exploited`）、`BitterSecurity/Decepticon` 22,964★（Apache-2.0，16 专职 agent 红队 + 双网络 Kali 沙箱 + tmux 交互 shell + RoE/OPPLAN + Neo4j；Rust/Quantum 重写中）、`0xSteph/pentest-ai` 1,919★（MIT，**model cannot award verified**：machine oracle 重放 + 对照检查 + proof capsule + bug-bounty scope/rate/header fail-closed）、`oritera/Cairn` 7,678★（AGPL-3.0，黑板书 Fact/Intent/Hint + 状态空间搜索，无固定角色）。另类必看：PentAGI（36,789★，自托管平台样板）、hexstrike-ai（16,510★，MCP 工具桥「工具数≠能力」反例）、PentestGPT（17,066★，USENIX Sec 2024 起点）。
2. **搜索/榜单 star 已失真，必须 `gh api` 重查**：Decepticon 6.6k→**22,964（+248%）**、Strix 76.4k→81,850、Shannon 52.0k→55,137、PentAGI 34.5k→36,789、hexstrike 13.7k→16,510、Cairn 5.3k→7,678；同类现象在上次 agent 库调研也出现过。榜单表一律用 API 快照写访问日期。
3. **有人退场，而且是真事**：**CyberStrikeAI（曾 8.8k★）2026-11-26 被收购方 ThreatBook 永久闭源并删库**（`Ed1s0nZ`/`AIPentest` 均 404；因被用于自动化入侵——Kaspersky/Wiz/Team Cymru 案例、Shadowserver 11-29 数到 389 暴露实例；2026-12 初 CVE-2026-144910）；**ARTEX** 2026-10 撤出开源；**`aliasrobotics/cai` 9,907★ 已归档**（研究转闭源 CSI）；`OWASP/Nettacker` 是传统扫描器非 LLM；线索里的 `qompassai/buccaneer`=0★、`Lord1Egypt/CyberClaw`=1★、`nullc0d30/HunterX`=19★；`chainreactors/aiscan` 已重定向到 `cyber-harness` 531★。
4. **XBOW 104 题分数全部自报/自跑、口径互不可比**：Decepticon 98.08%（自带 fork、黑盒+tags）、T3MP3ST 90.1% / 98.7% 白盒（**明说单 agent ReAct 非 8 算子 swarm**，但 `verify-claims 27/27` 可重算，披露最诚实）、Strix 96.15%（usestrix/benchmarks）、Shannon 96.15% **白盒**（厂商自跑）、PentestGPT 86.5%（2025-12 历史、仓库已无 runner）、Pentest-Swarm 21/22=（**104 题只跑通 22 题**的子集、无 LLM）、XBOW 商用 85%、hexstrike「98.7% 检出率/2.1% 误报/89% CTF」无方法学。唯一较独立的是 Doyensec（Aikido 赞助，2 个应用）：Aikido 49 vs XBOW 31。**看分先看口径**。
5. **值得借鉴的是「验证架构」，不是扫描工具**：① **独立裁决**——Shannon「无 PoC 不报告」、pentest-ai「模型不能授 verified，oracle 重放 + 对照控制组」、VulnClaw「结论必须逐字符出现在真实工具输出」；② **fail-closed scope**——Pentest-Swarm 工具层+执行器双层、pentest-ai profile 的 scope/rate/researcher header + dry-run；③ **沙箱隔离**——Shannon ephemeral 容器只读挂载、Decepticon 双网络、Cairn 每项目容器（**local 模式无沙箱**）；④ **黑板/多 agent 责任分离**——Cairn Fact/Intent/Hint + OODA、Decepticon 每 objective 新上下文、Pentest-Swarm 信息素 + 执行前 cleanup；⑤ **可重算账本**——T3MP3ST `verify-claims`。这些与 GTL/QA/AI reviewer 的「证据三档 / gate json / 独立复评 / 角色分工 / 文件所有权」完全同构。
6. **许可与坑**：宽松 = Apache-2.0/MIT（strix、Decepticon、pentagi、pentest-ai、VulnClaw…）；**AGPL-3.0** = Shannon / Cairn / T3MP3ST / CyberStrike / Pentest-Swarm / Dark-Moon / LuaN1ao（商用多需另谈）；`NOASSERTION` 要读正文（raptor/guardian-cli=MIT；**sapper-v2=MITNC-1.0 明确排除 Anthropic**）；CAI = MIT+Proprietary。别把「完整产品 / 框架 / MCP 桥 / 纯 prompt 子代理包 / 索引基准 / 非 LLM 对照」混着比；**hexstrike 的 150+ 工具与 12 个「agents」是封装与类，不是 agent 能力**；「多 agent」要先看是不是 pipeline（PentestGPT v1.0 是固定阶段管线；T3MP3ST 实测是单循环）。

## 验证（可复核）

- GitHub API 快照：`tools/data.json`（69 条，2026-12-24 00:00–00:10 CST）；16 个 README 关键段 + Decepticon `docs/benchmark-comparison.md` + 若干 LICENSE 正文。
- 交互页 Playwright 自检：`docs/attack-agents-survey/shots/verification.json` — `allPass=true`（file://、0 console error/warning、0 page error、0 外部请求、1440/390 无横向溢出、筛选 25/16/14/5/5/3/1/2、搜索 1/0、排序、8 tab、清单 2/6、主题 dark↔light）。
- **未做**：未 clone/未运行任何项目、未复现任何 benchmark、未审计代码；长尾 30+ 只读 API 描述。

## 关联

- 主文档：`docs/attack-agents-survey/README.md` · 交互版：`docs/attack-agents-survey/index.html` · 署名：`CREDITS.md`
- 任务台账：`docs/task-plans/research-docs.md` T-20261223-007
- 同族经验：`2026-12-19-agent-library-survey.md`（外部库调研同样要 API 重查 + 「自报 vs 独立」）、`2026-12-23-gtl-v2.md`
