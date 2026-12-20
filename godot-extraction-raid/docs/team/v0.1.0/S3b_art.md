# S3b · 美术实现 — B2「背包即护甲」纯视觉反馈层（v0.1.0）

> 任务：`T-20261219-012`（GTL `GTL-20261219-173826` · v0.1.0 · S3b_art · 第 1 次尝试）· 根任务 T-20261219-008 · 父任务 T-20261219-011（S3a 美术 brief）
> 角色：`game-artist` · 生成：2026-12-19 · 上游合同：`S3a_art_brief.md` §3.5 A/B/C/D/E（P0-1..P0-4、P1-2、P2-2）
> 引擎：Godot 4.6 stable（GL Compatibility）· 真实 GPU `OpenGL API 4.1 INTEL-18.8.16 · Intel(R) HD Graphics 6000` · 目标显示 1280×720
> 只读声明：未改玩法/数值/AI/经济逻辑，未改 `inventory.gd`/`items.gd`/`player.gd`/`enemy*.gd`/`main.gd`/`hud.gd`/`backpack_panel.gd`/`result_screen.gd`/`fx.gd`/`shaders/`；未改 `docs/game-team/state.json`、`versions.*`、`VERSIONS.md`、其他 stage `.json`、已发布版本目录。未签 S6。

---

## 1. 结论（先读）

1. **G4 pass（实现者自测，非 QA/非 S6 复评）**：把 S3a brief 的 B2 视觉合同 4 模块 + 首局文案全部落成**纯视觉绘制层**——新 `scripts/hit_feedback.gd`（428 行，只有静态常量与静态绘制函数）+ `ui_theme.gd` 仅加语义注释（常量值 0 改）+ 纯视觉摆拍工具 `scripts/preview_b2_visual.gd`（545 行）。
2. **真实 GPU 证据**：8 张 1280×720 `after_s3b_*`（摆拍）+ 5 张派生（25% / 剪影 / 4×）+ `demo.gif`（720×405 / 10fps / 10.0s / **2.10 MB ≤8 MB**）+ `demo_b2_s3b.mp4`（1280×720 / 30fps / 300 帧 / 0.69 MB）；`S3B_VISUAL_OK checks=32 failures=0`；`EXTRACTION_B2_PREVIEW_OK count=8`。
3. **P0 逐条 before/after 自测全过**（见 §4）：P0-1 交火挡弹 toast+世界层（V1/V11/V2 数值）；P0-2 背包命中/耐久/半区/损毁（V3–V6、V12）；P0-3 结算账本成功/失败（V7/V8）；P0-4 语义层级（V10 新增 hex=0、V11 红边=0、V12 命中 3px > 选中 2.5px > 稀有度 1.0px）。
4. **未触碰玩法逻辑**：`git status` 工程侧只有 `scripts/ui_theme.gd`（纯注释 diff）+ 2 个新脚本 + `docs/team/v0.1.0/` + `README.md`；`godot --headless --quit-after 600` 0 ERROR/0 WARNING；`EXTRACTION_SMOKE_OK checks=286 failures=0`（与基线一致，未改 smoke）。
5. **预算**：新增 hex **0**（全用 `ui_theme.gd`/`items.gd` 既有常量与浮点 `Color(r,g,b,a)`）；新增节点/CanvasItem **0**（`hit_feedback.gd` 无节点，全部画进既有 `_draw` 或 `fx` 池；预览工具自建的 CanvasLayer 只存在于摆拍工具，不进游戏路径）；新增贴图 **0**；HUD 常驻 16.17% + toast 1.52% = **17.69% ≤ 18.5%**；碎片 ≤8。
6. **交接 S4**（§7）：`main.gd` 命中路径调 `HitFeedback.apply_world_hit(...)`；`hud._draw` 调 `draw_hud_toast(self, ev, t)`；`backpack_panel._draw` 调 6 个函数（**draw_durability_pips 必须在 draw_backpack_hit 之后**）；`result_screen._draw` 调 `draw_result_ledger(self, b2, alpha)` + `MAX_ITEM_ROWS=6` + `draw_result_items_header`；首局文案两段 3.2s+3.2s；`run_info["b2"]` 写账本数据；P2-1 `player.pack_flash`、P0-4 暂停计时挂 ui_layer 侧、P2-2 账本淡入已内置。
7. **NOT ASSESSED（留给 S4/S5/S6）**：真实逻辑路径的 `after_b2_*`（V2 的 1.6s 帧、V7/V8 数值与 `demo_b2_get_block_log()` 一致、V9 7 件物资 → 6 行、V15 第二段原行动文案、V16 背包多边形闪白、V13 性能）、1920×1080 实机、S6 加权分。

---

## 2. 交付物

| 文件 | 说明 |
| --- | --- |
| `godot-extraction-raid/scripts/hit_feedback.gd`（新，428 行） | B2 纯视觉反馈层：常量 + 时间包络 + 世界层/HUD toast/背包/账本绘制函数（S4 调用） |
| `godot-extraction-raid/scripts/preview_b2_visual.gd`（新，545 行） | 纯视觉摆拍工具（真实 GPU SubViewport 1280×720）：8 张 `after_s3b_*` + `--frames` 300 帧演示；**不接判定** |
| `godot-extraction-raid/scripts/ui_theme.gd`（仅注释） | B2 语义色说明块（P0-4 色义表）；**常量值 0 改**（check 脚本核对 `+const` 行 = 0） |
| `godot-extraction-raid/docs/team/v0.1.0/check_s3b_visual.py`（新，249 行） | 像素自测 + 派生图生成：`S3B_VISUAL_OK checks=32 failures=0` |
| `docs/team/v0.1.0/shots/after_s3b_*.png`（13 张） | 8 张 1280×720：`block_hud / full_backpack / block_backpack / destroy_backpack / destroy_after06_backpack / result_success_ledger / result_death_ledger / raid_start_announce`；5 张派生：`block_hud_25pct / block_hud_silhouette / block_backpack_25pct / block_backpack_silhouette / block_backpack_4x` |
| `docs/team/v0.1.0/shots/demo.gif` | 720×405 / 10fps / 100 帧 / 10.0s / **2,104,182 B（2.10 MB）** ≤8MB（md5 `1cacbaa7c7b63df44184f85fbd7e932f`） |
| `docs/team/v0.1.0/shots/demo_b2_s3b.mp4` | 1280×720 / 30fps / 300 帧 / 10.0s / 691,761 B（源帧 `/tmp/b2_s3b_frames` 不入库） |
| `docs/team/v0.1.0/S3b_preview_output.txt` / `S3b_check_output.txt` / `S3b_regression_output.txt` | 原始命令输出（preview / check / headless+smoke） |
| `godot-extraction-raid/README.md` | 「效果展示」顶部新增 B2 视觉层预览区（3 图 + GIF + MP4 相对链接，标注为 S3b 摆拍） |
| `docs/agent-knowledge/game-artist/EXPERIENCE.md` | 经验回流 +3 条（不在本任务 `commit_paths`，需后续 sync） |

> 命名说明：brief §9 的可选路径 `tools/preview_b2_visual.gd` 实际放在 **`scripts/preview_b2_visual.gd`**——本任务 `commit_paths` 只含 `scripts/`、`shaders/`、`docs/team/v0.1.0/`、`README.md`，不含 `tools/`；放 `scripts/` 才能被 git_publisher 提交并可复跑。命令改为：`godot --path godot-extraction-raid --resolution 1280x720 -s scripts/preview_b2_visual.gd`（S4 可任意迁移到 `tools/`）。

---

## 3. 实现（对照 S3a brief §3.5）

### 3.1 A. 世界层（复用 `fx.gd` 池，0 新节点）

`HitFeedback.apply_world_hit(fx, player_pos, from_angle, destroyed)`：
- 挡下：`add_float(pos+(0,−26), "挡下", UI.MINT, 15)` + `add_arc(pos, from_angle, spread 1.0, radius 26.0, UI.MINT, width 4.0, dur 0.22)`。
- 损毁追加：`add_float(pos+(0,−46), "损毁", UI.CORAL, 15)` + `add_ring(pos, 30.0, UI.CORAL, 2.5, 0.30)` + `spawn_sparks(pos, dir=朝向来源方向, UI.CORAL, count 8, speed 160.0)`（方向 = `Vector2.from_angle(from_angle)` = −弹丸飞行方向；brief 写「−入射方向」，按「朝来源侧飞溅」实现并在此注明）。
- **不触碰** `hud.hurt_flash` / `_add_shake` / `player.take_damage`。

### 3.2 B. HUD toast（`hud.gd` `_draw` 追加；无新 CanvasItem）

`HitFeedback.draw_hud_toast(canvas, ev, t)`，`ev = {mode:"block"|"destroy", item_id, durability_before, durability_after, hit_cell:Vector2i, cells:Array（形如 inventory.entries 的当前/损毁前 layout）, combo:int}`，`t` = 距最新事件秒数（新事件重置；损毁态覆盖挡下态；`t≥1.5` 不画）：
- 面板 `Rect2(24,566,318,44)` 切角 8、填充 `Color(0.07,0.065,0.12,0.94)`、边框 1.5px：挡下 `MINT·0.85` / 损毁 `CORAL·0.85`。
- 6×4 迷你格：原点 `(38,574)`、格 6、间距 2（pitch 8，46×30）；空 `UI.BORDER_SOFT(#2a2942)`；占用 = 稀有度色 α0.45；命中格 = 挡下 MINT 实心 / 损毁 CORAL 实心；损毁时其余占格 = CORAL α0.55。
- 图标 `ItemArt.draw_icon(id, Rect2(92,577,22,22))`；主行 `(122,588)` 14 bold「挡下 · 物品名」/「损毁 · 物品名」；次行 `(122,603)` 11「耐久 a→b」/「耐久 a→0 · 已从背包移除」`UI.DIM`；连挡 `combo≥2` 右对齐 `Rect2(230,570,100,18)` 12 bold MINT「连挡 ×N」。
- 包络 `toast_alpha(t)`：`t≤1.25→1`；`1.25<t<1.5→1−(t−1.25)/0.25`；其余 0（α 作用于全部颜色）。

### 3.3 C. 背包面板（`backpack_panel.gd` `_draw` 追加；函数清单与顺序）

S4 调用顺序（**重要**）：占用物品/选中 → `draw_backpack_hit` → `draw_durability_pips` → `draw_destroy_shards` → `draw_feedback_line` → 详情卡（`draw_half_labels` / `draw_bottom_tip` 位置任意）。

| 函数 | 规格（已实现） |
| --- | --- |
| `draw_backpack_hit(canvas, entry_rect, hit_cell_rect, cell_rects, t)` | 包络 `highlight_alpha(t)`：`t≤1.1→1`、`(1.1,1.5]→1−(t−1.1)/0.4`、`t≥1.5→0`。整件外框 **3.0px MINT**（沿 `entry_rect.grow(-1.5)` 路径描 3px → 顶边占满 y=174..176 共 3 行，见 §5 坑 ①）；角标 `draw_corner_ticks(entry_rect.grow(3), MINT·a, 16, 2.5)`；扫描命中格填充 `MINT·(0.40+0.06·sin(2π·2.5·t))·a`；同件其余占格 `MINT·0.28·a` |
| `draw_durability_pips(canvas, entry_rect, current, maximum)` | 原点 `(rect.x+6, rect.end.y−10)`、4×4、间距 2；完整 `UI.TEXT`；受损（`current<maximum`）剩余点 `UI.CORAL`；空槽 `UI.BORDER`；1×1=1 / 2×1=2 / 2×2=4 |
| `draw_half_labels(canvas)` | 「正」`(258,212)`、「背」`(258,360)` 11 bold `UI.DIM`；分隔线 1px `Color(0.6,0.58,0.8,0.30)` 于 y=319（像素对齐：画在 y=319.5 → 实占像素行 319，见 §5 坑 ②） |
| `draw_bottom_tip(canvas)` | `(282,572)` 12px `Color(0.62,0.6,0.76,0.9)`：「小提示：打开背包时世界暂停 · 受击半区：行 0–1 正 / 行 2–3 背」 |
| `block_feedback_text / destroy_feedback_text / draw_feedback_line` | `(282,604)` 15 bold，时长 `FEEDBACK_DURATION=1.5s`；挡下 `UI.MINT`「挡下 · 物品名 耐久 a→b」；损毁 `UI.CORAL`「物品名 损毁！」；`feedback_alpha(t_left)=clamp(t_left/0.3,0,1)` |
| `draw_destroy_shards(canvas, entry_rect, item_id, t)` | 0.5s：CORAL 2.5px 外框（chamfer 8）+ 8 条 45° 向外 10px 碎片线（2px，起点半径 6→36 随 t 展开）+ 原图标 `entry_rect.grow(-10)` α `0.8→0`；包络 `destroy_alpha(t)`：`t<0.25→1`，`0.25..0.5` 线性到 0，`t≥0.5→0` |
| `draw_detail_durability(canvas, current, maximum)` | `(870,302)` 12 `UI.DIM`「耐久 a / b」；pips 6×6、间距 2、右缘 x=996、y=292..298（同色规则）；布局常量 `DETAIL_SEP_Y=322` / `DETAIL_TITLE_Y=346` / `DETAIL_BODY_Y=368`（S4 改 `backpack_panel.gd` 坐标） |

### 3.4 D. 结算账本（`result_screen.gd` `_draw` 追加）

`HitFeedback.draw_result_ledger(canvas, b2, alpha)`，`b2 = {"blocked": int, "destroyed": [{"id","count","value"}]}`（`value` = 整条损毁总价值；缺省按 `单价×数量`），`alpha = ledger_alpha(t)`（0.4s ease-out；`t≥0.4→1`）：
- 账本带 `Rect2(250,496,412,60)` 切角 8，填充 `MINT α0.06`、边框 1.0px `MINT α0.40`。
- 标题 `(264,519)` 12 bold MINT「背包挡弹」；摘要右对齐 `Rect2(380,503,268,22)` 14 bold「挡下 N 发 · 损毁 M 件」（N=0 → DIM；M=0 → DIM；`·` DIM）。
- 损毁列表 `(264,543)` 12 `UI.DIM`：每条 = 18×18 图标（`(x, 528)`）+ `名 ×数量（价值 回响）`，最多 2 条、超出追加 ` …另有 K 件`（宽度自适应，放不下自动截断并并入「另有」）；M=0 → 「本局没有物品被击毁」；**N=0 且 M=0 → 摘要全 DIM + 列表行改画「本局背包没有替你挡下子弹」**（brief 未指明该句位置，按列表行实现，已写 gate notes）。
- 物资列表：`MAX_ITEM_ROWS := 6`；`draw_result_items_header(canvas, extra_count)` 在 `Rect2(480,230,182,24)` 右对齐 12 DIM「另有 N 项」。

### 3.5 E. 首局文案 / 其它常量（S4 接线用）

`FIRST_RAID_ANNOUNCE_TEXT = "背包格会替你挡子弹 · 受击先打最靠边的物品格"`、`FIRST_RAID_ANNOUNCE_DURATION = 3.2`、`RAID_START_ANNOUNCE_DURATION = 3.2`（原句「行动开始 · 搜刮补给箱，或撑到 01:30 激活撤离点」不删，接在 3.2s 后）、`PACK_FLASH_DURATION = 0.15` / `PACK_FLASH_DECAY = 6.67`（P2-1 `player.gd` 由 S4 实现：背包多边形 `Color("2b8f86")` → `lerp(UI.TEXT, pack_flash)`）。
预览摆拍中首局文案直接调既有 `hud.announce(FIRST_RAID_ANNOUNCE_TEXT, UI.MINT, 3.2)` 实现（零改动 hud.gd）。

---

## 4. P0 逐条 before/after 自测（实现者自测）

| P0 | before 证据（S3a） | after 证据（S3b 摆拍） | 实测（`S3b_check_output.txt`） | 结果 |
| --- | --- | --- | --- | --- |
| **P0-1** 交火中挡弹零反馈 | `before_04b_combat_1280x720.png`（仅受伤红边+`-N`，无挡弹通道） | `after_s3b_block_hud_1280x720.png`（同机位：同 `demo_stage_combat` + 同两次开火流程；HUD 5 面板像素差 max **0.19/255**） | V1 迷你格 (41,577) 3×3 = **(95,227,192)** G=227≥180、G−R=132≥80；玩家 ±(90,60) 世界层 MINT 像素 **367≥250**（G−R≥50 & G≥110，SDF 光照压暗 → 色相口径）；红边带 (0,0,1280,22) CORAL=**0**；toast MINT 像素 1427；world 浮字/弧可见 | ✅（真实逻辑 V1/V2 帧归 S4/S5） |
| **P0-2** 背包无命中/耐久/半区/损毁 | `before_05_backpack_1280x720.png` + `before_05_backpack_grid_4x.png` | `after_s3b_full_backpack_1280x720.png`、`…block_backpack_1280x720.png`、`…block_backpack_4x.png`、`…destroy_backpack_1280x720.png`、`…destroy_after06_backpack_1280x720.png` | V3 顶边均值 **(95,227,192)**；x=353 连续 MINT 行 **3**；命中格 G−R **52**≥45；其余占格 **31**∈[25,44]；V4 受损点 **(255,107,94)**、空槽 **(59,58,94)**≈`#3b3a5e`、满点 **(242,234,216)**×2、详情 CORAL **36≥20**；V5 正 **24** / 背 **34** DIM 像素、行 319 vs 316 亮度 **+22.4≥8**；V6 损毁 CORAL **1188≥400**、反馈行 CORAL **652≥100**、0.6s 后 (292,184)/(366,184)=**(34,33,54)**=`#222136` | ✅ |
| **P0-3** 结算无「背包挡弹」账本 | `before_07_result_success_1280x720.png`、`before_08_result_death_1280x720.png` | `after_s3b_result_success_ledger_1280x720.png`（带外均值差 **0.16/255**，物资列表与 before 逐行一致：凝胶×3/凝胶×1/磁带×2/示波器×1/信号芯×1、+110、8 件、9/26）；`after_s3b_result_death_ledger_1280x720.png`（带外 **0.11/255**，6 行遗失物资同 before） | V7 成功账本带 MINT 文本 **570≥150** / CORAL **242≥60**；V8 失败 **628 / 256**；损毁列表 2 项图标+文本在带内不溢出（死亡屏目测复核） | ✅（数值 == `demo_b2_get_block_log()` 与 V9 归 S4） |
| **P0-4** 语义/层级冲突 | `items.gd RARITY_COLORS[1]=#5fe3c0`；`backpack_panel.gd` 选中 2.5px/α0.20；`hud.gd` hurt_flash 红边 | `after_s3b_block_backpack_1280x720.png`（selected_index=0 即被命中物品）+ `after_s3b_block_hud_1280x720.png` | V10 新 hex 字面量 **0**、`ui_theme.gd` `+const` 行 **0**；V11 红边 CORAL=0；V12 命中边宽 **3**±1（> 选中 2.5 > 稀有度 1.0）、命中格 G−R **52** > 未命中选中态 −15（full 图）；色义表只放 `hit_feedback.gd` 常量/注释 | ✅ |

---

## 5. 实现坑（S4 照抄即可过 V 项；已写进 `hit_feedback.gd` 注释）

1. **命中外框 3px 要内缩 1.5px 再描边**：直接对 `rect` 描 3px polyline 覆盖 y∈[172.5,175.5)，第 175 行只有半覆盖（G≈130 < 180）→ V3「(350..356,175) = MINT」不过。改为 `entry_rect.grow(-1.5)` 描 3px → 实占 y=174/175/176 三行全 MINT（实测均值 (95,227,192)，连续行=3）。
2. **分隔线画在 y=319.5**：既有格子边框 AA 会渗到 y=316 行（实测该行亮度 37.3，高于面板底色 ≈25）；1px 线若居中在 y=319 会被半分子像素分到 318/319 两行 → 319 行只到 ~24，低于 316 行。像素对齐到 319.5 后 319 行亮度 59.6，差 **+22.4**（V5 要求 ≥8）。
3. **耐久点必须画在命中高亮之后**：3px 外框左下切角斜线正好穿过 (290,234)（pip0 中心）；先画 pips 再画框会把 CORAL 混成 (182,162,139) → V4 不过。顺序：`draw_backpack_hit` → `draw_durability_pips` → 反馈行。
4. **命中格填充是叠加在既有选中/稀有度填充上的**：t=0.10s（脉冲峰 α0.46）时 (292,184) G−R=52；t=0（α0.40）在「命中格同时被选中 + 稀有度2 α0.20」时约 44 边缘；V3/V12 采样在小节拍内取 t≈0.05–0.1s 更稳（S4 计时器步进 20Hz 时首帧 t≈0.05 → α≈0.457）。
5. **预览遮罩只在 preview 工具里**：旧提示行 (282,572) 与详情卡旧 y（300/324/346）在 S4 要**直接改 `backpack_panel.gd` 坐标/文本**，不要搬预览遮罩。
6. **账本 `value` 字段=整条损毁总价值**（如 medgel ×3 = 78），不是单价。

---

## 6. 自测矩阵（S3b 范围 vs 留 S4）

| 项 | 层级 | S3b 实测 | 备注 |
| --- | --- | --- | --- |
| V1 | 摆拍像素 | ✅ 见 §4 | 真实逻辑帧由 S4 复拍 `after_b2_*` |
| V2 | 静态数值 | ✅ `toast_alpha(1.25)=1.0 / (1.5)=0.0 / (1.6)=0.0`；`highlight_alpha(1.1)=1.0 / (1.6)=0.0`（Godot 打印 `B2_S3B_ALPHA`） | 1.6s 帧归 S4 |
| V3 / V4 / V5 / V6 / V11 / V12 | 摆拍像素 | ✅ 见 §4 | 同上 |
| V7 / V8 | 摆拍像素 | ✅ 像素阈值通过；**数值一致性（==demo log）归 S4/S5** | 摆拍数字为例值（blocked 3 / 2、destroyed 168 / 168+78） |
| V9 | 逻辑+像素 | ⬜ NOT ASSESSED（S4：`MAX_ITEM_ROWS=6` 已导出 + `draw_result_items_header` 已实现） | — |
| V10 | 静态扫描 | ✅ 新增 hex=0 | — |
| V13 性能 | 实测 | ⬜ NOT ASSESSED（S4/S5：`perf_extraction.gd`）；本 stage 0 新节点/0 新贴图/0 每帧逻辑 | 回归 smoke 286/286 通过 |
| V14 覆盖率 | 算式 | ✅ HUD 16.17% + toast 1.52% = 17.69% ≤18.5% | 矩形取自 `hud.gd` 与 `TOAST_RECT` |
| V15 | 摆拍像素 | ✅ 第一段 B2 文案：(390..890,120..160) MINT 文本 3591≥300、面板顶边 962≥80；背包 y=572 提示行非底色像素 1449≥120 | 3.2s 后原句归 S4 |
| V16 (P2-1) | — | ⬜ NOT ASSESSED（S4 `player.gd` `pack_flash`；常量已导出） | — |
| V17 (P2-2) | 静态 | ✅ 账本淡入 `ledger_alpha(0.1)=0.44 / (0.4)=1.0`；损毁列表 18px 图标已实现 | 抽帧帧对比归 S4 |
| 同机位 | 像素差 | ✅ HUD 5 面板 max 0.19；背包面板外 0.49；成功/失败账本带外 0.16 / 0.11；播报区外 0.31（均 /255） | 见 `SC_*` 检查 |

---

## 7. S4 接线清单（game-engineer）

1. **`main.gd`**：B2 判定命中路径 → `HitFeedback.apply_world_hit(fx, player.global_position, (来源位置 − 玩家位置).angle(), destroyed)`（挡住弹**不**调用 `_on_player_hurt`/`hurt_flash`/`_add_shake`）；`_finish_run` 写 `run_info["b2"] = {"blocked": int, "destroyed": [{"id","count","value"}]}`（成功/失败都写）；开局 `hud.announce(FIRST_RAID_ANNOUNCE_TEXT, UI.MINT, 3.2)`，3.2s 后再播原行动文案 3.2s；命中后开背包暂停时 toast/高亮计时器挂在 `ui_layer` 侧（ALWAYS）。
2. **`hud.gd`**：`_draw` 末尾（红边之后、任意面板之后均可，建议最后）`HitFeedback.draw_hud_toast(self, toast_ev, toast_t)`；`_process` 里递减 `toast_t`（1.5s 窗口结束清零 `combo`）；事件刷新规则：同一 1.5s 窗口内新事件覆盖内容 + `combo += 1`、损毁态优先、新事件重置 `toast_t=0`。
3. **`backpack_panel.gd`**：`_draw` 中画占用物品/选中后依次调用 `draw_backpack_hit` → 对每个条目 `draw_durability_pips` → `draw_destroy_shards` → `draw_feedback_line`；y=572 文本替换为 `HitFeedback.BOTTOM_TIP_TEXT`（可直接调 `draw_bottom_tip`）；详情卡：`draw_detail_durability` + 分隔线移到 `DETAIL_SEP_Y=322`、说明 `346`、正文 `368`；`set_feedback` 挡下/损毁时长用 `FEEDBACK_DURATION=1.5` 与 `block_feedback_text`/`destroy_feedback_text`。
4. **`result_screen.gd`**：左列 `max_rows = HitFeedback.MAX_ITEM_ROWS`（6）+ 超出时 `HitFeedback.draw_result_items_header(self, list.size() − 6)`（取代原 y=538 的「…… 另有 N 项」）；`_draw` 末尾 `HitFeedback.draw_result_ledger(self, info.get("b2", {}), HitFeedback.ledger_alpha(_t))`（`_process` 需在 `_t<LEDGER_FADE_IN` 期间继续 `queue_redraw`：把 `if _t < 0.5` 改为 `if _t < 0.5 or _t < HitFeedback.LEDGER_FADE_IN`，即保持 0.5s 即可）。
5. **`player.gd`（P2-1，可选）**：`pack_flash` 0.15s 衰减 6.67/s；背包多边形 `Color("2b8f86").lerp(UI.TEXT, clamp(pack_flash,0,1))`；不改碰撞/判定。
6. **`tools/screenshot_b2.gd` + `tools/check_b2_visual.py`**：S4 另写；`after_b2_*` 12 张按 S3a §6；本 stage 的 `check_s3b_visual.py` 可作为阈值/采样口径参考（MINT/CORAL 像素定义、同机位 diff 方法）。

---

## 8. 真实 GPU / 回归证据（原始输出在 `S3b_*_output.txt`）

- **摆拍**：`godot --path godot-extraction-raid --resolution 1280x720 -s scripts/preview_b2_visual.gd` → `SHOT …×8`，`B2_S3B_ALPHA toast(1.25)=1.00 toast(1.5)=0.00 toast(1.6)=0.00 highlight(1.1)=1.00 highlight(1.6)=0.00 ledger(0.1)=0.44 ledger(0.4)=1.00 destroy(0.6)=0.00`，`EXTRACTION_B2_PREVIEW_OK count=8`。设备：`OpenGL API 4.1 INTEL-18.8.16 - Compatibility - Intel(R) HD Graphics 6000`。
- **像素自测**：`python3 godot-extraction-raid/docs/team/v0.1.0/check_s3b_visual.py` → **`S3B_VISUAL_OK checks=32 failures=0`**（27 项 V/预算 + 5 项同机位 diff）。
- **帧采集**：`godot --path godot-extraction-raid --resolution 1280x720 --fixed-fps 30 -s scripts/preview_b2_visual.gd -- --frames` → 300 帧 `/tmp/b2_s3b_frames` → ffmpeg：`demo_b2_s3b.mp4`（lf 30/300 帧/10.0s/0.69 MB）、`demo.gif`（720×405/10fps/100 帧/10.0s/**2.10 MB**）。GIF 序列：0–1.4s 开局 B2 播报 → 1.4–3.2s 交火挡下（f48）+ 损毁（f84，连挡 ×2 损毁 toast）→ 3.2–4.3s 背包损毁碎裂 + 反馈行 → 4.3–5.8s 背包命中高亮 + 耐久 1/2 + 详情 → 5.8–7.4s 成功账本 → 7.4–10s 失败账本（2 项损毁列表）。
- **回归**：`godot --headless --path godot-extraction-raid --quit-after 600` → 仅引擎 banner，**0 ERROR / 0 WARNING**；`godot --headless --path godot-extraction-raid -s tools/smoke_extraction.gd` → `EXTRACTION_SMOKE_OK checks=286 failures=0`。

---

## 9. 预算 / 复用 / 许可

| 项 | 预算（S3a §7） | 实测 |
| --- | --- | --- |
| 新贴图 / atlas | 0 / 0 | 0 / 0（纯矢量） |
| 新 hex | 0 | **0**（V10；只用 `UI.*` 与既有浮点 `Color(...)`） |
| 新节点 / CanvasItem | 0（游戏路径） | **0**（`hit_feedback.gd` 无 Node；预览工具的 CanvasLayer 11 只在摆拍脚本内） |
| HUD 覆盖率 | ≤18.5% | 16.17% + 1.52% = **17.69%** |
| 同屏 VFX | 碎片 ≤8/次 | 8（`SHARD_COUNT=8`，寿命 0.22–0.42s，复用 `fx.gd`） |
| 账本带 | 412×60 | 412×60 = 结算卡 4.9% |
| 资产许可 | 原创/0 外部 | 原创程序化；`asset_ids=[]`；`CREDITS.md` 不变 |
| 复用 | `tech_refs` | `GT-T01`（流程/README 媒体/门禁）；项目 `TECH.md` §1/§6/§7/§8.3/§12；既有 `ui_theme.gd`/`item_art.gd`/`fx.gd`/`hud.gd`/`backpack_panel.gd`/`result_screen.gd` 的常量与几何；`game-tech/INDEX.md` 24 条无同类视觉方案（沿用 S3a 判定）；`game-assets/MANIFEST.json` 15 项均为 3D 模型/字体，无 2D UI 资产 → 不引用 |
| 新做 | — | `hit_feedback.gd`（全部 B2 绘制函数 + 常量）、`preview_b2_visual.gd`、`check_s3b_visual.py`、13 张 after_s3b 证据 + GIF/MP4 |

---

## 10. 未解决 / NOT ASSESSED / 给下一棒的备注

- **NOT ASSESSED**：真实 B2 逻辑下的 `after_b2_*`（S4）；V9 / V13 / V15 第二段 / V16 / V17 抽帧对比（S4/S5）；性能（S4/S5 `perf_extraction.gd`，预算 avg≥45.9 / P95≤31.3ms / dc max≤280）；1920×1080 实机；S6 加权分。
- **上一步备注（未改上游文件，写进 gate notes）**：
  1. S3a brief V3 采样 `(350..356,175)` 与 V5「y=319 高于 y=316 ≥8」按字面画法（居中 3px 边 / 居中 1px 线）过不了，已用「内缩 1.5px 描边」「线 y=319.5」解决并写进 `hit_feedback.gd` 注释（见 §5）。
  2. S3a §3.5-D「N=0 且 M=0 →『本局背包没有替你挡下子弹』」未指明与「本局没有物品被击毁」谁放列表行；本实现 N=0&&M=0 时列表行只画前者。
  3. brief §9 可选路径 `tools/preview_b2_visual.gd` 因 `commit_paths` 不含 `tools/` 改为 `scripts/preview_b2_visual.gd`（命令已回填 §2）。
  4. 摆拍工具「遮罩改字」只是预览手段（`backpack_panel.gd`/`result_screen.gd` 在 S4 才改）；S6 以 `after_b2_*` 为准。
- **风险**：世界层「挡下」浮字/弧在 SDF 光照层之下被压暗（既有架构：lighting CanvasLayer 3 > world）；预览实测色相可读（367 px），若 S6 认为 25% 下偏弱，可在 S4 把浮字改挂 ui_layer 或调 SDF `darkness`（会改光照，需 AD 确认，本 stage 不动）。

---

## 11. 相对父任务（T-20261219-011 · S3a brief）新增

- 首次把 S3a 的 B2 四模块 + 首局文案从「参数合同」落成**可调用代码**：`hit_feedback.gd` 21 个静态函数（绘制/包络/辅助）+ 99 个常量；`ui_theme.gd` 语义注释；`preview_b2_visual.gd` 纯视觉摆拍 + 300 帧演示。
- 首次产出 `after_s3b_*` 真实 GPU 证据 13 张 + `demo.gif`（2.10 MB）+ `demo_b2_s3b.mp4` + `S3B_VISUAL_OK checks=32 failures=0`；5 组同机位 before/after 像素差（0.11–0.49/255）。
- 发现并解决 3 个像素级实现坑（3px 边内缩、分隔线 y=319.5、pips 画在命中框之后）——均已写入代码注释与 §5，S4 照抄可过 V3/V4/V5。
- 更新 `README.md`「效果展示」B2 预览区；`cc-connect send --image` 已发 3 张代表图（交火挡弹 toast / 背包命中态 / 成功结算账本）。
- 未改：玩法/数值逻辑、`state.json`、`versions.*`、其他 stage `.json`；未签 S6。

---

## 12. G4 自检

| 检查 | 结果 | 证据 |
| --- | --- | --- |
| P0 逐条 before/after 自测 | ✅ 4/4 | §4、`S3b_check_output.txt` 32/32 |
| 未触碰玩法逻辑 | ✅ | `git status` 仅注释+新脚本+版本产物+README；headless 0 ERROR；smoke 286/286 failures=0 |
| 只改视觉所有权文件 | ✅ | `scripts/hit_feedback.gd`、`scripts/preview_b2_visual.gd`、`scripts/ui_theme.gd`（注释）、`docs/team/v0.1.0/*`、`README.md` |
| 真实 GPU 证据（非 mockup） | ✅ | Intel HD 6000 OpenGL 4.1，8×1280×720 + 5 派生 + GIF/MP4；同机位 diff 0.11–0.49 |
| 预算：0 新 hex / 0 新节点 / 0 新贴图 / 覆盖率 17.69% / 碎片 8 | ✅ | V10/V14、§9 |
| 媒体交付 | ✅ | `demo.gif` 2.10MB ≤8MB；README 3 图 + GIF + MP4 相对链接存在；`cc-connect send` 3 图已发 |
| 未自签 / 未代签 | ✅ | S6 复评与 S5 QA 未签；真实逻辑 `after_b2_*` 标 NOT ASSESSED |
| gate json 完整 | ✅ | `S3b_art.json`：`stage/version/task_id/generated_at/status/gate{name,pass,checks[]}/artifacts/next` |

**G4 判定：pass**（实现者自测；下一步 `S4_engineer`）。
