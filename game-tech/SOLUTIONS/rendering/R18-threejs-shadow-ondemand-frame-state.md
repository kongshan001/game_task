# GT-R18 · three.js 渲染循环降载三件套：阴影贴图按需更新 + 每帧状态单次读取 + 去冗余清屏

- 领域：rendering / 渲染循环 / 性能
- 引擎/版本：three.js **r180**（WebGL2，本地 vendor，MIT）· Chromium headful `--use-angle=gl` · Intel HD Graphics 6000 · 1280×720 DPR1
- 来源任务：T-20261224-020（S4 修复轮 1，修 S5 `T-20261224-019` 的 P0-1；首轮 `T-20261224-017`）
- 状态：**已验证**（verify 76/76；P95 34.1 → **18.7 ms**；avg 46.9 → **59.9**；同窗口 A/B v0.1 47.0/34.0 vs 60.0/18.5；0 console error/warning）
- 适用：three.js 单页小游戏（场景大部分静止、只有少数动态投影体）、`shadowMap.autoUpdate` 默认 true、视觉/表现层每帧多次调用「全量 getState()」的项目；Intel HD 6000 级别 720p 30fps+。
- 不适用：所有投影体每帧都在动（阴影本来就要逐帧）；多端帧同步要求逐帧确定性；无 `shadowMap` 的自定义管线。

## 1. 问题

P95 卡在 2×vsync 边界（33.3–34.1 ms > 33.33 门禁），avg 46.9 已过（≥30）且 dc/tris 远低预算（146 / 5,610）。p50 16.9 ms 说明「多数帧刚好压线」——任何 ~1 ms 级浪费都会让 >5% 帧掉到 2×vsync。实测剖析（同一页 `performance.now()` 直接量）：

| 浪费项 | 实测 | 原因 |
| --- | ---: | --- |
| 每帧多次 `getState()` | **≈ 3.9 ms/帧**（4.95 次 × 0.72 ms） | 每次含 `scene.updateMatrixWorld(true)` 0.18 ms + 6 个 `hotspotScreen`（`getWorldPosition().clone().project().clone()` + `getBoundingClientRect()`）+ 大量对象/字符串；视觉层 `puzzle_visual.frame()` 3–5 次、`fold_hint.tick()` 2 次 |
| 每帧重渲染 2048² PCFSoft 阴影贴图 | **≈ 8.9 ms/帧** | `shadowMap.autoUpdate` 默认 true；场景里只有 hero / 折页 / 门 / 铰链 / 风车在动，静止待机帧的阴影图逐像素相同（`noShadow` 11.55 ms vs base 20.47 ms；`shadowFrozen` 10.84 ms） |
| `post.render()` 里的 `r.clear()` + 随后的 `r.render()` | 一次多余全屏清屏 | `WebGLRenderer.autoClear=true` 时 `render()` 内部已 clear 当前 RT（1280×720 HalfFloat MSAA×2） |

## 2. 方案 / 公式 / 参数

### 2.1 阴影贴图按需更新（最大头，≈ 8.9 ms/帧）

```js
renderer.shadowMap.autoUpdate = false;
renderer.shadowMap.needsUpdate = true;       // 首帧/显式失效时置 true；three 渲染后自动置回 false
```

每帧在逻辑更新末尾（`updateScene(dt)`）跑 `updateShadow(dt)`，**只有「需要」时才置 `needsUpdate=true`**：

| 需要重渲染（逐帧，与原行为一致） | 判据 |
| --- | --- |
| 强制窗口 | `shadow.forceT > 0`（`invalidateShadow(sec)`：restart/reset 0.4 s、solved 0.6 s 覆盖门板 0.24 s 开合） |
| 阿折在动 | `hero.S.moving > 0.02` / `hopY > 0` / `hopV !== 0` / `hero.S.x,z` 与上次阴影渲染时不同（覆盖 `hero.teleport()`） |
| 折页弹簧动画 | `|p − target| > 1e-3` 或 `|spring.v| > 1e-4`（任一面板） |
| 完成态切换 | `puzzle.S.solved` 翻转（门板开合动画） |
| 铰链折/展 | 任一 hinge `timer < 0` / `|spring.v| > 1e-4` / `|spring.x − target| > 1e-3` |
| 静止帧环境刷新 | `shadow.idleT ≥ SHADOW_IDLE_REFRESH`（**2.0 s**；风车叶 / 小旗 / 微摆） |

- 参数：`SHADOW_IDLE_REFRESH = 2.0 s`；`invalidateShadow` 默认 0.05 s；reset 0.4 s、solved 0.6 s。
- 观测：`api.shadowStats() → {updates, autoUpdate, idleRefresh, forceT, idleT}`（`renderNow()` 中 `needsUpdate` 为 true 时 `updates++`）。
- 实测：静止 1 s（10× `step(0.1,30)`）只有 forceT 尾部 4 次；渲染循环静止帧 0 次；`step + rAF` 下待机 ~0 次/帧。
- **阴影参数一律不变**（2048² PCFSoft / 正交 ±17 / near 1 far 110 / bias −0.0006 / normalBias 0.035）→ 视觉输出不变。

### 2.2 每帧状态单次读取（≈ 3.9 → ~0.1 ms/帧）

- 问题根源：视觉层把 `getState()` 当廉价 getter；但它每次要 `scene.updateMatrixWorld(true)` + 6 个热点屏幕投影 + `toFixed` 大对象。
- 修法：
  1. `main.js` 增**只读轻量** `frameState()`：`{ simTime, cam: { view }, puzzle: puzzleSnapshot() }`（仍含 `hover`/`panels`/`solved`/`folds`/`door`/`geom`）——跳过 6 热点与整场矩阵更新。`getState()` 公开契约/字段完全不变（验收/QA 仍读 `getState()`）。
  2. `puzzle_visual.frame()` 每帧只读 **1 次**：`st = typeof P.frameState === 'function' ? P.frameState() : P.getState()`；把同一份 `st/pz` 传给 `sample(st, pz)`、`drawCueAll(simT, pz)`、`panelsFolded` 判据（原 `currentPuzzle()` 内再调 `getState()`）。
  3. `fold_hint.js` 在 `sample()` 看到 `st.puzzle` 后置 `S.puzzle = true` → `tick()` 直接 `return`（清一次 #foldCue）→ 谜题模式 **0 次 getState/帧**；v0.1 非谜题行为不变。
- 实测：`getState()` 调用 4.95 → **0 次/帧**（经 `frameState()` ≈ 0.1 ms/帧，0.79 → ≈0.1 ms）。

### 2.3 去冗余清屏

`post.render()` 里 `r.setRenderTarget(rt); r.clear(); r.render(scene, camera)` → 删掉 `r.clear()`（`WebGLRenderer.autoClear=true` 时 `render()` 内部已经 clear(当前 RT)）。同 clearColor/同顺序 → 像素不变（确定性截帧对照：改动前后 mean |Δ| 1.27/255 ≈ 重复截帧噪声 1.19/255）。

### 2.4 Godot 映射【推断】

- 阴影：`DirectionalLight3D.shadow_enabled` + `RenderingServer` 的阴影图更新开关（或用 `shadow_max_distance` / `directional_shadow_mode` 不变，手动控制 `Light3D` 的 `light_cull_mask`/`shadow` 重建时机）；或 `Viewport.update_mode = UPDATE_WHEN_VISIBLE` 的等价「静止跳刷新」。
- 状态：`sim` 纯逻辑 `RefCounted` 每帧只产一份快照 `Dictionary`，视图层读同一份，不要每帧在多个节点各自查询全量状态。

## 3. 参考实现

| 文件（相对路径） | 作用 |
| --- | --- |
| [`web-papercraft-town/src/main.js`](../../../web-papercraft-town/src/main.js) | `shadowMap.autoUpdate=false` + `invalidateShadow` / `updateShadow(dt)` / `frameState()` / `shadowStats()` / `renderNow()` 计数 |
| [`web-papercraft-town/src/puzzle_visual.js`](../../../web-papercraft-town/src/puzzle_visual.js) | `frame()` 每帧单次 `frameState()`；`sample(st,pz)` / `drawCueAll(simT,pz)` |
| [`web-papercraft-town/src/fold_hint.js`](../../../web-papercraft-town/src/fold_hint.js) | `S.puzzle` 一次性让位（谜题模式 0 次采样） |
| [`web-papercraft-town/src/post.js`](../../../web-papercraft-town/src/post.js) | 去冗余 `r.clear()` |
| [`web-papercraft-town/tools/verify.cjs`](../../../web-papercraft-town/tools/verify.cjs) | 76 项（含 perf 5）；`cueCount` 改离屏 `willReadFrequently` canvas（消 console warning） |
| [`web-papercraft-town/docs/team/v1.0.0/s4fix_perf_summary.json`](../../../web-papercraft-town/docs/team/v1.0.0/s4fix_perf_summary.json) | 所有采样与 A/B 原始 JSON+判定 |
| [`web-papercraft-town/docs/TECH.md`](../../../web-papercraft-town/docs/TECH.md) | §2.3 修复轮 1、§4 性能表 |

## 4. 性能 / 证据

口径：`tools/perf_run.cjs` / `qa_perf.cjs`：fresh 进程 · headful Chromium `--use-angle=gl` · 1280×720 DPR1 · `restartPuzzle(); step(0.2,30)` → 3×160 帧（去前 8 帧，P95 中位样本）；低负载窗口 = `loadavg[0]<4 && 动画空白页 rAF ≥55`。

| 场景 | 分辨率/规模 | avg FPS | P95 ms | dc | 其他 | 来源 |
| --- | --- | ---: | ---: | ---: | --- | --- |
| 修复前（S5 独立复测） | 1280×720，146 dc / 5,610 tris | 46.9 | **34.1** | 146 | load 3.68/3.71 · blankRaf 60.0 | `S5_qa.json` / `qa_perf_v1_run1/2.json` |
| 修复后（官方 `docs/perf.json`） | 同上 | **59.9** | **18.7** | 146 | load 2.48 · blankRaf 60.0 · P50 16.7 / P99 19.3 | `docs/perf.json` |
| 同窗口 A/B · v0.1.0 快照（64debe9） | overview，230 dc / 12,430 tris | 47.0 | 34.0 | 230 | load 4.76 | `s4fix_perf_v01_run1.json` |
| 同窗口 A/B · v1.0.0 修复后 | puzzle 默认机位 | **60.0** | **18.5** | 146 | load 4.81 | `s4fix_perf_v1_run4.json` |
| 受扰窗口（load 4.05） | puzzle | 52.1 | 33.8 | 146 | 机器噪声；同窗口 v0.1 34.0 | `/tmp`（未入库） |

- **Δ**：vs 修复前 **avg +27.7% / P95 −45.2%**；vs 同窗口 v0.1 **avg +27.7% / P95 −45.6%**；dc / tris 不变（146 / 5,610）。
- 验收：`node tools/verify.cjs` → `VERIFY_OK · 76/76`（0 console error / 0 pageerror / 0 console warning）；`qa_probe.cjs` → `QA_PROBE_OK 58/58`；`s3a_accept.cjs` → `S3A_V1_ACCEPT_OK 45/45`（视觉未变）。
- 视觉：确定性截帧（同状态 `restartPuzzle(); step(0.2,30)`）post.js 改动前后 mean|Δ| 1.27/255 ≈ 重复截帧噪声 1.19/255 → 无可见差异；S3a 45 项全过。

## 5. 坑 / 限制（最重要）

1. **S.manual 冻结逻辑后 updateScene 不再跑**：`P.step(sec)` 把 `S.manual=true`，之后 rAF 只 `renderNow()`（`if (!S.manual) updateScene(dt)`）→ 性能采样窗口里 `updateShadow` 不会被调用（静止帧阴影恰好在 step 的 renderNow 里已渲染）。→ 排查「谁在拖着帧」时别把 updateShadow 当嫌疑人；要测真实逻辑帧需 `P.resume()`。
2. **别把「静止帧跳过渲染」当优化**：本方案只跳过**阴影贴图**重渲染，主画面/后处理每帧照常渲染（避免变成 benchmark 作弊）；且阴影的「需要」判据覆盖所有会动且投影的对象。
3. **新增动态投影体必须补判据**：以后加会动且 `castShadow` 的物体（非 hero / 折页 / 门 / 铰链），要在 `updateShadow()` 的「需要」里加条件，否则阴影停最后一帧（`api.shadowStats().updates` 可核对）。
4. **`--use-angle=metal` 不能做性能采样**：本机共享 GPU 重负载下 rAF 1.2–2.0 fps（截图用 metal 可以）；性能只用 `--use-angle=gl`。
5. **环境噪声大**：同代码同机器 loadavg 2.4→7.6 间抖动，1m loadavg<4 也不保证同速（52–60 fps 都出现过）→ 必须记 loadavg + blankRaf，并用**同窗口 A/B 基线快照**判断「相对上一版」；P95 贴 vsync 边界时只有「> 全部工作 < 16.67 ms」才有余量（本方案把工作从 ~17 ms 降到 ~12–13 ms）。
6. **`getState()` 不是廉价 getter**：每次 `scene.updateMatrixWorld(true)` + N 个 hotspot 投影；把「每帧读状态」收敛到 1 次/帧（或专设 frameState），并避免在循环里重复调用（`drawCueAll → panelsFolded → currentPuzzle → getState` 这种隐式放大）。
7. **`shadowMap.needsUpdate` 是消费型标志**：`renderer.render()` 之后会被 three 置回 false；计数/断言要在 `renderNow()` 里 `if (needsUpdate) n++`，别在 render 之后看。
8. **`r.clear()` 之后紧跟 `r.render()` = 清两次**：three 的 `autoClear` 默认 true；除非 `renderer.autoClear=false`，否则删掉显式 clear（确认没有自定义清屏颜色/只清深度等特殊需求）。
9. **面板测试的取样**：`verify.cjs` 的 `cueCount()` 若直接对 `#foldCue`（GPU 加速 2D 画布）反复 `getImageData` 会触发 Chromium `willReadFrequently` console warning → 用离屏 canvas `drawImage` 后读取（`getContext('2d', {willReadFrequently:true})`），别改游戏代码。
10. **回归**：`getState()` 契约、`canStand/groundY`、`FoldPanel` 弹簧、DOM、toast 不动 → verify 76/76 + QA probe 58/58 + s3a 45/45 全过，证明只是「读法/渲染时机」变了。

## 6. 复用 checklist

- [ ] 开工前已读本条目，task JSON 写 `tech_refs`（`GT-R18`）。
- [ ] 先量再改：`performance.now()` 量 `getState` 次数/耗时、`noShadow` vs `base`、`shadowFrozen`（或 `autoUpdate=false`）。
- [ ] 只对**静止帧**跳过阴影；给所有动态投影源写「需要」判据并覆盖 teleport/重置/动画。
- [ ] 每帧状态读取收敛为 1 次；`getState()` 公开契约不动（新增只读 `frameState()`）。
- [ ] 采低负载窗口（loadavg<4 且 blankRaf≥55）+ 同窗口 A/B 基线（`git archive` 旧提交）。
- [ ] 视觉不变：跑 S3a 验收 + 确定性截帧对照（mean|Δ| ≈ 重复截帧噪声）。
- [ ] 完成后回写新参数/新坑，更新 `game-tech/INDEX.md`。

## 7. 许可 / 来源

- 代码：`web-papercraft-town` 原创（本项目自写）；three.js r180 MIT（本地 vendor）。
- 参考：three.js `WebGLShadowMap`（`autoUpdate/needsUpdate` 语义，MIT，r180 源码）；无外部竞品素材/代码。
- 参考帧/临时快照（`/tmp/papercraft_v010` 等）只在 `/tmp`，不入库。
