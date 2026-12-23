# game-engineer · 外部参考来源（SOURCES）

> 由任务或 evolve 任务追加；字段：来源 / URL / 许可 / 访问日期 / 用在哪。
> 说明：下列外部文件均由 T-20261219-005 通过 GitHub API 读取并整理（访问日期 2026-12-19），未复制原文。
> 本角色工具集不含 `WebSearch` / `WebFetch`：外部检索用 `Bash` 只读 `curl` 公开文档，或写入下方「待检索」交下次 evolve / 有 web 工具的角色补。

## 外部来源

| 来源 | URL | 许可/版权 | 访问日期 | 用在哪 |
| --- | --- | --- | --- | --- |
| `agency-agents` `game-development/godot/godot-gameplay-scripter.md` | <https://github.com/msitarzewski/agency-agents>（commit `dca2ec4dfad6`） | MIT · © 2025 AgentLand Contributors | 2026-12-19 | GDScript 4 规范：静态类型/typed signal、组合优于继承、autoload/Resource、safe node access |
| `agency-agents` `game-development/godot/godot-shader-developer.md` | 同上 | MIT | 2026-12-19 | Shader 规范/性能审计（已改 GL Compatibility，不搬 Forward+ 示例） |
| `wshobson/agents` `plugins/game-development/skills/godot-gdscript-patterns/SKILL.md` | <https://github.com/wshobson/agents>（commit `ec7a90c03fcb`） | MIT · © 2024 Seth Hobson | 2026-12-19 | 对照后**不用**（与 `.claude/skills/godot-gdscript` 重叠） |
| `VoltAgent` `categories/07-specialized-domains/game-developer.md` | <https://github.com/VoltAgent/awesome-claude-code-subagents>（commit `d58092ecba03`） | MIT · © 2025 VoltAgent | 2026-12-19 | 参考后**不用**（泛、`Query context manager` 本机不存在） |
| awesome-gamedev-agent-skills v3.0.1 `skills/godot/godot-gdscript-headless-testing/SKILL.md` | <https://github.com/gamedev-skills/awesome-gamedev-agent-skills>（commit `4a1a306d`，v3.0.1） | Apache-2.0 · © 2026 Abhishek Barali and contributors | 2026-12-20 | E-20261220-001：pipefail + grep SCRIPT ERROR/ERROR/Parse Error + 断言 `Results: N≥1 passed, 0 failed`；`call(t) != true` |
| awesome-gamedev-agent-skills v3.0.1 `skills/disciplines/performance-optimization/SKILL.md` + `assets/frame_stats.gd` | <https://github.com/gamedev-skills/awesome-gamedev-agent-skills>（commit `4a1a306d`，v3.0.1） | Apache-2.0 · © 2026 Abhishek Barali and contributors | 2026-12-20 | E-20261220-002：真实基线、干活 vs 等待、一次只测一个解释、≥3 runs spread、「保住观感」对比 |
| awesome-gamedev-agent-skills v3.0.1 `skills/web-engines/threejs-gltf-loading/SKILL.md`、`skills/web-engines/web-game-playtest/SKILL.md`、`skills/workflows/game-loop/SKILL.md` | <https://github.com/gamedev-skills/awesome-gamedev-agent-skills>（commit `4a1a306d`，v3.0.1） | Apache-2.0 · © 2026 Abhishek Barali and contributors | 2026-12-20 | E-20261220-003：gltf-transform `--instance false` 等标志；浏览器试玩回放（local loopback/--file）；单 agent 试玩 pass 循环 |
| awesome-gamedev-agent-skills v3.0.1 `skills/godot/godot-*`（7 个 active 刷新）+ `router/SKILL.md` | <https://github.com/gamedev-skills/awesome-gamedev-agent-skills>（commit `4a1a306d`，v3.0.1） | Apache-2.0 · © 2026 Abhishek Barali and contributors | 2026-12-20 | Godot 4.6 Project note 重核：4.7+ API（AreaLight3D / one_way_collision_direction / offset_transform_* / VirtualJoystick / texture_blit）在 4.6 不可用 |
| OhMyGame（`WhiteTowerAI/ohmygame`）：`docs/engine.md` · `packages/engine/src/preview/play.ts` · `docs/skills.md` | <https://github.com/WhiteTowerAI/ohmygame>（release `v0.0.0-beta.6.3`，`main` `de82439`） | Apache-2.0（名称/logo 不在许可内）· © WhiteTowerAI | 2026-12-23 | E-20261223-001：`window.__GAME_PLAYTEST__` 只读状态钩子 + Godot `PLAYTEST_STATE` 行 + `playtest_report.json` schema |

## 仓库内依据（非外部）

- `game-tech/INDEX.md`（R01–R17、G01–G03、T01）；`game-tech/SOLUTIONS/rendering/R17-godot-gl-ten-layer-lighting-fallbacks.md`
- `docs/workflows/game-replication-playbook.md` §0.1/§2.4/§5；`.claude/skills/godot-gdscript/`、`gamedev-router`
- `docs/experience/`：`2026-11-28-legionfall-stress-test.md`、`2026-11-28-cultivation-qa.md`、`2026-12-19-game-team-loop-impl.md`

## 待检索（下次 S4 或 evolve 补）

- Godot 4.6 官方文档：GL Compatibility 限制、`--headless --editor --quit`、SubViewport HDR、typed signal（附 URL + 访问日期）。
- Godot 性能 profiling 方法（fresh 进程、固定步长、loadavg 对照；公开来源 1–2 份）。
- 外部 GDScript 组合/测试模式示例（MIT 许可优先，不复制代码）。
