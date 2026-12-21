extends SceneTree
## S5 QA 独立探针 · B2「背包即护甲」逻辑 / 整场景 / 可玩性代理（T-20261220-001 · game-qa-lead）。
##
## 目的：独立于 S4 的 tools/smoke_extraction.gd / tools/autoplay_extraction.gd，用公开 demo API
## 与只读状态重验 S2 A5/A6/A9 的关键断言 + K1「受击无法归因」计数 + K2 信息性代理。
## 只读：不修改任何游戏脚本/资产；仅写 user://qa_probe_b2_save.json（结束时删除）。
## 用法：godot --headless --path godot-extraction-raid -s docs/team/v0.1.0/qa_probe_b2.gd
## 末行：QA_B2_PROBE_OK checks=N failures=0

const BackpackArmorScript = preload("res://scripts/backpack_armor.gd")
const InventoryScript = preload("res://scripts/inventory.gd")
const ItemsScript = preload("res://scripts/items.gd")
const HitFeedbackScript = preload("res://scripts/hit_feedback.gd")

const SAVE := "user://qa_probe_b2_save.json"

var _checks := 0
var _failures: Array[String] = []
var _attr_total := 0
var _attr_fail := 0
var _boot_ms := 0


func _initialize() -> void:
	_boot_ms = Time.get_ticks_msec()
	call_deferred("_run")


func _check(cond: bool, msg: String) -> void:
	_checks += 1
	if cond:
		print("PASS  " + msg)
	else:
		_failures.append(msg)
		printerr("FAIL  " + msg)


func _cleanup() -> void:
	var abs_path := ProjectSettings.globalize_path(SAVE)
	if FileAccess.file_exists(abs_path):
		DirAccess.remove_absolute(abs_path)


func _l1() -> Array:
	return [
		{"id": "scope_mini", "count": 1, "x": 0, "y": 0},
		{"id": "medgel", "count": 3, "x": 2, "y": 0},
		{"id": "signal_core", "count": 2, "x": 4, "y": 0},
		{"id": "tape_reel", "count": 2, "x": 0, "y": 2},
		{"id": "master_plate", "count": 1, "x": 2, "y": 2},
	]


func _run() -> void:
	_cleanup()
	_test_logic()
	await _test_scene()
	_cleanup()
	print("QA_ATTRIBUTION total=%d fail=%d" % [_attr_total, _attr_fail])
	print("checks=%d failures=%d" % [_checks, _failures.size()])
	if _failures.is_empty() and _attr_fail == 0:
		print("QA_B2_PROBE_OK checks=%d failures=0" % _checks)
		quit(0)
	else:
		for f in _failures:
			printerr("FAIL " + f)
		quit(1)


# ───────────────────────── QA-L1 纯逻辑（独立重验）─────────────────────────

func _test_logic() -> void:
	print("— QA-L1. B2 纯逻辑 —")
	var dur_ok := true
	for id in ItemsScript.all_ids():
		var d: Vector2i = ItemsScript.dims(str(id))
		if BackpackArmorScript.durability_max(str(id)) != maxi(1, d.x * d.y):
			dur_ok = false
	_check(dur_ok, "耐久公式覆盖全部 9 物品：max(1, 占格数)")

	_check(BackpackArmorScript.half_for(Vector2(1, 0), Vector2(1, 0)) == "front", "half_for：正前方 → front")
	_check(BackpackArmorScript.half_for(Vector2(-1, 0), Vector2(1, 0)) == "back", "half_for：正后方 → back")
	_check(BackpackArmorScript.half_for(Vector2(0, 1), Vector2(1, 0)) == "front", "half_for：θ=90°（dot=0）归正面")
	_check(BackpackArmorScript.half_for(Vector2(-0.01, 1), Vector2(1, 0)) == "back", "half_for：θ>90°（dot<0）→ back")
	_check(BackpackArmorScript.half_for(Vector2.ZERO, Vector2(1, 0)) == "front", "half_for：零向量兜底 front")
	_check(BackpackArmorScript.half_for(Vector2(0, 1), Vector2(0, 1)) == "front", "half_for：旋转坐标系（aim 向下，来自下方）→ front")
	_check(BackpackArmorScript.half_for(Vector2(0, -1), Vector2(0, 1)) == "back", "half_for：旋转坐标系（aim 向下，来自上方）→ back")

	# 扫描顺序：正面 行0→行1、列0→5；背面 行3→行2、列0→5
	var inv_f = InventoryScript.new()
	inv_f.clear()
	inv_f.entries.append({"id": "medgel", "count": 1, "x": 0, "y": 1, "dur": 1, "dur_max": 1})
	inv_f.entries.append({"id": "scope_mini", "count": 1, "x": 5, "y": 0, "dur": 2, "dur_max": 2})
	var sf: Dictionary = BackpackArmorScript.scan(inv_f, "front")
	_check(bool(sf["found"]) and sf["cell"] == Vector2i(5, 0), "扫描序 front：行 0 先于行 1（(5,0) 先于 (0,1)）")
	var sb_empty: Dictionary = BackpackArmorScript.scan(inv_f, "back")
	_check(not bool(sb_empty["found"]), "扫描 back：背侧半区无物品 → 未找到")

	var inv_b = InventoryScript.new()
	inv_b.clear()
	inv_b.entries.append({"id": "tape_reel", "count": 2, "x": 0, "y": 2, "dur": 1, "dur_max": 1})
	inv_b.entries.append({"id": "master_plate", "count": 1, "x": 2, "y": 2, "dur": 4, "dur_max": 4})
	var sb: Dictionary = BackpackArmorScript.scan(inv_b, "back")
	_check(bool(sb["found"]) and sb["cell"] == Vector2i(2, 3), "扫描序 back：行 3 先于行 2（master_plate (2,3) 先于 tape_reel (0,2)）")

	# 损毁：1×1 整叠 1 耐久 → 一发损毁；价值 = 单价 × count
	var inv_d = InventoryScript.new()
	inv_d.clear()
	inv_d.entries.append({"id": "medgel", "count": 2, "x": 0, "y": 0, "dur": 1, "dur_max": 1})
	var rd: Dictionary = BackpackArmorScript.apply_hit(inv_d, Vector2(1, 0), Vector2(1, 0))
	var medgel_unit: int = int(ItemsScript.get_item("medgel")["value"])
	_check(bool(rd["blocked"]) and bool(rd["destroyed"]) and inv_d.entries.is_empty(), "apply_hit：1×1 耐久 1 → 一发损毁并移除")
	_check(int(rd["destroyed_entry"].get("count", 0)) == 2 and int(rd["destroyed_entry"].get("value", 0)) == medgel_unit * 2, "destroyed_entry：count=2 / value=单价×2（%d）" % (medgel_unit * 2))
	_check(str(rd["item_id"]) == "medgel" and rd["cell"] == Vector2i(0, 0), "apply_hit：返回 item_id / cell")

	# 空半区 → 未挡下
	var re: Dictionary = BackpackArmorScript.apply_hit(inv_d, Vector2(1, 0), Vector2(1, 0))
	_check(not bool(re["blocked"]) and str(re["item_id"]) == "", "apply_hit：半区全空 → blocked=false（调用方走原伤害）")

	# K2 信息性代理：10 发正面/背面受击期望伤害（不考虑 0.40s 无敌帧，按间隔 ≥0.5s 计）
	var empty_dmg := _sim_10_shots([], "front")
	var l1_front_dmg := _sim_10_shots(_l1(), "front")
	var l1_back_dmg := _sim_10_shots(_l1(), "back")
	var full_1x1: Array = []
	for i in range(24):
		full_1x1.append({"id": "medgel", "count": 1, "x": i % 6, "y": i / 6})
	var full_dmg := _sim_10_shots(full_1x1, "front")
	print("QA_K2_10SHOTS empty=%d l1_front=%d l1_back=%d full_24x1x1=%d（每发 9 伤害，忽略无敌帧）" % [empty_dmg, l1_front_dmg, l1_back_dmg, full_dmg])
	_check(l1_front_dmg < empty_dmg and l1_back_dmg < empty_dmg, "K2 代理（信息性）：典型装包 L1 10 发受击期望伤害 < 空包（%d/%d < %d）" % [l1_front_dmg, l1_back_dmg, empty_dmg])


func _sim_10_shots(layout: Array, half: String) -> int:
	var inv = InventoryScript.new()
	inv.clear()
	for raw in layout:
		var e: Dictionary = raw
		var id := str(e["id"])
		var dmax: int = BackpackArmorScript.durability_max(id)
		inv.entries.append({"id": id, "count": int(e.get("count", 1)), "x": int(e.get("x", 0)), "y": int(e.get("y", 0)), "dur": dmax, "dur_max": dmax})
	var from_dir := Vector2(1, 0) if half == "front" else Vector2(-1, 0)
	var aim := Vector2(1, 0)
	var blocked := 0
	for _i in range(10):
		var r: Dictionary = BackpackArmorScript.apply_hit(inv, from_dir, aim)
		if bool(r["blocked"]):
			blocked += 1
	return (10 - blocked) * 9


# ───────────────────────── QA-L2 整场景 ─────────────────────────

func _click(pos: Vector2) -> void:
	for pressed in [true, false]:
		var ev := InputEventMouseButton.new()
		ev.button_index = MOUSE_BUTTON_LEFT
		ev.position = pos
		ev.global_position = pos
		ev.pressed = pressed
		root.push_input(ev, true)


func _attr_block(main, tag: String) -> void:
	# 归因口径：挡弹后 1.5s 内，玩家至少能说清「哪半区 / 哪格 / 哪件」。
	_attr_total += 1
	var lh: Dictionary = main.demo_b2_get_last_hit()
	var ev: Dictionary = main.hud.b2_toast_ev
	var bp = main.demo_get_backpack()
	var pk: Dictionary = bp.b2_hit
	var sh: Dictionary = bp.b2_shatter
	var destroyed := bool(lh.get("destroyed", false))
	var pack_ok := false
	if destroyed:
		pack_ok = not sh.is_empty() and str(sh.get("id", "")) == str(lh.get("item_id", ""))
	else:
		pack_ok = not pk.is_empty() and pk.get("hit_cell", Vector2i(-1, -2)) == lh.get("cell", Vector2i(-1, -1))
	var ok: bool = bool(lh.get("blocked", false)) \
		and str(lh.get("half", "")) in ["front", "back"] \
		and lh.get("cell", Vector2i(-1, -1)) != Vector2i(-1, -1) \
		and str(lh.get("item_id", "")) != "" \
		and not ev.is_empty() \
		and str(ev.get("item_id", "")) == str(lh.get("item_id", "")) \
		and ev.get("hit_cell", Vector2i(-1, -2)) == lh.get("cell", Vector2i(-1, -1)) \
		and pack_ok
	if not ok:
		_attr_fail += 1
		printerr("QA_ATTR_FAIL block %s lh=%s ev=%s pk=%s sh=%s" % [tag, str(lh), str(ev), str(pk), str(sh)])


func _attr_damage(main, tag: String) -> void:
	_attr_total += 1
	var lh: Dictionary = main.demo_b2_get_last_hit()
	var ok := (not bool(lh.get("blocked", true))) and float(main.hud.hurt_flash) > 0.0 and float(main.demo_get_player().hp) < 100.0
	if not ok:
		_attr_fail += 1
		printerr("QA_ATTR_FAIL damage %s lh=%s hurt_flash=%.2f hp=%.1f" % [tag, str(lh), float(main.hud.hurt_flash), float(main.demo_get_player().hp)])


func _test_scene() -> void:
	print("— QA-L2. 整场景（main.tscn，只读 demo API）—")
	var main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	await process_frame
	_check(main.demo_get_mode() == "base", "启动进入基地（首屏可见）")
	var base = main.demo_get_base_screen()
	_check(base != null, "基地界面已创建")
	var first_ms: int = Time.get_ticks_msec() - _boot_ms
	print("QA_FIRST_ACTION_MS=%d (进程启动→基地可交互，headless 代理)" % first_ms)
	_check(first_ms <= 60000, "首操作代理：启动到可点部署 %d ms ≤ 60s" % first_ms)
	_check(base.DEPLOY_RECT.size.x >= 32.0 and base.DEPLOY_RECT.size.y >= 32.0, "部署按钮点击区 ≥32px（%.0fx%.0f）" % [base.DEPLOY_RECT.size.x, base.DEPLOY_RECT.size.y])
	main.demo_use_save_path(SAVE)
	main.demo_reset_state()
	await process_frame
	await process_frame
	_click(base.DEPLOY_RECT.get_center())
	await process_frame
	await process_frame
	_check(main.demo_get_mode() == "raid", "首操作：一次点击部署进入行动")

	main.demo_set_manual_interaction(true)
	main.demo_freeze_rules(true)
	main.demo_set_god(true)
	var player = main.demo_get_player()
	var inv = main.demo_get_inventory()
	var pack = main.demo_get_backpack()
	var hud = main.hud
	var enemies: Array = main.demo_get_enemies()
	for en in enemies:
		if is_instance_valid(en):
			en.set_physics_process(false)
	player.demo_move_to(Vector2(1000, 800))
	player.demo_aim_at(Vector2(1300, 800))
	player.hp = 100.0
	player.invuln = 0.0
	hud.hurt_flash = 0.0
	await process_frame
	await process_frame

	# ── A. 正面 L1 序列：4 挡 → 第 5 发未挡下原伤害（A5 / A6）──
	main.demo_b2_set_layout(_l1())
	var h1: Dictionary = main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	_check(bool(h1["blocked"]) and str(h1["item_id"]) == "scope_mini" and h1["cell"] == Vector2i(0, 0) and int(h1["durability_before"]) == 2 and int(h1["durability_after"]) == 1, "正面第 1 发：scope_mini (0,0) 2→1 挡下")
	_check(player.hp == 100.0 and player.invuln == 0.0, "挡弹不再扣 HP，也不触发 0.40s 受击无敌帧（invuln=0）")
	_check(hud.hurt_flash == 0.0 and float(main.demo_b2_get_last_hit().get("hurt_flash", 1.0)) == 0.0, "挡弹不触发受伤红边（hurt_flash=0）")
	_attr_block(main, "h1")
	_check(not hud.b2_toast_ev.is_empty() and hud.b2_toast_ev.get("hit_cell", Vector2i(-1, -1)) == Vector2i(0, 0), "HUD toast 显示命中格 (0,0)")
	_check(not pack.b2_hit.is_empty() and pack.b2_hit.get("hit_cell", Vector2i(-1, -1)) == Vector2i(0, 0) and pack.b2_hit_t < 0.2, "背包命中高亮激活（hit_cell=(0,0)，t<0.2s）")
	_check(player.pack_flash > 0.0, "玩家背包闪白 pack_flash>0（P2-1）")
	await create_timer(0.3).timeout
	_check(not hud.b2_toast_ev.is_empty() and not pack.b2_hit.is_empty() and hud.b2_toast_t > 0.15, "挡弹后 0.3s：toast/高亮仍在（1.5s 窗口内）")
	await create_timer(1.4).timeout
	_check(hud.b2_toast_ev.is_empty() and pack.b2_hit.is_empty(), "挡弹后 ~1.7s：toast 与背包高亮已消失（1.5s 到期）")
	_check(hud.b2_combo == 0 and pack.feedback_time <= 0.0, "1.5s 窗口结束：连挡清零 / 反馈行到期")

	var h2: Dictionary = main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	_check(bool(h2["blocked"]) and bool(h2["destroyed"]) and int(h2["durability_after"]) == 0, "正面第 2 发：scope_mini 1→0 损毁")
	_check(player.hp == 100.0 and hud.hurt_flash == 0.0, "损毁一发仍不扣 HP / 不红边")
	_check(inv.count_of("scope_mini") == 0, "损毁后物品从背包移除")
	_check(str(hud.b2_toast_ev.get("mode", "")) == "destroy" and not pack.b2_shatter.is_empty(), "损毁态：toast=destroy / 背包碎裂态")
	_attr_block(main, "h2")

	var h3: Dictionary = main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	_check(bool(h3["blocked"]) and str(h3["item_id"]) == "medgel" and bool(h3["destroyed"]), "第 3 发逐发重扫 → medgel 整叠损毁")
	_attr_block(main, "h3")
	var h4: Dictionary = main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	_check(bool(h4["blocked"]) and str(h4["item_id"]) == "signal_core" and bool(h4["destroyed"]), "第 4 发：signal_core 损毁")
	_attr_block(main, "h4")
	var log_a: Dictionary = main.demo_b2_get_block_log()
	var log_a_ok: bool = int(log_a["blocked"]) == 4 and log_a["destroyed"].size() == 3 \
		and str(log_a["destroyed"][0]["id"]) == "scope_mini" and int(log_a["destroyed"][0]["value"]) == int(ItemsScript.get_item("scope_mini")["value"]) \
		and str(log_a["destroyed"][1]["id"]) == "medgel" and int(log_a["destroyed"][1]["count"]) == 3 and int(log_a["destroyed"][1]["value"]) == medgel_unit() * 3 \
		and str(log_a["destroyed"][2]["id"]) == "signal_core" and int(log_a["destroyed"][2]["count"]) == 2
	_check(log_a_ok, "账本聚合：blocked=4 / destroyed=[scope_mini ×1, medgel ×3, signal_core ×2]（%s）" % JSON.stringify(log_a))

	main.demo_set_god(false)
	player.hp = 100.0
	player.invuln = 0.0
	hud.hurt_flash = 0.0
	var h5: Dictionary = main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	_check(not bool(h5["blocked"]) and str(h5["item_id"]) == "", "正面半区 12 格全空 → 未挡下")
	_check(absf(player.hp - 91.0) < 0.01 and player.invuln > 0.0, "未挡下 → 原伤害 9（HP=91）+ 触发原 0.40s 无敌帧")
	_check(hud.hurt_flash > 0.0, "未挡下 → 受伤红边（与挡弹可区分）")
	_attr_damage(main, "h5")
	_check(int(main.demo_b2_get_block_log()["blocked"]) == 4, "未挡下不计入 blocked（仍 4）")
	main.demo_set_god(true)
	player.hp = 100.0
	player.invuln = 0.0
	hud.hurt_flash = 0.0

	# ── B. 背侧 L1：master_plate 4 发 → tape_reel 1 发 → 第 6 发未挡下 ──
	main.demo_b2_set_layout(_l1())
	var b1: Dictionary = main.demo_b2_fire_at_player(Vector2(-1, 0), 9.0)
	_check(bool(b1["blocked"]) and str(b1["item_id"]) == "master_plate" and b1["cell"] == Vector2i(2, 3) and int(b1["durability_before"]) == 4 and int(b1["durability_after"]) == 3, "背侧第 1 发：master_plate (2,3) 4→3（行 3 先于行 2）")
	_attr_block(main, "b1")
	var b2: Dictionary = main.demo_b2_fire_at_player(Vector2(-1, 0), 9.0)
	var b3: Dictionary = main.demo_b2_fire_at_player(Vector2(-1, 0), 9.0)
	var b4: Dictionary = main.demo_b2_fire_at_player(Vector2(-1, 0), 9.0)
	_check(bool(b2["blocked"]) and bool(b3["blocked"]) and bool(b4["blocked"]) and bool(b4["destroyed"]) and str(b4["item_id"]) == "master_plate", "背侧第 2–4 发：master_plate 3→2→1→0 损毁")
	_attr_block(main, "b4")
	var b5: Dictionary = main.demo_b2_fire_at_player(Vector2(-1, 0), 9.0)
	_check(bool(b5["blocked"]) and str(b5["item_id"]) == "tape_reel" and bool(b5["destroyed"]) and b5["cell"] == Vector2i(0, 2), "背侧第 5 发：tape_reel (0,2) 损毁")
	_attr_block(main, "b5")
	main.demo_set_god(false)
	player.hp = 100.0
	player.invuln = 0.0
	hud.hurt_flash = 0.0
	var b6: Dictionary = main.demo_b2_fire_at_player(Vector2(-1, 0), 9.0)
	_check(not bool(b6["blocked"]) and absf(player.hp - 91.0) < 0.01, "背侧第 6 发：半区全空 → 未挡下 HP=91")
	_attr_damage(main, "b6")
	main.demo_set_god(true)
	player.hp = 100.0
	player.invuln = 0.0
	hud.hurt_flash = 0.0

	# ── C. 三连发逐发重扫（0.12s 间隔近似：连续 3 次同步调用）──
	main.demo_start_raid()
	await process_frame
	await process_frame
	player = main.demo_get_player()
	player.demo_move_to(Vector2(1000, 800))
	player.demo_aim_at(Vector2(1300, 800))
	player.hp = 100.0
	player.invuln = 0.0
	main.demo_set_god(true)
	main.demo_freeze_rules(true)
	main.demo_set_manual_interaction(true)
	main.demo_b2_set_layout([
		{"id": "scope_mini", "count": 1, "x": 0, "y": 0},
		{"id": "medgel", "count": 1, "x": 2, "y": 0},
		{"id": "signal_core", "count": 1, "x": 4, "y": 0},
	])
	var q1: Dictionary = main.demo_b2_fire_at_player(Vector2(1, 0), 8.0)
	var q2: Dictionary = main.demo_b2_fire_at_player(Vector2(1, 0), 8.0)
	var q3: Dictionary = main.demo_b2_fire_at_player(Vector2(1, 0), 8.0)
	_check(bool(q1["blocked"]) and str(q1["item_id"]) == "scope_mini" and int(q1["durability_after"]) == 1, "三连发 #1：scope_mini 2→1")
	_check(bool(q2["blocked"]) and str(q2["item_id"]) == "scope_mini" and bool(q2["destroyed"]), "三连发 #2：重扫 → scope_mini 损毁")
	_check(bool(q3["blocked"]) and str(q3["item_id"]) == "medgel" and bool(q3["destroyed"]), "三连发 #3：重扫 → medgel 损毁")
	_check(player.hp == 100.0 and player.invuln == 0.0, "三连发全挡 → HP 100 且未触发无敌帧")
	_attr_block(main, "q3")

	# ── D. θ=90° 边界 + 负 dot 边界（场景路径）──
	main.demo_b2_set_layout([{"id": "medgel", "count": 1, "x": 0, "y": 0}])
	var p90: Dictionary = main.demo_b2_fire_at_player(Vector2(0, 1), 9.0)
	_check(bool(p90["blocked"]) and str(p90["item_id"]) == "medgel", "θ=90°（来自正侧，dot=0）→ 归正面 → 挡下")
	main.demo_b2_set_layout([{"id": "tape_reel", "count": 1, "x": 0, "y": 2}])
	main.demo_set_god(false)
	player.hp = 100.0
	player.invuln = 0.0
	hud.hurt_flash = 0.0
	var p90b: Dictionary = main.demo_b2_fire_at_player(Vector2(0, 1), 9.0)
	_check(not bool(p90b["blocked"]) and absf(player.hp - 91.0) < 0.01, "θ=90° 正面空、背侧有物 → 仍判正面 → 未挡下（不误伤背侧）")
	main.demo_set_god(true)
	player.hp = 100.0
	player.invuln = 0.0
	hud.hurt_flash = 0.0
	main.demo_b2_set_layout([{"id": "tape_reel", "count": 1, "x": 0, "y": 2}])
	var p91: Dictionary = main.demo_b2_fire_at_player(Vector2(-0.02, 1), 9.0)
	_check(bool(p91["blocked"]) and str(p91["item_id"]) == "tape_reel", "dot<0（-0.02,1）→ 背侧 → tape_reel 挡下")
	_attr_block(main, "p91")

	# ── E. 暂停语义（R6）：开背包暂停世界 → 计时器仍走、1.5s 后仍消失 ──
	main.demo_b2_set_layout(_l1())
	main.demo_open_backpack()
	_check(self.paused and main.demo_get_backpack().visible, "打开背包 → 世界暂停")
	var pt: Dictionary = main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	_check(bool(pt["blocked"]) and not hud.b2_toast_ev.is_empty() and not pack.b2_hit.is_empty(), "暂停中挡弹 → toast/高亮仍生成（ui_layer ALWAYS）")
	var t0: float = hud.b2_toast_t
	var k0: float = pack.b2_hit_t
	await create_timer(0.3).timeout
	_check(hud.b2_toast_t > t0 + 0.15 and pack.b2_hit_t > k0 + 0.15, "暂停期间计时继续走（toast %.2f→%.2f，高亮 %.2f→%.2f）" % [t0, hud.b2_toast_t, k0, pack.b2_hit_t])
	await create_timer(1.4).timeout
	_check(hud.b2_toast_ev.is_empty() and pack.b2_hit.is_empty(), "暂停期间 1.5s 到期 → toast / 高亮消失")
	main.demo_close_backpack()
	_check(not self.paused and not pack.visible, "关闭背包恢复世界")

	# ── F. 存档 schema / 新一局清零（A9 回归）──
	var dict: Dictionary = main.demo_get_state().to_dict()
	var keys: Array = dict.keys()
	keys.sort()
	_check(keys == ["credits", "stats", "upgrades", "version", "warehouse"], "存档 to_dict 仍 5 键（无 b2/dur 字段）")
	var snap: Array = inv.snapshot()
	var snap_fields_ok := true
	for raw in snap:
		var e: Dictionary = raw
		if e.size() != 4 or not (e.has("id") and e.has("count") and e.has("x") and e.has("y")):
			snap_fields_ok = false
	_check(snap_fields_ok, "inventory.snapshot() 仍 4 字段（不把 dur 写进存档视图）")

	main.demo_start_raid()
	await process_frame
	await process_frame
	var log_new: Dictionary = main.demo_b2_get_block_log()
	_check(int(log_new["blocked"]) == 0 and log_new["destroyed"].is_empty() and main.demo_b2_get_last_hit().is_empty(), "新一局：挡弹账本 / last_hit 清零")
	_check(main.hud.b2_toast_ev.is_empty() and main.demo_get_backpack().b2_hit.is_empty(), "新一局：toast / 背包命中高亮无残留")

	main.free()
	await process_frame


func medgel_unit() -> int:
	return int(ItemsScript.get_item("medgel")["value"])
