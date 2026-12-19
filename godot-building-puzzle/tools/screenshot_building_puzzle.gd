extends SceneTree
# 《屿光拼筑》真实 GPU 截图矩阵（1280×720，SubViewport + own_world_3d，固定 60fps 步进）：
#   01 title / 02 play_start(选中+错朝向吸附) / 03 snap_exact(旋转后完美预览) / 04 place_exact(放置中) /
#   05 invalid(非法预览+toast) / 06 progress_snap(4/8 进度) / 07 complete(完工+彩纸) /
#   08 level2_water(潮汐灯塔初始) / 09 level2_snap(水面吸附) / 10 level3_harbor(山港 8 件) /
#   11 help(操作说明) / 12 pause(暂停) / 13 worlds(小屿图鉴)
# 全部通过 puzzle_sim 的玩家 API 驱动真实流程（非摆拍常量），视图/音效/相机由 main.gd 正常响应事件。
# 用法：godot --path godot-building-puzzle --resolution 1280x720 --fixed-fps 60 -s tools/screenshot_building_puzzle.gd
# 末行 BUILDING_PUZZLE_SHOTS_OK count=N / BUILDING_PUZZLE_SHOTS_FAIL。

const OUT := "res://docs/shots"
const SIZE := Vector2i(1280, 720)

var _vp: SubViewport
var _scene: Node
var _names: Array[String] = []


func _initialize() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	call_deferred("_run")


func _wait(n: int) -> void:
	for i in n:
		await process_frame


func _next_unplaced(sim: RefCounted) -> int:
	for i in sim.slots.size():
		if not bool(sim.slots[i]["placed"]):
			return i
	return -1


func _aim(sim: RefCounted) -> bool:
	var si: int = _next_unplaced(sim)
	if si < 0:
		return false
	if int(sim.selected_slot) != si:
		sim.select_slot(si)
	sim.set_hover(sim.slot_target_origin(si))
	var pv: Dictionary = sim.preview()
	var guard: int = 0
	while not pv.is_empty() and str(pv.get("status", "")) == "snap_wrong_rot" and guard < 6:
		var d: int = int(pv.get("delta_rot", 1))
		sim.rotate_selected(1 if d <= 2 else -1)
		pv = sim.preview()
		guard += 1
	return not pv.is_empty() and str(pv.get("status", "")) == "exact"


func _solve_next(sim: RefCounted) -> bool:
	if not _aim(sim):
		return false
	return sim.place_preview()


func _run() -> void:
	_vp = SubViewport.new()
	_vp.size = SIZE
	_vp.size_2d_override = SIZE
	_vp.size_2d_override_stretch = true
	_vp.own_world_3d = true
	_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_vp.msaa_3d = Viewport.MSAA_DISABLED
	root.add_child(_vp)
	_scene = load("res://scenes/main.tscn").instantiate()
	_vp.add_child(_scene)
	await _wait(50)
	print("GPU=", RenderingServer.get_video_adapter_name(), " method=", str(ProjectSettings.get_setting("rendering/renderer/rendering_method")))
	var sim: RefCounted = _scene.sim

	# 01 标题
	await _shot("01_title")

	# 02 开始游玩：选中主屋 + 吸附锚点但朝向差一步（琥珀色 ghost）
	sim.start_play()
	await _wait(2)
	_scene.debug_snap_camera()
	await _wait(18)
	await _shot("02_play_start")

	# 03 旋转后：完美对接预览（金色 ghost + 完美对接文案）
	sim.rotate_selected(1)
	await _wait(12)
	await _shot("03_snap_exact")

	# 04 放置中：下落动画 + 落尘 + 「+100」+ toast
	sim.place_preview()
	await _wait(5)
	await _shot("04_place_exact")
	await _wait(26)

	# 05 非法：侧屋悬停到 (0,5)（不挨结构，红色 ghost + 不可放置文案），再点一次出 toast
	sim.set_hover(Vector2i(0, 5))
	await _wait(10)
	await _shot("05_invalid_preview")
	sim.place_preview()
	await _wait(5)
	await _shot("05b_invalid_feedback")
	await _wait(6)

	# 06 进度：解完前 4 块（含侧屋），第 5 块旋转到错朝向 → 4/8 进度 + 吸附提示
	_solve_next(sim)
	await _wait(14)
	_solve_next(sim)
	await _wait(14)
	_solve_next(sim)
	await _wait(14)
	sim.rotate_selected(1)
	sim.rotate_selected(1)
	await _wait(12)
	await _shot("06_progress_snap")

	# 07 完工：解完剩下 4 块 → 完工卡 + 彩纸 + 自动环绕
	_solve_next(sim)
	await _wait(12)
	_solve_next(sim)
	await _wait(12)
	_solve_next(sim)
	await _wait(12)
	_solve_next(sim)
	await _wait(24)
	await _shot("07_complete")

	# 08 下一屿（潮汐灯塔 · 水面）：初始状态
	sim.next_level()
	await _wait(2)
	_scene.debug_snap_camera()
	await _wait(24)
	await _shot("08_level2_water")

	# 09 水面吸附：归位灯塔 + 守塔小屋 + 栈桥，第 4 块小船错朝向吸附
	_solve_next(sim)
	await _wait(12)
	_solve_next(sim)
	await _wait(12)
	_solve_next(sim)
	await _wait(14)
	await _shot("09_level2_snap")

	# 10 第 3 屿（层叠山港）：强行载入，归位 8 块（含拱桥），第 9 块栈桥错朝向吸附
	sim.load_level(2, true)
	await _wait(2)
	_scene.debug_snap_camera()
	await _wait(16)
	for i in 8:
		_solve_next(sim)
		await _wait(8)
	sim.rotate_selected(1)
	await _wait(14)
	await _shot("10_level3_harbor")

	# 11 操作说明
	_scene.debug_set_modal("help")
	await _wait(8)
	await _shot("11_help")
	_scene.debug_set_modal("")

	# 12 暂停
	_scene.debug_set_paused(true)
	await _wait(8)
	await _shot("12_pause")
	_scene.debug_set_paused(false)

	# 13 小屿图鉴（第 1 屿已唤醒 → 第 2 屿解锁可前往，第 3 屿未解锁）
	_scene.debug_set_modal("worlds")
	await _wait(8)
	await _shot("13_worlds")
	_scene.debug_set_modal("")

	# 校验
	var ok: bool = _names.size() >= 12
	for n in _names:
		var p: String = "%s/%s.png" % [OUT, n]
		if not FileAccess.file_exists(p):
			ok = false
			printerr("missing ", p)
			continue
		var img := Image.new()
		var err: int = img.load(ProjectSettings.globalize_path(p))
		if err != OK or img.get_width() != SIZE.x or img.get_height() != SIZE.y:
			ok = false
			printerr("bad image ", p, " err=", err)
	print("SHOT_NAMES=", ",".join(_names))
	print("BUILDING_PUZZLE_SHOTS_OK count=%d" % _names.size() if ok else "BUILDING_PUZZLE_SHOTS_FAIL count=%d" % _names.size())
	quit(0 if ok else 1)


func _shot(nm: String) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = _vp.get_texture().get_image()
	var path: String = "%s/%s.png" % [OUT, nm]
	var err: int = img.save_png(ProjectSettings.globalize_path(path))
	if err != OK:
		printerr("FAILED save ", path, " err=", err)
	else:
		_names.append(nm)
		print("shot ", nm)
