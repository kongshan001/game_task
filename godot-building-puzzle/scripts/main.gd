extends Node3D
# 《屿光拼筑》主控：程序化组装 3D 棋盘视图 → 输入 → puzzle_sim → 视图 / HUD / 音效 / 相机。
# 逻辑全部在 puzzle_sim.gd（RefCounted，无节点）；本文件只做接线。
# 运行参数：`-- --autoplay` 进入 bot 自动演示（录屏用）；截图/探针工具用 enable_bot()/debug_* 接管输入。

const PuzzleSim = preload("res://scripts/puzzle_sim.gd")
const BoardView = preload("res://scripts/board_view.gd")
const Hud = preload("res://scripts/hud.gd")
const Sfx = preload("res://scripts/sfx.gd")
const AutoBot = preload("res://tools/autoplay_bot.gd")

const CAM_YAW := 0.62
const CAM_PITCH := 0.72
const CAM_DIST := 12.4
const CAM_TARGET := Vector3(0.0, 0.66, 0.0)
const PITCH_MIN := 0.22
const PITCH_MAX := 1.22
const DIST_MIN := 7.5
const DIST_MAX := 19.0

var sim: RefCounted
var view: Node3D
var cam: Camera3D
var hud: Control
var sfx: Node
var bot: RefCounted = null
var autoplay: bool = false

var modal: String = ""
var _paused: bool = false

var _t: float = 0.0
var _mode_t: float = 0.0
var _last_mode: String = "title"
var _complete_yaw0: float = CAM_YAW

var _yaw: float = CAM_YAW
var _pitch: float = CAM_PITCH
var _dist: float = CAM_DIST
var _target: Vector3 = CAM_TARGET
var _yaw_g: float = CAM_YAW
var _pitch_g: float = CAM_PITCH
var _dist_g: float = CAM_DIST
var _target_g: Vector3 = CAM_TARGET

var _trauma: float = 0.0
var _rmb_down: bool = false
var _mmb_down: bool = false
var _prev_keys: Dictionary = {}
var _auto_quit_t: float = 0.0


func _ready() -> void:
	sim = PuzzleSim.new()
	view = BoardView.new()
	view.name = "BoardView"
	add_child(view)
	view.build(sim)

	cam = Camera3D.new()
	cam.name = "Camera"
	cam.fov = 32.0
	cam.near = 0.1
	cam.far = 90.0
	add_child(cam)
	cam.current = true

	var layer := CanvasLayer.new()
	layer.layer = 10
	add_child(layer)
	hud = Hud.new()
	hud.name = "HUD"
	layer.add_child(hud)
	hud.setup(sim)

	sfx = Sfx.new()
	sfx.name = "Sfx"
	add_child(sfx)

	var args: PackedStringArray = OS.get_cmdline_user_args()
	if "--autoplay" in args:
		autoplay = true
		bot = AutoBot.new()
	_last_mode = str(sim.mode)
	_reset_cam_goals(true)
	_update_camera(0.016)


func enable_bot(bot_ref: RefCounted) -> void:
	bot = bot_ref
	autoplay = true


# ── 主循环 ────────────────────────────────────────────────────────
func _process(delta: float) -> void:
	_t += delta
	_mode_t += delta
	hud.tick(delta)
	if not _paused and str(sim.mode) == "play":
		sim.advance_time(delta)

	if autoplay and bot != null:
		bot.decide(sim, delta)
		if bool(bot.finished):
			_auto_quit_t += delta
			if _auto_quit_t > 0.25:
				print("[auto] finished t=%.2f score=%d level=%d turns=%d" % [_t, int(sim.score), int(sim.level_index), int(sim.turns)])
				get_tree().quit()
				return
	else:
		_handle_keys()

	_handle_events()

	var mode_now: String = str(sim.mode)
	if mode_now != _last_mode:
		_last_mode = mode_now
		_mode_t = 0.0
		if mode_now == "complete":
			_complete_yaw0 = _yaw_g
		elif mode_now == "title":
			view.load_level(sim)
			_reset_cam_goals(false)
			_set_paused(false)
		elif mode_now == "play":
			_set_paused(false)

	_update_camera(delta)
	var pv: Dictionary = sim.preview()
	view.update(delta, sim, pv, _t)
	hud.modal = modal
	hud.paused = _paused
	hud.queue_redraw()


# ── 事件 → 视图 / 音效 / 反馈 ─────────────────────────────────────
func _handle_events() -> void:
	for e in sim.take_events():
		var ty: String = str(e.get("type", ""))
		match ty:
			"level_loaded":
				view.load_level(sim)
				view.refresh_markers(sim)
				_reset_cam_goals(false)
				_set_paused(false)
				hud.clear_pop()
				sfx.play("start")
				var lv: Dictionary = sim.level_data()
				hud.set_toast("第 %s 屿 · %s" % [str(lv["index_label"]), str(lv["name"])], "info", 1.6)
				if autoplay:
					print("[auto] t=%.2f load level %d %s" % [_t, int(sim.level_index), str(lv["id"])])
			"select":
				sfx.play("select")
				view.refresh_markers(sim)
			"rotate":
				var rot: int = int(e.get("rot", 0))
				sfx.play("rotate", 0.9 + 0.08 * float(rot))
				if str(sim.preview().get("status", "")) == "exact":
					sfx.play("snap", 1.0)
					hud.set_toast("朝向对上了 · 完美对接 +100 · 左键 / 空格放置", "ok", 1.5)
				view.refresh_markers(sim)
			"place_exact":
				var slot_i: int = int(e.get("slot", 0))
				var o: Vector2i = e.get("origin", Vector2i.ZERO)
				view.spawn_piece(sim, slot_i, _t)
				view.refresh_markers(sim)
				view.fx_puff(BoardView.origin_world(o) + Vector3(0, BoardView.TILE_TOP + 0.1, 0))
				sfx.play("place_exact")
				_add_trauma(0.14)
				hud.pop_score("+%d" % int(e.get("gain", 100)))
				hud.set_toast("完美归位！+%d" % int(e.get("gain", 100)), "ok", 1.2)
				if autoplay:
					print("[auto] t=%.2f place exact slot=%d piece=%s score=%d matched=%d/%d" % [_t, slot_i, str(e.get("piece", "")), int(sim.score), int(sim.matched_count), sim.slots.size()])
			"place_free":
				var slot_j: int = int(e.get("slot", 0))
				view.spawn_piece(sim, slot_j, _t)
				view.refresh_markers(sim)
				sfx.play("place_free")
				_add_trauma(0.08)
				hud.pop_score("+%d" % int(e.get("gain", 25)))
				hud.set_toast("位置合法但不在蓝图上：+25 · 按 Z 可撤销重归位", "warn", 2.2)
			"invalid":
				sfx.play("invalid")
				_add_trauma(0.10)
				hud.set_toast(str(e.get("reason", "这里放不下")), "bad", 1.8)
				if autoplay:
					print("[auto] t=%.2f invalid (%s) %s" % [_t, str(e.get("code", "")), str(e.get("reason", ""))])
			"undo":
				view.remove_last_piece()
				view.refresh_markers(sim)
				sfx.play("undo")
				hud.set_toast("已撤销上一块", "info", 1.1)
			"reset":
				view.load_level(sim)
				view.refresh_markers(sim)
				hud.clear_pop()
				sfx.play("reset")
				hud.set_toast("本屿已重置", "info", 1.2)
			"complete":
				view.celebrate(_t)
				sfx.play("complete")
				_add_trauma(0.40)
				hud.flash = 1.0
				hud.set_toast("全部蓝图归位 · 完工！", "ok", 2.4)
				if autoplay:
					print("[auto] t=%.2f complete level=%d score=%d turns=%d perfect=%s" % [_t, int(e.get("level", 0)), int(sim.score), int(sim.turns), str(sim.perfect)])


func _add_trauma(a: float) -> void:
	_trauma = clampf(_trauma + a, 0.0, 1.0)


# ── 键盘（边沿触发） ──────────────────────────────────────────────
func _key_edge(key: int) -> bool:
	var now: bool = Input.is_key_pressed(key)
	var was: bool = bool(_prev_keys.get(key, false))
	_prev_keys[key] = now
	return now and not was


func _handle_keys() -> void:
	var q_e: bool = _key_edge(KEY_Q)
	var e_e: bool = _key_edge(KEY_E)
	var space: bool = _key_edge(KEY_SPACE)
	var enter: bool = _key_edge(KEY_ENTER) or _key_edge(KEY_KP_ENTER)
	var tab: bool = _key_edge(KEY_TAB)
	var z_e: bool = _key_edge(KEY_Z)
	var r_e: bool = _key_edge(KEY_R)
	var esc: bool = _key_edge(KEY_ESCAPE)
	var f_e: bool = _key_edge(KEY_F)
	var h_e: bool = _key_edge(KEY_H)
	var m_e: bool = _key_edge(KEY_M)
	var k1: bool = _key_edge(KEY_1)
	var k2: bool = _key_edge(KEY_2)
	var k3: bool = _key_edge(KEY_3)
	var w_e: bool = _key_edge(KEY_W)
	var s_e: bool = _key_edge(KEY_S)
	var a_e: bool = _key_edge(KEY_A)
	var d_e: bool = _key_edge(KEY_D)
	var up_e: bool = _key_edge(KEY_UP)
	var dn_e: bool = _key_edge(KEY_DOWN)
	var lf_e: bool = _key_edge(KEY_LEFT)
	var rt_e: bool = _key_edge(KEY_RIGHT)
	var shift: bool = Input.is_key_pressed(KEY_SHIFT)

	if m_e:
		sfx.muted = not sfx.muted
		hud.set_toast("音效：%s" % ("关" if sfx.muted else "开"), "info", 1.0)
		return
	if _paused:
		if esc:
			_set_paused(false)
			sfx.play("click", 1.1)
		return
	if modal != "":
		if esc or h_e:
			modal = ""
			sfx.play("click", 0.8)
		return

	if f_e:
		_reset_cam_goals(false)
		sfx.play("click")
	if h_e:
		modal = "help"
		sfx.play("click")

	var m: String = str(sim.mode)
	if m == "title":
		if space or enter:
			if sim.start_play():
				sfx.play("click", 1.2)
		if k1:
			_try_level(0)
		elif k2:
			_try_level(1)
		elif k3:
			_try_level(2)
		return

	if m == "complete":
		if esc:
			sim.enter_title()
		elif space or enter:
			_complete_primary()
		elif r_e:
			sim.reset_level()
		if k1:
			_try_level(0)
		elif k2:
			_try_level(1)
		elif k3:
			_try_level(2)
		return

	# play
	if esc:
		_set_paused(true)
		sfx.play("click", 0.7)
		return
	if q_e:
		sim.rotate_selected(-1)
	if e_e:
		sim.rotate_selected(1)
	if space or enter:
		sim.place_preview()
	if tab:
		sim.select_cycle(-1 if shift else 1)
	if z_e:
		sim.undo()
	if r_e:
		sim.reset_level()
	if k1:
		_try_level(0)
	elif k2:
		_try_level(1)
	elif k3:
		_try_level(2)
	var mx: int = 0
	var mz: int = 0
	if w_e or up_e:
		mz += 1
	if s_e or dn_e:
		mz -= 1
	if d_e or rt_e:
		mx += 1
	if a_e or lf_e:
		mx -= 1
	if mx != 0 or mz != 0:
		_move_hover_screen(mx, mz)


func _move_hover_screen(mx: int, mz: int) -> void:
	var f: Vector3 = -cam.global_transform.basis.z
	f.y = 0.0
	if f.length() < 0.001:
		return
	f = f.normalized()
	var r: Vector3 = cam.global_transform.basis.x
	r.y = 0.0
	r = r.normalized()
	var dir: Vector3 = r * float(mx) + f * float(mz)
	var dx: int = 0
	var dz: int = 0
	if absf(dir.x) >= absf(dir.z):
		dx = 1 if dir.x > 0.0 else -1
	else:
		dz = 1 if dir.z > 0.0 else -1
	sim.move_hover(dx, dz)


func _complete_primary() -> void:
	if int(sim.level_index) + 1 < sim.LEVELS.size():
		if not sim.next_level():
			sim.enter_title()
	else:
		sim.enter_title()


func _try_level(idx: int) -> void:
	if sim.is_level_unlocked(idx):
		_set_paused(false)
		modal = ""
		sim.load_level(idx)
	else:
		hud.set_toast("先唤醒上一屿", "warn", 1.2)


func _set_paused(b: bool) -> void:
	_paused = b
	sim.paused = b


# ── 鼠标 ──────────────────────────────────────────────────────────
func _unhandled_input(event: InputEvent) -> void:
	if autoplay:
		return
	if event is InputEventMouseButton:
		var mb: InputEventMouseButton = event
		if mb.button_index == MOUSE_BUTTON_LEFT:
			if mb.pressed:
				_on_left_click(mb.position)
		elif mb.button_index == MOUSE_BUTTON_RIGHT:
			if mb.pressed:
				_rmb_down = true
			else:
				_rmb_down = false
		elif mb.button_index == MOUSE_BUTTON_MIDDLE:
			_mmb_down = mb.pressed
		elif mb.button_index == MOUSE_BUTTON_WHEEL_UP and mb.pressed:
			_dist_g = clampf(_dist_g - 0.9, DIST_MIN, DIST_MAX)
		elif mb.button_index == MOUSE_BUTTON_WHEEL_DOWN and mb.pressed:
			_dist_g = clampf(_dist_g + 0.9, DIST_MIN, DIST_MAX)
	elif event is InputEventMouseMotion:
		var mm: InputEventMouseMotion = event
		if _rmb_down and (mm.button_mask & MOUSE_BUTTON_MASK_RIGHT) != 0:
			if mm.shift_pressed or (mm.button_mask & MOUSE_BUTTON_MASK_LEFT) != 0:
				_pan(mm.relative)
			else:
				_orbit(mm.relative)
		elif _mmb_down:
			_pan(mm.relative)
		elif str(sim.mode) == "play" and not _paused and modal == "":
			_hover_from_mouse(mm.position)


func _orbit(rel: Vector2) -> void:
	_yaw_g -= rel.x * 0.0055
	_pitch_g = clampf(_pitch_g + rel.y * 0.0045, PITCH_MIN, PITCH_MAX)


func _pan(rel: Vector2) -> void:
	var right: Vector3 = Vector3(cos(_yaw_g), 0.0, -sin(_yaw_g))
	var fwd: Vector3 = Vector3(-sin(_yaw_g), 0.0, -cos(_yaw_g))
	var sc: float = _dist_g * 0.0012
	_target_g -= right * (rel.x * sc)
	_target_g += fwd * (rel.y * sc)
	_target_g.x = clampf(_target_g.x, -4.6, 4.6)
	_target_g.z = clampf(_target_g.z, -4.6, 4.6)
	_target_g.y = CAM_TARGET.y


func _hover_from_mouse(pos: Vector2) -> void:
	if str(sim.mode) != "play":
		return
	var o: Vector3 = cam.project_ray_origin(pos)
	var d: Vector3 = cam.project_ray_normal(pos)
	if absf(d.y) < 0.0001:
		return
	var tt: float = (BoardView.TILE_TOP - o.y) / d.y
	if tt <= 0.0:
		return
	var w: Vector3 = o + d * tt
	if absf(w.x) > 5.8 or absf(w.z) > 5.8:
		return
	sim.set_hover(BoardView.world_to_cell(w))


func _on_left_click(pos: Vector2) -> void:
	if hud != null:
		var hit: String = hud.hit_test(pos)
		if hit != "":
			_handle_hit(hit)
			return
	if _paused or modal != "":
		return
	if str(sim.mode) == "play":
		_hover_from_mouse(pos)
		sim.place_preview()


func _handle_hit(hit: String) -> void:
	match hit:
		"start":
			if str(sim.mode) == "title":
				sim.start_play()
		"next":
			if str(sim.mode) == "complete":
				if not sim.next_level():
					sim.enter_title()
		"replay":
			sim.reset_level()
		"title":
			sim.enter_title()
		"worlds":
			modal = "worlds"
			sfx.play("click")
		"close_worlds":
			modal = ""
			sfx.play("click", 0.8)
		"help":
			modal = "help"
			sfx.play("click")
		"close_help":
			modal = ""
			sfx.play("click", 0.8)
		"cam_reset":
			_reset_cam_goals(false)
			sfx.play("click")
		"undo":
			sim.undo()
		"reset":
			sim.reset_level()
		"resume":
			_set_paused(false)
			sfx.play("click", 1.1)
		"pause_restart":
			_set_paused(false)
			sim.reset_level()
		"pause_title":
			_set_paused(false)
			sim.enter_title()
		_:
			if hit.begins_with("level:"):
				var idx: int = int(hit.substr(6))
				modal = ""
				if sim.is_level_unlocked(idx):
					_set_paused(false)
					sim.load_level(idx)
				else:
					hud.set_toast("先唤醒上一屿", "warn", 1.2)


# ── 相机 ──────────────────────────────────────────────────────────
func _reset_cam_goals(snap: bool) -> void:
	match str(sim.mode):
		"title":
			_yaw_g = CAM_YAW
			_pitch_g = 0.72
			_dist_g = 13.4
			_target_g = Vector3(0.0, 0.72, 0.0)
		"complete":
			_yaw_g = _complete_yaw0
			_pitch_g = 0.70
			_dist_g = 13.0
			_target_g = Vector3(0.0, 0.82, 0.0)
		_:
			_yaw_g = CAM_YAW
			_pitch_g = CAM_PITCH
			_dist_g = CAM_DIST
			_target_g = CAM_TARGET
	if snap:
		_yaw = _yaw_g
		_pitch = _pitch_g
		_dist = _dist_g
		_target = _target_g


func _update_camera(delta: float) -> void:
	if cam == null:
		return
	var m: String = str(sim.mode)
	if m == "title":
		_yaw_g = CAM_YAW + _mode_t * 0.05
	elif m == "complete":
		_yaw_g = _complete_yaw0 + _mode_t * 0.17
	var k: float = 1.0 - exp(-delta * 8.0)
	_yaw = _yaw + wrapf(_yaw_g - _yaw, -PI, PI) * k
	_pitch = lerpf(_pitch, _pitch_g, k)
	_dist = lerpf(_dist, _dist_g, k)
	_target = _target.lerp(_target_g, k)
	var cp: float = cos(_pitch)
	var pos: Vector3 = _target + Vector3(sin(_yaw) * cp, sin(_pitch), cos(_yaw) * cp) * _dist
	_trauma = maxf(0.0, _trauma - delta * 1.9)
	var sh := Vector3.ZERO
	if _trauma > 0.0:
		var s2: float = _trauma * _trauma
		sh = Vector3(sin(_t * 67.0), sin(_t * 53.0), cos(_t * 61.0)) * 0.11 * s2
	cam.position = pos + sh
	if (pos + sh - _target).length() > 0.01:
		cam.look_at(_target, Vector3.UP)


# ── 调试 / 工具接口 ───────────────────────────────────────────────
func debug_snap_camera() -> void:
	_yaw = _yaw_g
	_pitch = _pitch_g
	_dist = _dist_g
	_target = _target_g
	_update_camera(0.016)


func debug_rebuild() -> void:
	view.rebuild_from_sim(sim, _t)
	_reset_cam_goals(false)
	_yaw = _yaw_g
	_pitch = _pitch_g
	_dist = _dist_g
	_target = _target_g
	_last_mode = str(sim.mode)
	_mode_t = 0.0
	_complete_yaw0 = _yaw_g
	_update_camera(0.016)


func debug_set_camera(yaw: float, pitch: float, dist: float, target: Vector3 = Vector3(0.0, 0.66, 0.0)) -> void:
	_yaw_g = yaw
	_pitch_g = pitch
	_dist_g = dist
	_target_g = target
	_yaw = yaw
	_pitch = pitch
	_dist = dist
	_target = target
	_update_camera(0.016)


func debug_set_modal(m: String) -> void:
	modal = m


func debug_set_paused(b: bool) -> void:
	_paused = b
	sim.paused = b


func debug_force_title() -> void:
	sim.enter_title()
	view.load_level(sim)
	_last_mode = "title"
	_mode_t = 0.0
	_reset_cam_goals(true)
	_update_camera(0.016)
