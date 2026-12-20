# game-engineer · 经验条目（EXPERIENCE）

> 模板见 [`../TEMPLATE.md`](../TEMPLATE.md)；状态 `active` / `superseded`；每任务新增 ≤3 条，必须有来源 + 证据。
> 当前：4 条（active 4 / superseded 0）· 最近更新 2026-12-19

## E-20261128-001 · 压测口径：固定逻辑步长 + 重场景最后跑 + fresh 进程 + loadavg

- 场景/问题：共享主机/热漂移下同场景 FPS 可差 15–50%；平均 FPS 掩盖 P95 跌破 30；同进程连续跑被“后半段更热”污染。
- 做法：`game.set_process(false)` + 每渲染帧 `advance(1/60)` 固定逻辑步长；保持计数在报告披露；先 baseline/中规模再跑重场景；720/1080 分 fresh 进程 + 冷却；每次记录 `loadavg`；指标成组报 P50/P95/P99/dc/对象/三角面/墙钟；`ui_hud` vs `ui_off` 对照隔离 HUD 成本。
- 效果/证据：Legionfall 720p 基线 36.5–45.7 FPS、100 单位 10.7、500 单位 2.0；UI 5.2 vs HUD off 13.8；同进程连续跑 1080 基线从 ~39 掉到 22.4；`godot-legion-td/docs/stress_T-20261127-023.md`。
- 来源：T-20261127-023 / `docs/experience/2026-11-28-legionfall-stress-test.md`；`docs/workflows/game-replication-playbook.md` §5
- 适用范围/限制：GL Compatibility 无 GPU timer；热漂移/共享负载下跨 run 比值不算干净结论。
- 状态：active

## E-20261128-002 · 对象池：当前活跃列表 ≠ 全量池，reset 不清空容器

- 场景/问题：VFX 池在进入标题后冻结（`after_title_enter_vfx_active=0`，2s 后仍 `t=0.0/visible=true`）。
- 做法：把“全量池”和“当前活跃列表”分开；reset 只重置 item 状态、不清空容器；`_play_vfx()` 负责回填活跃列表；每个对象池加 `t` 递增 + ttl 到期断言；运行期 bug 用独立小探针复现。
- 效果/证据：`godot --path godot-cultivation-autobattler -s tools/qa_probe_vfx.gd` → 标题阶段活跃 52、进入后 0；根因 `_clear_battle_view()` 清空 `vfx_active`；T-20261128-004 QA 判 REJECT（P1）。
- 来源：T-20261128-004 / `docs/experience/2026-11-28-cultivation-qa.md`
- 适用范围/限制：所有对象池/粒子/飘字系统；修复后必须回归。
- 状态：active

## E-20261219-001 · GDScript 4.6 / GL 版本坑与自测命令顺序

- 场景/问题：`:=` 对未类型化 `Array/Dictionary`/Node 属性推断会 Parse Error；GL SubViewport `hint_depth_texture` 可能恒 0；Forward+ `CompositorEffect` 在 GL 不可用；`Trail3D` 4.8+ 才有。
- 做法：先 `godot --path <proj> --headless --editor --quit` 注册 `class_name` 再 headless/smoke；显式标注 `Array[T]`/类型；无直射光用自算光照/投影条带/顶点 AO fallback（R17）；`sun/spec` uniform 传能量/夜因子不传 bool；夜景截图等 90 帧 @60；新增中文文案重跑字体子集。
- 效果/证据：`docs/workflows/game-replication-playbook.md` §0.1/§2.4；`game-tech/INDEX.md` §3 版本提醒；R17 189 smoke / 108.4 FPS / P95 13.70ms / 10/10 层可测。
- 来源：T-20261205-001 / `game-tech/INDEX.md` §3；`docs/workflows/game-replication-playbook.md` §0.1、§2.4
- 适用范围/限制：Godot 4.6 GL Compatibility 默认；其他引擎/版本需在 TECH 写例外并重测。
- 状态：active

## E-20261219-002 · `git add --ignore-errors` 遇不存在 pathspec 返回 128 且不暂存任何文件

- 场景/问题：任务 `commit_paths` 写了尚未创建的目录（如 `assets/`），`git_publisher` 调 `git add --ignore-errors` → rc=128，一个文件都不暂存 → `git.json: no_changes`（被当作已发布，实为假发布）。
- 做法：`commit_paths` 只写当前已存在路径 + 必然生成的目录；生成任务 JSON 时过滤不存在的 pathspec；完成前用 `git status` 核对产物是否真的入库。
- 效果/证据：T-20261219-004 实测；`tools/game_team_loop.py` tick 过滤 `commit_paths`（设计差异 D4），隔离演练覆盖。
- 来源：T-20261219-004 / `docs/experience/2026-12-19-game-team-loop-impl.md` 第 1 条；`docs/game-team/README.md` 差异 4
- 适用范围/限制：本机 git CLI 行为；其他发布器需自查。
- 状态：active
