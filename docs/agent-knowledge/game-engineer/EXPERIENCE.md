# game-engineer · 经验条目（EXPERIENCE）

> 模板见 [`../TEMPLATE.md`](../TEMPLATE.md)；状态 `active` / `superseded`；每任务新增 ≤3 条，必须有来源 + 证据。
> 当前：13 条（active 13 / superseded 0）· 最近更新 2026-12-23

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

## E-20261219-014 · 给既有玩法加"防御性新机制"：先守住旧 smoke/autoplay + 用 demo_god/无敌帧做原语义闸门

- 场景/问题：B2 背包挡弹接入 `_on_bullet_hit_player` 后，旧 smoke「哨兵弹丸命中玩家扣血」场景里初始凝胶正好在正面半区 → 子弹被挡下，旧断言失败；autoplay 全程 `demo_god`，若 god 也挡弹会在 staged 交火把 4 件初始物资打空，撤离入库断言失败。
- 做法：① 弹丸路径在 `player.demo_god or player.invuln > 0` 时提前 return（与旧 `take_damage` 早退语义一致，挡弹不触发 0.40s 无敌帧）；② demo API `demo_b2_fire_at_player` 不走该闸门（可控演示/测试）；③ 旧 smoke 场景只加一行 `demo_aim_at(player.pos + (-200,0))` 让来袭落空背侧半区，断言数量与语义不变；④ 新断言显式测「god 关 + 半区空 → 原伤害」「真实哨兵弹丸正面 → 挡下」「守夜人三连发逐发重扫」。
- 效果/证据：T-20261219-013：`EXTRACTION_SMOKE_OK checks=374 failures=0`（旧 286 全过 + 新 88）；`EXTRACTION_AUTOPLAY checks=24 failures=0`（旧 20 + 新 4）。
- 来源：T-20261219-013
- 适用范围/限制：有 demo/无敌开关的既有工程；改旧测试场景须在 S4/TECH 写明改了什么、为什么。
- 状态：active

## E-20261219-015 · Godot 4 截图抓瞬时态：process_frame 在 _process 前、frame_post_draw 在画完后；固定步长故事板用 --fixed-fps 30 + 帧号

- 场景/问题：B2 截图要抓「命中后 t≈0.05–0.1s 脉冲峰 / pack_flash 峰值 / 账本 0.4s 淡入的 0.1s 帧」。`await process_frame` 后多等帧会让 `pack_flash` 从 1.0 衰减到 <0.8，近白像素 19<20 差 1px 不过 V16。
- 做法：`await process_frame; await RenderingServer.frame_post_draw` 抓到的就是「刚被重绘的这一帧」；抓 `pack_flash` 峰值在命中后 `player.set_physics_process(false)` 冻结衰减；等 `pack.b2_hit_t` 进 0.06–0.11 再 `frame_post_draw`；10s 演示用 `--fixed-fps 30` + 帧号（f=45/120/124/180/210）触发事件，300 帧 = 10.0s → ffmpeg 抽 10fps 得 100 帧 GIF。
- 效果/证据：T-20261219-013：`B2_VISUAL_OK checks=36 failures=0`（V16 近白 21≥20；V17 MINT 通道差均值比 0.225∈[0.20,0.40]）；`screenshot_b2.gd` 12 张 + `capture_b2.gd` 300 帧。
- 来源：T-20261219-013
- 适用范围/限制：Godot 4.x SceneTree；截图工具里可接受冻结物理等摆拍手段（不改真实游玩行为）。
- 状态：active

## E-20261220-001 · Godot headless CI：exit 0 不等于通过——pipefail + grep SCRIPT ERROR + 断言 Results 行（v3.0）

- 场景/问题：Godot 日志出现 `SCRIPT ERROR` / `ERROR` / `Parse Error` 仍可能 exit 0；runner 也可能一条断言没跑就打印 `Results: 0 passed, 0 failed` 被当通过；`call(t)` 运行期出错返回默认值（`-> bool` 返回 `false`，未标类型返回 `null`）而非 `true`。
- 做法：按 `godot-gdscript-headless-testing` v3.0：`set -euo pipefail` + `godot --headless --path . --import 2>&1 | tee import.log` + `godot --headless --path . --script res://tests/test_runner.gd 2>&1 | tee test.log`；`grep -E '^[[:space:]]*(SCRIPT ERROR:|ERROR:|Parse Error:)' import.log test.log` 命中即 exit 1；再 `grep -Eq '^Results: [1-9][0-9]* passed, 0 failed' test.log` 要求 ≥1 条断言；测试循环用 `if call(t) != true`（`await call(t)` 用于异步）。对象泄漏警告不算失败但报告要注明。
- 效果/证据：T-20261220-010 读上游 v3.0.1 `skills/godot/godot-gdscript-headless-testing/SKILL.md`（Last verified 2026-12-16 on Godot 4.8-stable）；与既有「必须 grep `SHADER ERROR`，不能只看 exit 0」（`docs/workflows/game-dev-skill-router.md` §8.3）同向并更通用；本地 `.claude/skills/godot-gdscript-headless-testing/`。
- 来源：T-20261220-010；https://github.com/gamedev-skills/awesome-gamedev-agent-skills（commit `4a1a306d`，v3.0.1，访问日期 2026-12-20，Apache-2.0）；`docs/workflows/game-dev-skill-router.md`
- 适用范围/限制：Godot 4.x CI/本地 headless 验证（本仓库 4.6 实测过 runner 模式，`pipefail` 段尚未在 4.6 重跑）；现有 smoke 仍以末行 `*_SMOKE_OK ... failures=0` 为准。
- 状态：active

## E-20261220-002 · 性能排查：先分「干活 vs 等待」，一次只测一个解释；"保住观感"比亮部/轮廓/繁忙瞬间（v3.0）

- 场景/问题：卡顿归因常把 CPU/GPU 混谈；靠感觉砍粒子数，观感掉了但仍卡在 overdraw；改动小于 run 间波动被当提升。
- 做法：按 `performance-optimization` v3.0：① 录真实基线（4ms 与 15ms 都可能显示 60 FPS）；桌面诊断可 `--disable-vsync --max-fps 0` 对比，最后恢复玩家设置并在目标 cap 复测；② 分开「工作」与「等待」：看 CPU/GPU 时间线、同步、stall、frame cap 与呈现成本；③ 一次只测一个解释：如粒子数不变、缩覆盖面积 → GPU 降=查 blending/overdraw；再试更少粒子同等覆盖；④ 同路线同机 ≥3 runs，小于 spread 的改动=噪声；⑤ "keep the look"：按 play size 对比改前改后最亮 accent、玩家轮廓、繁忙瞬间，走样时用 `game-visuals` 找更便宜做法；⑥ 资产预算防回归（新 `assets/frame_stats.gd` 可做 Godot 稳态负载测量）。
- 效果/证据：T-20261220-010 读上游 v3.0.1 `skills/disciplines/performance-optimization/SKILL.md`、`references/profiling-and-budgets.md` 与新增 `assets/frame_stats.gd`；本仓库压测口径（固定步长/loadavg/P95）不变；本地 `.claude/skills/performance-optimization/`。
- 来源：T-20261220-010；https://github.com/gamedev-skills/awesome-gamedev-agent-skills（commit `4a1a306d`，v3.0.1，访问日期 2026-12-20，Apache-2.0）；`docs/workflows/game-dev-skill-router.md`
- 适用范围/限制：跨引擎方法；Godot 4.6 GL Compatibility 无 GPU timer，用真实 GPU 截图 + P95/1% low 组合；本仓库门槛（avg ≥30 / P95 ≤33.33ms）不改。
- 状态：active

## E-20261220-003 · three.js gltf-transform 防「命名节点消失」：--flatten false --join-named false --instance false（v3.0）

- 场景/问题：`gltf-transform optimize` 默认扁平化/合并命名节点，无动画时还把 ≥5 个同 mesh 节点换成一个未命名 GPU 实例化节点（`EXT_mesh_gpu_instancing`）；空 marker 节点（socket/spawn）也会被裁掉——代码按 `Wheel_FL` 或门节点查找/动画时找不到。
- 做法：用 `--flatten false --join-named false --instance false`；代码还要找空 marker 节点则加 `--join false --prune false`；meshopt 量化会把带子节点的命名节点的 mesh 挪到新的未命名子节点，要在子节点里找 mesh；输出需 `setMeshoptDecoder`。浏览器验证用 Playwright `page.evaluate` 暴露 `scene`/`mixer`（仅测试入口，不进生产）并对比运动截图；本地 r180 无 `DRACO_GLTF_CONFIG`（r185+），用显式 `setDecoderPath()`。
- 效果/证据：T-20261220-010 读上游 v3.0.1 `skills/web-engines/threejs-gltf-loading/SKILL.md`（Last verified 2026-11-30 against r187）；本地 active `.claude/skills/threejs-gltf-loading/` 顶部已加 r180 Project note；探针 `agent-probes/gamedev-skill-router/threejs-glb-orbit/` 仅验证普通 GLB。
- 来源：T-20261220-010；https://github.com/gamedev-skills/awesome-gamedev-agent-skills（commit `4a1a306d`，v3.0.1，访问日期 2026-12-20，Apache-2.0）；`docs/workflows/game-dev-skill-router.md`
- 适用范围/限制：使用 `@gltf-transform/cli` 压缩/裁剪 three.js 模型时；本机 r180 未实测 `--instance` 标志，执行前先 `--help` 核对，`npx` 需批准。
- 状态：active

## E-20261220-004 · 折起后仍可点：热点锚点取「随铰链变换的卡内点」+ 不可见 proxy 做窄条触摸带

- 场景/问题：逐件折叠（three.js HingeSet）后，地标整体绕地面铰链旋转 → `mesh.getWorldPosition()` 与固定世界点都可能落到折叠后实体之外（射线落 ground，hover 无 pointer/拾取失败）；窄条地标（390×844 拱桥投影 92×33 px < 44 px 触摸阈值）上下 ±20 px 轻点落空。
- 做法：① 每件地标选一个「卡片内部局部点」（风车前墙中心 `(0,wallH/2,0)`、小屋前墙中心 `(0,h/2,0)`），用 `content.localToWorld(v)` 投影 → 折/展后都在实体上；`getState()` 里先 `scene.updateMatrixWorld(true)` 一次再 `hotspotScreen(name, skipUpdate=true)` 逐个 project（fold_hint 每帧调 getState 也不贵）。② 触摸带：加 `visible=false` 的 Box proxy（覆盖 footprint，`userData.hotspot=name`）——three r180 `Raycaster` 不检查 visible、`projectObject`/shadow pass 跳过 → 0 draw call 仍可拾取；`handleTap(cx,cy,pointerType)` 对 touch 且射线落 ground 时再看最近可折叠热点屏距 ≤22 px。③ 验证用 `s3a_accept.cjs` 的 V2（hot[name] 射线首命中===name）、V5（折起态 hover pointer）、V18（±20 px 双 tap 翻转）。
- 效果/证据：T-20261220-011（web-papercraft-town v0.1）：V2 7/7 firstHotspot==name；折起态 7/7 pick==name（probe）；V18_bridge_touch_44_390 `up20→true / down20→false`；`verify.cjs` 74/74；drawCalls 230（proxy 不计）；`docs/team/v0.1.0/S4_engineer.md §3`。
- 来源：T-20261220-011
- 适用范围/限制：three.js 射线拾取（r180 已实测不看 visible，升级需回归）；Godot 可换成不可见 Area3D/碰撞体或屏幕距离回退。
- 状态：active

## E-20261220-005 · 低负载 perf 口径：Chromium 纯 about:blank 会被节流（~45–50 fps），要用「动画空白页」测 rAF 上限

- 场景/问题：GTL 要求「loadavg<4 且 about:blank rAF≥55」证明环境干净；但本机 headful Chromium 对无 damage 的 about:blank 只给 45–50 fps（4 次重复 47.7–50.1，p95 33.4 ms），而同窗口 2D canvas 每帧填色的空白页 = 60.0 fps / 18.5 ms（= vsync 上限）——直接拿 about:blank 会把干净环境判成受扰。
- 做法：`perf_run.cjs` 先测 about:blank 原值（照实记录 `aboutBlankFps`），再 `setContent('<canvas><script>每帧 fillRect 交替颜色 + rAF</script>')` 测 `blankRafFps`；低负载判据用 `loadavg(1m)<4 && blankRafFps>=55`；场景采样 fresh 进程 1280×720 3×160 帧（去前 8 帧，取 P95 中位样本）；同代码至少跑 2–3 次并全表记录（本机同代码 53.6–57.4 fps / P95 20.8–33.3 ms，另一次瞬时扰动 36.3/50.5）。
- 效果/证据：T-20261220-011（web-papercraft-town v0.1）：12:49Z 低负载窗口 loadavg 2.86、blankRaf 60.0 fps → 57.4 fps avg / P50 16.7 / P95 21.6 / P99 34.3 ms（`docs/perf.json`）；6 次样本表见 `docs/迭代记录.md §6.4`。
- 来源：T-20261220-011
- 适用范围/限制：Chromium headful 共享 GPU 环境；受扰窗口如实写 gate.notes，不编数；其他浏览器/设备需复测空白页 rAF 是否也被节流。
- 状态：active

## E-20261220-006 · 改既有确定性场景：派生初值别多抽 rng——用 Frustum 逐 mesh 对比 + 移除法归因 draw call ±1

- 场景/问题：为花瓣加累计相位时在对象字面量里多调 1 次 `rng()` → 后续 ripple 的初始 z 序列整体错位 1 格 → 1 片流纹进入视锥，draw calls 229→230 / tris 12,428→12,430；只看总数会误以为新增了对象。
- 做法：新派生值用已有变量（`u = ((ph % 1)+1)%1`）而不是再抽随机数，保持既有 rng 调用序列逐位一致；归因：① 怀疑对象 `visible=false` 时先 `scene.remove` 对比 `renderer.info.render.calls`；② 用 `THREE.Frustum().setFromProjectionMatrix(proj × camInv)` 逐 mesh 统计视锥内数量，与 HEAD 基线（`git archive HEAD | tar -x -C /tmp/base`）逐 key diff → 一眼定位是哪个几何（本次唯一差异 `PlaneGeometry(0.34,0.075)` 9→10）。
- 效果/证据：T-20261220-011：probe 输出 base 229/12428 vs cur 230/12430，diff 仅 `PlaneGeometry:0.34x0.075 9 -> 10`；移除 bridgeProxy 前后均 230（排除 proxy）；`docs/迭代记录.md §6.5-1`、`TECH §4`。
- 来源：T-20261220-011
- 适用范围/限制：three.js/任意确定性程序化场景；若故意改 rng 序列需在文档写明并重拍确定性截图/GIF。
- 状态：active

## E-20261223-001 · 给试玩报告挂稳定状态钩子：Web `window.__GAME_PLAYTEST__`（只读 getter）+ Godot `PLAYTEST_STATE` 行

- 场景/问题：自动试玩若只截图/按键，断言不到「状态真的变了」；各项目状态入口不统一（如 `window.__papercraft.getState()`、`main.demo_*`），runner 无法通用。
- 做法：Web 在 ready 后挂 `window.__GAME_PLAYTEST__ = () => ({ready:true, ...})`——纯 JSON、只读、<4KB、不进 release build；已有 `window.__papercraft` 用 harness adapter 包一层（`const s=P.getState(); return {ready:!!P.ready, folded:s.folded, bridgeOpen:s.bridgeOpen, ...}`），不重写 `verify.cjs`。Godot autoplay 在关键点 `print("PLAYTEST_STATE " + JSON.stringify({"label":label,"player":1,"state":{"mode":main.demo_get_mode(),"chests":rules.chests_searched,"inventory":inv.total_count(),"kills":main.kills}}))`，断言处打 `PLAYTEST_EXPECT {...}`，wrapper 汇总为 `playtest_report.json`（协议 §1.2/§1.3）。
- 效果/证据：契约见 `docs/workflows/playtest-protocol.md` §1.2；样例状态字段取自 `web-papercraft-town/src/main.js` `getState()`（folded/bridgeOpen/smokeOn/moodK/hero）与 `godot-extraction-raid/tools/autoplay_extraction.gd` 既有 `_check(...)`（mode/chests/inventory/kills/credits）。
- 来源：T-20261223-002；`docs/workflows/playtest-protocol.md`；https://github.com/WhiteTowerAI/ohmygame（访问日期 2026-12-23，Apache-2.0）
- 适用范围/限制：hook 只读（`expect` 不能经 hook 改状态）；测试钩子不进发布包；headless 可跑状态断言，截图/性能仍真实 GPU；Godot 端需 wrapper 才能得到同 schema 报告。
- 状态：active
