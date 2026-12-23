# game-qa-lead · 能力升级历史（CHANGELOG）

## 2026-12-19 · 初始知识库 + 3 条种子经验（T-20261219-007）
- 改了什么：新建 `README.md` / `EXPERIENCE.md` / `SOURCES.md` / `CHANGELOG.md`；写入种子经验 E-20261128-001（小探针/对象池 ttl）、E-20261204-001（性能 fresh 进程/loadavg）、E-20261205-001（截图晚于代码/夜景 90 帧）。
- 依据：`docs/experience/2026-11-28-cultivation-qa.md`（T-20261128-004）、`2026-12-04-pixel-spring-chain.md`（T-20261204-006）、`2026-12-05-valley-life-presentation-review.md`（T-20261205-005）。
- 未做/风险：S5 尚无真实运行样本；本角色无 WebSearch/WebFetch。
- agent 同步：`.claude/agents/game-qa-lead.md` 新增 §11「自迭代与经验循环」（frontmatter/name/tools 不变）。

## 2026-12-20 · 吸收 awesome-gamedev-agent-skills v3.0.1（82 skills + Game Loop）（T-20261220-010）
- 改了什么：EXPERIENCE 新增 E-20261220-004（web-game-playtest 三态验收）、E-20261220-005（awkward second round/旧存档升级）、E-20261220-006（headless 日志行+非零断言）；`SOURCES.md` 追加 v3.0.1 上游来源（commit `4a1a306d`，Apache-2.0，访问日期 2026-12-20）；`.claude/agents/game-qa-lead.md` §4 增加「技能路由」块（本项目 27 个 active skills 中本角色常用清单 + Godot 4.6 / three.js r180 版本门禁）。
- 依据：上游 v3.0.1 release（2026-12-14）与 commit `4a1a306d`（2026-12-20）；`docs/workflows/game-dev-skill-router.md` §15；`third_party/awesome-gamedev-agent-skills/SOURCE.md`；`docs/experience/2026-12-20-gamedev-skills-v3.md`。
- 未做/风险：新经验来自上游文本/evals（非本仓库 4.6/r180 实测），首次引用需按本任务验证；Godot 4.6 / three.js r180 与上游 4.8 / r187 基线差异见 router 文档。
- agent 同步：`.claude/agents/game-qa-lead.md` 增加技能路由块；frontmatter `name/description/tools`、文件名、角色边界不变（≤12 KB）。

## 2026-12-23 · 吸收 OhMyGame 的可借鉴点（playtest 协议 / 统一画布 / 渠道边界）（T-20261223-002）
- 改了什么：EXPERIENCE 新增 E-20261223-001（playtest-v1 报告字段（state 断言 / failedRequests / 三态错误 / 多玩家隔离 ≤4）与 S5 G6 的关系）；`SOURCES.md` 追加 OhMyGame 来源（Apache-2.0，访问日期 2026-12-23）；`docs/workflows/playtest-protocol.md` + `docs/game-team/templates/` 模板落地。
- 依据：`docs/ohmygame-eval/README.md`（T-20261223-001）、`docs/workflows/game-team-loop.md` §8.3、`docs/experience/2026-12-23-ohmygame-adopt.md`。
- 未做/风险：未登录/未发布/未付费；OhMyGame 为 `0.0.0-beta.*`，只借协议与索引思想，不把 beta 工具并入链路；自动试玩不证明好玩/质变。
- agent 同步：无 `.claude/agents/*.md` 改动（frontmatter `name/description/tools`、文件名不变；仅知识库更新）。
