# game-artist · 外部参考来源（SOURCES）

> 由任务或 evolve 任务追加；字段：来源 / URL / 许可 / 访问日期 / 用在哪。
> 说明：下列外部文件均由 T-20261219-005 通过 GitHub API 读取并整理（访问日期 2026-12-19），未复制原文。

## 外部来源

| 来源 | URL | 许可/版权 | 访问日期 | 用在哪 |
| --- | --- | --- | --- | --- |
| `agency-agents` `game-development/technical-artist.md` | <https://github.com/msitarzewski/agency-agents>（commit `dca2ec4dfad6`） | MIT · © 2025 AgentLand Contributors | 2026-12-19 | Asset Budget Spec（2D 版）、Asset Handoff Protocol、VFX 审计结构 |
| `agency-agents` `game-development/godot/godot-shader-developer.md` | 同上 | MIT | 2026-12-19 | Shader 规范/性能审计（已改为 GL Compatibility 版） |
| `agency-agents` `design/design-ui-designer.md` | 同上 | MIT | 2026-12-19 | UI token：主/辅/点缀色 + 字号阶梯 + 间距 + 状态 |
| `agency-agents` `game-development/godot/godot-gameplay-scripter.md` | 同上 | MIT | 2026-12-19 | 间接参考（GL 坑说明，未直接用于美术） |
| awesome-gamedev-agent-skills v3.0.1 `skills/disciplines/game-visuals/SKILL.md` + `references/renderers.md` + `references/looks.md` | <https://github.com/gamedev-skills/awesome-gamedev-agent-skills>（commit `4a1a306d`，v3.0.1） | Apache-2.0 · © 2026 Abhishek Barali and contributors | 2026-12-20 | E-20261220-010：加特效前先做减法；低特效/静音仍可读；按渲染器查实现 |
| awesome-gamedev-agent-skills v3.0.1 `skills/disciplines/create-game-assets/SKILL.md`、`skills/disciplines/game-feel/SKILL.md` | <https://github.com/gamedev-skills/awesome-gamedev-agent-skills>（commit `4a1a306d`，v3.0.1） | Apache-2.0 · © 2026 Abhishek Barali and contributors | 2026-12-20 | 矢量/程序化 art 可缩放、动画命中区稳定；hit-stop 改模拟时间要测输入/计时器；视觉变化放碰撞体之外 |
| OhMyGame（`WhiteTowerAI/ohmygame`）：`docs/engine.md` · `packages/engine/src/preview/play.ts` · `docs/skills.md` | <https://github.com/WhiteTowerAI/ohmygame>（release `v0.0.0-beta.6.3`，`main` `de82439`） | Apache-2.0（名称/logo 不在许可内）· © WhiteTowerAI | 2026-12-23 | E-20261223-001：统一画布资产登记（图/视频/3D/音频 + 来源许可）、媒体 provider 对照清单（Seedream/Seedance/Tripo 等） |

## 仓库内依据（非外部）

- `docs/workflows/game-replication-playbook.md` §2.3/§2.6；`game-tech/INDEX.md`（R15/R16/R17、S01）
- `game-assets/MANIFEST.json`；`docs/tripo-high-quality-workflow.md`
- `docs/experience/`：`2026-12-04-pixel-spring-chain.md`、`2026-12-01-interactive-ground-fog.md`、`2026-11-28-cultivation-autobattler-art.md`、`2026-12-05-valley-life-presentation-review.md`

## 待检索（下次 S3b 或 evolve 补）

- Godot 4.6 GL Compatibility 2D CanvasItem shader 官方文档要点（附 URL + 访问日期）。
- 2D 游戏 UI 可读性/色板/动画 12 原则的公开来源（只借结构，短引用标许可）。
- 程序化角色/描边/像素动画的可复用方法 1–2 份（MIT/CC0 优先）。
