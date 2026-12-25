# game-engineer · 能力升级历史（CHANGELOG）

## 2026-12-19 · 初始知识库 + 4 条种子经验（T-20261219-007）
- 改了什么：新建 `README.md` / `EXPERIENCE.md` / `SOURCES.md` / `CHANGELOG.md`；写入种子经验 E-20261128-001（压测口径）、E-20261128-002（对象池）、E-20261219-001（GDScript/GL 版本坑与自测顺序）、E-20261219-002（`git add` pathspec 假发布）。
- 依据：`docs/experience/2026-11-28-legionfall-stress-test.md`（T-20261127-023）、`2026-11-28-cultivation-qa.md`（T-20261128-004）、`2026-12-19-game-team-loop-impl.md`（T-20261219-004）、`game-tech/INDEX.md` §3、playbook §0.1/§2.4/§5。
- 未做/风险：S4 尚无真实运行样本；本角色无 WebSearch/WebFetch，外部检索走 Bash 只读 curl 或待检索队列。
- agent 同步：`.claude/agents/game-engineer.md` 新增 §11「自迭代与经验循环」（frontmatter/name/tools 不变）。

## 2026-12-20 · 吸收 awesome-gamedev-agent-skills v3.0.1（82 skills + Game Loop）（T-20261220-010）
- 改了什么：EXPERIENCE 新增 E-20261220-001（headless CI：pipefail+grep+非零断言）、E-20261220-002（性能：干活 vs 等待/一次一解释/保住观感）、E-20261220-003（gltf-transform 命名节点/实例化标志）；`SOURCES.md` 追加 v3.0.1 上游来源（commit `4a1a306d`，Apache-2.0，访问日期 2026-12-20）；`.claude/agents/game-engineer.md` §4 增加「技能路由」块（本项目 27 个 active skills 中本角色常用清单 + Godot 4.6 / three.js r180 版本门禁）。
- 依据：上游 v3.0.1 release（2026-12-14）与 commit `4a1a306d`（2026-12-20）；`docs/workflows/game-dev-skill-router.md` §15；`third_party/awesome-gamedev-agent-skills/SOURCE.md`；`docs/experience/2026-12-20-gamedev-skills-v3.md`。
- 未做/风险：新经验来自上游文本/evals（非本仓库 4.6/r180 实测），首次引用需按本任务验证；Godot 4.6 / three.js r180 与上游 4.8 / r187 基线差异见 router 文档。
- agent 同步：`.claude/agents/game-engineer.md` 增加技能路由块；frontmatter `name/description/tools`、文件名、角色边界不变（≤12 KB）。

## 2026-12-23 · 吸收 OhMyGame 的可借鉴点（playtest 协议 / 统一画布 / 渠道边界）（T-20261223-002）
- 改了什么：EXPERIENCE 新增 E-20261223-001（`window.__GAME_PLAYTEST__` 只读状态钩子、Godot `PLAYTEST_STATE` 行与 `playtest_report.json` schema）；`SOURCES.md` 追加 OhMyGame 来源（Apache-2.0，访问日期 2026-12-23）；`docs/workflows/playtest-protocol.md` + `docs/game-team/templates/` 模板落地。
- 依据：`docs/ohmygame-eval/README.md`（T-20261223-001）、`docs/workflows/game-team-loop.md` §8.3、`docs/experience/2026-12-23-ohmygame-adopt.md`。
- 未做/风险：未登录/未发布/未付费；OhMyGame 为 `0.0.0-beta.*`，只借协议与索引思想，不把 beta 工具并入链路；自动试玩不证明好玩/质变。
- agent 同步：无 `.claude/agents/*.md` 改动（frontmatter `name/description/tools`、文件名不变；仅知识库更新）。

## 2026-12-24 · web-papercraft-town v1.0.0（W1 折痕即路）S4 经验回流（T-20261224-017）
- 改了什么：EXPERIENCE 新增 E-20261224-001（three Raycaster 不看 visible → 退役旧物 `scene.remove`）、E-20261224-002（可折页 180° 镜像落点：原址半开/落点全含 + 折起落点优先于别页原址洞 + 纸缝）、E-20261224-003（`--use-angle=metal` 重负载 rAF 1.5 fps vs `--use-angle=gl` 46 fps → 性能采样只用 gl）；13 → 16 条。
- 依据：`web-papercraft-town/docs/team/v1.0.0/S4_engineer.md`、`docs/team/v1.0.0/s3a_accept.cjs`（45/45）、`tools/verify.cjs`（76/76）、`docs/perf.json`。
- 未做/风险：未改 `.claude/agents/game-engineer.md`（规则无需改动）；经验基于 three r180 / Chromium 1228 / Intel HD 6000 单机实测。
- agent 同步：无 agent 文件改动（frontmatter/name/tools、文件名不变）。

## 2026-12-24 · web-papercraft-town v1.0.0 修复轮 1（性能 P0-1）经验回流（T-20261224-020）
- 改了什么：EXPERIENCE 新增 E-20261224-004（three.js 阴影贴图按需更新：`autoUpdate=false` + 判据表 + 2 s 环境刷新，8.9 ms/帧）、E-20261224-005（`getState()` 不是廉价 getter → 每帧状态单次读取/`frameState()`，4.95→0 次/帧）、E-20261224-006（P95 是 vsync 二元门：每帧工作 ≤13 ms 留余量 + 周期尖峰 <5% 帧 + 同窗口 A/B）；16 → 19 条。
- 依据：`web-papercraft-town/docs/team/v1.0.0/S4_engineer.md`（修复轮 1）、`s4fix_perf_summary.json`、`docs/perf.json`（59.9 fps / P95 18.7 ms @ load 2.48）、`game-tech/SOLUTIONS/rendering/R18-threejs-shadow-ondemand-frame-state.md`。
- 未做/风险：未改 `.claude/agents/game-engineer.md`（规则无需改动）；经验基于 three r180 / Chromium / Intel HD 6000 单机实测；环境噪声（load 2.4–7.6）下数字须配 loadavg/blankRaf 一起读。
- agent 同步：无 agent 文件改动（frontmatter/name/tools、文件名不变）。
