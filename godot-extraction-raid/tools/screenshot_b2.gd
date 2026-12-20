extends SceneTree
## B2「背包即护甲」真实逻辑路径截图（1280×720 真实 GPU SubViewport）· GTL v0.1.0 / S4 T-20261219-013。
## 合同：docs/team/v0.1.0/S3a_art_brief.md §4–§6（V1–V17）。
## 用法：godot --path godot-extraction-raid --resolution 1280x720 -s tools/screenshot_b2.gd
## 末行：EXTRACTION_B2_SHOTS_OK count=N
## 产出：docs/team/v0.1.0/shots/after_b2_*.png（12 张 + ledger 淡入抽帧 1 张）

const OUT := "res://docs/team/v0.1.0/shots"
const SIZE := Vector2i(1280, 720)
const SAVE := "user://afterwave_b2_shots_save.json"

# 标准摆拍场景 L1（S3a §6）
const L1_LAYOUT := [
	{"id": "scope_mini", "count": 1, "x": 0, "y": 0},
	{"id": "medgel", "count": 3, "x": 2, "y": 0},
	{"id": "signal_core", "count": 2, "x": 4, "y": 0},
	{"id": "tape_reel", "count": 2, "x": 0, "y": 2},
	{"id": "master_plate", "count": 1, "x": 2, "y": 2},
]

# 7 条非货币物资（V9：左列物资行上限 6 + 「另有 1 项」）
const SEVEN_LAYOUT := [
	{"id": "medgel", "count": 1, "x": 0, "y": 0},
	{"id": "copper_coil", "count": 1, "x": 1, "y": 0},
	{"id": "vacuum_tube", "count": 1, "x": 2, "y": 0},
	{"id": "cell_pack", "count": 1, "x": 3, "y": 0},
	{"id": "tape_reel", "count": 1, "x": 4, "y": 0},
	{"id": "signal_core", "count": 1, "x": 5, "y": 0},
	{"id": "scope_mini", "count": 1, "x": 0, "y": 1},
]

var vp: SubViewport
var main
var _shots := 0


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	call_deferred("_run")


func _run() -> void:
	vp = SubViewport.new()
	vp.size = SIZE
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.render_target_clear_mode = SubViewport.CLEAR_MODE_ALWAYS
	root.add_child(vp)
	main = load("res://scenes/main.tscn").instantiate()
	vp.add_child(main)
	await _settle(10)
	main.demo_use_save_path(SAVE)
	main.demo_reset_state()
	await _settle(6)

	# ───────────── A. 首局两段文案（V15）t≈0.5s / t≈3.5s ─────────────
	main.demo_start_raid()
	main.demo_set_manual_interaction(true)
	main.demo_freeze_rules(true)
	main.demo_set_god(true)
	var player = main.demo_get_player()
	main.demo_teleport(Vector2(720, 790))
	player.demo_aim_at(Vector2(1150, 720))
	main.demo_set_crosshair(Vector2(1015, 735))
	await create_timer(0.35).timeout
	print("B2_ANNOUNCE_1=", main.hud.announce_text)
	await _shot("after_b2_raid_start_announce_1280x720")
	await create_timer(2.9).timeout
	print("B2_ANNOUNCE_2=", main.hud.announce_text)
	await _shot("after_b2_raid_start_announce_32_1280x720")
	main.hud.announce_time = 0.0
	main.demo_set_crosshair(Vector2(-1, -1))

	# ───────────── B. 背包完整 L1（V4 full / V5）─────────────
	main.demo_b2_set_layout(L1_LAYOUT)
	main.demo_open_backpack()
	var pack = main.demo_get_backpack()
	pack.selected_index = 0
	pack.hover_pos = Vector2(-999, -999)
	pack.refresh()
	await _settle(8)
	await _shot("after_b2_full_backpack_1280x720")

	# ───────────── C. 背包命中态：正面第 1 发 scope_mini 2→1（V3 / V4 / V12）─────────────
	player = main.demo_get_player()
	player.demo_aim_at(player.global_position + Vector2(300, 0))
	main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	var guard := 0
	while pack.b2_hit_t < 0.06 and guard < 90:
		await process_frame
		guard += 1
	print("B2_BACKPACK_HIT_T=%.3f" % pack.b2_hit_t)
	await _shot("after_b2_block_backpack_1280x720")

	# ───────────── D. 背包损毁态：正面第 2 发 scope_mini 1→0（V6 t≈0.15s / 0.6s）─────────────
	main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	pack.selected_index = 2
	pack.refresh()
	guard = 0
	while pack.b2_shatter_t < 0.12 and guard < 90:
		await process_frame
		guard += 1
	print("B2_BACKPACK_SHATTER_T=%.3f" % pack.b2_shatter_t)
	await _shot("after_b2_destroy_backpack_1280x720")
	guard = 0
	while not pack.b2_shatter.is_empty() and guard < 120:
		await process_frame
		guard += 1
	await create_timer(0.1).timeout
	print("B2_DESTROY_LAYOUT_IDS=", _layout_ids(main.demo_b2_get_layout()))
	await _shot("after_b2_destroy_after06_backpack_1280x720")
	main.demo_close_backpack()
	await _settle(2)

	# ───────────── E. 成功结算账本（V7）：L1 正面 3 发 → blocked 3 / destroyed 2 ─────────────
	main.demo_start_raid()
	await _settle(4)
	main.demo_set_manual_interaction(true)
	main.demo_freeze_rules(true)
	main.demo_set_god(true)
	player = main.demo_get_player()
	player.demo_move_to(Vector2(1000, 800))
	player.demo_aim_at(Vector2(1300, 800))
	main.hud.announce_time = 0.0
	main.demo_b2_set_layout(L1_LAYOUT)
	main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	var succ_log: Dictionary = main.demo_b2_get_block_log()
	print("B2_SUCCESS_LOG=", JSON.stringify(succ_log))
	main.demo_finish(true, "撤离成功")
	await process_frame
	await process_frame
	var rs = main.demo_get_result_screen()
	guard = 0
	while rs != null and rs._t < 0.05 and guard < 60:
		await process_frame
		guard += 1
	if rs != null:
		print("B2_LEDGER_FADE_T=%.3f" % rs._t)
	await _shot("after_b2_result_success_ledger_01s_1280x720")
	await create_timer(0.55).timeout
	print("B2_SUCCESS_RESULT_B2=", JSON.stringify(main.demo_get_result().get("b2", {})))
	await _shot("after_b2_result_success_ledger_1280x720")

	# ───────────── F. 失败结算账本（V8）：L1 正面 2 发 + 背面 1 发 → blocked 3 / destroyed 1 ─────────────
	main.demo_start_raid()
	await _settle(4)
	main.demo_set_manual_interaction(true)
	main.demo_freeze_rules(true)
	main.demo_set_god(true)
	player = main.demo_get_player()
	player.demo_move_to(Vector2(1000, 800))
	player.demo_aim_at(Vector2(1300, 800))
	main.hud.announce_time = 0.0
	main.demo_b2_set_layout(L1_LAYOUT)
	main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	main.demo_b2_fire_at_player(Vector2(-1, 0), 9.0)
	print("B2_DEATH_LOG=", JSON.stringify(main.demo_b2_get_block_log()))
	main.demo_finish(false, "阵亡")
	await create_timer(0.6).timeout
	print("B2_DEATH_RESULT_B2=", JSON.stringify(main.demo_get_result().get("b2", {})))
	await _shot("after_b2_result_death_ledger_1280x720")

	# ───────────── G. 7 件物资结算（V9：6 行 + 另有 1 项）─────────────
	main.demo_reset_state()
	main.demo_start_raid()
	await _settle(4)
	main.demo_set_manual_interaction(true)
	main.demo_freeze_rules(true)
	main.demo_set_god(true)
	main.hud.announce_time = 0.0
	main.demo_b2_set_layout(SEVEN_LAYOUT)
	main.demo_finish(true, "撤离成功")
	await create_timer(0.6).timeout
	var seven_stored: int = (main.demo_get_result().get("summary", {}) as Dictionary).get("stored", []).size()
	print("B2_SEVEN_STORED=%d" % seven_stored)
	await _shot("after_b2_result_7items_1280x720")

	# ───────────── H. 交火中挡弹 HUD（V1 / V2 / V11 / V16）─────────────
	main.demo_start_raid()
	await _settle(4)
	main.demo_set_manual_interaction(true)
	main.demo_freeze_rules(true)
	main.hud.announce_time = 0.0
	main.demo_stage_combat()
	await _settle(6)
	main.demo_b2_set_layout(L1_LAYOUT)
	main.hud.announce_time = 0.0
	main.hud.hurt_flash = 0.0
	player = main.demo_get_player()
	var enemies: Array = main.demo_get_enemies()
	if enemies.size() > 0 and is_instance_valid(enemies[0]):
		main.demo_set_crosshair(_screen_of(enemies[0].global_position))
	var hit: Dictionary = main.demo_b2_fire_at_player(player.aim_dir, 9.0)
	print("B2_HUD_HIT blocked=%s item=%s dur=%d->%d" % [str(hit.get("blocked", false)), str(hit.get("item_id", "")), int(hit.get("durability_before", 0)), int(hit.get("durability_after", 0))])
	# 摆拍冻结玩家物理（不衰减 pack_flash），抓「挡弹当帧」的闪白峰值（V16）
	player.set_physics_process(false)
	await process_frame
	print("B2_HUD_FRAME pack_flash=%.3f toast_t=%.3f toast_mode=%s hurt_flash=%.3f" % [player.pack_flash, main.hud.b2_toast_t, str(main.hud.b2_toast_ev.get("mode", "")), main.hud.hurt_flash])
	await _shot("after_b2_block_hud_1280x720")
	print("B2_HUD_LAST_HIT=", JSON.stringify(main.demo_b2_get_last_hit()))
	for en in enemies:
		if is_instance_valid(en):
			en.set_physics_process(false)
			en.velocity = Vector2.ZERO
	guard = 0
	while main.hud.b2_toast_t < 1.62 and guard < 400:
		await process_frame
		guard += 1
	print("B2_HUD_AFTER16 toast_t=%.3f toast_empty=%s" % [main.hud.b2_toast_t, str(main.hud.b2_toast_ev.is_empty())])
	await _shot("after_b2_block_hud_after16_1280x720")

	DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE))
	print("EXTRACTION_B2_SHOTS_OK count=%d" % _shots)
	quit(0)


func _layout_ids(lay: Array) -> String:
	var parts: Array = []
	for raw in lay:
		if raw is Dictionary:
			parts.append(str((raw as Dictionary).get("id", "")))
	return ",".join(parts)


func _screen_of(world_pos: Vector2) -> Vector2:
	var cam: Camera2D = main.camera
	return (world_pos - cam.get_screen_center_position()) * cam.zoom + Vector2(640, 360)


func _settle(frames: int) -> void:
	for _i in range(maxi(1, frames)):
		await process_frame
	await RenderingServer.frame_post_draw


func _shot(shot_name: String) -> void:
	await RenderingServer.frame_post_draw
	var image: Image = vp.get_texture().get_image()
	var path := OUT + "/" + shot_name + ".png"
	var err := image.save_png(ProjectSettings.globalize_path(path))
	if err != OK:
		printerr("FAILED save ", path, " err=", err)
		quit(1)
		return
	_shots += 1
	print("SHOT ", path, " ", image.get_width(), "x", image.get_height())
