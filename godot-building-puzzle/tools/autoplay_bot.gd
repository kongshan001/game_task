extends RefCounted
# 《屿光拼筑》自动演示 bot（确定性，状态机）：
#   标题 → 第 1 屿 8 块按蓝图逐块「吸附 → 旋转 → 归位」（第 2 块先演示一次非法悬停）
#   → 完工庆祝 → 下一屿（潮汐灯塔 · 水面）切镜停留 → finished。
# 直接调用 puzzle_sim 的玩家 API（select_slot / set_hover / rotate_selected / place_preview / next_level），不改规则。
# 也供截图 / 探针 / 录屏复用。

const T_TITLE := 1.15
const T_SETTLE := 0.34
const T_INVALID_HOLD := 0.34
const T_ROT_CD := 0.13
const T_AIM := 0.30
const T_PLACED := 0.18
const T_COMPLETE := 2.05
const T_NEXT := 1.70

var finished: bool = false
var _t: float = 0.0
var _state: String = "title"
var _phase: float = 0.0
var _slot: int = -1
var _demo_done: bool = false
var _rot_cd: float = 0.0


func decide(sim: RefCounted, dt: float) -> void:
	_t += dt
	_phase += dt
	_rot_cd = maxf(0.0, _rot_cd - dt)
	match _state:
		"title":
			if str(sim.mode) == "title" and _t >= T_TITLE:
				sim.start_play()
				_state = "slot_prep"
				_phase = 0.0
		"slot_prep":
			if str(sim.mode) == "complete":
				_state = "complete_wait"
				_phase = 0.0
				return
			var si: int = _next_unplaced(sim)
			if si < 0:
				_state = "complete_wait"
				_phase = 0.0
				return
			if int(sim.selected_slot) != si:
				sim.select_slot(si)
			_slot = si
			sim.set_hover(sim.slot_target_origin(si))
			_state = "settle"
			_phase = 0.0
		"settle":
			if _slot == 1 and not _demo_done:
				if _phase >= 0.20 and _phase < 0.54:
					sim.set_hover(Vector2i(0, 7))
				elif _phase >= 0.54:
					sim.set_hover(sim.slot_target_origin(_slot))
				if _phase >= T_SETTLE + T_INVALID_HOLD:
					_demo_done = true
					_state = "rotate"
					_phase = 0.0
			elif _phase >= T_SETTLE:
				_state = "rotate"
				_phase = 0.0
		"rotate":
			if _rot_cd > 0.0:
				return
			var pv: Dictionary = sim.preview()
			if pv.is_empty():
				_state = "slot_prep"
				_phase = 0.0
				return
			var st: String = str(pv.get("status", ""))
			if st == "snap_wrong_rot":
				var d: int = int(pv.get("delta_rot", 1))
				sim.rotate_selected(1 if d <= 2 else -1)
				_rot_cd = T_ROT_CD
			else:
				_state = "aim"
				_phase = 0.0
		"aim":
			if _phase >= T_AIM:
				var pv2: Dictionary = sim.preview()
				var st2: String = str(pv2.get("status", ""))
				if st2 == "exact" or st2 == "legal_free":
					sim.place_preview()
				else:
					sim.set_hover(sim.slot_target_origin(_slot))
					sim.rotate_selected(1)
				_state = "placed"
				_phase = 0.0
		"placed":
			if _phase >= T_PLACED:
				_state = "slot_prep"
				_phase = 0.0
		"complete_wait":
			if _phase >= T_COMPLETE:
				if str(sim.mode) == "complete" and int(sim.level_index) == 0:
					if sim.next_level():
						_state = "next_wait"
						_phase = 0.0
						return
				_state = "finished"
				finished = true
		"next_wait":
			if _phase >= T_NEXT:
				_state = "finished"
				finished = true
		_:
			finished = true


func _next_unplaced(sim: RefCounted) -> int:
	for i in sim.slots.size():
		if not bool(sim.slots[i]["placed"]):
			return i
	return -1
