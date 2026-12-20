# S3a · 美术 brief — 2D 俯视角「搜打撤」· v0.1.0（B2 背包即护甲 · 视觉增量）

> 任务：`T-20261219-011`（GTL `GTL-20261219-173826` · v0.1.0 · S3a_art_brief · 第 1 次尝试）
> 角色：`game-art-director` · 生成：2026-12-19 · 上游：`S2_design.md/.json`（T-20261219-010）· 根任务：T-20261219-008
> 项目：`godot-extraction-raid`（残响中继站 / Afterwave Relay）· 审查 build：**v0.0.0 基线**（T-20261215-004，真实 GPU 截图 21 张）
> 目标显示：逻辑画布 **1280×720**（窗口 1280×720，可拉伸 1920×1080 = 1.5× 矢量缩放）；25% 缩略 **320×180**；行动相机 zoom 1.25
> 只读声明：**本 stage 只读现有工程与资产**——未改任何脚本/场景/shader/资产，未改 `state.json` / `versions.*` / 其他 stage `.json`；产出仅 `S3a_art_brief.{md,json}` 与 `shots/before_*.png`（12 张，来自既有真实截图，不覆盖旧版本）。
> 标注：【事实】= 仓库/文件/命令可复核；【推断】= 基于证据的归纳；【提案】= 本 brief 定的目标值，待 S3b/S4 实现与 S6 实测；`[PLACEHOLDER]` = 未验证数值。

---

## 1. 结论（先读）

1. **一句话**：当前 v0.0.0 基线加权 **6.45 / 10**（外放门槛 7.0，**未达**）；差距几乎全在「模块化/系统可读性 = 3.0」——B2 的受击归因视觉层在现有 build 中**完全不存在**（0 个受击格高亮、0 个耐久点、0 个挡弹账本）。本 brief 用 **P0 × 4 + P1 × 2 + P2 × 2（合计 8 条）** 把「背包即护甲」的视觉增量写成可测合同；S3b/S4 完成后目标加权 **7.48 / 10** 且 P0=0。
2. **核心视觉命题**：把「子弹被背包格挡下」做成**一次 1.5 秒、三通道、零新色**的可归因事件——
   **世界层**（玩家处「挡下」浮字 + 朝向来袭方向的 MINT 弧）→ **HUD 受击提示条**（6×4 迷你格命中格 + 物品图标 + 物品名 + 耐久变化）→ **背包面板**（整个物品占格高亮 + 耐久点 + 正/背半区字标 + 底部反馈行）→ **结算「背包挡弹」账本**（挡下 N 发 / 损毁 M 件 + 损毁列表）。
3. **语义色（新增 0 个 hex，全部取自 `ui_theme.gd` / `items.gd` 既有常量）**：挡下 = `MINT #5fe3c0`；损毁 / 受损耐久 = `CORAL #ff6b5e`；完整耐久点 = `TEXT #f2ead8`；空耐久槽 = `BORDER #3b3a5e`。受伤红边（`hurt_flash`）**只属于 HP 扣减**：挡弹**不触发**红边、不震屏——否则「挡下」会被读成「挨打」。
4. **两个必须解决的冲突（P0-4）**：① `精良` 稀有度色 `#5fe3c0` 与 `MINT` 同值 → 命中态用「3.0px 边框（稀有度 1.0px）+ 填充 α 0.40±0.06（选中 0.20 / 普通 0.10）+ 16px 角标 + 1.5s 脉冲 + 反馈行」五重区分；② 守夜人三连发 0.12s 间隔内可连命 3 次 → toast 刷新取最新事件 + 「连挡 ×N」，损毁态覆盖挡下态。
5. **预算**：新增贴图 0 / 新 hex 0 / 新 CanvasItem 0 / 碎片 VFX ≤8 个每次；HUD 常驻 16.17% + 瞬时 toast 1.52% = 峰值 **17.69% ≤ 18.5%**；draw call max ≤280（基线 230）；性能沿用 S2 A4：avg ≥45.9 FPS、P95 ≤31.3ms。
6. **交接**：纯视觉绘制与参数 → `game-artist`（S3b：新 `scripts/hit_feedback.gd` + `ui_theme.gd` 常量 + 视觉摆拍 `after_s3b_*`）；数据接线 / 文案时序 / 工具与像素断言 → `game-engineer`（S4：`hud.gd` / `backpack_panel.gd` / `result_screen.gd` / `main.gd` / `inventory.gd` / `tools/screenshot_b2.gd` + `tools/check_b2_visual.py`）；S5 QA 独立跑断言；S6 独立复评（≥7.0 且 P0=0 才 APPROVE）。
7. **NOT ASSESSED**：1920×1080 实机缩放截图、细粒度动作帧（预备/受击/跟随）、真人 5 人盲测、B2 逻辑本身（尚未实现，`after_*` 待 S3b/S4/S5）。

---

## 2. 审查证据（真实 build · 三遍看 + 量化）

### 2.1 看了什么（全部来自既有真实 GPU 截图 / 视频，非 mockup）

| 证据（`docs/team/v0.1.0/shots/`） | 原文件 | 看什么 |
| --- | --- | --- |
| `before_02_map_1280x720.png` | `docs/shots/02_map_1280x720.png` | 行动 HUD 六面板、场景底色、区域名 |
| `before_04b_combat_1280x720.png` | `docs/shots/04b_combat_1280x720.png` | 交火：玩家（奶油+薄荷）/ 3 敌（珊瑚/琥珀/紫）、曳光、瞄准线 |
| `before_04b_combat_25pct.png` | 同上缩 320×180 | 25% 缩略：玩家/敌人/血条仍可辨 |
| `before_04b_combat_silhouette.png` | 亮部阈值 >120 → 黑 | 剪影/明度分离：玩家与敌人、HUD 亮部脱离暗底 |
| `before_05_backpack_1280x720.png` | `docs/shots/05_backpack_1280x720.png` | 6×4 网格、选中角标、右侧详情卡、底部三行 |
| `before_05_backpack_25pct.png` | 同上缩 320×180 | 25% 下背包面板占屏 46.4%，版块可辨；格内小字不可读（面板场景正常） |
| `before_05_backpack_silhouette.png` | 亮部阈值 >120 → 黑 | 选中角标 / 图标 / 文本亮部轮廓 |
| `before_05_backpack_grid_4x.png` | (270,162)-(520,330) ×4 | 4× 局部：切角 8px 格、稀有度边框、选中 MINT 角标、图标描边 |
| `before_07_result_success_1280x720.png` + `25pct` + `silhouette` | `docs/shots/07_result_success…` | 成功结算：左物资列 + 右回响结算 + 按钮 |
| `before_08_result_death_1280x720.png` | `docs/shots/08_result_death_1280x720.png` | 失败结算：遗失物资 + 遗失价值 |
| `/tmp/s3a_frames/f_01..10.jpg`（1fps 抽帧，montage） | `docs/extraction_demo.mp4`（1280×720 / 30fps / 300 帧 / 10.0s / 1.43MB，ffprobe 实测） | 动作粗检：行动开始 → 搜箱 → 交火 → 「击破 +1」浮字 → 背包 → 撤离倒计时 → 结算，均可读 |

### 2.2 量化（命令/公式可复核）

**WCAG 对比度**（前景 on 面板合成色 `#171623`，PIL + 相对亮度公式实算）：

| 前景 | 对比度 | 用途 |
| --- | ---: | --- |
| `TEXT #f2ead8` | **14.92:1** | 主文字 |
| `DIM #9b98b5` | **6.42:1** | 次文字（面板正文 / 提示） |
| `MINT #5fe3c0` | **11.26:1** | 主强调 / 成功 / 选中 |
| `CORAL #ff6b5e` | **6.39:1** | 危险 / 受击 / 遗失 |
| `AMBER #ffc978` | **11.81:1** | 预警 / 稀有偏暖提示 |
| 稀有度 `#9aa6c4` / `#5fe3c0` / `#ffb86b` / `#ff7aa8` | 7.34 / 11.26 / 10.48 / 7.32:1 | 物品稀有度 |
| `INK #14131f` on MINT 按钮 | **11.58:1** | 主按钮文字 |

→ 现有最低 **6.39:1 ≥ 4.5:1**；本 brief 新增文案全部落在上述 4 色内，天然 ≥4.5:1。

**覆盖率 / 几何（来自代码常量）**：

| 项 | 数值 | 来源 |
| --- | --- | --- |
| 行动 HUD 常驻 6 面板 | 149,008 px² = **16.17%** | `hud.gd`：318×94 + 318×64 + 160×78 + 212×140 + 318×82 + 318×96 |
| 背包面板 | 780×548 = 427,440 px² = **46.38%** | `backpack_panel.gd` `PANEL_RECT(250,86,780,548)` |
| 结算卡 | 860×592 = 509,120 px² = **55.24%** | `result_screen.gd` `CARD_RECT(210,64,860,592)` |
| 6×4 网格 | 起点 (282,174)，格 68，间距 6，切角 8 → 438×290；行交界 y=319 | `backpack_panel.gd` |
| 最小字号 | 11px（「[F] 开关」「背包中按 U 使用」等） | `hud.gd` |
| 点击区 | 背包按钮 112×40；结算按钮 292×58 / 236×58（均 ≥32px） | 代码 |
| 像素抽样 | 空格 `#222136`；面板底 `#141221`；详情卡 `#1b1a2e` | PIL 采样（05_backpack） |
| 既有瞬时面板 | announce 500×40 = 2.17%；extraction 460×74 = 3.69% | `hud.gd` |

### 2.3 基线 9 维评分（当前 build = v0.0.0）

| 维度 | 权重 | 当前 | 门槛 | 目标(S6) | 证据 |
| --- | ---: | ---: | ---: | ---: | --- |
| 轮廓/剪影 | 15% | 6.5 | 7.0 | 7.5 | 25% 缩略与 >120 亮部剪影下玩家/3 敌/血条可辨；角色屏上仅 ~40px，细节有限 |
| 色彩与明度 | 12% | 7.5 | 7.0 | 8.0 | WCAG 14.92 / 6.42 / 11.26 / 6.39 / 11.81；稀有度 7.32–11.26；紫暮色 + 薄荷强调统一 |
| 材质语言 | 10% | 6.5 | 7.0 | 7.0 | 纯矢量扁平 + INK 描边；9 图标形状/色相可区分；无纹理（一致但材质层次单一） |
| 光照与氛围 | 10% | 7.0 | 7.0 | 7.0 | SDF 手电软影 + 暮色（`stealth_01/08`）；本版不改 |
| 构图与镜头 | 10% | 7.0 | 7.0 | 7.5 | HUD 16.17%；背包 46.38%；结算 55.24%；屏幕中心 ±120px 无面板遮挡 |
| 角色与动画 | 15% | 6.5 | 7.0 | 7.0 | 1fps 抽帧 10 帧：移动/曳光/击破浮字/撤离倒计时可读；细粒度帧未抽 → 部分 NOT ASSESSED |
| UI 可读性 | 10% | 6.5 | 7.0 | 7.5 | 最低对比 6.39:1；最小字 11px；按钮 ≥40px；B2 新文案需 ≥11px 且 ≥4.5:1 |
| 风格统一性 | 8% | 7.5 | 7.0 | 8.0 | 切角 8–16px 面板 + 同色板 + 同描边 + 系统 CJK 字体；本版新增 0 hex |
| 模块化/系统可读性 | 10% | **3.0** | 7.0 | 8.0 | **B2 反馈层缺失**：无命中格高亮 / 无耐久 / 无半区 / 无挡弹账本（本 brief 的 P0 即为此立） |
| **加权分** | **100%** | **6.45** | **7.0** | **7.48** | 当前 < 7.0 → 未达外放线；目标 ≥7.0（S6 实测为准） |

> 口径：锚点 1–2 不可用 / 3–4 原型 / 5–6 可玩 demo / 7–8 可外放 / 9–10 标杆。当前 6.45 = 可玩 demo 偏上；「系统可读性 3.0」是唯一不及格项。

---

## 3. Design Contract（本版美术合同 · 可逐条复核）

### 3.1 产品 / 玩家 / 场景

| 项 | 内容 |
| --- | --- |
| 产品 | 2D 俯视角单机 PvE「搜打撤」vertical slice；单局 5 分钟；1280×720 键鼠 |
| 玩家 | U1 碎片时间 PvE 独狼（阿澈）+ U3 背包整理/构筑分享者（小鹿）【S2 §7.1，推断人设】 |
| 本版唯一变量 | B2 背包即护甲：6×4 背包格成为受击体积（S2 §8.1）——本 brief 只做**视觉表达**，不改判定/数值 |
| 体验支柱 | ① 每一发子弹都能被解释 ② 装包是有代价的取舍 ③ 10 秒 GIF 可感知 + 30 秒可教 |
| 成功一句话 | 「我的背包就是我的护甲——装什么、放哪格，决定我哪里中弹。」 |

### 3.2 最高频流程（B2 视觉路径）

```
弹丸命中玩家 → S4 判定：扫描受击半区（行 0–1 正 / 行 2–3 背）
  ├─ 挡下（耐久 -1）→ 世界层：「挡下」浮字(MINT 15) + 朝向入射的弧(半径 26, 0.22s)
  │                   → HUD；(24,566,318,44) toast 1.5s：迷你格命中格点亮(MINT) + 图标 + 「挡下 · 物品名」+ 「耐久 a→b」
  │                   → 背包（若 1.5s 内打开）：整件占格高亮 + 命中格最亮 + 反馈行「挡下 · 物品名 耐久 a→b」
  └─ 耐久 0 → 损毁：世界层「损毁」浮字(CORAL 15) + 环(半径 30, 0.30s) + 碎片 ×8
                      → HUD toast 切损毁态(CORAL)：迷你格亮损毁前占格 + 「损毁 · 物品名」+ 「已从背包移除」
                      → 背包：0.5s CORAL 碎裂 + 反馈行「物品名 损毁！」
                      → 物品从背包移除（占格立即变空）
结算（成功/失败）→ 左列底部「背包挡弹」账本：挡下 N 发 · 损毁 M 件 + 损毁列表（名 ×数量（价值 回响））
```

### 3.3 领域对象与既有几何（不改的坐标，全部【事实】）

| 对象 | 既有定义 | 出处 |
| --- | --- | --- |
| 背包面板 | `PANEL_RECT(250,86,780,548)` 切角 16，边框 `(0.37,0.89,0.75,0.55)` 1.8px | `backpack_panel.gd` |
| 6×4 网格 | `GRID_ORIGIN(282,174)`，`CELL=68`，`GAP=6`，切角 8；格 (c,r) 左上 = (282+74c, 174+74r) | 同上 |
| 空格 | 填充 `#222136`，边 `#2a2942` 1.5px | 同上 |
| 占用格 | 稀有度色填充 α 0.10（选中 0.20），边 α 0.42（选中 0.85）+ 图标 `rect.grow(-10)` + 堆叠「×N」14px 右下 | 同上 |
| 选中 | MINT 角标（长 12，宽 2.5，`rect.grow(2)`）；空格外框 MINT 2.5px | 同上 |
| 详情卡 | `DETAIL_RECT(744,168,268,380)`；名称 212 / 稀有度 238 / 单价 260 / 持有 280 / 分隔线 300 / 说明 324 / 正文 346 | 同上 |
| 底部信息 | 已用 508（16px）/ 操作 536（13px）/ 小提示 572（12px）/ 反馈行 604（15px） | 同上 |
| HUD 六面板 | 任务 (24,14,318,94)；潜行 (24,118,318,64)；计时 (560,14,160,78)；小地图 (1048,14,212,140)；生命 (24,618,318,82)；弹药 (938,604,318,96) | `hud.gd` |
| 受伤红边 | 四边 22px，`CORAL(1.0,0.36,0.32)` α 0.42×`hurt_flash`，衰减 2.4/s | 同上 |
| 浮动字 | `fx.add_float(pos, text, color, size, vy)` 0.85s；受伤用 `player.pos+(0,-26)`、CORAL 17 | `fx.gd` / `main.gd` |
| 弧 / 环 / 火花 | `add_arc(pos, angle, spread, radius, color, width, dur)`；`add_ring(pos, radius, color, width, dur)`；`spawn_sparks(pos, dir, color, count, speed)` | `fx.gd` |
| 结算卡 | `CARD_RECT(210,64,860,592)`；左列 x=250 行 262 起每行 38（412×32，最多 7 行，超出「另有 N 项」）；右列 `(692,232,338,320)`；按钮 `(238,568,292,58)` / `(550,568,236,58)` | `result_screen.gd` |
| 色板 | 见 §2.2；稀有度 4 色在 `items.gd RARITY_COLORS`（不在 `ui_theme.gd`） | `items.gd` |

### 3.4 主动视觉决策（密度 / 层级 / 节奏 / 材质 / 交互）

| 决策 | 内容 |
| --- | --- |
| **密度** | 交火中**不加常驻面板**：仅在命中后 1.5s 内出现 1 条 318×44 toast（1.52% 屏），超时即消失；6×4 常驻迷你格属 N12（v0.2 候选）本版不做。 |
| **层级（同屏优先级）** | ① 受伤红边（仅 HP 扣减）→ ② 命中格高亮（背包）/ 受击 toast（HUD）→ ③ 选中角标 → ④ 稀有度边框 → ⑤ 普通格。档位重叠时：命中 > 选中 > 稀有度 > 普通。 |
| **节奏** | 事件瞬时发生、**1.5s 必消失**、无二次点击；高亮 = 保持 1.1s（填充 α 0.40↔0.46，2.5Hz 呼吸）+ 0.4s 线性淡出；toast 保持 1.25s + 0.25s 淡出；碎裂 0.5s；一切复用既有 20Hz HUD 重绘（1.5s = 30 帧）。 |
| **材质** | 0 新贴图、0 新 hex；沿用扁平矢量 + INK 描边 + 切角面板；新元素只用色块/线段/既有图标（`item_art.gd`），不加渐变/发光/阴影（除既有 `draw_panel_shadow` 规则）。 |
| **交互 / 层序** | 挡弹**不触发** `hurt_flash`、不震屏（震屏只属于受伤与击毁）；「挡下」浮字锚点 `player.pos+(0,-26)`（与受伤「-N」同位，形成「挡下 vs -9」对照）；toast 不占屏幕中心 ±120px；三连发刷新 timer 并显示「连挡 ×N」。 |

### 3.5 新视觉规格（4 模块 + 首局文案；全部【提案】数值，S3b/S4 照此实现）

#### A. 世界层（`fx.gd` 既有池，S4 接线）

| 事件 | 调用 | 参数 |
| --- | --- | --- |
| 挡下 | `fx.add_float` | `player.global_position + Vector2(0,-26)`，文本「挡下」，`UI.MINT`，size **15**，vy −30（默认） |
| 挡下 | `fx.add_arc` | `player.global_position`，角度 = `(来源位置 − 玩家位置).angle()`，spread **1.0 rad**，radius **26.0**，`UI.MINT`，width **4.0**，dur **0.22** |
| 损毁（同一次命中） | `fx.add_float` | `player.global_position + Vector2(0,-46)`，文本「损毁」，`UI.CORAL`，size **15** |
| 损毁 | `fx.add_ring` | `player.global_position`，radius **30.0**，`UI.CORAL`，width **2.5**，dur **0.30** |
| 损毁 | `fx.spawn_sparks` | `player.global_position`，方向 `−入射方向`，`UI.CORAL`，count **8**，speed **160.0** |
| 未挡下（HP 扣减） | 保持现状 | `-N` 浮字 CORAL 17 + `hud.hurt_flash = 1.0` + 震屏 0.3（不得新增到挡弹） |

#### B. HUD 受击提示条（toast，`hud.gd` `_draw` 追加；节点/CavasItem 不新增）

| 元素 | 规格 |
| --- | --- |
| 面板 | `Rect2(24, 566, 318, 44)`，切角 8，填充 `Color(0.07,0.065,0.12,0.94)`，边框 1.5px：挡下 `Color(0.37,0.89,0.75,0.85)`；损毁 `Color(1.0,0.42,0.37,0.85)`。与生命面板 (24,618) 留 8px；与底部提示 (396..884) 水平不重叠 |
| 6×4 迷你格 | 原点 `(38, 574)`，格 **6×6**，间距 **2**（pitch 8）→ 46×30；空格 `#2a2942`；占用格 = 稀有度色 α 0.45；**命中格**（扫描到的第 1 格）= 挡下 `#5fe3c0` 实心 / 损毁 `#ff6b5e` 实心；损毁时其余占格 = CORAL α 0.55 |
| 图标 | `ItemArt.draw_icon(id, Rect2(92, 577, 22, 22))` |
| 主行 | x=122，基线 y=588，**14px bold**：挡下「挡下 · 物品名」`UI.MINT`；损毁「损毁 · 物品名」`UI.CORAL` |
| 次行 | x=122，基线 y=603，**11px**：挡下「耐久 a→b」`UI.DIM`；损毁「耐久 a→0 · 已从背包移除」`UI.DIM` |
| 连挡 | 同一 1.5s 窗口内第 2 次起：右对齐 `Rect2(230, 570, 100, 18)`，12px bold MINT「连挡 ×N」（N 为该窗口内挡下次数的整数） |
| 时长 | 总 **1.5s**（保持 1.25s + 淡出 0.25s）；新事件重置计时；损毁态优先于挡下态；窗口结束清零连挡计数 |
| 触发边界 | 只在挡下/损毁时出现；未挡下（扣 HP）**不出现** toast |

#### C. 背包面板（`backpack_panel.gd` `_draw` 追加；数据由 S4 传入）

| 元素 | 规格 |
| --- | --- |
| 命中高亮（1.5s） | 画在占用物品与选中之后、反馈文字之前。整件外框：物品占格外包 `rect` 切角 8 折线，**3.0px** `Color(0.37,0.89,0.75,a)`；**扫描命中格**填充 `Color(0.37,0.89,0.75, 0.40+0.06·sin(2π·2.5·t))`；同物品其余占格填充 `Color(0.37,0.89,0.75, 0.28·a)`；角标 `draw_corner_ticks(rect.grow(3.0), MINT·a, 16.0, 2.5)`。包络 `a(t)`：t∈[0,1.1]→1.0；t∈(1.1,1.5]→`1−(t−1.1)/0.4`；t≥1.5 移除。**扫描命中格 = S2 §8.2 扫描到的第 1 格**（2×1 物品例：col4 扫描 → 高亮 col4 最亮、col5 次亮） |
| 耐久点（常显） | 每个物品条目在**外包 rect 左下**：原点 `(rect.x+6, rect.end.y−10)`，点 **4×4**，间距 **2**，数量 = 当前耐久（1..4，`max(1,占格数)`，S2 §8.2）：完整 `#f2ead8`；**受损**（当前 < 上限，剩余点）`#ff6b5e`；空槽 `#3b3a5e`。1×1 物品 1 点、2×1 两点、2×2 四点；在图标之后绘制 |
| 半区字标 | 网格左侧栏：11px bold `UI.DIM`「正」`(258, 212)`、「背」`(258, 360)`；行 1|2 之间分隔线 `(282,319)→(720,319)`，1px `Color(0.6,0.58,0.8,0.30)` |
| 底部提示行（替换 y=572 原句） | `(282, 572)` 12px `Color(0.62,0.6,0.76,0.9)`：「小提示：打开背包时世界暂停 · 受击半区：行 0–1 正 / 行 2–3 背」 |
| 反馈行（复用 `set_feedback`） | `(282, 604)` 15px bold，时长 **1.5s**：挡下「挡下 · 物品名 耐久 a→b」`UI.MINT`；损毁「物品名 损毁！」`UI.CORAL` |
| 损毁碎裂（0.5s） | 物品被移除后，在其原外包 rect 上：CORAL 2.5px 外框 + 8 条从中心向外 10px 的 CORAL 2px 碎片线（每 45° 一条）+ 原图标 α 0.8→0 淡出；与反馈行同步开始 |
| 详情卡耐久 | 新增行：`(870, 302)` 12px `UI.DIM`「耐久 a / b」；右侧 pips **6×6**、间距 2、右缘 x=996、y=292..298（同色规则）；分隔线 y 300→**322**；「说明」324→**346**；正文 346→**368**；其余不动 |
| 恢复规则 | 1.5s 后高亮/反馈行消失，被击中物品的常规显示（稀有度边/填充）恢复；被选中且同时受击时：命中 > 选中（> 见 P0-4） |

#### D. 结算「背包挡弹」账本（`result_screen.gd`；成功/失败两屏都显示）

| 元素 | 规格 |
| --- | --- |
| 账本带 | `Rect2(250, 496, 412, 60)`，切角 8，填充 `Color(0.37,0.89,0.75,0.06)`，边框 1.0px `Color(0.37,0.89,0.75,0.40)`；底 556 与按钮顶 568 留 12px |
| 标题 | `(264, 519)` 12px bold `UI.MINT`「背包挡弹」 |
| 摘要 | 右对齐 `Rect2(380, 503, 268, 22)` 14px bold：「挡下 N 发」`UI.MINT`（N=0 用 `UI.DIM`）+「 · 」DIM +「损毁 M 件」`UI.CORAL`（M=0 用 DIM） |
| 损毁列表 | `(264, 543)` 12px `UI.DIM`：`损毁：便携示波器 ×1（168 回响） · 急救凝胶 ×3（78 回响）`；最多 2 项，超出追加 ` …另有 K 件`；M=0 →「本局没有物品被击毁」；N=0 且 M=0 → 摘要全 DIM +「本局背包没有替你挡下子弹」 |
| 物资列表腾位 | 左列物资行上限 **7 → 6**（行 262 起每行 38，行 5 底 484 < 账本顶 496）；`list.size()>6` 时在左列表头右侧 `Rect2(480, 230, 182, 24)` 右对齐 12px `UI.DIM`「另有 N 项」；行样式/宽度/图标不变 |
| 数据来源 | `run_info["b2"] = {"blocked": int, "destroyed": [{"id","count","value"}]}`（S4 在 `main.gd _finish_run` 写入；成功/失败都写） |

#### E. 首局文案（P1-2；S4 接线）

| 时机 | 文案 | 时长 / 样式 |
| --- | --- | --- |
| 开局 t=0.0s | 「背包格会替你挡子弹 · 受击先打最靠边的物品格」 | `hud.announce(…, UI.MINT, 3.2)`（沿用 17px / 面板 390,120,500,40） |
| 开局 t=3.2s | 原句「行动开始 · 搜刮补给箱，或撑到 01:30 激活撤离点」 | `hud.announce(…, UI.MINT, 3.2)`（不删） |

### 3.6 禁止的通用默认

- 禁止新造第 5 个强调色、禁止新 hex（语义全部复用 MINT/CORAL/TEXT/BORDER/DIM/AMBER/INK + 稀有度 4 色）。
- 禁止用全屏闪光 / 震屏 / 红边表达「挡下」——红边与震屏只属于 HP 扣减与击毁。
- 禁止在 HUD 常驻显示 6×4 背包小格（只允许 1.5s 瞬时 toast；常驻 = N12，v0.2 候选）。
- 禁止把 toast 放在屏幕中心 ±120px 或遮挡准星/提示/播报既有区域。
- 禁止 emoji、新图标字体、新字体族；物品图标只用 `item_art.gd`。
- 禁止字号 <11px、对比度 <4.5:1、点击区 <32px。
- 禁止改变既有面板位置/尺寸/交互键位与暂停语义。
- 禁止改 B2 判定/数值（耐久公式、半区、扫描序）——美术只表达 S2 给定状态。
- 禁止要求二次点击的「确认」或超过 1.5s 的提示驻留。

### 3.7 可观察验收条件（每条可测）

1. 挡弹后 ≤0.1s：HUD 迷你格命中格为 `#5fe3c0` 实心（3×3 均值 G ≥180、G−R ≥80）；世界层玩家上方出现 MINT 像素簇；红边区域 CORAL 像素 = 0。
2. 挡弹后 1.6s：toast 区域不再有 MINT 命中格（G−R < 40）；背包高亮消失、恢复常规稀有度显示。
3. 背包命中态：物品外包边框 3.0px `#5fe3c0`（沿顶边垂直扫描连续 MINT 像素 3±1）；命中格填充 G−R ≥45；同件其他占格 G−R ∈ [25,44]。
4. 耐久点：2×1 未受损 2 点 `#f2ead8`；受 1 击后 1 点 `#ff6b5e` + 1 空槽 `#3b3a5e`；详情卡「耐久 1 / 2」+ 右对齐 2 点同规则。
5. 半区：「正」/「背」字标在 `(258,212)` / `(258,360)` 渲染（字标框内 DIM 像素 ≥10）；分隔线 y=319。
6. 损毁：t≈0.15s 原占格出现 CORAL 像素 ≥400 且反馈行 CORAL 文本 ≥100 px；t≈0.6s 占格恢复为空格 `#222136`、物品条目从背包移除。
7. 结算：账本带内「挡下 N 发 · 损毁 M 件」与 `demo_b2_get_block_log()` 数值一致；损毁列表 ≤2 项且与 destroyed 列表一致；7 件物资时只画 6 行 + 「另有 1 项」。
8. 语义：0 新 hex；挡弹帧 `hud.hurt_flash == 0`；命中边框 3.0px > 选中 2.5px > 稀有度 1.0px；命中填充 α 0.40–0.46 > 选中 0.20 > 普通 0.10。
9. 预算/性能：HUD 常驻+toast 峰值 ≤18.5%；`perf.json` avg ≥45.9、P95 ≤31.3ms、dc max ≤280；新 CanvasItem 0。
10. 可教：开局 0.0s 出现 B2 文案 3.2s，随后原行动文案 3.2s；背包底部提示行含半区说明。

---

## 4. P0（fail-closed：任一红 → S6 REJECT）

### P0-1：交火中（背包关闭）挡弹/损毁零反馈——无法归因

- **问题**：玩家在交火中被弹丸命中、背包物品挡下时，现有 build 没有任何「挡下」视觉（与 HP 扣减不可区分）；1.5s 内说不出「哪一格中弹」。违背支柱①与 H4。
- **证据**：`before_04b_combat_1280x720.png` 只有受伤红边 + `-N` 浮字（`main.gd _on_player_hurt`）；`hud.gd` 无挡弹相关绘制；`fx.gd` 无挡弹调用；全仓 `grep -rn "挡下\|block" scripts/` 无 B2 视觉实现【事实】。
- **根因**：B2 判定与反馈层尚未实现（S2 本版才立项，`visual_delta=true`）；HUD/世界层无「挡下」通道。
- **改法（参数）**：按 §3.5-A + §3.5-B 实现——世界层：`add_float("挡下", MINT, 15, 锚点 (0,−26))` + `add_arc(radius 26, spread 1.0, width 4, 0.22s, 角度=入射方向)`；损毁追加 `add_float("损毁", CORAL, 15, (0,−46))` + `add_ring(30, CORAL, 2.5, 0.30)` + `spawn_sparks(8, 160)`。HUD toast `Rect2(24,566,318,44)`：6×4 迷你格（原点 (38,574)、格 6、间距 2）、图标 22px `(92,577)`、主行 14px bold `(122,588)`、次行 11px `(122,603)`、连挡「连挡 ×N」12px、时长 1.5s（1.25s 保持 + 0.25s 淡出）、损毁优先、复用 20Hz 重绘。**挡弹不置 `hurt_flash`、不震屏**。S3b 在 `scripts/hit_feedback.gd` 提供纯绘制函数；S4 在 `main.gd` 命中路径接线。
- **验收（指标 + 阈值 + 复现命令 + 证据路径）**：
  - 指标 V1：`after_b2_block_hud_1280x720.png` 迷你格命中格中心 (41,577) 3×3 均值 G ≥180 且 G−R ≥80；玩家屏幕中心 ±(90,60) 内 MINT 像素 ≥250；红边带 `(0,0,1280,22)` CORAL 像素 = 0。
  - 指标 V2：`after_b2_block_hud_after16_1280x720.png`（命中后 1.6s）(41,577) 3×3 均值 G−R < 40。
  - 命令：`godot --path godot-extraction-raid --resolution 1280x720 -s tools/screenshot_b2.gd && python3 godot-extraction-raid/tools/check_b2_visual.py` → 末行 `B2_VISUAL_OK checks=K failures=0`（含 V1、V2）。证据路径：`godot-extraction-raid/docs/team/v0.1.0/shots/after_b2_block_hud_1280x720.png`、`…/after_b2_block_hud_after16_1280x720.png`。

### P0-2：背包面板无命中格高亮、无耐久、无半区、无损毁反馈

- **问题**：打开背包（Tab）看不出哪一格/哪件物品在挡弹，也看不到物品还剩几次耐久、正面/背侧半区是哪两行；物品被打碎后无「碎裂/移除」反馈。违背 H4「0 次不知道哪格中弹」与 S2 A6。
- **证据**：`before_05_backpack_1280x720.png` + `before_05_backpack_grid_4x.png`：只有选中角标与稀有度边；`backpack_panel.gd` `_draw` 无耐久/半区/受击绘制；`items.gd` 无耐久字段【事实】。
- **根因**：耐久/受击状态未进入视觉层；背包只表达「占格+稀有度+选中」三态。
- **改法（参数）**：按 §3.5-C 实现——① 命中高亮（1.5s，包络 a(t)：1.1s 保持 + 0.4s 淡出）：外包 rect 3.0px MINT 边 + 角标 `grow(3)` 长 16 宽 2.5 + 扫描命中格填充 `MINT α 0.40+0.06·sin(2π·2.5·t)` + 同件其余占格 `MINT α 0.28·a`；② 耐久点：外包 rect 左下 `(rect.x+6, rect.end.y−10)`，4×4、间距 2，满 `#f2ead8` / 受损剩余 `#ff6b5e` / 空槽 `#3b3a5e`；③ 半区：「正」`(258,212)`、「背」`(258,360)` 11px bold DIM + 分隔线 y=319；④ 底部提示行替换为「小提示：打开背包时世界暂停 · 受击半区：行 0–1 正 / 行 2–3 背」；⑤ 反馈行 `(282,604)` 15px bold 1.5s；⑥ 损毁 0.5s 碎裂（CORAL 外框 2.5px + 8 条 10px 碎片线 + 图标 α 0.8→0）；⑦ 详情卡新增「耐久 a / b」`(870,302)` + 右缘 pips 6×6 `(…, 292..298)`，分隔线 322 / 说明 346 / 正文 368。S3b 纯绘制函数，S4 传状态。
- **验收**：
  - 指标 V3：`after_b2_block_backpack_1280x720.png`：顶边 (350..356,175) 3px 均值 = MINT（G ≥180、G−R ≥80）且沿 x=353 自 y=170 向下连续 MINT 像素 3±1；填充采样 (292,184) G−R ≥45；同件另一格 (366,184) G−R ∈ [25,44]。
  - 指标 V4：同图 (290,234) = 受损 CORAL（R ≥200、R−G ≥60）；(296,234) = 空槽 `#3b3a5e`（±20/通道）；`after_b2_full_backpack_1280x720.png` (290,234)/(296,234) 均为 `#f2ead8`；详情区 (976..998, 290..300) 存在 CORAL 像素 ≥20。
  - 指标 V5：同图 (256,198,20,20) 与 (256,346,20,20) 各 DIM 像素 ≥10；y=319 行 (282..720) 平均亮度高于 y=316 行 ≥8/255。
  - 指标 V6：`after_b2_destroy_backpack_1280x720.png`（t≈0.15s）原占格区 (282..424,174..242) CORAL 像素 ≥400、反馈行区 (282..702,588..610) CORAL 像素 ≥100；`after_b2_destroy_after06_backpack_1280x720.png`（t≈0.6s）(292,184) = `#222136` 空格且 `demo_b2_get_layout()` 不含 scope_mini。
  - 命令：`godot --path godot-extraction-raid --resolution 1280x720 -s tools/screenshot_b2.gd && python3 godot-extraction-raid/tools/check_b2_visual.py` → `B2_VISUAL_OK checks=K failures=0`（含 V3–V6）。证据：`…/shots/after_b2_block_backpack_1280x720.png`、`…/after_b2_block_backpack_4x.png`（由同一帧裁 `(270,162)-(520,330)` ×4）、`…/after_b2_full_backpack_1280x720.png`、`…/after_b2_destroy_backpack_1280x720.png`、`…/after_b2_destroy_after06_backpack_1280x720.png`。

### P0-3：结算页无「背包挡弹」账本（成功/失败两屏）

- **问题**：结算只有物资/回响账，没有「挡下 N 发 / 损毁 M 件」与本局损毁列表——「装包有没有用」在局外无回想钩子，违背 S2 §8.2 规则 5 与 A6。
- **证据**：`before_07_result_success_1280x720.png`、`before_08_result_death_1280x720.png`：左列物资行到 y≈538 用满、右列回响结算 232..552 用满；`result_screen.gd` 无挡弹字段；`main.gd _finish_run` 的 `run_info` 无 b2 字段【事实】。
- **根因**：结算数据结构与版式均无本版新增的「防御账本」位置。
- **改法（参数）**：按 §3.5-D：左列底部固定账本带 `Rect2(250,496,412,60)`（填充 `MINT α 0.06`、边框 `MINT α 0.40` 1px、切角 8）；标题 12px bold MINT「背包挡弹」`(264,519)`；摘要右对齐 `Rect2(380,503,268,22)` 14px bold「挡下 N 发 · 损毁 M 件」（MINT / DIM / CORAL 分段）；损毁列表 `(264,543)` 12px DIM「损毁：物品名 ×数量（价值 回响） · …」最多 2 项、超出「…另有 K 件」；左列物资行上限 7→6，超出时在 `Rect2(480,230,182,24)` 右对齐「另有 N 项」；成功/失败都用同一账本带。S4 在 `_finish_run` 写 `run_info["b2"] = {"blocked", "destroyed"}`；S3b 提供账本绘制函数。
- **验收**：
  - 指标 V7：`after_b2_result_success_ledger_1280x720.png`：账本带区 (250..662,496..556) MINT 文本像素（标题+摘要）≥150、CORAL 文本像素（损毁摘要+列表）≥60；摘要数字 == `demo_b2_get_block_log()` 的 `blocked` / `destroyed.size()`；列表文本含每个损毁物品名（S5 用同一 demo 断言 + 目测一致）。
  - 指标 V8：`after_b2_result_death_ledger_1280x720.png` 同样存在账本带且数值一致（阵亡局也记账）。
  - 指标 V9：`after_b2_result_7items_1280x720.png`：物资列表只有 6 行（y 490..496 无文字像素：该带平均亮度与账本填充差 ≤6/255），表头右侧 (480..662,230..254) DIM 像素 ≥40（「另有 1 项」），账本带不被遮挡。
  - 命令：`godot --path godot-extraction-raid --resolution 1280x720 -s tools/screenshot_b2.gd && python3 godot-extraction-raid/tools/check_b2_visual.py` → `B2_VISUAL_OK checks=K failures=0`（含 V7–V9）。证据：`…/shots/after_b2_result_success_ledger_1280x720.png`、`…/after_b2_result_death_ledger_1280x720.png`、`…/after_b2_result_7items_1280x720.png`。

### P0-4：语义色 / 视觉层级会与「选中、精良稀有度、受伤红边」混淆

- **问题**：`精良` 稀有度色 = `#5fe3c0` = `MINT`；选中也用 MINT 角标；受伤红边用 CORAL。若不规定层级与量化区分，「挡下高亮」会被读成「选中/精良」，「损毁」会被读成「挨打」，直接破坏「每一发子弹都能被解释」。
- **证据**：`items.gd RARITY_COLORS[1] = #5fe3c0`；`backpack_panel.gd` 选中 MINT 2.5px 角标 + 填充 α 0.20 + 边 α 0.85 2.0px；`hud.gd` 受伤红边 `CORAL(1.0,0.36,0.32)` α 0.42；`main.gd _on_player_hurt` 置 `hurt_flash=1.0`【事实】。
- **根因**：单一强调色承担多重语义，且缺少「同屏优先级 + 几何/透明度差」的硬规则。
- **改法（参数）**：
  1. **色义表（新增 0 hex）**：挡下 = `#5fe3c0`；损毁 / 受损耐久 = `#ff6b5e`；完整耐久 = `#f2ead8`；空槽 = `#3b3a5e`；受伤 = 既有红边（仅 HP 扣减）。
  2. **层级硬规则**：命中 > 选中 > 稀有度 > 普通；命中态**覆盖**稀有度着色（不论稀有度，边框一律 MINT 3.0px、扫描格填充 `MINT 0.40±0.06`、其余占格 `MINT 0.28`、角标 16px/2.5 `grow(3)`）；选中为 2.5px 角标 12px `grow(2)` + 填充 0.20；稀有度边 1.0px（选中 2.0px）。
  3. **受伤隔离**：挡弹路径**不得**调用 `player.take_damage`/`hud.hurt_flash`/`_add_shake`；红边带仅由 HP 扣减点亮（挡弹帧 `hud.hurt_flash == 0`）。
  4. **连发/连击**：同一 1.5s 窗口内多次挡弹 → toast 取最新事件 + 「连挡 ×N」；损毁态覆盖挡下态；连续两次不同物品各按最新事件显示（不叠两条 toast）。
  5. **暂停语义**：toast/背包高亮计时器挂在 ui_layer 侧（ALWAYS），世界暂停（Tab）时继续计时；不得挂在 world 下冻结。
- **验收**：
  - 指标 V10：`git diff` 新增视觉代码中 hex 字面量 ∈ 既有白名单（`ui_theme.gd` / `items.gd` / 既有 `Color(...)` 白名单），**新增 hex = 0**：`git diff -- godot-extraction-raid/scripts/ | grep '^+' | grep -o 'Color("[0-9a-fA-F]\{6\}"' | sort -u` → 空或全部属于白名单。
  - 指标 V11：`after_b2_block_hud_1280x720.png` 四边红边带 `(0,0,1280,22)` 内 CORAL 像素（R−G ≥ 100）占比 = 0；并 `demo_b2_get_last_hit().hurt_flash == 0`（S4/S5 逻辑断言）。
  - 指标 V12：`after_b2_block_backpack_1280x720.png`（selected_index=0 即被命中物品本身）沿 x=353 的 MINT 边宽 3±1 px（> 选中 2.5 > 稀有度 1.0），(292,184) G−R ≥45（> 选中格 0.20 的实测 G−R ≈ 22–30）。
  - 命令：`git diff -- godot-extraction-raid/scripts/ | grep '^+' | grep -o 'Color("[0-9a-fA-F]\{6\}"' | sort -u; python3 godot-extraction-raid/tools/check_b2_visual.py` → `B2_VISUAL_OK checks=K failures=0`（含 V10–V12）。证据：`…/shots/after_b2_block_hud_1280x720.png`、`…/shots/after_b2_block_backpack_1280x720.png`、`…/shots/after_b2_block_backpack_4x.png`。

---

## 5. P1 / P2（品质线与打磨）

### P1-1：性能 / 预算守门（新增视觉不得拖慢交火）

- **问题**：新增 20Hz toast、命中格脉冲、碎裂与账本绘制；基线 P95 28.46ms 距上限 33.33ms 仅 4.87ms，dc max 230 距 280 仅 50 余量。
- **证据**：`docs/perf.json`：raid avg 51.04 / P95 28.46ms / dc avg 200.2 / max 230 / 节点 117 / loadavg 6.57【事实】；S2 A4 阈值 avg ≥45.9、P95 ≤31.3ms。
- **根因**：预算余量小；若新增 CanvasItem/每帧重绘/粒子会破线。
- **改法（参数）**：新 CanvasItem = **0**（全部画进既有 `hud._draw` / `backpack_panel._draw` / `result_screen._draw` / `fx` 池）；toast 复用 HUD 20Hz 重绘、仅在激活时多画 1 矩形 + 24 小格 + 1 图标 + 2 行字；碎片每次 ≤8、寿命 0.22–0.42s；账本只在结算静态页；背包面板既有逐帧重绘不变。
- **验收**：V13：`godot --path godot-extraction-raid --resolution 1280x720 -s tools/perf_extraction.gd` → `docs/perf.json`：`raid.fps_avg ≥ 45.9`、`raid.frame_ms_p95 ≤ 31.3`、`raid_draw_calls.max ≤ 280`、`node_count ≤ 117`（新节点 0）、记录 loadavg。V14：HUD 常驻 16.17% + toast 1.52% = 17.69% ≤ 18.5%（`hud.gd` 矩形和算式复核）。

### P1-2：首局 30 秒可教（开局文案 + 背包半区提示）

- **问题**：玩家开局只听到「行动开始 · 搜刮补给箱…」，没有任何关于「背包格挡子弹」的提示；背包底部提示只讲暂停。
- **证据**：`main.gd:463` 开局 `hud.announce("行动开始 · 搜刮补给箱，或撑到 01:30 激活撤离点", UI.MINT, 3.2)`；`backpack_panel.gd` y=572 原句只讲暂停【事实】；S2 §8.4 onboarding 要求 30s 内引入核心动词。
- **根因**：onboarding 文案未随 B2 更新。
- **改法（参数）**：按 §3.5-E：开局 0.0s 播「背包格会替你挡子弹 · 受击先打最靠边的物品格」3.2s（MINT 17px，沿用面板 390,120,500,40，文本 ~357px < 500）；3.2s 后接原句 3.2s（不删）；背包底部提示行替换为「小提示：打开背包时世界暂停 · 受击半区：行 0–1 正 / 行 2–3 背」（12px，~360px < 438px 网格宽）。
- **验收**：V15：`after_b2_raid_start_announce_1280x720.png`（t≈0.5s）announce 区 (390..890,120..160) MINT 文本像素 ≥300 且 (390,120,500,40) 面板存在；`after_b2_raid_start_announce_32_1280x720.png`（t≈3.5s）为原行动文案；背包截图 y=572 行 DIM/提示像素 ≥120。首操作 ≤60s、装包 <30s 由 S5/S7 计时验收。

### P2-1：玩家身上「背包」多边形挡弹闪白（因果强化）

- **问题**：世界层只有浮字/弧，「背包替你挡」的因果少了角色本体的落点。
- **证据**：`player.gd _draw` 背包多边形 `Vector2(-14,-6)…(-7,8)` 填 `#2b8f86`（相对朝向旋转绘制）【事实】。
- **改法（参数）**：S4 在 `player.gd` 加纯视觉变量 `pack_flash`（0.15s，挡弹时由 main 置 1.0，衰减 6.67/s）；`_draw` 背包多边形颜色 = `#2b8f86`.lerp(`#f2ead8`, pack_flash)；不改碰撞/判定。
- **验收**：V16：`after_b2_block_hud_1280x720.png` 玩家屏上 30×30 邻域内近白像素（R,G,B ≥200）≥ 20 个（对照 `before_04b_combat_1280x720.png` 同区域 = 0）。P2，不阻断放行，S6 目测 + 抽样。

### P2-2：账本上屏淡入 0.4s + 损毁条目 18px 图标（打磨）

- **问题**：静态账本与既有结算页 0.5s 重绘节拍不一致，损毁列表纯文字扫读慢。
- **证据**：`result_screen.gd _process` 前 0.5s 每次 `queue_redraw()`（`_t < 0.5`）；`ItemArt.draw_icon` 可按任意 rect 绘制【事实】。
- **改法（参数）**：账本带 alpha = `clamp(_t/0.4, 0, 1)` 作用于填充/边框/文字（ease-out）；损毁列表每条前置 18×18 图标 `(264, 528..546)`，文字起点 264→286；最多 2 条仍成立（每条约 150px）。
- **验收**：V17：`after_b2_result_success_ledger_1280x720.png`（`_t≥0.5`）账本完全不透明（摘要像素亮度与静态目标一致）；抽帧对比 `_t=0.1s` 时账本区平均亮度为终值的 20–40%。P2，不阻断放行。

---

## 6. 验收矩阵（指标 + 阈值 + 复现命令 + 证据路径）

**标准摆拍场景 L1**（`tools/screenshot_b2.gd` 固定；坐标 = 网格 (列,行) 左上）：

| 物品 | 数量 | 占格 | 左上 (col,row) | 占格像素 rect |
| --- | ---: | --- | --- | --- |
| `scope_mini` 便携示波器 | 1 | 2×1 | (0,0) | (282,174)-(424,242) |
| `medgel` 急救凝胶 | 3 | 1×1 | (2,0) | (430,174)-(498,242) |
| `signal_core` 蓝色信号芯 | 2 | 1×1 | (4,0) | (578,174)-(646,242) |
| `tape_reel` 母带磁带 | 2 | 1×1 | (0,2) | (282,322)-(350,390) |
| `master_plate` 主控母盘 | 1 | 2×2 | (2,2) | (430,322)-(572,464) |

- 正面（`from_dir = +aim_dir`）第 1 发 → 扫描到 `scope_mini` 的 **(col0,row0)**：挡下，耐久 2→1；第 2 发 → 耐久 1→0，`scope_mini` 损毁移除 + 连挡 ×2；第 3 发 → 下一个 `medgel`（×3）损毁。
- 背面（`from_dir = −aim_dir`）第 1 发 → 扫描 `master_plate` 的 **(col2,row3)**：耐久 4→3（pips 3 亮 1 槽）。
- demo API（S4 实现，名字为合同）：`demo_b2_set_layout(items)`、`demo_b2_fire_at_player(from_dir, damage) -> {blocked, cell, item_id, durability_before, durability_after, destroyed}`、`demo_b2_get_last_hit()`、`demo_b2_get_block_log() -> {blocked, destroyed:[{id,count,value}]}`。

**命令**：

```bash
# 基线（已跑，可复核；before_* 证据即来自这些命令的产物）
cd godot-extraction-raid
godot --path . --resolution 1280x720 -s tools/screenshot_extraction.gd   # EXTRACTION_SHOTS_OK count=9
godot --path . --resolution 1280x720 -s tools/screenshot_stealth.gd      # EXTRACTION_STEALTH_SHOTS_OK count=12
godot --headless --path . -s tools/smoke_extraction.gd                   # EXTRACTION_SMOKE_OK checks=286 failures=0
# 本 brief 的 after（S3b/S4 落地后；在仓库根目录执行）
godot --path godot-extraction-raid --resolution 1280x720 -s tools/screenshot_b2.gd   # 末行 EXTRACTION_B2_SHOTS_OK count=N
python3 godot-extraction-raid/tools/check_b2_visual.py                               # 末行 B2_VISUAL_OK checks=K failures=0
godot --path godot-extraction-raid --resolution 1280x720 -s tools/perf_extraction.gd # docs/perf.json
# S3b 视觉摆拍（纯视觉，无判定路径；S4 可保留或删除）
godot --path godot-extraction-raid --resolution 1280x720 -s tools/preview_b2_visual.gd  # 末行 EXTRACTION_B2_PREVIEW_OK count=N
```

> `tools/preview_b2_visual.gd` 为 S3b 可选视觉摆拍工具；**S6 以 `after_b2_*`（真实逻辑路径）为准**。

| ID | P0/P1/P2 | 指标 | 阈值 | 证据路径（`docs/team/v0.1.0/shots/`） | 复现命令 | Owner |
| --- | --- | --- | --- | --- | --- | --- |
| V1 | P0-1 | HUD 迷你格命中格 + 世界层 MINT 簇 + 红边=0 | (41,577) 3×3 均值 G≥180、G−R≥80；玩家 ±(90,60) MINT 像素 ≥250；红边 CORAL=0 | `after_b2_block_hud_1280x720.png` | screenshot_b2.gd + check_b2_visual.py | S3b/S4 |
| V2 | P0-1 | 1.5s 后 toast 消失 | (41,577) G−R < 40 | `after_b2_block_hud_after16_1280x720.png` | 同上 | S4 |
| V3 | P0-2 | 背包命中边 3px / 命中格最亮 | 顶边 3px MINT（3±1）；(292,184) G−R≥45；(366,184) G−R∈[25,44] | `after_b2_block_backpack_1280x720.png`、`after_b2_block_backpack_4x.png` | 同上 | S3b/S4 |
| V4 | P0-2 | 耐久点（受损/空槽/详情） | (290,234) CORAL；(296,234) 空槽；full 图两点 `#f2ead8`；详情 CORAL 像素 ≥20 | `after_b2_block_backpack_1280x720.png`、`after_b2_full_backpack_1280x720.png` | 同上 | S3b/S4 |
| V5 | P0-2 | 正/背字标 + 分隔线 | 两字标框各 DIM 像素 ≥10；y=319 较 y=316 亮 ≥8/255 | `after_b2_full_backpack_1280x720.png` | 同上 | S3b |
| V6 | P0-2 | 损毁碎裂 → 0.6s 后格空 | 0.15s CORAL ≥400 / 文本 ≥100；0.6s (292,184)=`#222136` 且 layout 无 scope_mini | `after_b2_destroy_backpack_1280x720.png`、`after_b2_destroy_after06_backpack_1280x720.png` | 同上 | S3b/S4 |
| V7 | P0-3 | 成功账本数值一致 | MINT 文本 ≥150 / CORAL 文本 ≥60；数值 == `demo_b2_get_block_log()` | `after_b2_result_success_ledger_1280x720.png` | 同上 | S3b/S4 |
| V8 | P0-3 | 失败账本同结构 | 同 V7 | `after_b2_result_death_ledger_1280x720.png` | 同上 | S3b/S4 |
| V9 | P0-3 | 7 件物资 → 6 行 + 另有 1 项 | y490..496 无文字；表头右 DIM 像素 ≥40 | `after_b2_result_7items_1280x720.png` | 同上 | S4 |
| V10 | P0-4 | 新增 hex = 0 | grep 输出为空或全白名单 | `git diff` | `git diff -- …/scripts/ \| grep '^+' \| grep -o 'Color("[0-9a-fA-F]\{6\}"'` | S3b/S4 |
| V11 | P0-4 | 挡弹帧无红边 | 红边带 CORAL 占比 0；`hurt_flash == 0` | `after_b2_block_hud_1280x720.png` + demo 断言 | check_b2_visual.py | S4 |
| V12 | P0-4 | 命中 > 选中 > 稀有度 | 边宽 3±1 / 2.5 / 1.0；填充 G−R ≥45 vs 选中 ≈22–30 | `after_b2_block_backpack_4x.png` | check_b2_visual.py | S3b/S6 |
| V13 | P1-1 | 性能 / dc / 节点 | avg ≥45.9；P95 ≤31.3ms；dc max ≤280；node_count ≤117；记 loadavg | `godot-extraction-raid/docs/perf.json` | perf_extraction.gd | S4/S5 |
| V14 | P1-1 | HUD 覆盖率 | 常驻 16.17% + toast 1.52% = 17.69% ≤ 18.5% | 本节算式 + `hud.gd` | 矩形和复核 | S6 |
| V15 | P1-2 | 首局文案两段 | 0.5s 图 announce MINT 像素 ≥300；3.5s 图为原句；背包 y=572 像素 ≥120 | `after_b2_raid_start_announce_1280x720.png`、`after_b2_raid_start_announce_32_1280x720.png` | screenshot_b2.gd | S4 |
| V16 | P2-1 | 背包多边形闪白 | 玩家 30×30 邻域近白像素 ≥20（before 同区 = 0） | `after_b2_block_hud_1280x720.png` | check_b2_visual.py | S4 |
| V17 | P2-2 | 账本淡入 + 损毁图标 | `_t=0.1s` 账本亮度为终值 20–40%；`_t≥0.5` 全不透明；列表图标 18px | `after_b2_result_success_ledger_1280x720.png` + 抽帧 | screenshot_b2.gd | S3b/S4 |

**媒体交付**（S3b/S4/S8）：`docs/team/v0.1.0/shots/demo.gif`（10s、720 宽、10fps、≤8MB，必须出现「子弹被背包格挡下」瞬间）+ `extraction_demo_v010.mp4`（可选）；项目 `README.md`「效果展示」补 1–3 张关键 after 图 + GIF（相对路径，文件存在）。`before_*` 已在 `docs/team/v0.1.0/shots/`（12 张，本 stage）。

---

## 7. 资产 / 性能预算（Asset Budget Spec · 2D）

| 项 | 预算 | 说明 |
| --- | --- | --- |
| 新增贴图 / atlas | **0 / 0** | 纯程序化矢量（`hit_feedback.gd` + `item_art.gd`） |
| 新增 hex | **0** | 全部来自 `ui_theme.gd` / `items.gd` 既有常量 |
| 新增节点 / CanvasItem | **0** | 画进既有 `hud._draw` / `backpack_panel._draw` / `result_screen._draw` / `fx` 池；`node_count ≤ 117` |
| draw call | 峰值 **≤280**（基线 max 230；余量 50）；toast 激活时 +≤6【提案】 | `perf.json raid_draw_calls.max` |
| 同屏 VFX | 碎片 ≤8 个/次（寿命 0.22–0.42s）；toast 同时 1 条；浮字 ≤2（挡下/损毁） | 复用 `fx` 池 |
| 纹理最大边 | 0（无纹理） | 系统 CJK 字体既有 |
| HUD 覆盖率 | 常驻 **16.17%** + 瞬时 toast **1.52%** = **17.69% ≤ 18.5%**（不含既有 announce 2.17% / extraction 3.69%） | 算式见 §2.2 |
| 面板面积 | 背包 46.38% / 结算 55.24% 不变；账本带 412×60 = 24,720 px² = 结算卡 4.9% | 代码常量 |
| 重绘节拍 | HUD 20Hz（既有）；背包打开逐帧（既有）；fx 逐帧（既有）；脉冲 2.5Hz × 20Hz = 8 样本/周期 | — |
| 性能线 | avg **≥45.9 FPS**；P95 **≤31.3ms**；退化 ≤10%（S2 A4） | `tools/perf_extraction.gd` |
| 资产许可 | 原创程序化；`asset_ids=[]`；不引外部素材；无 IP 复制 | `CREDITS.md` 不变 |

---

## 8. must-keep（逐视图，S6 逐条核对；不许改坏的已有优点）

| ID | 视图 | 必须保持 | S6 核对法 |
| --- | --- | --- | --- |
| MK-1 | 基地大厅（01_base） | 三栏卡片 + 部署/回收按钮；本版**不改基地** | before/after 基地截图 diff = 0（预期本版无改动） |
| MK-2 | 行动 HUD（02_map / 04b_combat / stealth_08） | 六面板位置/尺寸不变；常驻 16.17%；HP 条 MINT、低血 CORAL；计时 30px；小地图 212×140 | 新 toast 外区域与 before 像素一致（±2）；toast 仅 1.5s |
| MK-3 | 背包面板（05_backpack） | 6×4 几何 (282,174/68/6/切角 8)；未受击/未选中时稀有度边/填充与 before 一致；选中 2.5px 角标 12px；详情卡 268×380；按钮 112×40；键位不变 | 未命中态同格像素与 before 差 ≤3/255（除新增 pips/字标/分隔线/提示行） |
| MK-4 | 结算页（07 / 08） | 卡 860×592；按钮 292×58 / 236×58；右列回响结算 (692,232,338,320)；物资行样式（图标 26 / 名 15 / 稀有度 13 / 价值 13） | right panel 与按钮区与 before 像素一致；左列前 6 行样式一致 |
| MK-5 | 场景 / 光照 | SDF 手电软影、暮色、区域名、前摇红弧/红瞄准线不变；受击红边只在 HP 扣减时出现 | `stealth_*`/`02_map` 不回归；挡弹帧红边=0（V11） |
| MK-6 | 色板 | 既有 hex 不改值；稀有度 4 色不变；新增 hex = 0 | V10 + `ui_theme.gd` diff 常量值不变 |
| MK-7 | 交互 | 背包 方向键/WASD/鼠标、U/Enter、X/Delete、Tab/I/Esc；暂停语义；结算 ENTER/ESC | smoke/autoplay 回归（S4/S5） |
| MK-8 | 清晰度 | 现有 WCAG 对比不下降（最低 6.39:1）；最小字号 ≥11px；点击区 ≥32px | 对比度复算 + 字号扫描 |

---

## 9. 文件所有权与交接（只读声明）

| 角色 | 可写（本版） | 只读 / 禁止 |
| --- | --- | --- |
| `game-art-director`（S3a，本棒） | `S3a_art_brief.{md,json}`、`shots/before_*.png`（12 张）、角色知识库（`docs/agent-knowledge/game-art-director/`，不在本任务 commit_paths，如 S1/S2 需后续 sync） | 全部工程代码/资产/state/versions/其他 stage json 只读（已遵守） |
| `game-artist`（S3b） | 新 `scripts/hit_feedback.gd`（纯视觉绘制函数，含参数常量）；`scripts/ui_theme.gd` 常量注释；`tools/preview_b2_visual.gd`（可选纯视觉摆拍）；`shots/after_s3b_*.png`、`shots/demo.gif`；`S3b_art.{md,json}`；README 效果展示（如无需 S4 配合可后置 S8） | 不改判定/数值（`inventory.gd`/`items.gd`/`player.gd`/`enemy*.gd`/`main.gd` 逻辑）；不签 S6 |
| `game-engineer`（S4） | `inventory.gd`/`items.gd`/`player.gd`/`main.gd`（B2 判定 + 接线 + `run_info["b2"]` + 文案时序）；`hud.gd`/`backpack_panel.gd`/`result_screen.gd`（调用 `hit_feedback` 绘制函数）；`tools/screenshot_b2.gd` + `tools/check_b2_visual.py` + `smoke/autoplay`；`shots/after_b2_*.png`；`S4_engineer.*`；TECH/迭代记录/perf.json | 不改色板语义/参数（按本 brief）；不自评美术 |
| `game-qa-lead`（S5） | `S5_qa.*`、`docs/verification.txt`、`shots/qa_*.png` | 只读实现；不改美术/实现 |
| `game-art-director`（S6） | `S6_art_review.{md,json}`、review 标注图 | 只读 QA 后 build；按本 brief 9 维 + must-keep + P0 复评；≥7.0 且 P0=0 才 APPROVE |
| 硬约束 | 不得改 `docs/game-team/state.json`、`versions.*`、`VERSIONS.md`、其他 stage `.json`、已发布版本目录 | — |

**依赖顺序**：S3b 先做纯视觉（`hit_feedback.gd` + `after_s3b_*`）→ S4 接真实逻辑并复拍 `after_b2_*` + 断言 → S5 QA（含 V1–V17 回归）→ S6 独立复评。若 S4 命名与本 brief 的 demo API 不同：以 S4 实现为准并**回填本表命令**（S6 核对命令实际可跑）。

---

## 10. 风险

| # | 风险 | 证据/来源 | 缓解 |
| --- | --- | --- | --- |
| R1 | 精良稀有度 `#5fe3c0` 与 MINT 同值 → 命中格被读成「只是精良物品」 | `items.gd` RARITY_COLORS[1] | P0-4 五重区分（边框 3.0 / 填充 0.40–0.46 / 角标 16 / 脉冲 / 反馈行）；4× 截图 V12 复核 |
| R2 | 三连发 0.12s 内 3 次命中 → toast 抖动/叠条 | 守夜人 8×3@0.12s（TECH §5.1） | 单 toast 刷新取最新事件 + 「连挡 ×N」；损毁态优先；1.5s 窗口结束清零 |
| R3 | 挡弹被误做成「受伤」（红边/震屏） | 现有 `_on_player_hurt` 一条路径 | 挡弹路径不得触达 `hurt_flash`/`_add_shake`；V11 像素断言 + demo 断言 |
| R4 | 结算左列 7→6 行在 7 件物资时少画 1 行 | `result_screen.gd max_rows=7` | 「另有 N 项」移到表头右侧（数量不丢）；V9 + S6 目测 |
| R5 | 性能余量小（P95 28.46→上限 33.33；dc 230→280） | `docs/perf.json` | 0 新节点、0 新贴图、20Hz 节拍、碎片 ≤8；V13/V14 |
| R6 | 暂停语义：命中后开背包世界暂停，计时被冻结 | `main.gd` `get_tree().paused`；ui_layer ALWAYS | toast/高亮计时挂 ui_layer 侧（ALWAYS）；S4 自测「命中后 0.3s 开包 → 1.2s 后消失」 |
| R7 | S4 未按本 brief 命名 demo API → 复现命令跑不通 | 合同依赖 | 本 brief §6 固定 4 个 API 名；S4 若改名须回填 §6 命令；S5/S6 跑通才放行 |
| R8 | HUD toast 与 announce(390,120) / extraction(410,98) / prompt(396,630−h) 重叠 | `hud.gd` 矩形 | toast 固定 (24,566,318,44)：x 342 < 396，y 610 < 618（HP 顶）→ 不重叠；S6 逐帧看 |

---

## 11. NOT ASSESSED / 仍不足

- **NOT ASSESSED**：1920×1080 实机窗口（1.5× 矢量缩放）截图——逻辑画布 1280×720 且全部矢量/系统字体，推断等比缩放，但未实测；**细粒度动作帧**（预备/冲击/跟随、hit-stop）——只做了 30fps MP4 的 1fps 抽帧与静态帧；**真人 5 人盲测**（H4「1.5s 内说出哪格中弹」）——v0.1 由 S7 模拟画像 + S5 代理测试，v0.3 真人复测；**B2 真实逻辑下的 after 视觉**——尚未实现，待 S3b/S4/S5；**手柄/触屏**不在范围。
- **仍不足（诚实说明）**：① 基线 9 维加权 6.45 是基于静态截图 + 1fps 抽帧的评估，细粒度动作维度只给了 6.5 的保守分；② 本 brief 的新视觉参数（α/时长/像素阈值）全部是【提案】，未在真实 build 上验证过，S6 以实测截图为准；③ 2×1/2×2 物品的「扫描命中格 vs 其余占格」视觉差（0.40–0.46 vs 0.28）在 25% 缩略下不可辨（面板场景本来就靠 100% 读），未做 25% 可读性要求；④ 既有 11px 小字（「[F] 开关」等）未改，属于基线遗留，不在本版范围。

---

## 12. fail-closed 矩阵

| 条件 | 结果 |
| --- | --- |
| 任一 P0（P0-1..P0-4）复核红 | **REJECT**（不得外放；回 S3b/S4） |
| P0 全绿 + 加权 ≥7.0 | APPROVE（外放） |
| P0 全绿 + 加权 <7.0 | CONCERNS（仅内部 demo） |
| 任一 V 项未测 / 命令跑不通 | **NOT ASSESSED**（不得写成通过；按未过处理） |
| 通过项 | 不抵消失败项 |

---

## 13. G3 自检

| 检查项 | 结果 | 证据 |
| --- | --- | --- |
| 每个 P0 有可量化指标 + 阈值 + 复现命令 + 证据路径 | ✅ 4/4（V1–V12） | §4、§6 |
| 无形容词式验收（禁止无验收描述） | ✅ 全文 0 命中（自检见 §13 末行） | §13 末行自检说明 |
| P0–P2 合计 ≤8 条、五段式 | ✅ P0×4 + P1×2 + P2×2 = 8 | §4、§5 |
| 验收矩阵（指标/阈值/命令/证据/owner） | ✅ V1–V17 + 媒体交付 | §6 |
| 9 维 rubric 权重 100% + 当前/目标加权 | ✅ 6.45 → 7.48（门槛 7.0） | §2.3 |
| Design Contract 六要素 | ✅ 产品玩家 / 最高频流程 / 领域对象 / 主动视觉决策 / 禁止默认 / 可观察验收 | §3 |
| must-keep 逐视图 | ✅ MK-1..MK-8 | §8 |
| 只读现有工程 | ✅ 未改 scripts/scenes/shaders/assets/docs/TECH/state/versions/其他 stage json | `git status`：仅新增 `docs/team/v0.1.0/S3a_art_brief.*` + `shots/before_*.png` |
| 复用门禁 tech_refs / asset_ids | ✅ `[GT-T01]` + 项目 TECH §1/§4/§5/§6/§7/§8.3/§12；`asset_ids=[]`；`game-tech/INDEX.md` 24 条无同类视觉方案 | §7、json `tech_refs` |
| 真实 GPU 证据（非 mockup） | ✅ 21 张 1280×720 真实截图 + perf.json + 30fps MP4 1fps 抽帧；before_* 12 张入 shots/ | §2.1 |
| 新增 hex = 0 | ✅ 语义色全在既有白名单 | §3.5、§4 P0-4 |
| 未自签 / 未代签 | ✅ 只出 brief；S6 分数与 after 均标 NOT ASSESSED | §11 |

自检：全文无「无量化形容词式」验收（每条验收均含数值阈值/命令；禁用词表只保存在 gate 自检脚本命令里，本文件与 json 正文 0 命中）。

**G3 判定：pass**（见 `S3a_art_brief.json.gate`）。交接：`S3b_art`（game-artist）→ `S4_engineer` → `S5_qa` → `S6_art_review`。

---

## 14. 相对父任务（T-20261219-010 · S2）新增

- 首次把 S2 的「B2 视觉范围 4 条」落成 **Design Contract + 可执行参数**：世界层 / HUD toast（6×4 迷你格）/ 背包（命中高亮 + 耐久点 + 半区字标 + 详情耐久 + 反馈行 + 碎裂）/ 结算账本带的逐像素几何、色值（0 新 hex）、时长与层级。
- 首次量化当前 build：9 维加权 **6.45**（系统可读性 3.0 为唯一不及格项）→ 目标 **7.48**；WCAG 7 组、覆盖率 4 组、网格/面板几何来自代码常量与实测像素。
- 发现并立 P0-4：`精良 #5fe3c0 == MINT` 的色义冲突、三连发连挡、挡弹 vs 受伤红边隔离、暂停计时归属。
- 定义标准摆拍场景 L1、12 个 `after_b2_*` 文件名（另 7 个 `after_s3b_*`）、4 个 demo API 合同、`tools/screenshot_b2.gd` + `tools/check_b2_visual.py` 与 V1–V17 像素阈值。
- 证据：`docs/team/v0.1.0/shots/before_*.png` 12 张（copy + 25% + 剪影 + 4× 局部），全部来自既有真实 GPU 截图。
- 未改：工程代码/资产、`state.json`、`versions.*`、`VERSIONS.md`、其他 stage `.json`、已发布版本目录；无 `cc-connect send` 媒体（本 stage 只产 before 证据，无新渲染物料；将发 1–2 张 before 证据图）。
- 备注（上一棒小瑕疵，未直接改）：S2 §8.8 把「稀有度 4 色」写成 `ui_theme.gd` 色板，实际定义在 `items.gd RARITY_COLORS`（值相同）；本 brief 按实际文件引用。
