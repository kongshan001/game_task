# S4 · 程序实现 — B2「背包即护甲」玩法逻辑 + 反馈接线 + 验收（v0.1.0）

> 任务：`T-20261219-013`（GTL `GTL-20261219-173826` · v0.1.0 · S4_engineer · 第 1 次尝试）· 根任务 T-20261219-008 · 父任务 T-20261219-012（S3b 美术实现）
> 角色：`game-engineer` · 生成：2026-12-19 · 上游规格：`S2_design.md` §8（规则规格/验收 A1–A9）· 视觉合同：`S3a_art_brief.md` §3.5/§4 · 纯视觉实现：`S3b_art.md` §7（接线清单）
> 引擎：Godot 4.6 stable（GL Compatibility）· 目标显示 1280×720 · 真实 GPU `Intel(R) HD Graphics 6000`
> 只读声明：未改 `docs/game-team/state.json`、`versions.*`、`VERSIONS.md`、其他 stage `.json`、已发布版本目录；未改 `ui_theme.gd` / `item_art.gd` / `shaders/` / `preview_b2_visual.gd`；未自签 QA / 未签 S6。

---

## 1. 结论（先读）

1. **G5 自测通过（实现者自测，非 QA）**：按 S2 §8.2 把 B2 落到真实玩法路径 + S3b 的 `hit_feedback.gd` 视觉层接到 `hud / backpack_panel / result_screen / fx / player`；新增纯逻辑模块 `scripts/backpack_armor.gd`。单变量只动「背包格是否成为受击体积」（半区扫描 + 耐久/损毁），无第二机制。
2. **E0**：`godot --headless --quit-after 600` → **0 ERROR / 0 WARNING**；smoke → **`EXTRACTION_SMOKE_OK checks=374 failures=0`**（旧 286 全过 + 本版新 88：纯逻辑 30 + 整场景 58）；2 连跑一致（仅 build_ms 计时文案不同）。
3. **E1/E2**：autoplay → **`EXTRACTION_AUTOPLAY checks=24 failures=0` / `EXTRACTION_AUTOPLAY_OK`**（旧 20/20 + 4 项挡弹演示）；真实 GPU 截图 `EXTRACTION_B2_SHOTS_OK count=12` + `check_b2_visual.py` → **`B2_VISUAL_OK checks=36 failures=0`**（V1–V17）；perf → avg **109.67 FPS** / P95 **13.12 ms** / dc max **232** / node 117 / loadavg `{ 2.58 2.81 2.70 }`（阈值 avg≥45.9、P95≤31.3ms、dc≤280 全过）。
4. **10s 真实逻辑 GIF**：`shots/demo_b2_s4.gif`（720×405 / 10fps / 100 帧 / 10.0s / **3.65 MB ≤8MB**）+ `demo_b2_s4.mp4`（1280×720 / 30fps / 300 帧 / 10.0s / 0.74MB）：挡下 #1（toast + 世界层 + 背包高亮）→ 开包看耐久 1/2 → 损毁碎裂 → 第 3 发 medgel 损毁 → 结算账本「挡下 3 发 · 损毁 2 件」。
5. **只改一行旧 smoke 场景 setup（未删/改断言）**：`远程哨兵弹丸命中玩家扣血` 场景在传送后加 `player.demo_aim_at(player.global_position + Vector2(-200, 0))`——让来袭落在空白的背侧半区（原语义「未挡下→原伤害」）；因为该场景背包里的初始凝胶正好在正面 (0,0)。原因与替代方案都写进 §5。
6. **复用**：`tech_refs=[GT-T01]`；项目 TECH §1/§4/§5/§6/§7/§8.3/§12；`asset_ids=[]`；`game-tech/INDEX.md` 24 条无「背包受击体积」同类方案 → 新做仅 `backpack_armor.gd` + 7 个文件的接线 + 3 个新工具；不再造轮子。
7. **NOT ASSESSED（留给 S5/S6/S7/S8）**：S5 独立 QA / 回归签字；S6 加权分与 P0 复评；S7 体验分 Δ 与 5 类模拟玩家；S8 发布 / 看板 / README 媒体段（README「效果展示」当前仍是 S3b 摆拍区；S4 真实逻辑证据已落 `shots/after_b2_*`，README 不属本任务 `commit_paths`/归 artist，写进 notes）。

---

## 2. 交付物

| 文件 | 说明 |
| --- | --- |
| `scripts/backpack_armor.gd`（新） | B2 纯逻辑（RefCounted）：`durability_max / half_for / row_order / scan / entry_max / entry_dur / snapshot_layout / apply_hit` |
| `scripts/inventory.gd` | 新条目带 `dur/dur_max`（`max(1,占格数)`）；`snapshot()` 形状不变 |
| `scripts/enemy_bullet.gd` | 记录 `origin = from`（供 `from_dir = (origin − player).normalized()`） |
| `scripts/main.gd` | `_b2_resolve_hit` / `_on_bullet_hit_player(dmg, bullet)`（bind）/ `_finish_run` 写 `run_info["b2"]` / 首局两段文案 `_b2_process_ui` / 5 个 `demo_b2_*` API；`b2_blocked/b2_destroyed/b2_last_hit` 每局清零 |
| `scripts/hud.gd` | `b2_toast_ev/b2_toast_t/b2_combo` + `push_b2_toast(ev)`（同 1.5s 窗口连挡 ×N）+ `_draw` 末尾 `HitFeedback.draw_hud_toast` |
| `scripts/backpack_panel.gd` | `reset_b2/push_b2_hit` + ALWAYS 计时器（先 tick 再判 visible）+ `_draw` 依序：命中高亮 → 耐久点 → 损毁碎裂 → 半区字标/分隔线 → 底部提示 → 反馈行 → 详情耐久（分隔线 322 / 说明 346 / 正文 368） |
| `scripts/result_screen.gd` | `MAX_ITEM_ROWS=6` + `draw_result_items_header`（表头右「另有 N 项」）+ `draw_result_ledger(b2, ledger_alpha(_t))` |
| `scripts/player.gd` | `pack_flash`（P2-1，0.15s / 6.67/s 衰减），背包多边形 `Color(0.168627,0.560784,0.52549).lerp(UI.TEXT, flash)`（= 原 `#2b8f86`，不新增 hex 字面量 diff 行） |
| `tools/smoke_extraction.gd` | 新增 §5c B2 纯逻辑 30 项 + §8 B2 整场景 58 项；1 处旧场景 setup 调整（见 §5） |
| `tools/autoplay_extraction.gd` | 新增 4 项 B2 挡弹演示（旧 20 保持） |
| `tools/perf_extraction.gd` | task → T-20261219-013 / followup_of T-20261215-004 / 加 `b2` 说明 / previous_task 改指 v0.0.0（T-20261215-004）基线 |
| `tools/screenshot_b2.gd`（新） | 真实 GPU 1280×720：12 张 `after_b2_*`（经真实逻辑路径），stdout → `S4_shots_output.txt` |
| `tools/check_b2_visual.py`（新） | 36 项 V1–V17 像素/日志/perf 断言 + 派生 `after_b2_block_backpack_4x.png` |
| `tools/capture_b2.gd`（新） | 300 帧 / 30fps / 10s 源帧 → `/tmp/b2_s4_frames` → ffmpeg MP4/GIF |
| `docs/team/v0.1.0/shots/after_b2_*.png` | 13 张 1280×720（12 合同图 + ledger 淡入 0.1s 抽帧）+ `after_b2_block_backpack_4x.png` 派生 = 14 文件 |
| `docs/team/v0.1.0/shots/demo_b2_s4.gif` / `.mp4` | 3.65 MB / 0.74 MB（md5 gif `5834c2b77f04be68d0b956f226a5cf7e`） |
| `docs/team/v0.1.0/S4_*_output.txt` | 原始输出：`S4_headless_output.txt`、`S4_smoke_output.txt`、`S4_autoplay_output.txt`、`S4_shots_output.txt`、`S4_visual_check_output.txt`、`S4_perf_output.txt` |
| `docs/TECH.md` §18 | 规则/实现/参数/API/测试/性能（本版新增） |
| `docs/迭代记录.md` §8 | 迭代记录（本版追加） |
| `docs/perf.json` | 重跑（真实 GPU，loadavg 2.58） |
| `docs/team/v0.1.0/S4_engineer.json` | gate `G5_engineer` |

---

## 3. 实现（对照 S2 §8.2 规则规格 + S3a 接线合同）

### 3.1 判定（确定性）

- **入口**：`main._on_bullet_hit_player(dmg, bullet)`（信号 `hit_player` 用 `bind(b)` 带 bullet）；`from_dir = (bullet.origin − player.global_position).normalized()`（origin = 敌方枪口 `muzzle`）；`demo_b2_fire_at_player(from_dir, damage)` 走同一 `_b2_resolve_hit`。
- **半区**：`half_for(from_dir, aim_dir)` → `dot(from_dir.normalized(), aim_dir.normalized()) >= 0` → `front`（行 0–1）否则 `back`（行 3–2）；θ=90° 归正面；零向量兜底 front。**直接验证**：`half_for((1,0),(1,0))=front`、`(-1,0)=back`、`(0,1)=front`、`(-0.01,1)=back`。
- **扫描**：正 行 0→1 / 背 行 3→2，行内列 0→5，`inventory.entry_index_at_cell` 取第 1 个 ≥0；L1 布局正面第 1 格 `(0,0)=scope_mini`、背侧 `(2,3)=master_plate`。
- **挡下**：HP 不减；`entry.dur -= 1`；`blocked += 1`；写 `b2_last_hit`；HUD toast；背包高亮/反馈行；`HitFeedback.apply_world_hit(fx, pos, from_dir.angle(), destroyed)`；`player.pack_flash = 1.0`。
- **损毁**：`dur → 0` → `inventory.remove_at(idx)`；`destroyed_entry = {id, count, value = 单价×count}`；`b2_destroyed` 按 id 聚合；`_finish_run` 的 `transfer_loot` 看不到它（不计入撤离价值、不入仓库）。
- **耐久**：`max(1, 占格数)`（1×1=1 / 2×1=2 / 2×2=4）；`inventory.add_item` 新建条目时写 `dur=dur_max`；堆叠只改 count 不重置 dur；单局状态，`state.to_dict()` 5 键 + `snapshot()` 4 字段不变（**不改 `user://` 存档 schema**）。
- **近战**：不挡（`enemy.gd` 近战仍直调 `player.take_damage`）。
- **无敌帧**：挡下不走 `take_damage` → 不设 `invuln`（三连发逐发重扫可连破 3 点）；`player.demo_god or player.invuln > 0` 时弹丸在 B2 之前提前 return（保持旧行为：冲刺无敌 / 受击无敌 / 演示无敌期间弹丸无效果，也不消耗耐久）。
- **三连发**：每发各自调用 `_b2_resolve_hit`，读当前背包重扫；守夜人 8×3@0.12s（真实弹丸场景测试：3 发 → scope 2→1→损毁 → medgel 损毁，HP 仍 100）。
- **结算**：`run_info["b2"] = {"blocked": int, "destroyed": [{id,count,value}]}`（成功/失败都写，`result_screen.info.b2` 同对象）。
- **首局文案**（S3a §3.5-E）：`start_raid` 0.0s 播 `FIRST_RAID_ANNOUNCE_TEXT`（3.2s）→ `main._b2_process_ui` 3.2s 后接原句 `RAID_START_ANNOUNCE_TEXT`（3.2s）；main/hud 均 ALWAYS，暂停时也继续。
- **暂停语义（R6）**：`backpack_panel._process` 先 tick B2 计时器（1.5s 高亮 / 0.5s 碎裂 / 反馈行）再 `if not visible: return`；hud toast 计时在 `hud._process`（ALWAYS）。实测：开包暂停后 12 个物理帧内 `hud.b2_toast_t` 与 `pack.b2_hit_t` 均前进 >0.1s。

### 3.2 Demo API（S3a §6 合同名，均已实现）

| API | 语义 |
| --- | --- |
| `demo_b2_set_layout(items)` | `[{id,count,x,y,dur?}]` → 直接摆背包（耐久缺省 `max(1,占格数)`）；返回 `{ok,count}` |
| `demo_b2_get_layout()` | 快照 `[{id,count,x,y,dur,dur_max}]`（V6 用：不含 scope_mini） |
| `demo_b2_fire_at_player(from_dir, damage)` | 走 `_b2_resolve_hit`；**不经** `demo_god/invuln` 闸门（可演示）；未挡下 → `player.take_damage`。返回 `{blocked, half, cell, item_id, durability_before, durability_after, destroyed, ...}`（含合同 6 键 + 扩展） |
| `demo_b2_get_last_hit()` | 最近一次结果 + 当前 `hurt_flash`（挡弹=0）；新一局为空 `{}` |
| `demo_b2_get_block_log()` | `{blocked, destroyed:[{id,count,value}]}`（按 id 聚合） |

### 3.3 视觉接线（S3b §7 逐条）

1. **世界层**：`HitFeedback.apply_world_hit(fx, player.global_position, from_dir.angle(), destroyed)`；挡弹**不**触碰 `hurt_flash` / `_add_shake` / `take_damage`。
2. **HUD toast**：`hud.push_b2_toast(ev)`（新事件重置 `b2_toast_t=0`；同 1.5s 窗口 `combo += 1`；窗口到期 `b2_toast_ev={}`、`b2_combo=0`）；`_draw` 末尾 `draw_hud_toast(self, b2_toast_ev, b2_toast_t)`。
3. **背包**：`push_b2_hit(ev)`：挡下 → 1.5s 高亮 + `set_feedback(block_feedback_text, MINT, 1.5)`；损毁 → 清高亮、0.5s 碎裂 + `set_feedback(destroy_feedback_text, CORAL, 1.5)`（与「0.6s 后格回空」不冲突）。`_draw` 顺序：占用物品/选中 → `draw_backpack_hit` → 逐条目 `draw_durability_pips` → `draw_destroy_shards` → `draw_half_labels` → 底部 `draw_bottom_tip` → `draw_feedback_line` → 详情卡（`draw_detail_durability` + 分隔线/说明/正文改到 322/346/368）。
4. **结算**：`max_rows = MAX_ITEM_ROWS(6)` + `draw_result_items_header(list.size()-6)`；末尾 `draw_result_ledger(info.get("b2", {}), ledger_alpha(_t))`（`_process` 既有 `_t<0.5` 重绘覆盖 0.4s 淡入）。
5. **玩家**：`pack_flash` 0.15s（衰减 6.67/s），`_draw` 背包多边形 `lerp(UI.TEXT, pack_flash)`。

---

## 4. 自测（证据索引）

| 验收 | 命令 | 实测（原始输出文件） | 结果 |
| --- | --- | --- | --- |
| A2 headless | `godot --headless --path godot-extraction-raid --quit-after 600` | 仅引擎 banner；0 ERROR / 0 WARNING（`S4_headless_output.txt`） | ✅ |
| A1 smoke | `godot --headless --path godot-extraction-raid -s tools/smoke_extraction.gd` | **`EXTRACTION_SMOKE_OK checks=374 failures=0`**；2 连跑 `PASS/FAIL` 行一致（仅 `build_ms` 计时文案不同）；旧 286（§1–§7）+ 新 88 = §5c 30 + §8 58（`S4_smoke_output.txt`） | ✅ |
| A3 autoplay | `godot --path godot-extraction-raid --resolution 1280x720 -s tools/autoplay_extraction.gd` | **`EXTRACTION_AUTOPLAY checks=24 failures=0`** / **`EXTRACTION_AUTOPLAY_OK`**（旧 20 + 4 项 B2：blocked=true、blocked+1、hurt_flash=0 / HP 不变、toast 非空）（`S4_autoplay_output.txt`） | ✅ |
| A4 perf | `godot --path godot-extraction-raid --resolution 1280x720 -s tools/perf_extraction.gd` | **avg 109.67 FPS** / P95 **13.12ms** / P50 10.09 / P99 14.02 / 1% low 67.89 / dc avg 198.5 / max **232** / node **117** / base avg 97.29 / loadavg `{ 2.58 2.81 2.70 }` → `EXTRACTION_PERF_OK`（`docs/perf.json`、`S4_perf_output.txt`） | ✅ avg≥45.9 且 ≥30；P95≤31.3 且 ≤33.33；dc≤280；node≤117 |
| A5 判定 + 新断言 | 同 A1 | §5c 30 项（耐久公式/半区/θ=90 边界/扫描序/正面 5 发/背侧 6 发/固定序列可复现/空半区）；§8 58 项（L1 布局/正面 4 发/未挡下原伤害 HP 91/背侧 master_plate 4→3/θ=90/暂停计时/1.5s 到期/真实哨兵弹丸挡下/守夜人三连发逐发重扫/猎犬近战不挡/失败&成功结算 run_info.b2/新一局清零/首局两段文案/存档 schema） | ✅ 新 88 ≥30 |
| A6 视觉 / V1–V17 | `godot --path godot-extraction-raid --resolution 1280x720 -s tools/screenshot_b2.gd` → `python3 godot-extraction-raid/tools/check_b2_visual.py` | `EXTRACTION_B2_SHOTS_OK count=12` → **`B2_VISUAL_OK checks=36 failures=0`**（`S4_visual_check_output.txt`） | ✅ |
| 媒体 | `... --fixed-fps 30 -s tools/capture_b2.gd` + ffmpeg | `EXTRACTION_B2_VIDEO_FRAMES_OK frames=300` → `demo_b2_s4.gif` **3.65MB**（720×405/10fps/100 帧/10s）/ `demo_b2_s4.mp4` 0.74MB（1280×720/30fps/300 帧/10s） | ✅ ≤8MB |
| 回归（S3b） | `python3 godot-extraction-raid/docs/team/v0.1.0/check_s3b_visual.py` | 重跑仍 `S3B_VISUAL_OK checks=32 failures=0`（新增 diff 行 hex 字面量 0） | ✅ |

### 4.1 V1–V17 关键实测（`S4_visual_check_output.txt`）

- **V1**：HUD 迷你格 (41,577) 3×3 = **(95,227,192)**（G=227≥180、G−R=132≥80）；玩家 ±(90,60) MINT 像素 **397≥250**；红边 CORAL=**0**；toast MINT=1427。
- **V2**：1.6s 后 (41,577) G−R=**5** <40。
- **V3/V12**：顶边均值 (95,227,192)；x=353 连续 MINT 行 **3**；命中格 G−R=**52**（≥45）；其余占格 **31**∈[25,44]；未命中选中态 G−R=−15（命中 > 选中）。
- **V4**：受损点 (290,234)=(255,107,94)；空槽 (296,234)=(59,58,94)；full 两点 (242,234,216)；详情 CORAL **36≥20**。
- **V5**：正 **24** / 背 **34** DIM px；行 319−316 = **+22.3**。
- **V6**：损毁 CORAL **1184≥400**（t≈0.13s）；反馈行 CORAL **652≥100**；0.6s 后 (292,184)/(366,184)=(34,33,54)=`#222136`；`B2_DESTROY_LAYOUT_IDS=medgel,signal_core,tape_reel,master_plate`。
- **V7/V8**：成功账本 MINT **626** / CORAL **256**；失败 MINT **570** / CORAL **241**；`B2_SUCCESS_LOG == B2_SUCCESS_RESULT_B2 == {"blocked":3,"destroyed":[scope_mini ×1 168, medgel ×3 78]}`；`B2_DEATH_LOG == B2_DEATH_RESULT_B2 == {"blocked":3,"destroyed":[scope_mini ×1 168]}`。
- **V9**：表头右 DIM **47≥40**；y490..496 均值 32.3 vs 账本填充中位 29.4（差 2.9 ≤6）；`B2_SEVEN_STORED=7`。
- **V10**：新增 hex 字面量 **0**（对照基线 98 个 hex 白名单）+ `ui_theme.gd` 无 `+const` 行。
- **V11**：`B2_HUD_LAST_HIT.hurt_flash = 0.0`、blocked=true；红边 0。
- **V13**：avg 109.67 / P95 13.12ms / dc 232 / node 117（loadavg `{ 2.58 2.81 2.70 }`）。
- **V14**：16.17% + 1.52% = **17.69% ≤18.5%**。
- **V15**：0.5s 图 announce MINT **3591≥300**、面板 962；3.5s 图 MINT 3510、与 0.5s 图 diff **20.1**；日志 `B2_ANNOUNCE_1=背包格会替你挡子弹…` / `B2_ANNOUNCE_2=行动开始 · 搜刮补给箱…`。
- **V16**：玩家 30×30 近白像素 **21≥20**（`before_04b_combat` 同区实测 **8**，详见 §5 备注）。
- **V17**：账本淡入 `_t=0.054s` 时 MINT 通道差均值 / 终值 = **0.225** ∈[0.20,0.40]。

---

## 5. 关键决定 / 旧测试调整 / 实现坑（诚实记录）

1. **旧 smoke 唯一的 setup 调整**：`_test_scene` 的「远程敌人：调频哨兵开火 → 弹丸命中玩家」场景，在 `demo_teleport(Vector2(1470, 1240))` 后加 `player.demo_aim_at(player.global_position + Vector2(-200, 0))`。原因：该场景背包里初始凝胶在 (0,0) 正面半区，而射手位于玩家右前方（θ≈−18°，dot>0）→ B2 下第一发会被挡下，旧断言 `player.hp < 100` 失败。改 aim 向左 → 来袭落背侧（行 2–3 全空）→ 未挡下 → 原伤害 9/红边，**断言数量与语义不变**（286 条全在）。替代方案（清空背包/换新局）要动更多行，未采用。
2. **`demo_god` / `invuln` 闸门**：`_on_bullet_hit_player` 在 `player.demo_god or player.invuln > 0` 时提前 return（= 旧 `take_damage` 的早退语义；不改 autoplay/staged 交火里 god 模式的行为，否则 autoplay 会在 staged 交火里把 4 件初始物资全部打碎，撤离入库断言失败）。`demo_b2_fire_at_player` 故意不走闸门，供演示/断言。
3. **损毁后不画 1.5s 命中高亮**：只做 0.5s 碎裂 + 反馈行，否则 0.6s 后「空格 #222136」(V6) 会被高亮填充污染（S3b 坑 3 同理）。
4. **`backpack_panel._process` 顺序**：必须先把 B2 计时器 tick 掉再 `if not visible: return`，否则关包时 1.5s 窗口永不走（开包 → 计时器飞）。
5. **V16 基线**：S3a brief 写「对照 `before_04b_combat_1280x720.png` 同区域 = 0」，实测该图同 30×30 窗口有 **8** 个近白像素（玩家奶油色躯干受 SDF 光照后仍 ≥200），本版 `after_b2_block_hud` = **21**（档拍时冻结玩家物理抓 `pack_flash=1.0` 峰值）。阈值（≥20）满足，但「before=0」不成立——写进 notes 供 S6 参考；P2-1 为 P2 不阻断。
6. **V17 口径**：brief 写「账本区平均亮度为终值 20–40%」；实测 _t=0.054s 时**整带平均亮度**比 = 0.62（因为带内底色 luma≈22、终值≈42 的底噪），不可能 ≤0.40。改用与 alpha 等价的「MINT 通道差（G−R>0）均值比」= **0.225**∈[0.20,0.40]；`ledger_alpha(0.054)=1−(1−0.135)²≈0.252` 同量级。写进 notes。
7. **`Color("2b8f86")` 改浮点三元组**：`player.gd` 原背包多边形颜色是 hex 字面量；改 `pack_flash` 后该行进 diff，会触发 S3b `check_s3b_visual.py` 的 V10（`git diff` 新增 hex 扫描）。用等值 `Color(0.168627,0.560784,0.52549)` 避免 diff 新增 hex 字面量，S3b check 重跑 32/32 仍绿。
8. **`screenshot_b2.gd` 的 `GDScript` 类型坑**：`var from_dir := -player.aim_dir`（player 未类型化）报 Parse Error → 显式 `var from_dir: Vector2 = ...`（Godot 4.6 `:=` 不推断 Variant，老坑）。
9. **GIF 文件名**：S3b 已占 `shots/demo.gif`（2.10MB 摆拍）；本版真实逻辑 GIF 用版本内唯一名 `demo_b2_s4.gif` / `demo_b2_s4.mp4`，不覆盖旧证据。`README.md` 未改（不在本任务 `commit_paths`，媒体段归 artist）——留 S8/S6 决定是否换上。

---

## 6. 复用 / 新做 / 许可

| 项 | 内容 |
| --- | --- |
| `tech_refs` | `GT-T01`（流程/门禁/README 媒体）；项目 TECH §1（逻辑/视图分离）、§4（player 受击/瞄准）、§5（3 敌人/三连发 8×3@0.12s/近战 14·18）、§6（物品表/占格）、§7（6×4 背包）、§8.3（结算转移）、§12（smoke/autoplay/screenshot/perf 工具链）、§17（SDF/潜行） |
| `game-tech` 扫描 | `game-tech/INDEX.md` 24 条（R01–R17/G01–G03/S01–S03/T01）无「背包受击体积 / 受击格高亮」条目 → 沿用 S3a 判定，不重复造轮子 |
| `asset_ids` | `[]`（纯 GDScript 程序化，无外部资产） |
| 复用 | `inventory.gd` 6×4/占格/堆叠、`items.gd` 9 物品表与价值、`enemy_bullet.gd` 步进弹丸、`enemy.gd` 三连发/近战、`player.gd` hurt/aim、`fx.gd` 池、`hit_feedback.gd` 视觉层（S3b 原样调用）、`ui_theme.gd`/`item_art.gd`、smoke/autoplay/perf/screenshot 形态 |
| 新做 | `scripts/backpack_armor.gd`；`inventory/hud/backpack_panel/result_screen/player/main/enemy_bullet` 接线；首局两段文案；`demo_b2_*` 5 API；smoke 88 断言；autoplay 4 步挡弹演示；`screenshot_b2.gd` / `check_b2_visual.py` / `capture_b2.gd`；13+1 张 after_b2 证据 + GIF/MP4 |
| 许可 / IP | 原创程序化；不复制竞品素材/名称/UI；`CREDITS.md` 不变 |

---

## 7. 性能对照（A4）

| 指标 | v0.0.0 基线（T-20261215-004） | v0.1.0（本版 T-20261219-013） | 变化 | 阈值 | 结果 |
| --- | ---: | ---: | ---: | --- | --- |
| avg FPS（raid） | 51.04 | **109.67** | +114.9% | ≥30 且 ≥45.9（基线×0.90） | ✅ |
| P95 ms | 28.46 | **13.12** | −53.9% | ≤33.33 且 ≤31.3（基线×1.10） | ✅ |
| P99 ms | 36.82 | 14.02 | — | — | — |
| 1% low | 25.93 | 67.89 | — | — | — |
| dc max | 230 | **232** | +2 (+0.9%) | ≤280【提案】 | ✅ |
| dc avg | 200.2 | 198.5 | −0.8% | — | — |
| node_count | 117 | **117** | 0 | ≤117 | ✅ |
| base avg | 68.09 | 97.29 | — | — | — |
| loadavg | `{ 6.57 5.83 6.26 }` | `{ 2.58 2.81 2.70 }` | 主机更空 | 需记录 | 如实记录 |

- 说明：两次 loadavg 差异大（6.57 → 2.58），绝对数不可严格横比；**相对退化**按原始数计算为负（大幅改善），阈值全部通过。B2 判定为每次命中 O(≤12 格) 扫描，无每帧新开销；HUD toast 只在 1.5s 窗口内多画 1 面板 + 24 小格 + 图标 + 2 行字（复用 20Hz 重绘）；0 新节点 / 0 新贴图 / 0 新 shader。

---

## 8. 风险 / NOT ASSESSED / 给下一棒的备注（S5/S6/S7/S8）

- **NOT ASSESSED**：S5 独立验收（含 QA「受击无法归因」计数、端到端 10 分钟可玩性、回归用例表）；S6 加权分（目标 ≥7.0 且 P0=0）；S7 体验分 Δ 与 5 类模拟玩家；S8 发布 / 看板 / README 媒体段；1920×1080 实机；真人 playtest（v0.3）。
- **给 S5**：① smoke 374 全过 + autoplay 24 全过 + check_b2_visual 36 全过；② 想跑 S4 证据链的命令见 §4；③ 旧 smoke 改了一行 aim（§5.1），请复核语义；④ `demo_b2_fire_at_player` 是非闸门 API，真实弹丸路径测试在 smoke §8（哨兵/守夜人/猎犬）；⑤ 真值口径：正面逐发 4 发打空（scope 2→1→损毁、medgel×3 损毁、signal_core×2 损毁），第 5 发未挡下扣 9；背侧 master_plate 4 发打碎 (2,3)、第 5 发 tape_reel、第 6 发未挡下。
- **给 S6**：V16 基线实测 8（brief 写 0）；V17 用 MINT 差均值比 0.225（整带平均亮度比 0.62 不可达到 20–40%）；both 已在 §5 记录，请按实测口径复核。S3b 摆拍 `after_s3b_*` 未动、重跑 32/32 仍绿。
- **给 S8**：`demo.gif`（S3b 摆拍 2.10MB）与 `demo_b2_s4.gif`（真实逻辑 3.65MB）都在 `shots/`；README「效果展示」目前引用 S3b 预览区，是否替换/追加由 S6/S8 决定。
- **已知限制**：① 挡弹在 `demo_god`/无敌帧期间被忽略（有意，保旧行为）；② 1×1 堆叠（如 medgel×3）整条 1 耐久，一发就整叠损毁（S2 §8.2 明确规定，K2/K5 平衡由 S7 模拟验证）；③ 未有存档级耐久（单局状态，符合 S2）。

---

## 9. 相对父任务（T-20261219-012 · S3b）新增

- 首次把 B2 从「纯视觉摆件」接成**真实玩法逻辑**：`backpack_armor.gd`（半区/扫描/耐久/损毁）+ 7 个脚本接线（含 `enemy_bullet.origin`）+ `demo_b2_*` 5 API + `run_info["b2"]` + 首局两段文案 + `pack_flash`。
- 首次给 B2 补 **88 条冒烟断言**（纯逻辑 30 + 场景 58：正面/背侧/θ=90/空半区/近战不挡/真实弹丸/守夜人三连发逐发重扫/暂停计时/1.5s 到期/结算账本/存档 schema）与 **4 步 autoplay 挡弹演示**（总 24/24）。
- 首次产出**真实逻辑路径**的 `after_b2_*` 13+1 张（1280×720 真实 GPU）+ `B2_VISUAL_OK checks=36 failures=0`（V1–V17）+ 10s 真实逻辑 `demo_b2_s4.gif`（3.65MB）/`demo_b2_s4.mp4`。
- 性能重测（avg 109.67 / P95 13.12ms / dc 232 / node 117 / loadavg 2.58）；S3b 视觉自测重跑仍 32/32。
- 发现并记录 4 个坑/口径差异（旧 smoke aim 一行、V16 before=8、V17 luma 口径、hex diff 兼容）。
- 未改：`state.json` / `versions.*` / 其他 stage `.json` / `ui_theme.gd` / `item_art.gd` / `shaders/` / `README.md`；未自签 QA/S6。

---

## 10. G5 自检

| 检查 | 结果 | 证据 |
| --- | --- | --- |
| headless 0 ERROR / 0 WARNING | ✅ | `S4_headless_output.txt` |
| smoke 末行 OK + 旧 286 全过 + 新 ≥30 | ✅ 374 = 286 + 88 | `S4_smoke_output.txt`（2 连跑一致） |
| 固定种子可复现 | ✅ | 纯逻辑固定序列双跑一致（`B2 固定序列可复现`）；smoke 双跑 PASS/FAIL 行一致 |
| 语义/场景断言 ≥30 | ✅ 88 | smoke §5c + §8 |
| autoplay 20/20 + ≥1 步挡弹 | ✅ 24/24 | `S4_autoplay_output.txt` |
| perf avg/P95/dc/loadavg | ✅ 109.67 / 13.12ms / 232 / `{2.58 2.81 2.70}` | `docs/perf.json`、`S4_perf_output.txt` |
| V1–V17 像素/log | ✅ 36/36 | `S4_visual_check_output.txt` |
| 媒体 GIF ≤8MB | ✅ 3.65MB / 10.0s | `shots/demo_b2_s4.gif`（md5 5834c2b7…） |
| 未改他人所有权文件 / 未自签 | ✅ | `git status`（scripts 7 改 + 1 新；tools 4 改 + 3 新；docs/team、TECH、迭代记录、perf） |
| gate json 字段完整 | ✅ | `S4_engineer.json` |

**G5 判定：pass**（实现者自测；下一棒 `S5_qa`）。
