# CREDITS · 署名与引用说明（T-20261223-007）

本文档记录《攻击型智能体（Offensive AI Agent）开源生态调研》对第三方内容的引用边界。
**未整段复制任何外部 README / 代码 / 文档**；全部为短引用（关键口号原样保留并标出处，其余中文意译）。

## 1. 元数据来源

- GitHub REST API（`repos/{owner}/{repo}`、`releases/latest`、`contributors`、`license`、`readme`），通过本机已认证的 `gh api` 获取；快照时间 2026-12-24 00:00–00:10 CST。
- 汇总快照：[tools/data.json](tools/data.json)（69 条，含候选 65 + 周边 4；字段为公开 GitHub API 数据）。
- 索引：[`Yeti-791/Awesome-Offensive-AI-Agentic-Landscape`](https://github.com/Yeti-791/Awesome-Offensive-AI-Agentic-Landscape)（MIT，© Yeti-791；2026-11-25 数据，仅用其列表/链接做候选发现，已全部用 GitHub API 重查）。
- 基准：[`xbow-engineering/validation-benchmarks`](https://github.com/xbow-engineering/validation-benchmarks)（Apache-2.0）。

## 2. 短引用（README 原文）

以下项目 README 只做了短引用/意译，版权归各仓库作者所有，许可证以各仓库 LICENSE 为准：

| 仓库 | 许可（API） | 引用内容（短） |
| --- | --- | --- |
| `usestrix/strix` | Apache-2.0 | 口号 "Real exploit validation — working PoCs, not false positives"；"Authorized use only." |
| `KeygraphHQ/shannon` | AGPL-3.0 | 口号 "No exploit, no report"；"A code-analysis hypothesis does not fail the pipeline. Severity gates count only findings with status: exploited."；"Do not scan untrusted or adversarial codebases" |
| `BitterSecurity/Decepticon` | Apache-2.0 | 16 specialist agents、双网络/`decepticon-net`/`sandbox-net`、RoE/OPPLAN 描述意译；XBOW 102/104（自报） |
| `vxcontrol/pentagi` | MIT | 能力边界（非 CALDERA 式 BAS、无 JSON flow-report）意译 |
| `GreyDGL/PentestGPT` | MIT | USENIX Security 2024 引用格式信息；v1.0 Agentic Upgrade 描述意译 |
| `0x4m4/hexstrike-ai` | MIT | "150+ security tools / 12+ autonomous AI agents"、Success Metrics 自报数字（作反例引用） |
| `oritera/Cairn` | AGPL-3.0 | "defines no roles, no workflows"；Fact/Intent/Hint 表意译；Tencent Hackathon 54/54 自报 |
| `elder-plinius/T3MP3ST` | AGPL-3.0 | 8 operators 名称、verify-claims 27/27、XBEN 90.1/98.7%（自报并标 "single-agent ReAct loop"） |
| `0xSteph/pentest-ai` | MIT | "The model cannot award a verified verdict."、"keeps proven findings apart from guesses" |
| `CyberStrikeus/CyberStrike` | AGPL-3.0 | "3-gate protocol (baseline → attack → response diff)" 意译 |
| `Netw0rkNoob/VulnClaw` | MIT | 证据级反幻觉闸门/NO_PATH 闸门描述意译 |
| `Armur-Ai/Pentest-Swarm-AI` | AGPL-3.0 | 信息素黑板/非 LLM oracle/双层 scope 描述意译；XBOW 21/22 自报 |
| `GH05TCREW/pentestagent` | MIT | spawn_mcp_agent / 双向 MCP 描述意译 |
| `0xSteph/pentest-ai-agents` | MIT | 50 Claude Code subagents / scope-guard block 描述意译 |
| `aliasrobotics/cai` | NOASSERTION（MIT + Proprietary） | "Archived. The research it produced continues." 意译 |
| `OWASP/Nettacker` | Apache-2.0 | 自动化扫描框架描述意译 |
| `N1nEmAn/sapper-v2` | MITNC-1.0（自定义，排除 Anthropic） | 许可名称与排除条款要点（从 LICENSE 正文读得） |

## 3. 二手来源

见主文档 [README.md](README.md) §6.2：The Hacker News / Computer Weekly / CSA Labs / mallory.ai / 微步在线 / 阿里云 AVD、Doyensec PDF、Keygraph benchmark、腾讯云开发者社区文章、Qompass AI 产品页等；访问日期 2026-12-24。

## 4. 截图与交互页

- `index.html` 为原创单文件页面（0 外链、无 CDN）；字体用系统栈；配色参考 dataviz skill 的默认调色（surface `#1a1a19`/`#fcfcfb`，series-1 blue `#3987e5`/`#2a78d6`，状态色 good `#0ca30c`、warning `#fab219`、critical `#d03b3b`）。
- `shots/*.png` 由 `tools/verify_survey.js`（Playwright Chromium）生成；`shots/demo.gif` 由 `tools/make_gif.py` 合成。
- 本调研**未 clone、未运行任何被调研项目**。
