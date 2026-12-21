# S6 · 独立美术复评 — v0.1.0（B2 背包即护甲 · 第 1 次尝试）

> 任务：`T-20261220-003`（GTL `GTL-20261219-173826` · v0.1.0 · S6_art_review · 第 1 次尝试）· 根任务 `T-20261219-008` · 父任务 `T-20261220-001`（S5 QA）
> 角色：`game-art-director`（独立复评，非实现者）· 生成：2026-12-20 11:14 CST · 上游合同：`S3a_art_brief.md` §2–§12（9 维 rubric / V1–V17 / MK-1..MK-8 / P0-1..P0-4）
> 被评构建：HEAD `f1b061c`（S5 QA 后；未改任何 `scripts/` `tools/` `shaders/` `docs/` 工程文件）· Godot 4.6 · 1280×720 · 真实 GPU `Intel(R) HD Graphics 6000`
> 只读声明：**未改游戏代码/资产/其他 stage `.json`/`state.json`/`versions.*`/`docs/perf.json`/`README`**；新增仅 `S6_art_review.{md,json}`、`s6_review_check.py`、`S6_review_*_output.txt`、`shots/s6_review_*.png`（均在 `docs/team/v0.1.0/`，commit_paths 内）。
> 标注：【事实】= 本次命令/截图可复核；【推断】= 基于证据的归纳；【提案】= 给下一棒的参数建议。

---

## 0. 结论（先读）

**Verdict：APPROVE**（`gate.name = G7_art_review`，`gate.pass = true`，`status = pass`）
**加权 7.38 / 10 ≥ 7.0 · P0 = 0 · P1 = 0 · P2 = 4（均不阻断）**

- 一句话：**四个 P0（挡弹归因 / 背包受击态 / 结算账本 / 语义色层级）全部复核通过**——S6 用自己的 47 项独立像素/几何/对比度检查 + 4 项复跑（smoke 374、autoplay 24、QA 探针 61、S4/S3b 视觉 36+32）全部通过；「模块化/系统可读性」从基线 3.0 → **7.9**，是本次加权从 6.45 → **7.38** 的唯一主因。
- 差在哪（非阻断）：① 结算「损毁 M 件」按**条目**计（2 件 vs 列表 ×1+×3=4 个实体）易误读；② 世界层「挡下」浮字被 SDF 光照层压暗（峰值 4.85:1、中位 ≈3:1，仅作辅助通道）；③ V16 指标口径需从「近白计数」改为「背包多边形区 G 均值差」；④ README「效果展示」仍是 S3b 摆拍（交 S8 收口）。
- 与 S3a 目标（7.48）差 0.10：角色与动画（7.0 vs 7.0 达目标）、轮廓（7.0 vs 7.5）、模块化（7.9 vs 8.0）略低于目标——**均 ≥7.0 单维门槛**，不阻断外放。
- 仍不足 / NOT ASSESSED 见 §9（必读；含「连挡 ×N」无静态帧直证、细粒度动作帧、1920×1080、真人 5 人 K1）。

---

## 1. 证据（真实画面三遍看 + 独立量化 + 复跑）

### 1.1 看了什么（全部真实 GPU 1280×720，非 mockup）

| 类别 | 文件（`docs/team/v0.1.0/shots/`） | 看什么 |
| --- | --- | --- |
| 100% before/after（同场景） | `before_04b_combat_1280x720.png` ↔ `after_b2_block_hud_1280x720.png`；对照合图 `s6_review_before_after_block_hud.png` | 同一行动场景「中庭·PLAZA」+ 同一 HUD 版式：before 只有挨打红边/`-N`；after 有世界层「挡下」浮字 + MINT 弧 + HUD toast（迷你格/图标/「挡下 · 便携示波器」/「耐久 2→1」） |
| 100% 背包 | `after_b2_block_backpack_1280x720.png`、`after_b2_full_backpack_1280x720.png`、`after_b2_destroy_backpack_1280x720.png`、`after_b2_destroy_after06_backpack_1280x720.png`、`before_05_backpack_1280x720.png` | 命中 3px MINT 外框 + 命中格最亮 + 同件另格次亮 + 角标；耐久点 3 态；「正/背」+ y=319 分隔线；底部提示行；反馈行；详情耐久 1 / 2；损毁碎裂 → 0.6s 空格 |
| 4× 局部 | `s6_review_crop_toast_4x.png`、`s6_review_crop_world_4x.png`、`s6_review_crop_ledger_4x.png`、`s6_review_backpack_4x_full_vs_block.png`、`after_b2_block_backpack_4x.png`、`after_s3b_block_backpack_4x.png` | toast 6×4 迷你格/命中格实心/图标；世界层浮字+弧（无红边）；账本 4×（标题/摘要/18px 图标列表）；命中 vs 未命中 4× 对照 |
| 结算 | `after_b2_result_success_ledger_1280x720.png`、`after_b2_result_death_ledger_1280x720.png`、`after_b2_result_7items_1280x720.png`、`after_b2_result_success_ledger_01s_1280x720.png`、`before_07_result_success_1280x720.png`、`before_08_result_death_1280x720.png` | 成功/失败同结构账本；7 件物资 6 行 + 「另有 1 项」；0.1s 淡入帧 |
| 首局文案 | `after_b2_raid_start_announce_1280x720.png`、`after_b2_raid_start_announce_32_1280x720.png` | 0.5s「背包格会替你挡子弹…」→ 3.5s 原「行动开始…」 |
| 25% / 灰阶 / 纯黑剪影 | `qa_01_block_hud_25pct.png`、`qa_01_block_hud_grayscale.png`、`qa_01_block_hud_silhouette.png`、`qa_04_result_success_ledger_25pct.png`、`after_s3b_block_backpack_25pct.png`、`after_s3b_block_backpack_silhouette.png` | 25% 下 toast 面板 + MINT 弧 + 玩家/3 敌仍可辨；>120 剪影下「挡下」浮字/弧/toast 面板/命中框全部成块；灰阶下 toast 迷你格与主次行可读 |
| 10s GIF | `demo_b2_s4.gif`（720×405 / 10fps / 100 帧 / 10.0s / 3,645,971 B = 3.48 MiB ≤8MB）；S6 抽 1fps + 4fps + 10fps 帧（临时 `/tmp/s6_review`，不入库） | 序列：开局 B2 播报 → 交火挡下（toast 1.5–2.3s MINT + 世界层「挡下」+ 弧，S6 抽帧 `toast_view_18/world_view_18`）→ 开包命中态（3px 框 + 反馈行）→ 损毁碎裂 → 损毁 toast（6.0–6.9s CORAL「损毁 · 急救凝胶 / 耐久 1→0 · 已从背包移除」，S6 抽帧 `toast_view_62`）→ 结算「挡下 3 发 · 损毁 2 件」 |
| 未看/不可看 | 1920×1080 实机、细粒度动作帧、真人 | NOT ASSESSED（§9） |

> **同机位口径【事实】**：`before_04b_combat` 与 `after_b2_block_hud` 为**同一行动场景（demo_stage_combat）+ 同一 1280×720 画幅 + 同一 HUD 六面板版式**；S6 复算 S3b 同机位机位对（`before_04b_combat` vs `after_s3b_block_hud`）HUD 面板 mean abs diff：quest 0.19 / timer 0.00 / minimap 0.11 / ammo 0.08 / hp 0.12（/255）。世界层因挡弹事件状态（敌人/弹药/计时）不同不逐像素相同——「同机位」= 同场景同画幅同面板版式，不是同一帧复制。

### 1.2 独立量化（S6 自己跑的，不复用 S4/S5 断言）

**命令**（仓库根目录）：
```bash
python3 godot-extraction-raid/docs/team/v0.1.0/s6_review_check.py   # → S6_review_check_output.txt：S6_REVIEW_CHECK_OK checks=47 failures=0
# 复跑（S6_review_rerun_output.txt）：
godot --headless --path godot-extraction-raid -s tools/smoke_extraction.gd          # EXTRACTION_SMOKE_OK checks=374 failures=0
godot --path godot-extraction-raid --resolution 1280x720 -s tools/autoplay_extraction.gd  # EXTRACTION_AUTOPLAY checks=24 failures=0 / _OK
godot --headless --path godot-extraction-raid -s docs/team/v0.1.0/qa_probe_b2.gd    # QA_B2_PROBE_OK checks=61 failures=0；QA_ATTRIBUTION total=11 fail=0
python3 godot-extraction-raid/tools/check_b2_visual.py                               # B2_VISUAL_OK checks=36 failures=0
python3 godot-extraction-raid/docs/team/v0.1.0/check_s3b_visual.py                   # S3B_VISUAL_OK checks=32 failures=0
git diff 6ff2667 HEAD -- godot-extraction-raid/scripts/ | grep '^+' | grep -o 'Color("[0-9a-fA-F]\{6\}"' | sort -u   # 空 = 0 新 hex
```

**V1–V17 复核（S6 实测 vs brief 阈值）**：

| ID | S6 实测 | 阈值 | 结果 |
| --- | --- | --- | --- |
| V1 | 迷你格 (41,577) 3×3 = **(95,227,192)** G=227、G−R=132；玩家 ±(90,60) MINT px **390**；toast MINT **1639**；红边 CORAL **0** | G≥180、G−R≥80；≥250；=0 | ✅ |
| V2 | 1.6s 后 (41,577) = (37.3,42.3,57.4) → G−R **5**；toast MINT **0** | G−R<40 | ✅ |
| V3 | 顶边 (350..356,174..176) 均值 **(95,227,192)**；x=353 连续 MINT 行 **3**；命中格 G−R **52**；另格 G−R **31** | 3±1；≥45；[25,44] | ✅ |
| V4 | (290,234) = **(255,107,94)** CORAL；(296,234) = **(59,58,94)**（#3b3a5e±20）；full 两点 (242,234,216)×2（#f2ead8）；详情 CORAL px **36** | R≥200 且 R−G≥60；空槽 ±20；≥20 | ✅ |
| V5 | 「正」DIM px **24** /「背」**34**；y=319 − y=316 = **+23.9** | ≥10；≥8 | ✅ |
| V6 | 损毁区 CORAL **1096**；反馈行 CORAL **652**；0.6s 后 (292,184)/(366,184) = (34,33,54) = `#222136` | ≥400；≥100；空格 | ✅ |
| V7 / V8 | 成功 MINT **626** / CORAL **256**；失败 **570 / 241**；读数与 `demo_b2_get_block_log()` 一致（S5 探针断言 + 目测「挡下 3 发 · 损毁 2 件」「便携示波器 ×1（168 回响） · 急救凝胶 ×3（78 回响）」） | ≥150 / ≥60 | ✅ |
| V9 | y490..496 与账本带填充均值差 **2.49**；表头右 DIM px **62**；6 行亮像素 1170/1100/812/1144/972/1061 | ≤6；≥40 | ✅ |
| V10 | scripts/ 新增行 hex 字面量 **0**；`ui_theme.gd` const 改动行 **0** | =0 | ✅ |
| V11 | 四边红边带 CORAL px **0**；QA 探针 `hurt_flash == 0.0`、blocked=true | =0 | ✅ |
| V12 | 命中 G−R **52** > 未命中选中 G−R **−15**；边宽 3px > 选中 2.5 > 稀有度 1.0 | 严格大于 | ✅ |
| V13 | `docs/perf.json`：avg **109.67** / P95 **13.12ms** / dc max **232** / nodes **117** / loadavg `{2.58 2.81 2.70}`；`S5_qa_perf.json`：avg **96.29** / P95 **14.32ms** / dc max 232；B2 激活 5s：avg **87.92** / P95 **15.53ms** / dc max **254** | avg≥45.9 且 ≥30；P95≤31.3 且 ≤33.33；dc≤280；node≤117 | ✅ |
| V14 | 常驻 149,008 px² = **16.17%** + toast 13,992 px² = **1.52%** = **17.69%** | ≤18.5% | ✅ |
| V15 | 0.5s announce MINT **3079**；3.5s **2998**；两图 mean diff **20.1**；背包 y=560..580 非底像素 **1350** | ≥300；≥3；≥120 | ✅ |
| V16（P2） | 背包多边形区均值 after **(131.7,156.3,132.5)** vs after16 (112.9,95.2,88.2) → **G +61**；近白 px after **20** / before **13**（brief 写 before=0 不成立，见 P2-3） | 见 §6 | ✅（口径已修） |
| V17（P2） | 0.1s 帧 MINT 通道差均值 / 终值 = **0.202**；带外 diff>8 px = **0** | [0.20, 0.40] | ✅ |

> **独立复跑【事实】**：smoke **374/374**、autoplay **24/24**、QA 探针 **61/61**（归因 11/11=0 fail）、B2 视觉 36/36、S3b 视觉 32/32；时间戳：`after_b2_*` 22:21:43–53 > 代码最后修改 22:20:19；`qa_*` 12-20 10:26 > 代码；`demo_b2_s4.gif` 22:20:02 早 17s——该 17s 内 `player.gd` 仅 `Color("2b8f86")`→`Color(0.168627,0.560784,0.52549)` 等值改写（S6 复算 diff 行确认，RGB=(43,143,134)），GIF 内容等价。

---

## 2. 分数表（9 维 rubric · 实测）

| 维度 | 权重 | 基线 v0.0.0 | 门槛 | S3a 目标 | **S6 实评** | 证据 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 轮廓/剪影 | 15% | 6.5 | 7.0 | 7.5 | **7.0** | 剪影图「挡下」浮字/弧/toast 面板/命中框成块；25% 下 toast 面板与 MINT 弧可辨、玩家/3 敌仍可辨；命中 3px 框 + 角标显著加粗轮廓；角色本体剪影未变（~40px），未达 7.5 |
| 色彩与明度 | 12% | 7.5 | 7.0 | 8.0 | **7.8** | 新增 0 hex；语义色表落实（V10）；WCAG 复算 on `#171623`：TEXT 14.92 / DIM 6.42 / MINT 11.26 / CORAL 6.39 / AMBER 11.81；on toast 合成色：15.58 / 6.71 / 11.76 / 6.68 / 12.33；命中 52 vs 选中 −15；灰阶 toast 可读 |
| 材质语言 | 10% | 6.5 | 7.0 | 7.0 | **7.0** | 0 新贴图；扁平矢量 + 切角 8 + 既有图标一致；耐久点 3 态（TEXT/CORAL/BORDER，4×4 / 6×6）、碎裂 8 条 45° 线、18px 账本图标——延展既有材质语言；仍无纹理/材质分层（基线遗留） |
| 光照与氛围 | 10% | 7.0 | 7.0 | 7.0 | **7.0** | `shaders/` 0 改动（git diff）；SDF 手电/暮色/前摇红弧未回归；挡弹帧无红边（V11）；扣分点：世界层浮字在光照层下峰值对比 4.85:1（P2-2） |
| 构图与镜头 | 10% | 7.0 | 7.0 | 7.5 | **7.5** | toast (24,566)-(342,610)：距 HP 面板 8px、x 342<396 不压底部提示、不占屏幕中心 ±120；账本带 (250,496,412,60) 距按钮 12px；7 件物资 6 行 + 「另有 1 项」；HUD 覆盖 17.69% ≤18.5% |
| 角色与动画 | 15% | 6.5 | 7.0 | 7.0 | **7.0** | 世界层弧（半径 26 / 4px / 0.22s，朝来袭方向）+ 损毁环/火花 + `pack_flash`（背包多边形区 G +61）+ 0.5s 碎裂 + 0.4s 账本淡入；10s GIF 5 个事件可读；细粒度动作帧未抽 → 上限 7.0 |
| UI 可读性 | 10% | 6.5 | 7.0 | 7.5 | **7.6** | 新文案字号集合 {11,12,14,15} min 11（MK-8）；全部文本色 ≥4.5:1（最低 6.39 on 面板 / 6.68 on toast）；toast 主行 14 bold、账本摘要 14 bold、反馈行 15 bold；25% 下 toast/账本成块可辨（小字 25% 不可读属既定口径）；主按钮 292×58 不变 |
| 风格统一性 | 8% | 7.5 | 7.0 | 8.0 | **8.0** | 0 新 hex；切角面板/`draw_corner_ticks`/既有图标/系统字体同套；账本带 (MINT α0.06 填充 + α0.40 边 + 切角 8) 与卡面同语言；迷你格/耐久点与既有格几何同尺度 |
| 模块化/系统可读性 | 10% | 3.0 | 7.0 | 8.0 | **7.9** | V1–V12 全过（S6 独立）；归因 11/11=0 fail；层级命中>选中>稀有度量化成立；半区/耐久/毁损/账本四通道齐；扣 0.1：「损毁 M 件」条目口径（P2-1）+ 世界层浮字偏暗（P2-2） |
| **加权分** | **100%** | **6.45** | **≥7.0** | **7.48** | **7.38** | Σ 权重×分 = 1.050+0.936+0.700+0.700+0.750+1.050+0.760+0.640+0.790 = **7.376 → 7.38** |

> 口径：锚点 1–2 不可用 / 3–4 原型 / 5–6 可玩 demo / 7–8 可外放 / 9–10 标杆。**9 维全部 ≥7.0；加权 7.38 ≥7.0；P0=0 → APPROVE。**

---

## 3. Design Contract 逐条核对（S3a brief 即合同）

| 合同项 | 要求 | S6 实测 | 结论 |
| --- | --- | --- | --- |
| 密度 | 不新增常驻面板；仅 1.5s toast | 常驻 16.17% 不变；1.6s 后 toast MINT=0（V2）；node 117 不变 | ✅ |
| 层级 | 命中 > 选中 > 稀有度 > 普通 | 命中 3.0px / G−R 52 > 选中 2.5px / G−R −15 > 稀有度 1.0px（4× 目测 + V12） | ✅ |
| 节奏 | 高亮 1.1s 保持 + 0.4s 淡出；toast 1.25+0.25；碎裂 0.5s；账本 0.4s 淡入 | 常量逐条一致（`hit_feedback.gd`）；V2 / V6 / V17(0.202) 实测 | ✅ |
| 材质 | 0 新贴图 / 0 新 hex / 无渐变发光 | V10=0；`git diff` 0 新 hex；代码无新 shader | ✅ |
| 交互 / 隔离 | 挡弹不触发 `hurt_flash`/震屏；红边只属 HP 扣减 | 挡弹帧红边 CORAL=0；QA 探针 `hurt_flash==0.0`（复跑 61/61） | ✅ |
| toast 位置 | 不占中心 ±120px、不压既有面板 | (24,566)-(342,610)；与 HP 顶 618 留 8px、x 342<396 | ✅ |
| 三连发 / 连挡 | 同 1.5s 窗口取最新事件 + 「连挡 ×N」；损毁态覆盖；窗口结束清零 | 逻辑断言 smoke（combo=1→2、1.5s 清零）通过；**「连挡 ×N」文案无静态帧/抽帧直证 → 视觉 NOT ASSESSED** | ⚠️ 逻辑 ✅ / 视觉 NA |
| 首局文案 | 0.0s B2 文案 3.2s → 3.2s 原句 3.2s；背包提示行含半区 | V15：0.5s MINT 3079 / 3.5s 2998 / diff 20.1；tip 1350 px | ✅ |
| 结算账本 | 成功/失败同结构；N/M 分段色；损毁列表 ≤2 项；7 件→6 行 | V7/V8/V9 全过；4× 目测排版不溢出 | ✅ |
| 禁止默认 | 无第 5 强调色 / emoji / 新字体 / 字号<11 / 对比<4.5 / 二次点击 | 全部 0 命中（V10、MK-8、WCAG、1.5s 自动消失） | ✅ |

---

## 4. Top 问题（P0 → P1 → P2，五段式）

### P0：**无**（P0-1..P0-4 逐条复核全绿，见 §5 验收图与指标）

### P1：**无**

### P2-1：结算「损毁 M 件」按条目计，与列表 ×1+×3 并列易误读为实体数

- **问题**：成功屏摘要「损毁 2 件」而下方列表「便携示波器 ×1（168 回响） · 急救凝胶 ×3（78 回响）」= 4 个实体 → 玩家可能把「2 件」读成 2 个实体（QA O8）。
- **证据**：`after_b2_result_success_ledger_1280x720.png` 账本带 4× 裁图 `s6_review_crop_ledger_4x.png`；`hit_feedback.gd:366` `var m := destroyed.size()`；`main.gd` 账本按 id 聚合。
- **根因**：`M = destroyed.size()`（条目/种类数）用「件」作量词。
- **改法（参数）**：`hit_feedback.gd` 摘要文案「损毁 %d 件」→「损毁 %d 项」（或 M 改 Σcount 写「损毁 4 件」）；其余像素阈值不变。
- **验收**：账本摘要 M == `destroyed.size()` 且量词为「项」（或 M == Σcount）；重拍 `after_b2_result_success_ledger_1280x720.png` / `after_b2_result_death_ledger_1280x720.png` 后 V7/V8 仍过。Owner：`game-artist`（1 行）→ S5 重拍。

### P2-2：世界层「挡下/损毁」浮字被 SDF 光照层压暗（峰值 4.85:1）

- **问题**：`lighting` CanvasLayer（3）在 world 之上，`fx` 浮字/弧被压暗——1× 下「挡下」不醒目，25% 缩略下只看得见 MINT 弧；HUD toast 为主通道不受影响。
- **证据**：`after_b2_block_hud_1280x720.png` 浮字区 (583..619,319..336)：峰值 (89,178,155) vs 局部底 (52.6,48.7,68.1) → 对比 **4.85:1**，中位 ≈3:1（15px bold 大号字 3:1 线附近）；25% 裁图 `qa_01_block_hud_25pct.png` 中浮字不可辨、弧可辨；S3b §10 已预警。
- **根因**：`HitFeedback.apply_world_hit` 把浮字/弧画进 world 侧 `fx` 池。
- **改法（参数）**：把挡弹/损毁的 `apply_world_hit` 改挂 ui_layer 侧 fx（或 world fx 不过光照调制）；坐标不变。
- **验收**：挡弹帧浮字峰值对比 ≥6:1；玩家 ±(90,60) MINT px 仍 ≥250；V1/V11 不变；`qa_01_block_hud_silhouette.png` 仍可辨。Owner：`game-engineer`（接线）。

### P2-3：V16 指标口径——「近白像素」不是 pack_flash 的好代理

- **问题**：HUD 世界层经光照后，玩家奶油色躯干在 before 里已有 8（S4）/ 13（S6 ±(90,60) 窗口）个近白像素，「before=0」不成立；阈值 ≥20 只是勉强擦线，不能稳定反映闪白。
- **证据**：S6 复算：背包多边形区均值 after **(131.7,156.3,132.5)** vs after16 **(112.9,95.2,88.2)** → G **+61**；近白 px after 20 / before 13。
- **根因**：S3a V16 提案时未实测 before 基线。
- **改法（参数）**：V16 指标改为「背包多边形区（相对玩家朝向的 pack 矩形）G 通道均值 after − after16 ≥ 20」；不再用近白计数。
- **验收**：`pack_flash` 帧 vs 1.6s 帧该区 G 差 ≥20（本版实测 +61）。Owner：`game-art-director`（下版 brief 修口径）。

### P2-4：README「效果展示」v0.1.0 段仍是 S3b 纯视觉摆拍（未换 S4 真实逻辑产物）

- **问题**：README 顶部引用 `after_s3b_*` + `demo.gif`（2.10MB 摆拍），真实逻辑证据 `after_b2_*` + `demo_b2_s4.gif`（3.48 MiB）已在 `shots/` 但未上 README；链接存在性 0 缺失（QA 已核）。
- **证据**：`godot-extraction-raid/README.md` L15–L32；`shots/` 文件清单；QA O1。
- **根因**：README 归 artist/S8，S4/S5/S6 `commit_paths` 均不含 README。
- **改法（参数）**：S8 `finalize` 前把 v0.1.0 段换为 `after_b2_block_hud_1280x720.png` / `after_b2_block_backpack_1280x720.png` / `after_b2_result_success_ledger_1280x720.png` + `demo_b2_s4.gif`（相对路径，GIF ≤8MB）。
- **验收**：README 相对链接 0 缺失；引用的 4 个文件真实存在。Owner：S8（或 `game-artist`）。

> P0–P2 合计 **4 条 ≤8**；全部保留「问题→证据→根因→改法→验收」五段式；P2 不阻断外放。

---

## 5. 验收图与指标（逐 P0）

| P0 | 验收指标（S6 独立实测） | 验收图（`docs/team/v0.1.0/shots/`） | 结果 |
| --- | --- | --- | --- |
| **P0-1** 交火挡弹可归因 | V1：(41,577)=**(95,227,192)** G−R=132；world MINT **390≥250**；toast MINT 1639；红边 **0**。V2：1.6s 后 G−R **5**、toast MINT 0。V11：`hurt_flash==0` | `after_b2_block_hud_1280x720.png`、`after_b2_block_hud_after16_1280x720.png`、`s6_review_before_after_block_hud.png`、`s6_review_crop_toast_4x.png`、`s6_review_crop_world_4x.png` | ✅ PASS |
| **P0-2** 背包受击态 | V3：顶边 (95,227,192)、边宽 **3**、命中 G−R **52**、另格 **31**。V4：CORAL 点 (255,107,94)、空槽 (59,58,94)、满点 (242,234,216)×2、详情 CORAL 36。V5：24/34 DIM px、+23.9。V6：CORAL 1096 / 反馈 652 / 0.6s 空格 (34,33,54) | `after_b2_block_backpack_1280x720.png`、`after_b2_full_backpack_1280x720.png`、`after_b2_destroy_backpack_1280x720.png`、`after_b2_destroy_after06_backpack_1280x720.png`、`s6_review_backpack_4x_full_vs_block.png` | ✅ PASS |
| **P0-3** 结算账本 | V7：626/256；V8：570/241；V9：差 2.49、表头 DIM 62、6 行；读数 == block log（挡下 3 发 / 损毁 2 件 / 便携示波器 ×1 168 / 急救凝胶 ×3 78） | `after_b2_result_success_ledger_1280x720.png`、`after_b2_result_death_ledger_1280x720.png`、`after_b2_result_7items_1280x720.png`、`s6_review_crop_ledger_4x.png` | ✅ PASS（P2-1 文案口径） |
| **P0-4** 语义色 / 层级 | V10：新增 hex **0**、`ui_theme.gd` const 0 改；V11：红边 0；V12：命中 G−R 52 > 选中 −15，边 3.0>2.5>1.0；4× 目测五重区分成立 | `s6_review_backpack_4x_full_vs_block.png`、`S6_review_check_output.txt`、`S6_review_rerun_output.txt` | ✅ PASS |

**Finish Gate（G7_art_review）**：

| Gate | 结果 | Evidence | Required before PASS | Keep | PASS criteria |
| --- | --- | --- | --- | --- | --- |
| **G7_art_review** | **PASS → APPROVE** | `S6_review_check_output.txt`（47/47）；`S6_review_rerun_output.txt`（smoke 374 / autoplay 24 / QA 探针 61 / B2 视觉 36 / S3b 视觉 32 / 0 新 hex）；`shots/s6_review_*.png` | **无**（P0=0、P1=0；P2×4 不阻断） | must-keep MK-1..MK-8（§7）+ 语义色义表 + 0 新 hex + 0 新节点 | 加权 **7.38 ≥ 7.0** 且 **P0=0** ✅ |

---

## 6. 整改 brief（给下一棒；P2 非阻断）

| # | 负责人 | 动作 | 参数 | 验收 |
| --- | --- | --- | --- | --- |
| P2-1 | `game-artist`（S8 前） | 账本摘要量词 | 「损毁 %d 件」→「损毁 %d 项」（或 M=Σcount） | 重拍 V7/V8 仍过；摘要 M 与列表一致 |
| P2-2 | `game-engineer`（v0.2 候选） | 挡弹浮字/弧挂 ui_layer 侧 fx | 不改坐标/半径/时长 | 浮字峰值对比 ≥6:1；V1/V11 不变 |
| P2-3 | `game-art-director`（下一版 brief） | V16 口径改「背包多边形区 G 均值差 ≥20」 | 实测 +61 为基准 | 写入 brief；不再用近白计数 |
| P2-4 | S8（`finalize` 前） | README 效果展示换真实逻辑产物 | 3 张 `after_b2_*` + `demo_b2_s4.gif` | 相对链接 0 缺失 |

**must-keep（逐视图，S6 已核对；不许改坏）**：见 §7 —— 任何后续整改必须复跑 `s6_review_check.py` 的 MK 项与 V1–V12。

---

## 7. must-keep 逐视图核对（MK-1..MK-8）

| ID | 视图 | 必须保持 | S6 核对法 + 实测 | 结果 |
| --- | --- | --- | --- | --- |
| MK-1 | 基地大厅 | 三栏卡片 + 部署/回收按钮；本版不改基地 | `git diff 6ff2667..HEAD -- scripts/base_screen.gd` = 空（文件未触碰） | ✅ |
| MK-2 | 行动 HUD | 六面板位置/尺寸不变；常驻 16.17%；HP 条/计时/小地图 212×140 | 同场景 block vs after16：quest 0.05 / timer 0.02 / minimap 0.06 / ammo 0.03 / hp 0.15（/255，≤0.5）；hud.gd 面板 Rect2 未改；toast 外框 (24,566)-(342,610) 44px | ✅ |
| MK-3 | 背包面板 | 6×4 几何 (282,174/68/6/切角 8)；未受击稀有度边/填充；选中 2.5px 角标 12；详情卡 268×380；键位 | 空格中心 (34,33,54)=`#222136` ×4；详情卡边 x=744/1012（BORDER_SOFT）；`backpack_panel.gd` 网格常量 diff 无 `-const`；未命中选中态 G−R −15（4× 对照） | ✅ |
| MK-4 | 结算页 | 卡 860×592；按钮 292×58 / 236×58；右列 (692,232,338,320)；物资行样式 | 卡边框峰位 左 209 / 右 1069 / 顶 64 / 底 655（=210,64–1070,656 ±1）；主按钮 bbox (238,568)-(529,625)=292×58；账本带 (250,496,412,60)；`result_screen.gd` 右列/行样式代码未改 | ✅ |
| MK-5 | 场景 / 光照 | SDF 手电软影/暮色/红弧/瞄准线不变；红边只在 HP 扣减 | `shaders/`、`scenes/`、`project.godot`、`station_map.gd` 0 改动；挡弹帧红边 0（V11） | ✅ |
| MK-6 | 色板 | 既有 hex 不改；稀有度 4 色不变；新增 hex = 0 | V10 新增 hex 0；`ui_theme.gd` const 0 改；`items.gd` 未触碰 | ✅ |
| MK-7 | 交互 | 背包键位 / 暂停语义 / 结算 ENTER·ESC | smoke **374/374**、autoplay **24/24**、QA 探针 **61/61**（暂停计时 0.00→0.32 仍走）复跑 | ✅ |
| MK-8 | 清晰度 | 对比度不降（最低 6.39:1）；字号 ≥11；点击区 ≥32 | WCAG 复算 min 6.39（面板）/ 6.68（toast）；新字号 {11,12,14,15} min 11；主按钮 292×58 | ✅ |

---

## 8. 风险

| # | 风险 | 证据 | 缓解 |
| --- | --- | --- | --- |
| R1 | 「连挡 ×N」文案只被逻辑断言覆盖，无静态截图/抽帧直证 | smoke combo=2 断言；GIF 损毁 toast combo=1；`draw_hud_toast` 在 combo≥2 时右对齐绘制 (230,570,100,18) | v0.2 截图脚本补一张 combo≥2 帧；【推断】主行最宽 ~248px < 连挡起点 ~276px 不重叠 |
| R2 | 世界层浮字偏暗（P2-2）在 25% 不可辨 | 峰值 4.85:1；25% 裁图 | HUD toast 为第一通道已足够归因（QA 归因 11/11）；P2-2 修 |
| R3 | 损毁整叠（medgel ×3 一发损毁）在 toast 未显示 ×3 | `toast_view_62.png` 显示「损毁 · 急救凝胶 / 耐久 1→0 · 已从背包移除」 | 账本列表显示 ×3；S7 判平衡/可读（K5） |
| R4 | B2 激活时 dc max 254（预算 280，余量 26） | S5_qa_perf.json b2_active | v0.2 加常驻 UI 需重测（QA O4） |
| R5 | 1920×1080 / 细粒度动作 / 真人 5 人未测 | §9 | v0.3 真人；本版放行按 1280×720 |

---

## 9. 仍不足 / NOT ASSESSED（必写）

- **NOT ASSESSED**：① 1920×1080 实机窗口截图（逻辑画布矢量缩放，未实拍）；② 细粒度动作帧（预备/冲击/跟随、hit-stop）——仅静态帧 + 10fps GIF 抽帧；③ 「连挡 ×N」文案的**视觉**证据（仅逻辑断言）；④ 真人 5 人 60 秒「说得出哪格中弹」（K1 真人部分，v0.3）与装包计时（K3）、单一最优解（K5）；⑤ 10 分钟浸泡/内存；⑥ 手柄/触屏/音频。
- **仍不足（诚实说明）**：① 轮廓/角色动画两维仍停在 7.0 门槛线（角色本体剪影未变，是 B2 单变量之外的基线遗留）；② 模块化 7.9 未到 8.0 目标——扣在 P2-1 文案口径与 P2-2 浮字偏暗；③ 25% 缩略下 toast 小字与背包命中格差异不可辨（面板场景靠 100% 读，S3a 已声明不在范围）；④ 同机位 before/after 为「同场景同画幅同版式」而非逐像素同帧（世界层状态不同为预期）；⑤ `demo_b2_s4.gif` 早于 `player.gd` 17s（经核为等值颜色改写，不采信为问题但如实披露）。
- **上一棒备注（未直接改他人文件，写进 gate notes）**：QA O2（S4 文档写 2 连跑仅 build_ms 不同，另有 1 行暂停计时文案）与 O6（V16 before=8 / V17 口径）已由 S6 实测复核（S6 用 ±(90,60) 窗口得 before=13），口径差异已在 P2-3 立项；QA O1（README 仍为摆拍）→ P2-4。

---

## 10. fail-closed 矩阵核对

| 条件 | 本次结果 |
| --- | --- |
| 任一 P0（P0-1..P0-4）复核红 | 无（4/4 绿） |
| P0 全绿 + 加权 ≥7.0 | **成立 → APPROVE**（7.38） |
| 任一 V 项未测 / 命令跑不通 | V1–V17 全测且通过（V16 按修正口径；「连挡 ×N」视觉单列为 NOT ASSESSED，不写成通过） |
| 通过项 | 未用于抵消失败项（无失败项） |

---

## 11. 复用 / 文件所有权

| 项 | 内容 |
| --- | --- |
| 复用（只读） | `S3a_art_brief.md`（合同/阈值/9 维权重）、`S5_qa.json/.md`、`S4_engineer.md`、`S3b_art.md`、`shots/` 全部既有 PNG/GIF；`game-tech/INDEX.md` 24 条无同类（沿用 S3a/S4/S5 判定）；`asset_ids=[]`（纯 GDScript 程序化） |
| 新做（本 stage） | `s6_review_check.py`（47 项独立核验）、`S6_review_check_output.txt`、`S6_review_rerun_output.txt`、5 张 `shots/s6_review_*.png` 派生图、`S6_art_review.{md,json}` |
| 未改 | 任何 `scripts/` `tools/` `shaders/` `scenes/` `docs/perf.json` `README.md` `docs/TECH.md` `docs/迭代记录.md` `docs/verification.txt` `docs/game-team/state.json` `versions.*` 其他 stage `.json`；`docs/agent-knowledge/game-art-director/EXPERIENCE.md` 仅追加经验条目（不在 commit_paths） |
| 许可 / IP | 原创程序化；无外部素材；参考帧仅本地；`CREDITS.md` 不变 |

---

## 12. 相对父任务（T-20261220-001 · S5 QA）新增

- 首次由**美术总监独立**完成 9 维 rubric 实评 + 加权分（**7.38**，基线 6.45 → 目标 7.48）+ verdict **APPROVE** + Finish Gate（G7）表。
- 首次用 S6 自己的 47 项独立核验脚本（`s6_review_check.py`，不复用 S4/S5 断言）复算 V1–V17 + MK-2/3/4/6/8 + WCAG + 覆盖率；并独立复跑 smoke 374 / autoplay 24 / QA 探针 61 / B2 视觉 36 / S3b 视觉 32。
- 首次完成真实画面三遍看（100% / 25% / 纯黑剪影 / 灰阶 / 4× / GIF 1·4·10fps 抽帧）+ 5 张 `s6_review_*` 派生对照图（before/after 合图、背包 4× full-vs-block、toast/世界层/账本 4×）。
- 新发现/立项：P2-1「损毁 M 件」量词口径、P2-2 世界层浮字对比 4.85:1、P2-3 V16 指标口径修正（近白计数 → 背包多边形区 G +61）、P2-4 README 摆拍 → S8；「连挡 ×N」视觉证据缺口列 NOT ASSESSED。
- 未改任何游戏代码/资产/其他 stage 产物/state/versions。

---

## 13. G7 自检

| 检查 | 结果 | 证据 |
| --- | --- | --- |
| 看了真实 GPU 画面（100%/25%/剪影/灰阶/4×/GIF 抽帧） | ✅ | §1.1、`shots/s6_review_*.png` |
| 9 维 rubric 逐项打分 + 加权 | ✅ 7.38（≥7.0） | §2 |
| P0–P2 ≤8 条、五段式 | ✅ P0=0 / P1=0 / P2×4 | §4 |
| Design Contract 逐条核对 | ✅ | §3 |
| must-keep 逐视图 | ✅ MK-1..MK-8 | §7 |
| V1–V17 阈值 + 命令 + 证据 | ✅ 全过（V16 按修正口径） | §1.2、`S6_review_check_output.txt` |
| 复用门禁 tech_refs / asset_ids | ✅ 沿用；未重复造轮子 | §11 |
| 只读工程（未改代码/资产/state/versions/其他 stage json/README） | ✅ | `git status` 仅新增 S6 产物 + shots/s6_review_* |
| gate json 字段完整 | ✅ `art_review{score,verdict,p0}` + `gate{name:G7_art_review,pass,checks[]}` + `artifacts[]` + `next` | `S6_art_review.json` |
| 未自评/未代签 | ✅ 实现者未参与本复评；下一棒 S7 未代签 | — |

**G7 判定：pass（APPROVE）**。交接：`S7_player_review`（game-market-researcher）；P2-1/P2-4 → S8 前收口。
