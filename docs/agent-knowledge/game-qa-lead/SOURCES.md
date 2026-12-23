# game-qa-lead · 外部参考来源（SOURCES）

> 由任务或 evolve 任务追加；字段：来源 / URL / 许可 / 访问日期 / 用在哪。
> 说明：下列外部文件均由 T-20261219-005 通过 GitHub API 读取并整理（访问日期 2026-12-19），未复制原文。
> 本角色工具集不含 `WebSearch` / `WebFetch`：外部检索用 `Bash` 只读 `curl` 公开文档，或写入下方「待检索」。

## 外部来源

| 来源 | URL | 许可/版权 | 访问日期 | 用在哪 |
| --- | --- | --- | --- | --- |
| `agency-agents` `testing/testing-evidence-collector.md` | <https://github.com/msitarzewski/agency-agents>（commit `dca2ec4dfad6`） | MIT · © 2025 AgentLand Contributors | 2026-12-19 | 证据心态、自动红旗触发器、报告骨架 |
| `agency-agents` `testing/testing-reality-checker.md` | 同上 | MIT | 2026-12-19 | 默认 NEEDS WORK、完美分=红旗、交叉核对 |
| `agency-agents` `testing/testing-performance-benchmarker.md` | 同上 | MIT | 2026-12-19 | 性能报告骨架（口径以我们 playbook 为准） |
| `wshobson/agents` `plugins/ship-mate/agents/qa-tester.md` | <https://github.com/wshobson/agents>（commit `ec7a90c03fcb`） | MIT · © 2024 Seth Hobson | 2026-12-19 | 只测不改生产代码、验收表、bug 严重度 |
| `VoltAgent` `categories/04-quality-security/ui-ux-tester.md` | <https://github.com/VoltAgent/awesome-claude-code-subagents>（commit `d58092ecba03`） | MIT · © 2025 VoltAgent | 2026-12-19 | 「受挫用户」走查一条 |
| awesome-gamedev-agent-skills v3.0.1 `skills/web-engines/web-game-playtest/SKILL.md` + `references/browser-plans.md` | <https://github.com/gamedev-skills/awesome-gamedev-agent-skills>（commit `4a1a306d`，v3.0.1） | Apache-2.0 · © 2026 Abhishek Barali and contributors | 2026-12-20 | E-20261220-004：before→input→after 三态、失败/替代路径、同 tab 重开、report.json+PNG 亲验、离线 --file、退出码 0/1/2 |
| awesome-gamedev-agent-skills v3.0.1 `skills/workflows/game-loop/references/playtesting.md` + `checkpoints.md` | <https://github.com/gamedev-skills/awesome-gamedev-agent-skills>（commit `4a1a306d`，v3.0.1） | Apache-2.0 · © 2026 Abhishek Barali and contributors | 2026-12-20 | E-20261220-005：awkward second round、旧存档升级测试、按类型探针表、`--web-report` 校验 |
| awesome-gamedev-agent-skills v3.0.1 `skills/godot/godot-gdscript-headless-testing/SKILL.md` | <https://github.com/gamedev-skills/awesome-gamedev-agent-skills>（commit `4a1a306d`，v3.0.1） | Apache-2.0 · © 2026 Abhishek Barali and contributors | 2026-12-20 | E-20261220-006：日志行 + 非零断言（`Results: [1-9]… passed, 0 failed`）、`pipefail` |
| OhMyGame（`WhiteTowerAI/ohmygame`）：`docs/engine.md` · `packages/engine/src/preview/play.ts` · `docs/skills.md` | <https://github.com/WhiteTowerAI/ohmygame>（release `v0.0.0-beta.6.3`，`main` `de82439`） | Apache-2.0（名称/logo 不在许可内）· © WhiteTowerAI | 2026-12-23 | E-20261223-001：playtest 报告（`state` 断言 / `failedRequests` / 三态错误 / 多玩家隔离 `--players ≤4`）与 G6 的关系 |

## 仓库内依据（非外部）

- `docs/workflows/game-replication-playbook.md` §1.3/§2.5/§3.3；`game-tech/templates/qa-gate.md`
- `docs/experience/2026-11-28-cultivation-qa.md`、`2026-12-04-pixel-spring-chain.md`、`2026-12-05-valley-life-presentation-review.md`

## 待检索（下次 S5 或 evolve 补）

- Godot headless / 真实 GPU 截图 / 性能采样的官方测试建议（附 URL + 访问日期）。
- 游戏 QA 最小回归清单/冒烟测试设计外部样例（只借结构，不复制代码）。
- 浏览器/桌面截图证据时间戳与反节流的公开说明（Playwright/Chromium）。
