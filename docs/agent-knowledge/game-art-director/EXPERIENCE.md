# game-art-director · 经验条目（EXPERIENCE）

> 模板见 [`../TEMPLATE.md`](../TEMPLATE.md)；状态 `active` / `superseded`；每任务新增 ≤3 条，必须有来源 + 证据。
> 当前：14 条（active 14 / superseded 0）· 最近更新 2026-12-23

## E-20261205-001 · 夜景截图可能只是黄昏：等够光照过渡（≥90 帧 @60）

- 场景/问题：审核“夜景/河灯会”交付时，截图标为夜但实际是黄昏，导致漏判时段没交付。
- 做法：光照过渡需 ≥1.2 s；夜景截图至少等 90 帧 @60；shot list 必须包含真实夜/河灯会；核对截图时间/帧数并确保晚于代码。
- 效果/证据：`godot-valley-life` 中 `debug_end_dusk()` 后只等 12 帧（0.2 s）→ 公开 07/09 标“夜”实为黄昏；真实夜地面 L*0.8、夜河 L*89.7、天空 L*40.4、河面 0 盏灯；外放复评 4.2/10 REJECT。
- 来源：T-20261205-005 / `docs/experience/2026-12-05-valley-life-presentation-review.md`；`godot-valley-life/docs/art-review/养成版视觉终审与整改brief.md`
- 适用范围/限制：所有光照/昼夜/天气过渡截图；不同帧率按 ≥1.2 s 折算。
- 状态：active

## E-20261205-002 · UI「黑框+小字」先用覆盖率量化，再谈对比度

- 场景/问题：评审“UI 挤/黑框难看”只谈对比度会跑偏——对比度其实已过 AA。
- 做法：先量常驻面板覆盖率（`ui_coverage`），再量字号/按钮尺寸/alpha；对比度单独报；结论落到可改参数（面板数、透明度、正文 px、按钮 px）。
- 效果/证据：玩法 41.8% / 烹饪 53.9% / 夜 59.0% 覆盖率；奶油字/黑面板对比 14.6:1 已过 AA；问题实为六个常驻面板、0.90 alpha、12–15 px 正文、28 px 按钮 → UI 重做（顶 2 纸片 + 底木条 + 世界气泡，正文 16 px，玩法 ≤18%）。
- 来源：T-20261205-005 / `docs/experience/2026-12-05-valley-life-presentation-review.md`；`godot-valley-life/docs/art-review/metrics.json`
- 适用范围/限制：2D/3D 游戏 HUD 评审；覆盖率阈值按目标尺寸/项目定，不跨项目照搬。
- 状态：active

## E-20261128-001 · fail-closed：资产预览≠运行证据，P0 未修不签样

- 场景/问题：静态美术预览/截图过关，但运行时 VFX 池冻结、遮挡/可读性崩坏。
- 做法：资产审查与运行审查分开，只认真实运行时截图/抽帧；25% 测试用真实背景；量化优先（L*/IoU/WCAG/bbox/alpha）；任一 P0 红 → REJECT，通过项不抵消失败项；外放门槛 ≥7.0 且无 P0。
- 效果/证据：T-20261128-005《拾烬行》独立复评发现 `after_title_enter_vfx_active=0`、抽帧同一星爆 2.5s→11.5s 不消失 → 6.8/10 REJECT（静态美术预览过关）；另 T-20261127-022 6.4/10 REJECT、T-20261126-012 6.2/10 REJECT。
- 来源：T-20261128-005 / `docs/experience/2026-11-28-cultivation-art-review.md`；`docs/workflows/game-replication-playbook.md` §2.6/§3.3
- 适用范围/限制：S6 独立复评/美术 brief 验收；内部 demo 可带 CONCERNS（仍不得有 P0）。
- 状态：active

## E-20261219-008 · 强调色与稀有度色同值时：先立「语义色义表 + 几何/透明度差」再写 brief

- 场景/问题：S3a 给「受击格高亮/耐久/损毁」立视觉合同时发现既有色板复用：精良稀有度 `#5fe3c0` 与 MINT 强调色同值，选中也用 MINT 角标（2.5px/12px + 填充 α0.20），受伤红边用 CORAL——不规定层级与量化差，新反馈会被读成「选中/精良」或「挨打」。
- 做法：① 先建色义表（挡下=MINT、损毁/受损=CORAL、完整=TEXT、空槽=BORDER，新增 hex=0）；② 用「边框 px + 填充 α + 角标尺寸 + 脉冲 + 反馈行」五重区分命中态与选中/稀有度（命中 3.0px/α0.40–0.46/16px/2.5Hz/文本 vs 选中 2.5px/α0.20/12px vs 稀有度 1.0px）；③ 受伤红边只由 HP 扣减点亮，挡弹路径禁触 hurt_flash/震屏；④ 写成像素采样断言（如 (292,184) G−R≥45、同件另一格 G−R∈[25,44]）。
- 效果/证据：`godot-extraction-raid` v0.1.0 S3a：4 个 P0 之一（P0-4）专门覆盖该冲突；WCAG 实算既有最低 6.39:1（CORAL on #171623），MINT 11.26:1；新文本 0 新色即可 ≥4.5:1。
- 来源：T-20261219-011 / `godot-extraction-raid/docs/team/v0.1.0/S3a_art_brief.md` §4 P0-4；代码 `scripts/items.gd RARITY_COLORS`、`scripts/ui_theme.gd`、`scripts/backpack_panel.gd`
- 适用范围/限制：2D/UI 反馈层设计，尤其强调色同时承担稀有度/状态语义时；不适用于每个语义都有独立色相的自定义色板。阈值需按项目尺寸与色值重算，不照搬。
- 状态：active

## E-20261219-009 · S3a 给「尚未实现的视觉增量」写可跑验收：用代码常量算矩形/坐标再合成像素阈值

- 场景/问题：B2 逻辑未实现时，S3a 的 P0 验收容易退化成「看起来对」；需要在 brief 阶段就给出可复现截图命令与像素阈值，让 S3b/S4/S5/S6 事后能机械复核。
- 做法：① 从现有脚本读几何常量（如 `GRID_ORIGIN(282,174) CELL=68 GAP=6` → 2×1 物品 rect (282,174)-(424,242)）；② 给新元素定不重叠矩形并验证（toast (24,566,318,44)：x 342<396、y 610<618，与 announce/底部提示/HP 面板均不重叠）；③ 用 α 合成公式算期望像素（MINT α0.46 over #222136 ≈ (61,118,114) → 阈值 G≥100、G−R≥45）；④ 写成「固定摆拍场景 L1 + 固定文件名 + 单条检查命令」（screenshot_b2.gd + check_b2_visual.py → `B2_VISUAL_OK checks=K failures=0`）。
- 效果/证据：S3a 产出 V1–V17 共 17 条可量化验收（含 12 个 after_b2_* 文件名与 4 个 demo API 合同）；覆盖率实算 HUD 常驻 16.17% + toast 1.52% = 17.69% ≤ 18.5%；面板 46.38% / 结算 55.24%。
- 来源：T-20261219-011 / `godot-extraction-raid/docs/team/v0.1.0/S3a_art_brief.md` §3.5/§6；`scripts/backpack_panel.gd`、`scripts/hud.gd`、`scripts/result_screen.gd`
- 适用范围/限制：布局由代码常量驱动的 2D 项目；若界面由运行时自适应/字体度量决定，坐标需改用相对锚点或运行时截图再标定。阈值是【提案】，S6 以实测截图为准。
- 状态：active

## E-20261219-010 · 用真实截图像素抽样反验代码色板常量，再把 WCAG/覆盖率写进 rubric「当前」列

- 场景/问题：S3a 基线评分若只读代码或凭印象，容易把「对比度达标/覆盖率超标」写错；且 α 面板叠加后实际颜色 ≠ 常量字面值。
- 做法：① 对既有真实 GPU 截图用 PIL 采样已知位置（空格中心 (390,282)=#222136、面板底 (400,480)=#141222 / (276,170)=#141221、详情卡 (760,320)=#1b1a2e）反验代码常量；② 用相对亮度公式实算 WCAG（TEXT 14.92 / DIM 6.42 / MINT 11.26 / CORAL 6.39 / AMBER 11.81 on 合成面板 #171623）；③ 用代码矩形求和算覆盖率（HUD 149,008px²=16.17%、背包 46.38%、结算 55.24%）并写入 9 维 rubric 的「当前」列（基线加权 6.45 < 7.0）。
- 效果/证据：`godot-extraction-raid` v0.0.0：抽样 3 点与常量一致（#222136 精确一致；#141221 ≈ PANEL α0.95 over BG_DEEP）；rubric 发现唯一不及格项「模块化/系统可读性 3.0」→ 4 个 P0 全部对准它。
- 来源：T-20261219-011 / `godot-extraction-raid/docs/team/v0.1.0/S3a_art_brief.md` §2.2–§2.3；`docs/shots/05_backpack_1280x720.png`、`docs/perf.json`
- 适用范围/限制：有真实 GPU 截图且布局坐标可映射到屏幕像素的项目；半透明叠加色按合成后颜色计算对比度，不用常量原值。
- 状态：active

## E-20261220-001 · S6 独立复评自写像素核验脚本 + 复跑，不直接采信实现者/QA 的 check 输出；V 项代理与真实画面不符时换更直接的物理量

- 场景/问题：S6 时 S4/S5 已有 36/14 项像素断言；若直接引用就成「实现者自证」。且 S3a 的 V16「近白像素计数」、V17「整带亮度比」两项口径在真实截图上不成立（before 近白 8–13 ≠ brief 的 0；整带亮度比 0.62 达不到 20–40%）。
- 做法：① S6 自写脚本只读 `shots/` 的真实 GPU PNG，阈值全抄 brief，独立复算 V1–V17 + must-keep + WCAG + 覆盖率（47 项）；② 另跑 smoke / autoplay / QA 探针 / S4·S3b check 做交叉复跑；③ 口径对不上的项改用更直接代理：V16→背包多边形区 G 均值 after−after16（+61）、V17→MINT 通道差均值比（0.202 ∈[0.20,0.40]），并写进 gate notes + 立 P2 修下一版 brief 口径，**不写成通过**。
- 效果/证据：`S6_REVIEW_CHECK_OK checks=47 failures=0`；复跑 smoke 374/374、autoplay 24/24、QA 探针 61/61、B2 视觉 36/36、S3b 视觉 32/32；加权 7.38 → APPROVE。
- 来源：T-20261220-003 / `godot-extraction-raid/docs/team/v0.1.0/S6_art_review.md` §1.2/§4 P2-3、`S6_review_check_output.txt`、`s6_review_check.py`
- 适用范围/限制：任何已有上一棒像素/逻辑断言的 S6 复评；brief 指标代理在真实画面不成立时，换成与视觉效果更直接的物理量并在 notes/P 项披露，不偷偷改 brief 阈值。
- 状态：active

## E-20261220-002 · 世界层 FX 在光照层之下会被压暗：用「峰值像素 vs 局部底」量化浮字对比，挡弹主通道交给 ui_layer

- 场景/问题：SDF 手电用全屏光照 CanvasLayer（3）盖在 world 上，world 侧 `fx` 的「挡下」浮字被压暗（S3b 只预警未量化）；25% 缩略下浮字不可辨。
- 做法：用 4× 裁图 + 峰值像素/局部底算对比：峰值 (89,178,155) vs 局部底 (52.6,48.7,68.1) = **4.85:1**、中位 ≈3:1（15px bold 大号字 3:1 线附近）。结论：HUD toast（ui_layer）才是归因主通道（归因 11/11=0 fail 够用），浮字/弧只算辅助；P2 提案把 `apply_world_hit` 改挂 ui_layer 侧 fx，验收阈值「浮字峰值对比 ≥6:1 且 V1/V11 不变」。
- 效果/证据：`after_b2_block_hud_1280x720.png` 浮字区 (583..619,319..336)；`qa_01_block_hud_25pct.png` 浮字不可辨、MINT 弧可辨；`s6_review_crop_world_4x.png`。
- 来源：T-20261220-003 / `S6_art_review.md` §4 P2-2；S3b §10 风险条目
- 适用范围/限制：全屏光照/遮罩/调色 CanvasLayer 位于 world 之上、又在 world 侧画 UI 性浮字/标记的 2D 项目；具体对比阈值按该画面底色重算。
- 状态：active

## E-20261220-003 · 结算账本「损毁 M 件」用条目数 vs 明细 ×N 实体数：量词/口径要在 brief 阶段钉死（件/项/种）

- 场景/问题：账本摘要 `M = destroyed.size()`（按 id 聚合的条目数）用「件」→「损毁 2 件」与同带列表「便携示波器 ×1 · 急救凝胶 ×3」（4 个实体）并列，容易被读成 2 个实体（QA 先发现，S6 4× 裁图复核）。
- 做法：S6 在 4× 账本裁图核对摘要/列表/数值一致后立 P2（不阻断）：文案改「损毁 M 项」或 M=Σcount「损毁 4 件」；建议 S3a 类 brief 的验收条件里把「计数单位（条目/实体）与量词一致」写成可测项。
- 效果/证据：`s6_review_crop_ledger_4x.png`；`hit_feedback.gd:366` `var m := destroyed.size()`；S5_qa.md O8；P2-1。
- 来源：T-20261220-003 / `S6_art_review.md` §4 P2-1
- 适用范围/限制：带「聚合计数 + 明细列表」的结算/统计 UI，尤其数字单位与列表项单位不同的场景。
- 状态：active

## E-20261220-004 · S3a 给 web 3D 俯拍场景写美术 brief：先用只读 Playwright 探针拿屏幕 bbox / 射线命中 / DOM rect / WCAG，再用冻结 simTime 的 hover 像素 diff 当可复跑验收

- 场景/问题：web-papercraft-town v0.1 的 visual_delta 是「可折地标 hover 折痕 + 首屏一句话 + 因果 toast」——没有现成截图能证明「玩家找不到 / hover 没反应」，凭印象写 P0 会变成主观判断。
- 做法：写只读探针（headful Chromium，不写工程文件）：① 用 `api.THREE + api.camera` 把 7 件地标世界 bbox 的 8 角投影成屏幕 bbox（1440/1280/390 三视口）；② 用与 `pickHotspot` 同规则的 Raycaster 在 `hot[name]` 屏幕点查首命中 hotspot（v0.0.0：bridge/house0..4 → 无 hotspot → ground）；③ 读 DOM rect/字号/`getComputedStyle` 算 WCAG；④ `stopAutoForManual()+restart(true)+step(3.0)` 冻结 simTime 后，mouse.move 到地标 → 截图 clip bbox+14px → 用 PIL 算 `ΔL* mean / changed(|ΔL*|≥4)% / newly_dark(L≤35 且原≥45)`；非 hover 两帧 diff=0.00 → hover diff 可复现；⑤ 把阈值写成 `s3a_accept.cjs`（28 checks）并在基线上先跑一遍，FAIL 清单即待关闭项。
- 效果/证据：基线 v0.0.0 → 28 checks 结果落 `s3a_accept_baseline.json`（PASS 仅 V6/V12/V0 等；V1–V5/V7–V11/V13–V18 全 FAIL）；7 地标 bbox 1440 为 159–287 px 宽，390 下 bridge 仅 92×33（<44 触摸线）；V16 实测按压态 tool `[2.75, 3.99]`、chip `[3.46, 4.46]`。
- 来源：T-20261220-008 / `web-papercraft-town/docs/team/v0.1.0/{S3a_art_brief.md §2/§5, s3a_accept.cjs, s3a_px.py, s3a_accept_baseline.json}`
- 适用范围/限制：有 `__papercraft.step()/getState()/camera` 确定性钩子的 three.js 页面；无确定性时钟的项目需改用 `page.screenshot` 前停 rAF 或做帧对齐。阈值按本画面亮度与尺寸定，不照搬。
- 状态：active

## E-20261220-005 · 46° 俯拍全画幅场景没有「纯黑剪影」法：用 Otsu 阈值剪影 + 25% 缩略 + 地标 bbox 标注图替代，并在 NOT ASSESSED 写「近似」

- 场景/问题：美术总监 checklist 要求「纯黑剪影」验轮廓，但俯拍 diorama 场景没有透明背景，全画面都是场景（地面/影子/天空）→ 直接阈值会把地面与影子混在一起，硬写「剪影通过」是假证据。
- 做法：① 把 L* 直方图做 Otsu 求阈值（本图 L*<59.8 置黑、其余白）→ 看屋窗/桥拱/风车叶/钟面是否成清晰负形；② 25% 缩略（360×225）+ 灰阶一并看，地标可辨性按「地标」而不是「角色」评（25% 下阿折 ~13px 只剩色点 → 如实写）；③ 用投影 bbox 画标注图（7 可折地标红框 + 现有热点青圈），S3b/S6 可逐框核对；④ 在 brief 的 NOT ASSESSED/附注明确「剪影法仅近似，不宣称 100% 等价」。
- 效果/证据：`s3a_analysis_overview_silhouette.png` / `s3a_analysis_silhouette_25pct.png` / `s3a_analysis_overview_25pct_360x225.png` / `s3a_annot_foldables_1440x900.png`；轮廓/剪影维度当前分 7.5 并写明「25% 下阿折不可辨」。
- 来源：T-20261220-008 / `web-papercraft-town/docs/team/v0.1.0/S3a_art_brief.md` §2.1/§10
- 适用范围/限制：俯拍/等距/全画幅铺满的无透明底场景（diorama、桌游、俯视策略）；2D 透明底 sprite 项目仍用标准纯黑剪影。
- 状态：active

## E-20261220-006 · CSS 渐变按压态要按「每个色标」分别算 WCAG：只看变量值会漏——顶档 #e37a55 只有 2.75:1，底部 #c9583b 也才 3.99:1

- 场景/问题：S3a 审 v0.0.0 UI 时，`.tool[aria-pressed=true]` 写 `linear-gradient(180deg, #e37a55, var(--coral))` + `#fff7e8` 字；只拿变量 `--coral #c9583b` 算是 3.99:1（已 <4.5），顶档 `#e37a55` 更只有 2.75:1；`.chip` 按下态同理（3.46 / 4.46）。
- 做法：① 在探针里把 `aria-pressed` 置 true 读 `getComputedStyle().backgroundImage`，正则抽出每个 `rgb()` 色标逐个算对比，取最小值判 AA；② 给候选色先算数再写 brief：tool 顶 `#b84c32` 4.79 → 底 `#9f3f2a` 6.13；chip 顶 `#386f6c` 5.39 → 底 `#2f6360` 6.41；③ 同理给折痕色定参数：墨 `#3a271c` 对地面 7.97 / 广场 10.54 / 阴影 2.97，珊瑚 `#c9583b` 对地面仅 2.40 → 选墨线 + 奶油 `#fff7e8` 衬边（对阴影 4.46），不用珊瑚画折痕。
- 效果/证据：V16 基线 tool `[2.75, 3.99]`、chip `[3.46, 4.46]`（FAIL）→ 写入 P1-2；V17 brand small 3.14、brief 3.19（FAIL）；V12 toast 9.06 / hint 5.01 通过。
- 来源：T-20261220-008 / `web-papercraft-town/docs/team/v0.1.0/S3a_art_brief.md` §2.3、`s3a_accept.cjs` V16/V17
- 适用范围/限制：任何 CSS 渐变/半透明底上的文字对比验收；渐变取最差色标、α 文字按合成后颜色算（不取字面值）。
- 状态：active

## E-20261220-007 · 玩家原话→效果表 + 同路线 A/B（同相机/曝光/时间/种子）作 S3a/S6 视觉验收（game-visuals v3.0）

- 场景/问题：S3a brief 常写成「更高级/更有氛围」等不可测词；S6 复评光照/氛围改动时，前后两张图相机、曝光、时段或粒子数不一致，无法归因。
- 做法：① 用 `game-visuals` 的「原话→效果→看什么」表落 brief：sparkle=视角相关金属 glint / 水面掠过高光 / 飘浮光点（区分收集瞬时爆发）；「地板随移动闪」先怀疑走样（细法线、过滤、亚像素边缘）；「窗口光填满房间」=间接光，对比阴影侧与彩墙旁中性墙并看高光/角落漏光；「ray-traced 观感」先找参考线索（软接触影/镜面/粗糙反射/反弹色）再选便宜实现；霓虹=自发光字+克制光晕+地面染色（关光晕地面仍受光）；「像塑料」=粗糙度尺度/金属 vs 漆/环境反射/色彩空间/灯尺寸；「电影感」=构图+有理由的光源+层次+明度+焦点剪影；「像 4K」=输出尺寸/渲染缩放/纹理/过滤/UI 缩放/运动清晰度分开查并读真实帧尺寸。② 验收：同路线 with/without、同相机/曝光/时段/种子；看静帧+慢摇+繁忙瞬间、按 play size、再看另一角度与最低配目标；记录帧时间/清晰度/新错误。③ 红旗：效果让一切更吵（先压背景再谈粒子/bloom）；转镜头就穿帮（屏幕空间限制）；贵且卡；低特效后线索消失（保留稳定形状/声音/动作线索，避免快速高对比闪烁）。
- 效果/证据：T-20261220-010 读上游 v3.0.1 `skills/disciplines/game-visuals/SKILL.md` + `references/looks.md` / `renderers.md`（Reviewed 2026-12-14，Apache-2.0）；本地 active `.claude/skills/game-visuals/`；与既有 E-20261220-006（CSS 渐变按每个色标算 WCAG）互补。
- 来源：T-20261220-010；https://github.com/gamedev-skills/awesome-gamedev-agent-skills（commit `4a1a306d`，v3.0.1，访问日期 2026-12-20，Apache-2.0）；`docs/workflows/game-dev-skill-router.md`
- 适用范围/限制：S3a 视觉 brief 与 S6 复评中的光照/材质/氛围类改动；Godot 4.6 GL Compatibility 先查 `game-tech` R17 fallback（4.7+ 的 Forward+/AgX 等按 4.6 实测）；不替代 9 维 rubric 与 fail-closed 门槛。
- 状态：active

## E-20261223-001 · 美术证据用「统一画布」一页互引（before/after、GIF、风格参考），不散在目录里

- 场景/问题：美术 brief/复评的参考图、before/after、GIF 分散在 `shots/`、`docs/team/<ver>/`，评审与被评审者靠路径口口相传；素材来源/许可容易只写在 CREDITS 里没和画面挂钩。
- 做法：在项目 `docs/PROJECT_CANVAS.md`（模板 `docs/game-team/templates/PROJECT_CANVAS.template.md`）的「资产」表逐行登记：类型 / 文件相对路径 / 来源·许可 / 用在哪（如 `after_*.png` → VERSION 效果对比；`demo.gif` → README）；S3a/S6 引用画布行而不是复制路径；素材 provider 只记「BYOK 用了哪家产出什么」，不写 key（OhMyGame 的 49 provider / 12 内置媒体插件仅作 provider 对照，不装 beta）。
- 效果/证据：模板已落地；OhMyGame 统一画布把文档/图/视频/3D/音频节点互引、`.ohmygame/media/` 原始件不随分享上传（`docs/ohmygame-eval/README.md` §2.2 / §2.5）。
- 来源：T-20261223-002；`docs/game-team/templates/PROJECT_CANVAS.template.md`；https://github.com/WhiteTowerAI/ohmygame（访问日期 2026-12-23，Apache-2.0）
- 适用范围/限制：只做索引，不改评分 rubric/门禁；复刻项目仍须 `docs/复刻来源与效果对照.md` + `CREDITS.md`；外部素材许可必须真核实。
- 状态：active
