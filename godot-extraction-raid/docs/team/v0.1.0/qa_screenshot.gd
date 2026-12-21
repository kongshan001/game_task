extends SceneTree
## S5 QA 独立截图（真实 GPU SubViewport 1280×720，真实逻辑路径）→ docs/team/v0.1.0/shots/qa_*.png
## T-20261220-001 · game-qa-lead。不改 S4 的 after_b2_* / demo_b2_s4.* 文件。
## 用法：godot --path godot-extraction-raid --resolution 1280x720 -s docs/team/v0.1.0/qa_screenshot.gd
## 末行：QA_SHOTS_OK count=N

const OUT := "res://docs/team/v0.1.0/shots"
const SIZE := Vector2i(1280, 720)
const SAVE := "user://qa_shots_save.json"

const L1 := [
	{"id": "scope_mini", "count": 1, "x": 0, "y": 0},
	{"id": "medgel", "count": 3, "x": 2, "y": 0},
	{"id": "signal_core", "count": 2, "x": 4, "y": 0},
	{"id": "tape_reel", "count": 2, "x": 0, "y": 2},
	{"id": "master_plate", "count": 1, "x": 2, "y": 2},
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

	# ── 1) 交火中挡弹 HUD（世界层 + toast）──
	main.demo_start_raid()
	await _settle(4)
	main.demo_set_manual_interaction(true)
	main.demo_freeze_rules(true)
	main.demo_set_god(true)
	main.demo_stage_combat()
	await _settle(6)
	main.demo_b2_set_layout(L1)
	main.hud.announce_time = 0.0
	main.hud.hurt_flash = 0.0
	var player = main.demo_get_player()
	var enemies: Array = main.demo_get_enemies()
	if enemies.size() > 0 and is_instance_valid(enemies[0]):
		main.demo_set_crosshair(_screen_of(enemies[0].global_position))
	var hit: Dictionary = main.demo_b2_fire_at_player(player.aim_dir, 9.0)
	print("QA_HUD_HIT blocked=%s item=%s cell=%s dur=%d->%d" % [str(hit.get("blocked", false)), str(hit.get("item_id", "")), str(hit.get("cell", Vector2i(-1, -1))), int(hit.get("durability_before", 0)), int(hit.get("durability_after", 0))])
	player.set_physics_process(false)
	await process_frame
	print("QA_HUD_FRAME pack_flash=%.3f toast_t=%.3f mode=%s hurt_flash=%.3f" % [player.pack_flash, main.hud.b2_toast_t, str(main.hud.b2_toast_ev.get("mode", "")), main.hud.hurt_flash])
	await _shot("qa_01_block_hud_1280x720")
	for en in enemies:
		if is_instance_valid(en):
			en.set_physics_process(false)
			en.velocity = Vector2.ZERO
	var guard := 0
	while main.hud.b2_toast_t < 1.62 and guard < 400:
		await process_frame
		guard += 1
	print("QA_HUD_AFTER16 toast_t=%.3f toast_empty=%s" % [main.hud.b2_toast_t, str(main.hud.b2_toast_ev.is_empty())])
	await _shot("qa_05_block_hud_after16_1280x720")

	# ── 2) 背包命中态 + 损毁态 ──
	main.demo_start_raid()
	await _settle(4)
	main.demo_set_manual_interaction(true)
	main.demo_freeze_rules(true)
	main.demo_set_god(true)
	main.hud.announce_time = 0.0
	player = main.demo_get_player()
	main.demo_teleport(Vector2(1000, 800))
	player.demo_aim_at(player.global_position + Vector2(300, 0))
	main.demo_b2_set_layout(L1)
	main.demo_open_backpack()
	var pack = main.demo_get_backpack()
	pack.selected_index = 0
	pack.hover_pos = Vector2(-999, -999)
	pack.refresh()
	await _settle(4)
	main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	guard = 0
	while pack.b2_hit_t < 0.06 and guard < 90:
		await process_frame
		guard += 1
	print("QA_PACK_HIT_T=%.3f" % pack.b2_hit_t)
	await _shot("qa_02_block_backpack_1280x720")
	main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	pack.selected_index = 2
	pack.refresh()
	guard = 0
	while pack.b2_shatter_t < 0.12 and guard < 90:
		await process_frame
		guard += 1
	print("QA_PACK_SHATTER_T=%.3f" % pack.b2_shatter_t)
	await _shot("qa_03_destroy_backpack_1280x720")
	main.demo_close_backpack()
	await _settle(2)

	# ── 3) 成功结算账本 ──
	main.demo_start_raid()
	await _settle(4)
	main.demo_set_manual_interaction(true)
	main.demo_freeze_rules(true)
	main.demo_set_god(true)
	main.hud.announce_time = 0.0
	player = main.demo_get_player()
	main.demo_teleport(Vector2(1000, 800))
	player.demo_aim_at(player.global_position + Vector2(300, 0))
	main.demo_b2_set_layout(L1)
	main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	print("QA_RESULT_LOG=", JSON.stringify(main.demo_b2_get_block_log()))
	main.demo_finish(true, "撤离成功")
	await create_timer(0.6).timeout
	print("QA_RESULT_B2=", JSON.stringify(main.demo_get_result().get("b2", {})))
	await _shot("qa_04_result_success_ledger_1280x720")

	DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE))
	print("QA_SHOTS_OK count=%d" % _shots)
	quit(0)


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
