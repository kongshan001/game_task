extends SceneTree
## S3b 纯视觉摆拍（真实 GPU · 1280×720）：把 scripts/hit_feedback.gd 的绘制函数叠加在真实游戏画面上，
## 产出 after_s3b_* 自测图与 demo.gif 源帧。**不接玩法判定**；真实逻辑路径由 S4 接线后复拍 after_b2_*。
## 用法（仓库根目录）：
##   godot --path godot-extraction-raid --resolution 1280x720 -s scripts/preview_b2_visual.gd                 # 8 张 PNG -> docs/team/v0.1.0/shots/
##   godot --path godot-extraction-raid --resolution 1280x720 --fixed-fps 30 -s scripts/preview_b2_visual.gd -- --frames  # 300 帧 -> /tmp/b2_s3b_frames/
## 末行：EXTRACTION_B2_PREVIEW_OK count=N

const HitFeedback = preload("res://scripts/hit_feedback.gd")
const UI = preload("res://scripts/ui_theme.gd")
const ItemsScript = preload("res://scripts/items.gd")

const OUT_DIR := "res://docs/team/v0.1.0/shots"
const FRAME_DIR := "/tmp/b2_s3b_frames"
const SIZE := Vector2i(1280, 720)
const SAVE := "user://afterwave_b2_s3b_save.json"

# 标准摆拍场景 L1（S3a brief §6）
const L1_LAYOUT := [
	{"id": "scope_mini", "count": 1, "x": 0, "y": 0},
	{"id": "medgel", "count": 3, "x": 2, "y": 0},
	{"id": "signal_core", "count": 2, "x": 4, "y": 0},
	{"id": "tape_reel", "count": 2, "x": 0, "y": 2},
	{"id": "master_plate", "count": 1, "x": 2, "y": 2},
]
const L1_NO_SCOPE := [
	{"id": "medgel", "count": 3, "x": 2, "y": 0},
	{"id": "signal_core", "count": 2, "x": 4, "y": 0},
	{"id": "tape_reel", "count": 2, "x": 0, "y": 2},
	{"id": "master_plate", "count": 1, "x": 2, "y": 2},
]
const L1_DUR := {"0,0": [2, 2], "2,0": [1, 1], "4,0": [1, 1], "0,2": [1, 1], "2,2": [4, 4]}
const L1_NO_SCOPE_DUR := {"2,0": [1, 1], "4,0": [1, 1], "0,2": [1, 1], "2,2": [4, 4]}
# 结算摆拍：与 before_07/before_08 相同的 demo 掉落布局（初始凝胶 1 + demo_add_demo_loot），使物资列表与 before 逐行一致
const DEMO_RESULT_LAYOUT := [
	{"id": "medgel", "count": 3, "x": 0, "y": 0},
	{"id": "echo_chip", "count": 5, "x": 1, "y": 0},
	{"id": "medgel", "count": 1, "x": 2, "y": 0},
	{"id": "tape_reel", "count": 2, "x": 3, "y": 0},
	{"id": "scope_mini", "count": 1, "x": 4, "y": 0},
	{"id": "signal_core", "count": 1, "x": 0, "y": 1},
]


class B2Overlay extends Node2D:
	const HF = preload("res://scripts/hit_feedback.gd")
	const UI2 = preload("res://scripts/ui_theme.gd")
	const Items2 = preload("res://scripts/items.gd")

	var hud_mode := false
	var hud_ev: Dictionary = {}
	var hud_t := 0.0

	var backpack_mode := false
	var layout: Array = []
	var dur: Dictionary = {}
	var hit_key := ""
	var hit_cell := Vector2i.ZERO
	var hit_t := 0.0
	var fb_text := ""
	var fb_color: Color = UI2.MINT
	var fb_alpha := 1.0
	var shatter_on := false
	var shatter_rect := Rect2()
	var shatter_id := ""
	var shatter_t := 0.0
	var detail_id := ""
	var detail_cur := 0
	var detail_max := 0

	var result_mode := false
	var b2: Dictionary = {}
	var result_t := 0.0

	static func entry_rect(e: Dictionary) -> Rect2:
		var d: Vector2i = Items2.dims(str(e.get("id", "")))
		return Rect2(282.0 + float(int(e["x"])) * 74.0, 174.0 + float(int(e["y"])) * 74.0,
			float(d.x) * 74.0 - 6.0, float(d.y) * 74.0 - 6.0)

	static func cell_rect(cx: int, cy: int) -> Rect2:
		return Rect2(282.0 + float(cx) * 74.0, 174.0 + float(cy) * 74.0, 68.0, 68.0)

	static func dur_key(e: Dictionary) -> String:
		return "%d,%d" % [int(e["x"]), int(e["y"])]

	func _draw() -> void:
		if backpack_mode:
			_draw_backpack()
		if hud_mode:
			HF.draw_hud_toast(self, hud_ev, hud_t)
		if result_mode:
			HF.draw_result_ledger(self, b2, HF.ledger_alpha(result_t))

	func _draw_backpack() -> void:
		# 1) 预览专用：用面板同底色遮掉 y=572 旧提示行，再画新提示（S4 直接替换 backpack_panel.gd 文本）
		draw_rect(Rect2(280, 558, 470, 24), Color(0.08, 0.075, 0.135, 0.97), true)
		HF.draw_bottom_tip(self)
		# 2) 半区字标 + 分隔线
		HF.draw_half_labels(self)
		# 3) 命中高亮（画在占用物品与选中之后；耐久点在它之后画，避免 3px 命中框盖住 pips — V4 采样）
		if hit_key != "":
			for raw in layout:
				var e2: Dictionary = raw
				if dur_key(e2) != hit_key:
					continue
				var d2: Vector2i = Items2.dims(str(e2["id"]))
				var rects: Array = []
				for oy in range(d2.y):
					for ox in range(d2.x):
						rects.append(cell_rect(int(e2["x"]) + ox, int(e2["y"]) + oy))
				HF.draw_backpack_hit(self, entry_rect(e2), cell_rect(hit_cell.x, hit_cell.y), rects, hit_t)
				break
		# 4) 耐久点（常显；在命中高亮之后、碎片/反馈之前）
		for raw in layout:
			var e: Dictionary = raw
			var k := dur_key(e)
			var cur := 1
			var mx := 1
			if dur.has(k):
				cur = int(dur[k][0])
				mx = int(dur[k][1])
			else:
				var d: Vector2i = Items2.dims(str(e["id"]))
				mx = maxi(1, d.x * d.y)
				cur = mx
			HF.draw_durability_pips(self, entry_rect(e), cur, mx)
		# 5) 损毁碎裂
		if shatter_on:
			HF.draw_destroy_shards(self, shatter_rect, shatter_id, shatter_t)
		# 6) 反馈行
		HF.draw_feedback_line(self, fb_text, fb_color, fb_alpha)
		# 7) 预览专用：遮掉详情卡旧版分隔线/说明/正文，按 S3a 新 y 重排（S4 直接改 backpack_panel.gd 坐标）
		draw_rect(Rect2(746, 286, 264, 202), Color(0.106, 0.102, 0.18, 1.0), true)
		if detail_id != "":
			HF.draw_detail_durability(self, detail_cur, detail_max)
			draw_line(Vector2(760, HF.DETAIL_SEP_Y), Vector2(996, HF.DETAIL_SEP_Y), Color(0.5, 0.48, 0.7, 0.25), 1.5)
			UI2.draw_text(self, Vector2(760, HF.DETAIL_TITLE_Y), "说明", 12, UI2.MINT, true)
			var item: Dictionary = Items2.get_item(detail_id)
			UI2.draw_wrapped(self, Vector2(760, HF.DETAIL_BODY_Y), str(item.get("desc", "")), 13, Color(0.82, 0.8, 0.9), 234.0, 6.0)


var vp: SubViewport
var main
var overlay: B2Overlay
var _shots := 0
var _frames_mode := false


func _initialize() -> void:
	_frames_mode = OS.get_cmdline_user_args().has("--frames")
	if _frames_mode:
		DirAccess.make_dir_recursive_absolute(FRAME_DIR)
		_clean_frames()
	else:
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	call_deferred("_run")


func _clean_frames() -> void:
	var dir := DirAccess.open(FRAME_DIR)
	if dir == null:
		return
	dir.list_dir_begin()
	var name := dir.get_next()
	while name != "":
		if name.ends_with(".jpg") or name.ends_with(".png"):
			dir.remove(name)
		name = dir.get_next()
	dir.list_dir_end()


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
	main.demo_seed_state()
	await _settle(14)
	# 预览叠加层：CanvasLayer 11（高于 ui_layer 10），只画 hit_feedback.gd 的纯视觉函数
	var layer := CanvasLayer.new()
	layer.layer = 11
	layer.name = "B2PreviewOverlay"
	main.add_child(layer)
	overlay = B2Overlay.new()
	overlay.name = "B2Overlay"
	layer.add_child(overlay)
	overlay.visible = false
	if _frames_mode:
		await _run_frames()
	else:
		await _run_shots()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE))
	print("EXTRACTION_B2_PREVIEW_OK count=%d" % (_shots if not _frames_mode else 300))
	quit(0)


func _screen_of(world_pos: Vector2) -> Vector2:
	var cam: Camera2D = main.camera
	return (world_pos - cam.get_screen_center_position()) * cam.zoom + Vector2(640, 360)


func _settle(frames: int) -> void:
	for _i in range(maxi(1, frames)):
		await process_frame
	await RenderingServer.frame_post_draw


func _shot(shot_name: String) -> void:
	overlay.visible = true
	overlay.queue_redraw()
	await _settle(2)
	var image: Image = vp.get_texture().get_image()
	var path := OUT_DIR + "/" + shot_name + ".png"
	var err := image.save_png(ProjectSettings.globalize_path(path))
	if err != OK:
		printerr("FAILED save ", path, " err=", err)
		quit(1)
		return
	_shots += 1
	print("SHOT ", path, " ", image.get_width(), "x", image.get_height())


func _layout_copy(layout: Array) -> Array:
	var out: Array = []
	for raw in layout:
		var e: Dictionary = raw
		out.append({"id": str(e["id"]), "count": int(e["count"]), "x": int(e["x"]), "y": int(e["y"])})
	return out


func _set_inventory_layout(layout: Array) -> void:
	var inv = main.demo_get_inventory()
	inv.entries = _layout_copy(layout)
	var pack = main.demo_get_backpack()
	if pack != null:
		pack.feedback = ""
		pack.refresh()


func _apply_backpack_state(layout: Array, dur_map: Dictionary, selected: int, detail_id: String, detail_cur: int, detail_max: int) -> void:
	_set_inventory_layout(layout)
	var pack = main.demo_get_backpack()
	if pack != null:
		pack.selected_index = selected
		pack.hover_pos = Vector2(640, 420)
		pack.refresh()
	overlay.layout = _layout_copy(layout)
	overlay.dur = dur_map
	overlay.detail_id = detail_id
	overlay.detail_cur = detail_cur
	overlay.detail_max = detail_max


# ─────────────────────────── 8 张 after_s3b_* 自测图 ───────────────────────────

func _run_shots() -> void:
	# ---------- 1) 行动中挡弹：HUD toast + 世界层（同机位 = before_04b_combat 流程）----------
	main.demo_start_raid()
	await _settle(24)
	main.demo_set_god(true)
	main.demo_teleport(Vector2(720, 790))
	main.demo_aim_at(Vector2(1150, 720))
	await _settle(22)
	main.hud.announce_time = 0.0
	main.demo_stage_combat()
	await _settle(8)
	var enemies: Array = main.demo_get_enemies()
	if enemies.size() > 0 and is_instance_valid(enemies[0]):
		main.demo_fire_at(enemies[0].global_position)
	await _settle(2)
	if enemies.size() > 1 and is_instance_valid(enemies[1]):
		main.demo_fire_at(enemies[1].global_position)
	await _settle(1)
	# 挡弹事件（纯视觉叠加；真实判定由 S4 接线）
	var ppos: Vector2 = main.player.global_position
	var src: Vector2 = ppos + Vector2(236, -8)
	if enemies.size() > 1 and is_instance_valid(enemies[1]):
		src = enemies[1].global_position
	var from_angle: float = (src - ppos).angle()
	main.fx.add_float(ppos + HitFeedback.FLOAT_BLOCK_OFFSET, HitFeedback.FLOAT_BLOCK_TEXT, UI.MINT, HitFeedback.FLOAT_SIZE)
	main.fx.add_arc(ppos, from_angle, HitFeedback.ARC_SPREAD, HitFeedback.ARC_RADIUS, UI.MINT, HitFeedback.ARC_WIDTH, HitFeedback.ARC_DUR)
	overlay.hud_mode = true
	overlay.hud_ev = {
		"mode": "block", "item_id": "scope_mini", "durability_before": 2, "durability_after": 1,
		"hit_cell": Vector2i(0, 0), "cells": _layout_copy(L1_LAYOUT), "combo": 1,
	}
	overlay.hud_t = 0.06
	overlay.visible = true
	await _settle(1)
	overlay.hud_t = 0.10
	await _shot("after_s3b_block_hud_1280x720")
	overlay.hud_mode = false
	main.hud.hurt_flash = 0.0

	# ---------- 2) 背包：满耐久（无受击）----------
	main.demo_add_demo_loot()
	main.demo_open_backpack()
	overlay.backpack_mode = true
	overlay.hit_key = ""
	overlay.shatter_on = false
	overlay.fb_text = ""
	overlay.fb_alpha = 1.0
	_apply_backpack_state(L1_LAYOUT, L1_DUR, 0, "scope_mini", 2, 2)
	await _settle(6)
	overlay.visible = true
	await _shot("after_s3b_full_backpack_1280x720")

	# ---------- 3) 背包：挡下命中态（选中的就是被命中物品；t=0.10s 脉冲峰）----------
	overlay.hit_key = "0,0"
	overlay.hit_cell = Vector2i(0, 0)
	overlay.hit_t = 0.10
	overlay.fb_text = HitFeedback.block_feedback_text("便携示波器", 2, 1)
	overlay.fb_color = UI.MINT
	overlay.fb_alpha = 1.0
	_apply_backpack_state(L1_LAYOUT, {"0,0": [1, 2], "2,0": [1, 1], "4,0": [1, 1], "0,2": [1, 1], "2,2": [4, 4]}, 0, "scope_mini", 1, 2)
	await _settle(2)
	overlay.visible = true
	await _shot("after_s3b_block_backpack_1280x720")

	# ---------- 4) 背包：损毁碎裂 t≈0.15s（scope_mini 已移除，选中下一件 medgel）----------
	overlay.hit_key = ""
	overlay.shatter_on = true
	overlay.shatter_rect = Rect2(282, 174, 142, 68)
	overlay.shatter_id = "scope_mini"
	overlay.shatter_t = 0.15
	overlay.fb_text = HitFeedback.destroy_feedback_text("便携示波器")
	overlay.fb_color = UI.CORAL
	overlay.fb_alpha = 1.0
	_apply_backpack_state(L1_NO_SCOPE, L1_NO_SCOPE_DUR, 2, "medgel", 1, 1)
	await _settle(2)
	overlay.visible = true
	await _shot("after_s3b_destroy_backpack_1280x720")

	# ---------- 5) 背包：损毁后 t≈0.6s（原占格恢复空格 #222136，条目已移除）----------
	overlay.shatter_on = false
	overlay.fb_alpha = HitFeedback.feedback_alpha(1.5 - 0.6)
	await _settle(2)
	overlay.visible = true
	await _shot("after_s3b_destroy_after06_backpack_1280x720")

	# ---------- 6) 结算成功账本（同机位 = before_07_result_success 流程）----------
	overlay.backpack_mode = false
	main.demo_close_backpack()
	await _settle(2)
	main.demo_set_manual_interaction(false)
	main.demo_freeze_rules(false)
	main.hud.announce_time = 0.0
	for en in enemies:
		if is_instance_valid(en) and en.is_alive():
			en.player = null
			en.state = "PATROL"
			en.target_visible = false
			en.alert_flash = 0.0
	main.demo_extraction_setup()
	main.demo_set_manual_interaction(false)
	await _settle(4)
	main.demo_force_extraction_progress(1.72)
	main.demo_set_crosshair(Vector2(640, 300))
	await _settle(3)
	_set_inventory_layout(DEMO_RESULT_LAYOUT)
	main.demo_finish(true, "撤离成功")
	await _settle(12)
	overlay.result_mode = true
	overlay.b2 = {"blocked": 3, "destroyed": [{"id": "scope_mini", "count": 1, "value": 168}]}
	overlay.result_t = 0.6
	overlay.visible = true
	await _shot("after_s3b_result_success_ledger_1280x720")
	overlay.result_mode = false

	# ---------- 7) 结算失败账本（同机位 = before_08_result_death 流程）----------
	main.demo_start_raid()
	await _settle(18)
	main.hud.announce_time = 0.0
	main.demo_add_demo_loot()
	main.demo_set_manual_interaction(true)
	main.demo_finish(false, "阵亡")
	await _settle(12)
	overlay.result_mode = true
	overlay.b2 = {"blocked": 2, "destroyed": [
		{"id": "scope_mini", "count": 1, "value": 168},
		{"id": "medgel", "count": 3, "value": 78},
	]}
	overlay.result_t = 0.6
	overlay.visible = true
	await _shot("after_s3b_result_death_ledger_1280x720")
	overlay.result_mode = false
	overlay.visible = false

	# ---------- 8) 首局文案（同机位 = before_02_map 流程，叠加 B2 播报）----------
	main.demo_start_raid()
	await _settle(24)
	main.demo_set_god(true)
	main.demo_teleport(Vector2(720, 790))
	main.demo_aim_at(Vector2(1150, 720))
	await _settle(22)
	main.demo_set_crosshair(_screen_of(Vector2(1015, 735)))
	main.hud.announce(HitFeedback.FIRST_RAID_ANNOUNCE_TEXT, UI.MINT, HitFeedback.FIRST_RAID_ANNOUNCE_DURATION)
	await _settle(4)
	overlay.visible = false
	await _shot("after_s3b_raid_start_announce_1280x720")

	# 时间包络数值自检（V2 的 S3b 静态部分）
	print("B2_S3B_ALPHA toast(1.25)=%.2f toast(1.5)=%.2f toast(1.6)=%.2f highlight(1.1)=%.2f highlight(1.6)=%.2f ledger(0.1)=%.2f ledger(0.4)=%.2f destroy(0.6)=%.2f" % [
		HitFeedback.toast_alpha(1.25), HitFeedback.toast_alpha(1.5), HitFeedback.toast_alpha(1.6),
		HitFeedback.highlight_alpha(1.1), HitFeedback.highlight_alpha(1.6),
		HitFeedback.ledger_alpha(0.1), HitFeedback.ledger_alpha(0.4), HitFeedback.destroy_alpha(0.6)])


# ─────────────────────────── 300 帧 @30fps 纯视觉演示 ───────────────────────────

func _trigger_world_block(destroyed: bool) -> void:
	var ppos: Vector2 = main.player.global_position
	var enemies: Array = main.demo_get_enemies()
	var src: Vector2 = ppos + Vector2(236, -8)
	if enemies.size() > 1 and is_instance_valid(enemies[1]):
		src = enemies[1].global_position
	HitFeedback.apply_world_hit(main.fx, ppos, (src - ppos).angle(), destroyed)


func _run_frames() -> void:
	var dt := 1.0 / 30.0
	var backpack_stage := 0
	var stage_t := 0.0
	for f in range(300):
		if f == 0:
			main.demo_start_raid()
			main.demo_set_god(true)
			main.demo_teleport(Vector2(720, 790))
			main.demo_aim_at(Vector2(1150, 720))
			main.hud.announce(HitFeedback.FIRST_RAID_ANNOUNCE_TEXT, UI.MINT, HitFeedback.FIRST_RAID_ANNOUNCE_DURATION)
		elif f == 42:
			main.hud.announce_time = 0.0
			main.demo_stage_combat()
			main.demo_set_crosshair(Vector2(-1, -1))
		elif f == 48:
			_trigger_world_block(false)
			overlay.visible = true
			overlay.hud_mode = true
			overlay.hud_ev = {
				"mode": "block", "item_id": "scope_mini", "durability_before": 2, "durability_after": 1,
				"hit_cell": Vector2i(0, 0), "cells": _layout_copy(L1_LAYOUT), "combo": 1,
			}
			overlay.hud_t = 0.0
		elif f == 84:
			_trigger_world_block(true)
			overlay.hud_ev = {
				"mode": "destroy", "item_id": "scope_mini", "durability_before": 1, "durability_after": 0,
				"hit_cell": Vector2i(0, 0), "cells": _layout_copy(L1_LAYOUT), "combo": 2,
			}
			overlay.hud_t = 0.0
		elif f == 96:
			overlay.hud_mode = false
			main.demo_open_backpack()
			overlay.backpack_mode = true
			overlay.hit_key = ""
			overlay.fb_text = HitFeedback.destroy_feedback_text("便携示波器")
			overlay.fb_color = UI.CORAL
			overlay.fb_alpha = 1.0
			overlay.shatter_on = true
			overlay.shatter_rect = Rect2(282, 174, 142, 68)
			overlay.shatter_id = "scope_mini"
			overlay.shatter_t = 0.0
			_apply_backpack_state(L1_NO_SCOPE, L1_NO_SCOPE_DUR, 2, "medgel", 1, 1)
			var pk = main.demo_get_backpack()
			if pk != null:
				pk.hover_pos = Vector2(-999, -999)
				pk.refresh()
			backpack_stage = 1
			stage_t = 0.0
		elif f == 128:
			main.demo_close_backpack()
			_set_inventory_layout(L1_LAYOUT)
			main.demo_open_backpack()
			overlay.shatter_on = false
			overlay.hit_key = "0,0"
			overlay.hit_cell = Vector2i(0, 0)
			overlay.hit_t = 0.0
			overlay.fb_text = HitFeedback.block_feedback_text("便携示波器", 2, 1)
			overlay.fb_color = UI.MINT
			overlay.fb_alpha = 1.0
			_apply_backpack_state(L1_LAYOUT, {"0,0": [1, 2], "2,0": [1, 1], "4,0": [1, 1], "0,2": [1, 1], "2,2": [4, 4]}, 0, "scope_mini", 1, 2)
			var pk2 = main.demo_get_backpack()
			if pk2 != null:
				pk2.hover_pos = Vector2(-999, -999)
				pk2.refresh()
			backpack_stage = 2
			stage_t = 0.0
		elif f == 173:
			main.demo_close_backpack()
			overlay.backpack_mode = false
			backpack_stage = 0
			for en in main.demo_get_enemies():
				if is_instance_valid(en) and en.is_alive():
					en.player = null
					en.state = "PATROL"
					en.target_visible = false
					en.alert_flash = 0.0
			_set_inventory_layout(DEMO_RESULT_LAYOUT)
			main.demo_finish(true, "撤离成功")
			overlay.result_mode = true
			overlay.b2 = {"blocked": 3, "destroyed": [{"id": "scope_mini", "count": 1, "value": 168}]}
			overlay.result_t = 0.0
		elif f == 222:
			overlay.result_mode = false
			main.demo_start_raid()
			main.demo_set_god(true)
			main.hud.announce_time = 0.0
			main.demo_add_demo_loot()
			main.demo_set_manual_interaction(true)
			main.demo_finish(false, "阵亡")
			overlay.result_mode = true
			overlay.b2 = {"blocked": 2, "destroyed": [
				{"id": "scope_mini", "count": 1, "value": 168},
				{"id": "medgel", "count": 3, "value": 78},
			]}
			overlay.result_t = 0.0
		# —— 逐帧推进预览计时（S4 真实实现中由 ui_layer 侧计时器驱动）——
		if overlay.hud_mode:
			overlay.hud_t += dt
		if backpack_stage == 1:
			stage_t += dt
			overlay.shatter_t = stage_t
			overlay.fb_alpha = HitFeedback.feedback_alpha(1.5 - stage_t)
		elif backpack_stage == 2:
			stage_t += dt
			overlay.hit_t = stage_t
			overlay.fb_alpha = HitFeedback.feedback_alpha(1.5 - stage_t)
		if overlay.result_mode:
			overlay.result_t += dt
		overlay.queue_redraw()
		await RenderingServer.frame_post_draw
		var image: Image = vp.get_texture().get_image()
		var path := "%s/frame_%04d.jpg" % [FRAME_DIR, f]
		var err := image.save_jpg(path, 0.9)
		if err != OK:
			printerr("FAILED frame ", f, " err=", err)
			quit(1)
			return
		if f % 30 == 0:
			print("FRAME ", f)
