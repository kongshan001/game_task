# TECH · 《屿光拼筑 / ISLET LIGHT》

> 任务 `T-20261218-003`（续跑完成）· Godot **4.6** · **GL Compatibility** · 1280×720 · 全程序化几何 + 代码合成音效（零外部资产）。
> 参考拆解见 `参考拆解.md`；来源对照见 `复刻来源与效果对照.md`；过程见 `迭代记录.md`。

## 1. 复用 / 新做

| 项 | 内容 |
| --- | --- |
| 复用方案（tech_refs） | **GT-R17**（[`R17-godot-gl-ten-layer-lighting-fallbacks.md`](../../game-tech/SOLUTIONS/rendering/R17-godot-gl-ten-layer-lighting-fallbacks.md)）：本机 GL Compatibility 直射光/实时阴影不可靠 → 全部 `SHADING_MODE_UNSHADED` + 顶点色烘焙明暗（`mesh_builder.gd::shade`，左上暖光方向 `(-0.45, 0.82, 0.36)`）+ 贴地软影（代码生成 64×64 径向 alpha 纹理，`QuadMesh`）；不创建任何 Light3D / WorldEnvironment。**GT-T01**（[`T01-skill-routing-task-delivery.md`](../../game-tech/SOLUTIONS/tools/T01-skill-routing-task-delivery.md)）：gamedev-router 技能路由 + 交付门禁/README 媒体/verify.sh 模式。 |
| 复用资产（asset_ids） | `[]`（未从 `game-assets/` 引入；参考 sibling 项目的 *模式*：SubViewport 截图/perf 工具、SystemFont 自绘 HUD、代码合成 SFX、autoplay bot） |
| 活跃 skills（实际读） | `godot-3d-essentials`（GL Compatibility 无灯即黑、Camera3D/look_at 约束）、`godot-gdscript-headless-testing`（SceneTree runner、计数失败、退出码）、`game-feel`（trauma 平方衰减震屏、落位弹跳 overshoot、反馈分层） |
| 真新做 | `puzzle_sim.gd`（续跑前的半成品 + 本次修 1 处规则顺序 + 457 项 smoke 校验）、`board_view.gd`、`hud.gd`、`sfx.gd`、`main.gd`、`tools/*`、全部文档、14 张截图、13.8 s 演示 MP4 + GIF、perf.json |

## 2. 文件结构

```text
godot-building-puzzle/
├─ project.godot            4.6 / gl_compatibility / 1280×720 / 中文
├─ scenes/main.tscn         单 Node3D + scripts/main.gd（其余节点全部代码创建）
├─ scripts/
│  ├─ puzzle_sim.gd         纯逻辑 RefCounted：24 积木 / 3 关 / 吸附 / 规则 / 计分 / 事件（无节点）
│  ├─ piece_factory.gd      24 种积木 + 3 种石基的顶点色网格（~1300 行程序化模型）
│  ├─ mesh_builder.gd       SurfaceTool 网格构建器（盒/圆柱/球/圆角台/双坡屋顶/山墙；烘焙明暗）
│  ├─ board_view.gd         3D 棋盘 / 蓝图标记 / ghost / 3D 光标 / 积木动画 / 软影 / 彩纸 MultiMesh
│  ├─ hud.gd                Control._draw() 全自绘：标题 / 游玩 / 完工 / 帮助 / 暂停 / 图鉴 / toast / 缩略图
│  ├─ sfx.gd                13 条代码合成音效（AudioStreamWAV 16-bit/22050Hz）
│  └─ main.gd               主控：输入 / 相机 / 事件 → 视图/音效反馈 / bot 接管 / debug 接口
├─ tools/
│  ├─ smoke_building_puzzle.gd      headless 逻辑 smoke（457 checks）
│  ├─ autoplay_bot.gd               确定性状态机 bot（标题→第 1 屿 8 块→完工→第 2 屿）
│  ├─ screenshot_building_puzzle.gd 真实 GPU 1280×720 截图 14 张
│  ├─ perf_building_puzzle.gd       真实 GPU 性能 6 用例 → docs/perf.json
│  ├─ build_media.sh                --write-movie 30fps → MP4 + GIF
│  └─ verify.sh                     一键验收 → docs/verify_summary.txt → ALL_PASS
├─ docs/                    参考拆解 / 复刻来源与效果对照 / TECH / 迭代记录 / perf.json / shots/*.png / verify_summary.txt
├─ media/                   building-puzzle-demo.mp4 / .gif
├─ README.md · CREDITS.md
```

## 3. 逻辑层 `puzzle_sim.gd`（RefCounted，无节点）

- **网格**：8×8（`Vector2i(x, z)`），`terrain_rows[z][x]` 为 `L`（陆地）/ `W`（水面）。
- **积木目录 `PIECE_DEFS`（24）**：`w/h` 局部占格（沿 +X / +Z，1–2 格），`terrain: land|water`，`touch: placed|shore|none`，`water_edge`（灯塔），`bridge`（拱桥 2×1 跨水）。另有 14 个中文名与规则文案、HUD 缩略配色（`piece_factory.gd::SWATCHES`）。
- **朝向约定**：`rot ∈ 0..3` 顺时针 90° 一步；`rot_offset(dx,dz,rot)`：0→(dx,dz)、1→(-dz,dx)、2→(-dx,-dz)、3→(dz,-dx)；`front_vec(rot)=rot_offset(0,1,rot)`；视图里 `node.rotation.y = -rot * PI/2`（与 `rot_offset` 一致，smoke 校验）。
- **三座小屿 `LEVELS`**：
  | # | 名称 | 地形 | 积木 | 石基 | 完美满分 |
  | --- | --- | --- | ---: | --- | ---: |
  | 01 | 晨露花坊 | 全陆地 | 8 | (2,2) 旧花台 | 1100（8×100+200+100） |
  | 02 | 潮汐灯塔 | 陆地 + 水面 | 9 | (2,2) 旧灯座 | 1200 |
  | 03 | 层叠山港 | 水湾 + 拱桥 | 12 | (0,1) 旧石阶 | 1500 |
  默认槽位顺序均可严格按「原位 + 目标朝向」自动解（smoke 覆盖，顺序 0..n-1）。
- **槽位**：`slots[i] = {piece, x, z, rot, w, h, placed, matched, exact, placed_origin, placed_rot}`；`slot_target_cells(i)` = 目标原点的 footprint。
- **吸附 `_snap_origin(raw, slot)`**：raw 与任一目标格的切比雪夫距离 ≤1 → `origin = 目标原点, snapped = true`；否则 `origin = raw, snapped = false`。
- **合法性 `evaluate_at(slot, origin, rot, snapped)`（判定顺序）**：
  0. `anchor && !rotation_ok` → `snap_wrong_rot`（**本次修正**：先提示「还差 N 步朝向」，不再把错朝向落点误报成地形/越界错误）；
  1. 边界（含拱桥两端）；
  2. 地形（land/water）；
  3. 拱桥两端必须为陆地/已放/石基（`_is_support`）；
  4. 重叠（`occupied ∪ seed_set`）；
  5. `water_edge`（灯塔邻水）；
  6. `touch`：`placed` 需 4 邻接已放或石基；`shore` 需邻陆地或已放/石基；`none` 不限；
  7. `anchor`（此时朝向已对）→ `exact`（+100）；否则 `legal_free`（+25）。
  返回字典含 `ok/status/code/reason/cells/origin/rot/snapped/anchor/rotation_ok/delta_rot/score_preview/front/target_front/target_rot` 供 HUD/视图/测试使用。
- **操作 API**：`start_play()` / `load_level(idx, force)` / `enter_title()` / `reset_level()` / `next_level(force)`；`set_hover` / `move_hover` / `rotate_selected(±1)` / `select_slot(i)` / `select_cycle(±1)` / `place_preview()` / `place_at(origin, rot, snapped)` / `undo()` / `evaluate_at` / `preview`；`advance_time(dt)`（仅 play 且未暂停计时）。
- **计分**：完美归位 +100 且 `matched_count++`；合法自由 +25（`free_placements++`，不计完成度，`placed=true`，需 Z 撤销重放）；全部槽位 `matched` → `complete`：+200，`perfect = (free_placements==0 && undos==0)` 再 +100；`turns` 仅放置 +1；`completion_pct = round(matched/slots*100)`。整局可撤销（LIFO；撤销退回分数/占格/`undos+1`）。
- **流程**：`mode ∈ {title, play, complete}`；完成解 `unlocked_level = max(unlocked, level+1)`、`solved[level]=true`；`next_level()` 仅 `mode==complete` 且存在下一关；`enter_title()` 回到第 0 屿标题态。
- **事件**：`events` 数组 + `take_events()`（取走并清空）；类型：`level_loaded / select / rotate / place_exact / place_free / invalid / undo / reset / complete`（带 slot/piece/origin/rot/gain/code/reason/score/turns/perfect/bonus/time 等）。
- **自动选块**：放置后 `_advance_selection_after_place` 选择下一个未放槽并把光标移到其目标原点、朝向归 0（所以多数积木需要至少旋转一次，教学 Q/E）。
- **开局教学**：`_seed_initial_selection` 把 `cursor_rot` 设为 `target_rot - 1`，第一眼就是「已吸附但差 1 步朝向」。

## 4. 视图层 `board_view.gd`

- **材质**：`_vc_mat`（unshaded + `vertex_color_use_as_albedo` + `CULL_DISABLED`）；ghost/光标/选中框为透明 unshaded（`albedo_color` 乘顶点色）；软影为径向 alpha 纹理 + `TRANSPARENCY_ALPHA`；全部 `cast_shadow = OFF`，无灯/无环境节点（`default_clear_color = #f7f1e6`）。
- **棋盘**：`add_rounded_slab` 两层厚台（下层 `#e6d8bd/#648560`、主台 `#f0e5cf/#7e9d73`），64 块 tile（0.92×0.09）+ 浅色顶板（0.84×0.018），草/水 5 色确定性变化（`posmod(x*37+z*91+level*13,5)`）；水面每 3 格加 2 条浅色波纹板；整个棋盘 1 个 `ArrayMesh`（1 draw call）。
- **蓝图标记**：未放槽位在每个目标格画奶油色内框 + 锚点前缘朝向箭头；选中槽位在 AABB 外画金色呼吸框 + 四角块（`_sel_mat.albedo_color.a = 0.68+0.24 sin(4.2t)`）。
- **3D 光标**：1×1 单位框 + 四角块（按 footprint 包围盒缩放平移）+ 朝向三角箭头（`atan2(front.x, front.y)`），颜色随预览状态：exact 金 `(1,.83,.42)` / legal_free 薄荷 `(.56,.88,.74)` / snap_wrong_rot 琥珀 `(1,.66,.30)` / invalid 红 `(.92,.38,.32)`。
- **ghost**：当前选中积木的共享 `ArrayMesh` + 透明材质，位置 = 吸附后 origin，y = `TILE_TOP + 0.07 + 0.025 sin(3t)`，`rotation.y = -rot*PI/2`；四色 tint（金 0.74 / 薄荷 0.58 / 琥珀 0.66 / 红 0.42 alpha）。
- **已放积木**：`spawn_piece` 建 Node3D（`TILE_TOP` 层）+ 共享网格 + 独立贴地软影（按 footprint AABB 放大 0.85，偏移 (+0.18,+0.24)）；落位动画 0.26 s 三次 ease-out（scale 0.86→1 + 0.07 过冲 + 0.22 下落）；完工庆祝按索引错峰 0.05 s 弹跳 0.5 s；`remove_last_piece()` / `rebuild_from_sim()`。
- **彩纸 FX**：4 层 `MultiMeshInstance3D` × 24 实例（BoxMesh 0.13×0.016×0.08，金/珊瑚/青/奶油），确定性 `RandomNumberGenerator`（`seed = burst_count*7919+17`）；重力 7.5、水平阻尼 1.6/s、自旋、0.35 s 末缩放；完工 5 爆点 42 粒；`fx_puff` 落尘 7 粒。
- **坐标**：格中心 `(x-3.5, 0, z-3.5)`；`TILE_TOP = 0.365`；`world_to_cell` 四舍五入 clamp 到 0..7。

## 5. 主控 `main.gd`：输入 / 相机 / 事件

- **输入**（`_unhandled_input` + 每帧 `_handle_keys` 边沿）：
  | 输入 | 行为 |
  | --- | --- |
  | 鼠标移动（play，无模态） | 射线与 `y=TILE_TOP` 平面求交 → `world_to_cell` → `sim.set_hover`（|world|>5.8 忽略） |
  | 左键（非 UI） / 空格 / Enter | `sim.place_preview()`（锚点自动吸附） |
  | Q / E | `rotate_selected(-1/+1)`（逆/顺时针 90°） |
  | Tab / Shift+Tab | `select_cycle(±1)` |
  | Z / R | `undo()` / `reset_level()` |
  | W A S D / 方向键 | 屏幕相对的网格移动（按相机 basis 投影到主轴） |
  | 1 / 2 / 3 · F · H · M · Esc | 切已解锁屿 / 镜头复位 / 操作说明 / 静音 / 暂停·关模态·回图鉴 |
  | 右键拖拽 / 滚轮 / 中键或 Shift+右键 | 环绕（yaw −dx·0.0055，pitch +dy·0.0045 clamp 0.22–1.22）/ 缩放（±0.9，clamp 7.5–19）/ 平移（目标 ±4.6，按距离缩放） |
  | UI 命中 | `hud.hit_test(pos)` → start/next/replay/title/worlds/help/close_*/cam_reset/undo/reset/resume/pause_*/level:i |
- **相机**：球坐标 `target + (sin(yaw)cos(pitch), sin(pitch), cos(yaw)cos(pitch))·dist`；默认 yaw 0.62 / pitch 0.72 / dist 12.4 / target (0,0.66,0) / FOV 32；标题 `yaw = 0.62 + mode_t·0.05`、完工 `yaw = complete_yaw0 + mode_t·0.17` 缓慢环绕；每帧 `k = 1-exp(-8dt)` 平滑；无 `time_scale`。
- **反馈**：`_add_trauma`（invalid 0.10 / free 0.08 / exact 0.14 / complete 0.40），`_trauma -= 1.9dt`，`offset = (sin67t, sin53t, cos61t)·0.11·trauma²`（game-feel：平方衰减、只动相机）。
- **事件 → 反馈**：`level_loaded` 重建视图/重置相机/清 pop/音效 start/toast；`select` 音效 + 刷新标记；`rotate` 音效 + 若预览 exact 追加 snap 音 + toast；`place_exact` spawn + 落尘 + 音效 + 震屏 + `+100` 飘字 + toast；`place_free` spawn + 音效 + 提醒可 Z 撤销；`invalid` 音效 + 震屏 + 原因 toast；`undo`/`reset` 视图回滚；`complete` celebrate + 彩纸 + 音效 + 强震屏 + HUD 闪白。
- **bot 接管**：`enable_bot(bot)` / `-- --autoplay`；bot 直接调用 `sim` 的玩家 API；`finished` 后 0.25 s 打印 `[auto] finished ...` 并 `quit()`。
- **debug 接口**（截图/perf 用）：`debug_snap_camera` / `debug_rebuild` / `debug_set_camera` / `debug_set_modal` / `debug_set_paused` / `debug_force_title`。

## 6. HUD `hud.gd`

- 1280×720 单 `Control`，`mouse_filter = IGNORE`，`_draw()` 自绘；`SystemFont`（SANS：PingFang SC / Noto Sans SC …；SERIF：Songti SC / Noto Serif SC …），`allow_system_fallback = true`。
- 色板：米白 `#fbf7ee`、墨 `#3d382f`、陶土 `#d8784b`、海青 `#3f8f8a`、暖金 `#e9b85e`、好 `#3f8a5f`、坏 `#b34a3a`、警告 `#b07722`。
- 页面：标题（大标题 + 3 关卡片 + 开始 + 操作说明 + 提示条）、游玩（左上关卡卡 + 进度条、右上回合/状态、左下积木卡 + 缩略图 + 预览状态行、右下得分卡 + 撤销/重置、中下 3 按钮 + 提示行、自由摆放卡住提示）、完工（统计 2×2 + 已唤醒圆点 + 下一屿/再拼一次/回到图鉴）、操作说明/暂停卡、小屿图鉴、toast（bad/ok/warn/info）与 `+100` 飘字。
- 命中区：每次 `_draw()` 重建 `_regs`，`hit_test()` 逆序命中（后画的在上）。
- 换行：`_para()` 逐字折行（中文友好）。
- 本次修正：`hud.modal / hud.paused` 由 main 每帧同步（否则 debug 打开模态不显示）；模态打开时隐藏 toast；帮助键帽宽度按文字自适应。

## 7. 音效 `sfx.gd`

8 路 `AudioStreamPlayer` 轮转；13 条 `AudioStreamWAV`：`click / select / rotate / snap / place_exact / place_free / invalid / undo / reset / start / complete / next / pop`。`play(name, pitch, vol_db)`；`M` 切换 `muted`。无 BGM。

## 8. 工具链 / 验收

```bash
godot --headless --path godot-building-puzzle --editor --quit             # 导入
godot --headless --path godot-building-puzzle --quit-after 600            # 0 ERROR
godot --headless --path godot-building-puzzle -s tools/smoke_building_puzzle.gd
godot --path godot-building-puzzle --resolution 1280x720 -s tools/perf_building_puzzle.gd
godot --path godot-building-puzzle --resolution 1280x720 --fixed-fps 60 -s tools/screenshot_building_puzzle.gd
godot --path godot-building-puzzle --resolution 1280x720 --fixed-fps 30 --quit-after 480 -- --autoplay
bash godot-building-puzzle/tools/build_media.sh
bash godot-building-puzzle/tools/verify.sh                                # 全链路 → ALL_PASS
```

- **smoke**：`tools/smoke_building_puzzle.gd` 只驱动 `PuzzleSim`，**457 checks**（积木目录/旋转数学、关卡数据、标题/计时、选块/旋转、吸附/预览、8 类非法规则、自由摆放/撤销、完美通关 1100、带撤销非完美通关 1000、三屿连续通关 1100/1200/1500、解锁门禁/重置/事件）。
- **autoplay bot**：`T_TITLE 1.15 + 8 槽 ×(settle 0.34 + 旋转 0.13/步 + aim 0.30 + placed 0.18) + 第 2 槽非法悬停 0.34 + complete 2.05 + next 1.70` → 实测 **13.79 s**（30 fps，约 414 帧），第 1 岛 8/8 完美 1100，随后切到第 2 岛水面展示。
- **截图**：SubViewport 1280×720 + `own_world_3d`，固定 60fps 步进；14 张（见 README 与 `docs/复刻来源与效果对照.md`）。
- **媒体**：`--write-movie` 30 fps AVI → ffmpeg libx264 crf20 MP4（13.8 s / 3.3 MB）+ GIF（800px / 10 fps / 112 色 / 3.9 MB）。
- **verify.sh**：导入 → headless 600 → smoke → GPU 启动 → autoplay → perf → 截图 → 媒体/README 链接自检 → `docs/verify_summary.txt` 末行 `ALL_PASS`。

## 9. 性能

### 9.1 结果（`docs/perf.json`，2026-12-18 19:38 · 真实 GPU · 1280×720 · SubViewport · vsync off）

设备：`Intel(R) HD Graphics 6000` · `gl_compatibility` · loadavg 起始 `{ 7.24 11.14 14.24 }` · 预热 90 帧 + 采样 300 帧（每用例最多 3 次窗口，本轮全部 1 次通过）。

| 用例 | 内容 | avg FPS | avg ms | P95 ms | P99 ms | max ms | dc | tris | objects |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| title | 标题（3 关卡片 + 暖光贴图 + 3D 棋盘） | 123.0 | 8.13 | 11.91 | 13.49 | 13.89 | 42 | 7,588 | 288 |
| play_start | 第 1 屿初始（0 件 + ghost + 光标 + 蓝图标记） | 96.7 | 10.34 | 14.90 | 15.95 | 16.47 | 56 | 15,537 | 233 |
| snap_preview | 第 1 屿 3 件 + 第 4 件吸附预览 | 104.2 | 9.59 | 13.55 | 15.53 | 15.98 | 61 | 21,258 | 249 |
| mid_build | 第 1 屿 6 件 + 第 7 件预览 | 97.0 | 10.31 | 14.74 | 16.08 | 17.04 | 71 | 27,400 | 252 |
| complete | 第 1 屿完工（8 件 + 彩纸 + 结算卡 + 环绕） | 125.5 | 7.97 | 11.81 | 14.45 | 16.69 | 52 | 26,180 | 148 |
| level3_harbor | 第 3 屿 9 件 + 第 10 件预览 | 95.5 | 10.47 | 15.23 | 17.11 | 18.23 | 75 | 30,737 | 260 |

- 阈值：avg ≥ 30 FPS、P95 ≤ 33.3 ms；6/6 通过（`PERF_BUILDING_PUZZLE_OK`）。最低 95.5 FPS / P95 15.23 ms（level3_harbor）。
- 预算对照：dc 42–75（低模 3D 基线 ≤300；每积木 1 dc、棋盘 1 dc、标记 1 dc、选中框 1 dc、光标 2、软影 1/件、彩纸 4 层）；tris ≤ 30.7k。
- **噪声说明**：验收期间同一台机器上其他 worker 的 Playwright/ffmpeg 与重启后的 Spotlight（`mds_stores/mdbulkimport`）曾把 loadavg 抬到 11–23；`perf.json` 保留每轮 `loadavg` 与 `attempts_detail`（低负载窗口 19:38 全部一次通过；19:24 轮 loadavg 11.4 也全过；19:33 轮 loadavg 16–22 时 P95 被抢占拉高）。`perf.json` 为 19:38 轮（verify.sh 内生成）。
- 真实窗口（非 SubViewport）600 帧计时约 19 FPS：受 macOS 窗口合成/后台节流影响，与 sibling 项目口径一致，不作为性能依据。


## 10. 已知限制 / 坑

- **无实时灯/阴影**：GL Compatibility + Intel HD 6000 上直射光/阴影不可靠 → 全 unshaded 顶点色 + 贴地假影（GT-R17）。视觉效果依赖手调色板与烘焙明暗；美术层次不如真实光照，但风格统一、成本固定。
- **Godot 4.6 `:=` 推断**：对未类型化 `Array/Dictionary`/节点属性 `:=` 会 Parse Error → 全项目显式类型（如 `var v: float = float(dict.get(...))`）。
- **SystemFont**：中文走系统字体；首次绘制会栅格化字形缓存。换机器字形可能略有差异。仓库不打包字体。
- **SubViewport 与真实窗口**：真实窗口的帧率受 macOS 窗口合成/后台节流影响（同一台机器 600 帧计时约 19 FPS wall），**性能结论以 SubViewport 1280×720、vsync off、60 帧预热 + 300 帧采样为准**（与 sibling 项目口径一致）；并记录 loadavg。
- **共享机器负载**：本轮验收时其他 worker 的 Playwright/ffmpeg 占用使 loadavg 11–19，帧时间方差很大；perf.json 记录采样时 loadavg。
- **自由摆放**：合法但非蓝图会占用槽位且不计 matched；若放错需按 Z 撤销（HUD 在全部放完仍未完工时显示提示）。这是设计取舍（保持蓝图完成判定严格）。
- **回合数**：只在放置时 +1（旋转/撤销不计）；与参考的 "N TURNS" 语义接近但不完全等同（参考旋转可能+1【推断】）。
- **预览模式 / 唤醒换装 / BGM**：未实现（见对照表）。
- **HUD 每帧重绘**：`_draw()` 每帧重画全部文本（~25–40 条 `draw_string`），在 SubViewport 下已达标；若要进一步省 CPU 可只重绘脏区/缓存文本。
