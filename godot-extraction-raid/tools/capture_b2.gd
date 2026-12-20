extends SceneTree
## B2「背包即护甲」10 秒 / 30fps 源帧采集（1280×720 SubViewport，真实逻辑路径）· S4 T-20261219-013。
## 故事板：0–1.5s 首局 B2 文案 + staged 交火 → 1.5s 正面挡下 #1（toast + 世界层 + 背包闪白）
##          → 2.4s 开包（命中高亮 + 耐久 1/2 + 详情）→ 3.5s 关包
##          → 4.0s 正面挡下 #2（scope_mini 损毁 · 连挡 ×2 · 碎裂）→ 4.13s 开包（碎裂 + 反馈行）
##          → 5.67s 关包 → 6.0s 正面挡下 #3（medgel 损毁）→ 7.0s 撤离成功结算（账本 挡下 3 发 / 损毁 2 件）→ 10s
## 用法：godot --path godot-extraction-raid --resolution 1280x720 --fixed-fps 30 -s tools/capture_b2.gd
## 输出：/tmp/b2_s4_frames/frame_0000.jpg … frame_0299.jpg；之后 ffmpeg 编码 MP4/GIF（见 S4_engineer.md）

const FRAME_DIR := "/tmp/b2_s4_frames"
const FRAME_COUNT := 300
const SIZE := Vector2i(1280, 720)
const SAVE := "user://afterwave_b2_capture_save.json"

const L1_LAYOUT := [
	{"id": "scope_mini", "count": 1, "x": 0, "y": 0},
	{"id": "medgel", "count": 3, "x": 2, "y": 0},
	{"id": "signal_core", "count": 2, "x": 4, "y": 0},
	{"id": "tape_reel", "count": 2, "x": 0, "y": 2},
	{"id": "master_plate", "count": 1, "x": 2, "y": 2},
]

var vp: SubViewport
var main
var _frame := 0


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(FRAME_DIR)
	_clean_frames()
	call_deferred("_run")


func _clean_frames() -> void:
	var dir := DirAccess.open(FRAME_DIR)
	if dir == null:
		return
	dir.list_dir_begin()
	var nm := dir.get_next()
	while nm != "":
		if nm.ends_with(".jpg") or nm.ends_with(".png"):
			dir.remove(nm)
		nm = dir.get_next()
	dir.list_dir_end()


func _run() -> void:
	vp = SubViewport.new()
	vp.size = SIZE
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.render_target_clear_mode = SubViewport.CLEAR_MODE_ALWAYS
	root.add_child(vp)
	main = load("res://scenes/main.tscn").instantiate()
	vp.add_child(main)
	for _i in range(10):
		await process_frame
	main.demo_use_save_path(SAVE)
	main.demo_reset_state()
	for _i in range(4):
		await process_frame

	for f in range(FRAME_COUNT):
		_frame = f
		if f == 0:
			main.demo_start_raid()
			main.demo_set_manual_interaction(true)
			main.demo_freeze_rules(true)
			main.demo_set_god(true)
			main.demo_stage_combat()
			var enemies: Array = main.demo_get_enemies()
			for en in enemies:
				if is_instance_valid(en):
					en.set_physics_process(false)
					en.velocity = Vector2.ZERO
			main.demo_b2_set_layout(L1_LAYOUT)
		elif f == 45:
			main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
		elif f == 72:
			main.demo_open_backpack()
		elif f == 105:
			main.demo_close_backpack()
		elif f == 120:
			main.demo_open_backpack()
		elif f == 124:
			main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
		elif f == 170:
			main.demo_close_backpack()
		elif f == 180:
			main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
		elif f == 210:
			main.demo_finish(true, "撤离成功")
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
	DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE))
	print("EXTRACTION_B2_VIDEO_FRAMES_OK frames=%d" % FRAME_COUNT)
	quit(0)
