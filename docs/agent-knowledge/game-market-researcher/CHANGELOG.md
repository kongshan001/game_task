# game-market-researcher · 能力升级历史（CHANGELOG）

## 2026-12-19 · 初始知识库 + 3 条种子经验（T-20261219-007）
- 改了什么：新建 `README.md` / `EXPERIENCE.md` / `SOURCES.md` / `CHANGELOG.md`；写入种子经验 E-20261219-001（来源去重）、E-20261219-002（体验分 6 维/Δ/模拟标注）、E-20261219-003（先核来源性质与许可）。
- 依据：`docs/workflows/game-team-loop.md` §1.2/§4、`docs/experience/2026-12-19-game-team-loop.md`、`docs/agent-library-survey/README.md` §2/§3.5（T-20261219-005）。
- 未做/风险：GTL 未 `--resume`，尚无真实 S1/S7 运行样本；真实外部品类数据待 S1 任务补。
- agent 同步：`.claude/agents/game-market-researcher.md` 新增 §11「自迭代与经验循环」（frontmatter/name/tools 不变）。

## 2026-12-20 · 吸收 awesome-gamedev-agent-skills v3.0.1（82 skills + Game Loop）（T-20261220-010）
- 改了什么：EXPERIENCE 新增 E-20261220-006（S7「Play like a newcomer」6 项探针 + awkward second round；bot≠真人）；`SOURCES.md` 追加 v3.0.1 上游来源（commit `4a1a306d`，Apache-2.0，访问日期 2026-12-20）；`.claude/agents/game-market-researcher.md` §4 增加「技能路由」块（本项目 27 个 active skills 中本角色常用清单 + Godot 4.6 / three.js r180 版本门禁）。
- 依据：上游 v3.0.1 release（2026-12-14）与 commit `4a1a306d`（2026-12-20）；`docs/workflows/game-dev-skill-router.md` §15；`third_party/awesome-gamedev-agent-skills/SOURCE.md`；`docs/experience/2026-12-20-gamedev-skills-v3.md`。
- 未做/风险：新经验来自上游文本/evals（非本仓库 4.6/r180 实测），首次引用需按本任务验证；Godot 4.6 / three.js r180 与上游 4.8 / r187 基线差异见 router 文档。
- agent 同步：`.claude/agents/game-market-researcher.md` 增加技能路由块；frontmatter `name/description/tools`、文件名、角色边界不变（≤12 KB）。

## 2026-12-23 · 吸收 OhMyGame 的可借鉴点（playtest 协议 / 统一画布 / 渠道边界）（T-20261223-002）
- 改了什么：EXPERIENCE 新增 E-20261223-001（真人反馈独立一档（发布链接 → 真人原话 → `user_verdict`），模拟玩家只标【模拟推断】）；`SOURCES.md` 追加 OhMyGame 来源（Apache-2.0，访问日期 2026-12-23）；`docs/workflows/playtest-protocol.md` + `docs/game-team/templates/` 模板落地。
- 依据：`docs/ohmygame-eval/README.md`（T-20261223-001）、`docs/workflows/game-team-loop.md` §8.3、`docs/experience/2026-12-23-ohmygame-adopt.md`。
- 未做/风险：未登录/未发布/未付费；OhMyGame 为 `0.0.0-beta.*`，只借协议与索引思想，不把 beta 工具并入链路；自动试玩不证明好玩/质变。
- agent 同步：无 `.claude/agents/*.md` 改动（frontmatter `name/description/tools`、文件名不变；仅知识库更新）。
