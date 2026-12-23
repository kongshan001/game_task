# v0.1.0 · 背包里的物品现在真的会挡子弹——装什么、放哪格，决定你哪里中弹

- 日期：2026-12-20 · 上一版：v0.0.0 · 类型：minor
- 主假设：把 6×4 背包从容量变成真实受击体积——物品按格挡子弹、计耐久，受击格高亮，结算显示挡下的子弹。（id=B2）
- 一句话变更（玩家语言）：背包里的物品现在真的会挡子弹——装什么、放哪格，决定你哪里中弹
- 用户可感知 delta：是 · 判定：positive（effective=positive） · 体验分 Δ +1.5
- gates_pass=True · g9_ok=True · commit=—

## 效果对比（同机位 / 同场景）

| 之前 | 之后 |
| --- | --- |
| ![before](../../../../../../godot-extraction-raid/docs/team/v0.1.0/shots/before_02_map_1280x720.png) | ![after](../../../../../../godot-extraction-raid/docs/team/v0.1.0/shots/after_b2_block_backpack_1280x720.png) |
| ![before](../../../../../../godot-extraction-raid/docs/team/v0.1.0/shots/before_04b_combat_1280x720.png) | ![after](../../../../../../godot-extraction-raid/docs/team/v0.1.0/shots/after_b2_block_backpack_4x.png) |
| ![before](../../../../../../godot-extraction-raid/docs/team/v0.1.0/shots/before_04b_combat_25pct.png) | ![after](../../../../../../godot-extraction-raid/docs/team/v0.1.0/shots/after_b2_block_hud_1280x720.png) |
- GIF：`../../godot-extraction-raid/docs/team/v0.1.0/shots/demo.gif`
- MP4：`../../godot-extraction-raid/docs/team/v0.1.0/shots/demo_b2_s3b.mp4`

## 指标 before → after

| 指标 | 本版 | Δ | 来源 |
| --- | ---: | ---: | --- |
| 体验分（0–10） | 7.1 | +1.5 | S7_player_review.json |
| 六维 fun/clarity/novelty/depth/polish/replay | 6.8/7.3/7.8/6.4/7.3/6.6 | — | S7 |
| idea N/D/C/F/A | 5/4/3/4/4 = 20 | — | S2_design.json |
| FPS avg / P95 / dc max | 96.29 / 14.32 / 232 | — | perf |
| QA verdict / P0 / P1 / smoke | PASS / 0 / 0 / 374 | — | S5_qa.json |
| 美术复评（分 / verdict） | 7.38 / APPROVE | — | S6_art_review.json |
| 用户裁定 | 未评 | — | user_verdict |

## 下一版假设

- v0.2.0（GTL §6.2 Branch A 预注册）：把 B2 从「能用」推进到「能读、可构筑」——加入背包内换格（把已装物品移到指定格，非被否 N18 背包朝向旋转；让「放哪格」可操作）+ 1 件占格「防弹板」+ 敌人开火前 0.5s 亮出将命中的背包格（N6）；若成立，则 >=4/5 模拟/真人玩家能说出 >=1 条「带什么/放哪格/怎么站」策略并首局至少一次主动改布局，送受击归因可读率 >=90%，体验分相对 v0.1.0 Δ >= +0.5；若 <3/5 说得出策略 或 Δ < +0.5 → 该扩展不成立，S2 须换假设（或评估 Branch B · B9 假声源）。

## 证据与链接

- QA：`godot-extraction-raid/docs/team/v0.1.0/S5_qa.md` · 美术复评：`godot-extraction-raid/docs/team/v0.1.0/S6_art_review.md` · 调研：`godot-extraction-raid/docs/team/v0.1.0/S1_market.md`
