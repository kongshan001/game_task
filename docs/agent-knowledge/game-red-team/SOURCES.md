# game-red-team · 外部参考来源（SOURCES）

> 由任务或 evolve 任务追加；字段：来源 / URL / 许可 / 访问日期 / 用在哪。
> 说明：下列外部文件均由 T-20261219-005 通过 GitHub API 读取并整理（访问日期 2026-12-19），未复制原文。
> 本角色工具集不含 `WebSearch` / `WebFetch`：外部检索用 `Bash` 只读 `curl` 公开文档，或写入下方「待检索」。

## 外部来源

| 来源 | URL | 许可/版权 | 访问日期 | 用在哪 |
| --- | --- | --- | --- | --- |
| `agency-agents` `testing/testing-reality-checker.md` | <https://github.com/msitarzewski/agency-agents>（commit `dca2ec4dfad6`） | MIT · © 2025 AgentLand Contributors | 2026-12-19 | 默认怀疑、完美分=红旗、交叉核对 |
| `agency-agents` `testing/testing-evidence-collector.md` | 同上 | MIT | 2026-12-19 | 自动红旗触发器、证据心态 |
| `agency-agents` `security/security-ai-generated-code-auditor.md` | 同上 | MIT | 2026-12-19 | “假设助手为 demo 抄近路”立场、只读默认（CWE/Web 内容不纳入） |
| `wshobson/agents` `plugins/agent-teams/agents/team-reviewer.md` + `skills/multi-reviewer-patterns/SKILL.md` | <https://github.com/wshobson/agents>（commit `ec7a90c03fcb`） | MIT · © 2024 Seth Hobson | 2026-12-19 | 同根因合并去重、严重度校准 |
| awesome-gamedev-agent-skills v3.0.1 `skills/workflows/game-loop/SKILL.md`（Gotchas）+ `references/playtesting.md`、`skills/web-engines/web-game-playtest/SKILL.md`（Gotchas） | <https://github.com/gamedev-skills/awesome-gamedev-agent-skills>（commit `4a1a306d`，v3.0.1） | Apache-2.0 · © 2026 Abhishek Barali and contributors | 2026-12-20 | E-20261220-001：「好截图、坏游戏」、bot 绕过/完美时机、测试没动状态、声称做不到的试玩 |
| awesome-gamedev-agent-skills v3.0.1 `skills/disciplines/performance-optimization/SKILL.md`、`skills/disciplines/game-visuals/SKILL.md`、`evals/GAME-LOOP.md` | <https://github.com/gamedev-skills/awesome-gamedev-agent-skills>（commit `4a1a306d`，v3.0.1） | Apache-2.0 · © 2026 Abhishek Barali and contributors | 2026-12-20 | E-20261220-002：≥3 runs / spread / 噪声；A/B 同相机/曝光/时间/种子；eval 方法自述（batched 非 held-out） |
| OhMyGame（`WhiteTowerAI/ohmygame`）：`docs/engine.md` · `packages/engine/src/preview/play.ts` · `docs/skills.md` | <https://github.com/WhiteTowerAI/ohmygame>（release `v0.0.0-beta.6.3`，`main` `de82439`） | Apache-2.0（名称/logo 不在许可内）· © WhiteTowerAI | 2026-12-23 | E-20261223-001：自动试玩 ≠ 质变证明；OhMyGame 循环是构建-校验（无角色评审/质变门） |

## 仓库内依据（非外部）

- `docs/workflows/game-replication-playbook.md` §0.1/§3.3/§4；`docs/agent-library-survey/CREDITS.md`
- `docs/experience/2026-12-05-valley-life-presentation-review.md`、`2026-11-28-cultivation-art-review.md`、`2026-12-19-game-team-loop-impl.md`
- `docs/game-team/templates/S0_red_team.template.md`、`docs/game-team/taste-rejections.md`

## 待检索（下次 S0 或 evolve 补）

- 对抗审查/证据审计 checklists（公开来源 1–2 份，附 URL + 访问日期 + 许可）。
- 评分卡被“刷分”的常见模式与检测方法（只借结构，不照搬 Web 安全内容）。
- 发布/提交链核对方法（git 对象/stat/status 交叉验证）。
