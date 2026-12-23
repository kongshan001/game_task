# game-artist · 能力升级历史（CHANGELOG）

## 2026-12-19 · 初始知识库 + 4 条种子经验（T-20261219-007）
- 改了什么：新建 `README.md` / `EXPERIENCE.md` / `SOURCES.md` / `CHANGELOG.md`；写入种子经验 E-20261204-001（像素弹簧链）、E-20261201-001（GL 2D SubViewport HDR）、E-20261128-001（Godot UI 属性顺序/chibi 描边）、E-20261205-001（sun/spec uniform bool 事故）。
- 依据：`docs/experience/2026-12-04-pixel-spring-chain.md`、`2026-12-01-interactive-ground-fog.md`、`2026-11-28-cultivation-autobattler-art.md`、`2026-12-05-valley-life-presentation-review.md`；`game-tech` R15/R17。
- 未做/风险：S3b 尚无真实运行样本；3D toon/绑骨自动化仍手工。
- agent 同步：`.claude/agents/game-artist.md` 新增 §11「自迭代与经验循环」（frontmatter/name/tools 不变）。

## 2026-12-20 · 吸收 awesome-gamedev-agent-skills v3.0.1（82 skills + Game Loop）（T-20261220-010）
- 改了什么：EXPERIENCE 新增 E-20261220-010（加特效前先做减法 + 低特效/静音仍可读 + 命中区稳定）；`SOURCES.md` 追加 v3.0.1 上游来源（commit `4a1a306d`，Apache-2.0，访问日期 2026-12-20）；`.claude/agents/game-artist.md` §4 增加「技能路由」块（本项目 27 个 active skills 中本角色常用清单 + Godot 4.6 / three.js r180 版本门禁）。
- 依据：上游 v3.0.1 release（2026-12-14）与 commit `4a1a306d`（2026-12-20）；`docs/workflows/game-dev-skill-router.md` §15；`third_party/awesome-gamedev-agent-skills/SOURCE.md`；`docs/experience/2026-12-20-gamedev-skills-v3.md`。
- 未做/风险：新经验来自上游文本/evals（非本仓库 4.6/r180 实测），首次引用需按本任务验证；Godot 4.6 / three.js r180 与上游 4.8 / r187 基线差异见 router 文档。
- agent 同步：`.claude/agents/game-artist.md` 增加技能路由块；frontmatter `name/description/tools`、文件名、角色边界不变（≤12 KB）。

## 2026-12-23 · 吸收 OhMyGame 的可借鉴点（playtest 协议 / 统一画布 / 渠道边界）（T-20261223-002）
- 改了什么：EXPERIENCE 新增 E-20261223-001（关键资产登记到项目画布资产表（路径/来源许可/用在哪）+ BYOK provider 对照）；`SOURCES.md` 追加 OhMyGame 来源（Apache-2.0，访问日期 2026-12-23）；`docs/workflows/playtest-protocol.md` + `docs/game-team/templates/` 模板落地。
- 依据：`docs/ohmygame-eval/README.md`（T-20261223-001）、`docs/workflows/game-team-loop.md` §8.3、`docs/experience/2026-12-23-ohmygame-adopt.md`。
- 未做/风险：未登录/未发布/未付费；OhMyGame 为 `0.0.0-beta.*`，只借协议与索引思想，不把 beta 工具并入链路；自动试玩不证明好玩/质变。
- agent 同步：无 `.claude/agents/*.md` 改动（frontmatter `name/description/tools`、文件名不变；仅知识库更新）。
