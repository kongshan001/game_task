extends RefCounted
# 《屿光拼筑》纯逻辑核心（RefCounted，无节点/渲染依赖；smoke / bot / 截图 / perf 共用）。
# 网格 8×8（Vector2i(x, z)）；每块积木有占格 w×h + 朝向 rot∈0..3（顺时针 90° 一步）。
# 放置合法性：在界内 → 地形规则 → 不重叠 → 连接/贴岸/桥端 → 锚点朝向。
# 蓝图锚点磁吸：悬停落在蓝图周围 1 格晕圈内 → 自动吸附到锚点原点（snapped=true）。
# 完成条件：全部蓝图槽位精准归位（exact）；自由摆放合法但不得分完成度，仅 +25，可 Z 撤销。

const BOARD_W := 8
const BOARD_H := 8

# 积木目录：w/h 为局部占格（沿 +X / +Z），规则字段：
#   terrain: land / water / any
#   touch:   placed（需 4 邻接已放积木或石基） / shore（水岸：邻接陆地或已放积木） / none
#   water_edge: 陆地块必须紧邻水面
#   bridge: 水面 2×1，沿局部 X 的两端外侧都必须是陆地或已放结构
const PIECE_DEFS := {
	"flower_shop": {"name": "花坊主屋", "w": 2, "h": 2, "terrain": "land", "touch": "placed"},
	"flower_annex": {"name": "花坊侧屋", "w": 1, "h": 2, "terrain": "land", "touch": "placed"},
	"stall": {"name": "条纹花棚", "w": 1, "h": 1, "terrain": "land", "touch": "placed"},
	"bench": {"name": "木长椅", "w": 2, "h": 1, "terrain": "land", "touch": "placed"},
	"sign": {"name": "迎宾花牌", "w": 1, "h": 1, "terrain": "land", "touch": "placed"},
	"cart": {"name": "花架推车", "w": 1, "h": 1, "terrain": "land", "touch": "placed"},
	"planter": {"name": "陶盆花丛", "w": 1, "h": 1, "terrain": "land", "touch": "placed"},
	"tree": {"name": "圆冠小树", "w": 1, "h": 1, "terrain": "land", "touch": "placed"},
	"lighthouse": {"name": "潮汐灯塔", "w": 2, "h": 2, "terrain": "land", "touch": "placed", "water_edge": true},
	"keeper_cottage": {"name": "守塔小屋", "w": 2, "h": 1, "terrain": "land", "touch": "placed"},
	"dock": {"name": "木栈桥", "w": 2, "h": 1, "terrain": "water", "touch": "shore"},
	"boat": {"name": "小帆船", "w": 1, "h": 1, "terrain": "water", "touch": "placed"},
	"buoy": {"name": "红白浮标", "w": 1, "h": 1, "terrain": "water", "touch": "none"},
	"lamp": {"name": "港口灯柱", "w": 1, "h": 1, "terrain": "land", "touch": "placed"},
	"crate": {"name": "木箱堆", "w": 1, "h": 1, "terrain": "land", "touch": "placed"},
	"rocks": {"name": "礁石", "w": 1, "h": 1, "terrain": "land", "touch": "placed"},
	"net_rack": {"name": "晒网架", "w": 1, "h": 1, "terrain": "land", "touch": "placed"},
	"bridge": {"name": "石拱桥", "w": 2, "h": 1, "terrain": "water", "touch": "none", "bridge": true},
	"harbor_house_a": {"name": "粉墙花屋", "w": 2, "h": 2, "terrain": "land", "touch": "placed"},
	"harbor_house_b": {"name": "蓝顶山屋", "w": 2, "h": 2, "terrain": "land", "touch": "placed"},
	"harbor_house_c": {"name": "绿顶小屋", "w": 1, "h": 2, "terrain": "land", "touch": "placed"},
	"harbor_house_d": {"name": "橙顶渔屋", "w": 2, "h": 1, "terrain": "land", "touch": "placed"},
	"sailboat": {"name": "双帆小船", "w": 1, "h": 1, "terrain": "water", "touch": "placed"},
	"rowboat": {"name": "小划艇", "w": 1, "h": 1, "terrain": "water", "touch": "shore"},
}

const TERRAIN_ALL_LAND := [
	"LLLLLLLL", "LLLLLLLL", "LLLLLLLL", "LLLLLLLL",
	"LLLLLLLL", "LLLLLLLL", "LLLLLLLL", "LLLLLLLL",
]

const LEVELS := [
	{
		"id": "morning_florist",
		"name": "晨露花坊",
		"index_label": "01",
		"tagline": "第一屿 · 花与晨光",
		"objective": "把 8 块积木按蓝图归位，唤醒晨露花坊。",
		"wake_line": "花坊的屋檐下又亮起了暖灯。",
		"seed_kind": "flower_plinth",
		"seed_cells": [Vector2i(2, 2)],
		"seed_name": "旧花台石基",
		"terrain": TERRAIN_ALL_LAND,
		"has_water": false,
		"palette": "florist",
		"slots": [
			{"piece": "flower_shop", "x": 3, "z": 2, "rot": 0},
			{"piece": "flower_annex", "x": 5, "z": 2, "rot": 3},
			{"piece": "bench", "x": 3, "z": 4, "rot": 0},
			{"piece": "stall", "x": 5, "z": 4, "rot": 1},
			{"piece": "sign", "x": 2, "z": 4, "rot": 0},
			{"piece": "cart", "x": 2, "z": 3, "rot": 3},
			{"piece": "planter", "x": 6, "z": 4, "rot": 2},
			{"piece": "tree", "x": 2, "z": 5, "rot": 0},
		],
	},
	{
		"id": "tide_lighthouse",
		"name": "潮汐灯塔",
		"index_label": "02",
		"tagline": "第二屿 · 风与潮声",
		"objective": "借石基与岸线，把 9 块积木拼成潮汐灯塔。",
		"wake_line": "灯塔转起了光，雾里的船找到了岸。",
		"seed_kind": "tide_bollard",
		"seed_cells": [Vector2i(2, 2)],
		"seed_name": "旧灯座石基",
		"terrain": [
			"WWWWWWWW",
			"WWWWWWWW",
			"WWLLLLWW",
			"WWLLLWWW",
			"WWLLLWWW",
			"WWLLWWWW",
			"WWWWWWWW",
			"WWWWWWWW",
		],
		"has_water": true,
		"palette": "bay",
		"slots": [
			{"piece": "lighthouse", "x": 3, "z": 2, "rot": 0},
			{"piece": "keeper_cottage", "x": 2, "z": 4, "rot": 0},
			{"piece": "dock", "x": 5, "z": 4, "rot": 0},
			{"piece": "boat", "x": 5, "z": 5, "rot": 2},
			{"piece": "buoy", "x": 7, "z": 5, "rot": 1},
			{"piece": "lamp", "x": 4, "z": 4, "rot": 1},
			{"piece": "crate", "x": 2, "z": 5, "rot": 0},
			{"piece": "rocks", "x": 3, "z": 5, "rot": 2},
			{"piece": "net_rack", "x": 2, "z": 3, "rot": 3},
		],
	},
	{
		"id": "terraced_harbor",
		"name": "层叠山港",
		"index_label": "03",
		"tagline": "第三屿 · 山与归舟",
		"objective": "跨水的拱桥与层叠屋舍，共 12 块积木等你归位。",
		"wake_line": "山港的窗一扇扇亮起，炊烟也醒了。",
		"seed_kind": "harbor_steps",
		"seed_cells": [Vector2i(0, 1)],
		"seed_name": "旧石阶台基",
		"terrain": [
			"LLLLLLLL",
			"LLLLLLLL",
			"LLLWWLLL",
			"LLWWWWLL",
			"LLLWWLLL",
			"LLWWWWLL",
			"LLLWWLLL",
			"LLLLLLLL",
		],
		"has_water": true,
		"palette": "harbor",
		"slots": [
			{"piece": "harbor_house_a", "x": 1, "z": 1, "rot": 0},
			{"piece": "harbor_house_b", "x": 3, "z": 0, "rot": 0},
			{"piece": "harbor_house_c", "x": 5, "z": 1, "rot": 0},
			{"piece": "harbor_house_d", "x": 6, "z": 1, "rot": 0},
			{"piece": "stall", "x": 6, "z": 2, "rot": 1},
			{"piece": "tree", "x": 0, "z": 2, "rot": 0},
			{"piece": "bridge", "x": 3, "z": 4, "rot": 0},
			{"piece": "lamp", "x": 5, "z": 4, "rot": 2},
			{"piece": "dock", "x": 2, "z": 5, "rot": 0},
			{"piece": "sailboat", "x": 4, "z": 5, "rot": 2},
			{"piece": "rowboat", "x": 5, "z": 3, "rot": 3},
			{"piece": "buoy", "x": 4, "z": 6, "rot": 1},
		],
	},
]

var level_index: int = 0
var mode: String = "title"            # title | play | complete
var paused: bool = false
var unlocked_level: int = 0
var solved: Array = [false, false, false]

var terrain_rows: Array = []
var slots: Array[Dictionary] = []
var placed: Array[Dictionary] = []
var occupied: Dictionary = {}         # Vector2i -> slot index
var seed_cells: Array[Vector2i] = []
var seed_set: Dictionary = {}         # Vector2i -> true

var selected_slot: int = -1
var hover_cell: Vector2i = Vector2i.ZERO
var cursor_rot: int = 0

var turns: int = 0
var free_placements: int = 0
var undos: int = 0
var invalid_attempts: int = 0
var matched_count: int = 0
var score: int = 0
var level_time: float = 0.0
var complete: bool = false
var perfect: bool = false
var completion_bonus: int = 0
var last_gain: int = 0
var last_reason: String = ""

var events: Array[Dictionary] = []


func _init() -> void:
	enter_title()


# ── 查询 ──────────────────────────────────────────────────────────
static func piece_def(piece_id: String) -> Dictionary:
	return PIECE_DEFS.get(piece_id, {})

static func level_count() -> int:
	return LEVELS.size()

func level_data() -> Dictionary:
	return LEVELS[level_index]

func slot_target_origin(slot_idx: int) -> Vector2i:
	var s: Dictionary = slots[slot_idx]
	return Vector2i(int(s["x"]), int(s["z"]))

func slot_target_rot(slot_idx: int) -> int:
	return posmod(int(slots[slot_idx]["rot"]), 4)

func slot_target_cells(slot_idx: int) -> Array[Vector2i]:
	var s: Dictionary = slots[slot_idx]
	return footprint_cells(int(s["w"]), int(s["h"]), Vector2i(int(s["x"]), int(s["z"])), posmod(int(s["rot"]), 4))

func slot_piece(slot_idx: int) -> String:
	return str(slots[slot_idx]["piece"])

func selected_piece() -> String:
	if selected_slot < 0:
		return ""
	return str(slots[selected_slot]["piece"])

func is_slot_placed(slot_idx: int) -> bool:
	return bool(slots[slot_idx]["placed"])

func is_slot_matched(slot_idx: int) -> bool:
	return bool(slots[slot_idx]["matched"])

func is_level_unlocked(idx: int) -> bool:
	return idx >= 0 and idx < LEVELS.size() and idx <= unlocked_level

func cell_terrain(x: int, z: int) -> String:
	if x < 0 or x >= BOARD_W or z < 0 or z >= BOARD_H or z >= terrain_rows.size():
		return "void"
	var row: String = str(terrain_rows[z])
	if x >= row.length():
		return "void"
	return "water" if row[x] == "W" else "land"

func cell_terrain_v(c: Vector2i) -> String:
	return cell_terrain(c.x, c.y)

func progress() -> float:
	if slots.is_empty():
		return 0.0
	return float(matched_count) / float(slots.size())

func completion_pct() -> int:
	return clampi(int(round(progress() * 100.0)), 0, 100)

func is_anchor_hovered() -> bool:
	if selected_slot < 0:
		return false
	var snap: Dictionary = _snap_origin(hover_cell, selected_slot)
	return bool(snap["snapped"])


# ── 几何辅助 ──────────────────────────────────────────────────────
# 把局部占格 (dx, dz) 按朝向 rot 旋转成相对锚点原点的网格偏移（顺时针 90° 一步）。
static func rot_offset(dx: int, dz: int, rot: int) -> Vector2i:
	match posmod(rot, 4):
		0:
			return Vector2i(dx, dz)
		1:
			return Vector2i(-dz, dx)
		2:
			return Vector2i(-dx, -dz)
		_:
			return Vector2i(dz, -dx)

static func footprint_cells(w: int, h: int, origin: Vector2i, rot: int) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	for dx in w:
		for dz in h:
			out.append(origin + rot_offset(dx, dz, rot))
	return out

static func front_vec(rot: int) -> Vector2i:
	return rot_offset(0, 1, rot)

static func facing_name(rot: int) -> String:
	match posmod(rot, 4):
		0:
			return "朝前（+Z）"
		1:
			return "朝左（-X）"
		2:
			return "朝后（-Z）"
		_:
			return "朝右（+X）"

static func rule_text(piece_id: String) -> String:
	var d: Dictionary = PIECE_DEFS.get(piece_id, {})
	if d.is_empty():
		return ""
	if bool(d.get("bridge", false)):
		return "跨水 · 两端都要接岸或石台"
	var terrain: String = str(d.get("terrain", "land"))
	if terrain == "land":
		if bool(d.get("water_edge", false)):
			return "陆地 · 需贴岸并连接已有结构"
		return "陆地 · 需贴合已有结构或石基"
	if terrain == "water":
		match str(d.get("touch", "none")):
			"shore":
				return "水面 · 需一头接岸或已放码头"
			"placed":
				return "水面 · 需靠泊在已有结构旁"
			_:
				return "水面 · 可独立安放"
	return "任意地形"


# ── 流程 ──────────────────────────────────────────────────────────
func enter_title() -> void:
	mode = "title"
	paused = false
	level_index = 0
	_load_level_data(0)
	_seed_initial_selection()


func load_level(idx: int, force: bool = false) -> bool:
	if idx < 0 or idx >= LEVELS.size():
		return false
	if not force and idx > unlocked_level:
		return false
	level_index = idx
	mode = "play"
	paused = false
	level_time = 0.0
	_load_level_data(idx)
	_seed_initial_selection()
	_ev("level_loaded", {"index": idx, "name": str(LEVELS[idx]["name"])})
	return true


func start_play() -> bool:
	return load_level(0, true)


func goto_level(idx: int, force: bool = false) -> bool:
	if mode == "title" and not force:
		# 标题 → 图鉴：只能进已解锁的关卡，并从标题态切到游玩态。
		pass
	return load_level(idx, force)


func reset_level() -> bool:
	if mode == "title":
		return false
	_load_level_data(level_index)
	mode = "play"
	paused = false
	level_time = 0.0
	_seed_initial_selection()
	_ev("reset", {"index": level_index})
	return true


func next_level(force: bool = false) -> bool:
	if mode != "complete":
		return false
	var nxt: int = level_index + 1
	if nxt >= LEVELS.size():
		return false
	if not force and nxt > unlocked_level:
		return false
	return load_level(nxt, force)


func _load_level_data(idx: int) -> void:
	var lv: Dictionary = LEVELS[idx]
	terrain_rows = lv["terrain"]
	slots = []
	placed = []
	occupied = {}
	seed_cells = []
	seed_set = {}
	for c in lv["seed_cells"]:
		var sc: Vector2i = c
		seed_cells.append(sc)
		seed_set[sc] = true
	for s in lv["slots"]:
		var def: Dictionary = PIECE_DEFS[str(s["piece"])]
		slots.append({
			"piece": str(s["piece"]),
			"x": int(s["x"]),
			"z": int(s["z"]),
			"rot": posmod(int(s["rot"]), 4),
			"w": int(def["w"]),
			"h": int(def["h"]),
			"placed": false,
			"matched": false,
			"exact": false,
			"placed_origin": Vector2i.ZERO,
			"placed_rot": 0,
		})
	selected_slot = -1
	hover_cell = Vector2i(0, 0)
	cursor_rot = 0
	turns = 0
	free_placements = 0
	undos = 0
	invalid_attempts = 0
	matched_count = 0
	score = 0
	level_time = 0.0
	complete = false
	perfect = false
	completion_bonus = 0
	last_gain = 0
	last_reason = ""


func _seed_initial_selection() -> void:
	if slots.is_empty():
		selected_slot = -1
		return
	selected_slot = 0
	hover_cell = slot_target_origin(0)
	# 开局朝向故意差 90°，让玩家第一眼就看到「锚点吸附 → 按 Q/E 旋转」教学。
	cursor_rot = posmod(slot_target_rot(0) - 1, 4)


func _ev(type: String, data: Dictionary = {}) -> void:
	var e: Dictionary = {"type": type}
	for k in data:
		e[k] = data[k]
	events.append(e)


func take_events() -> Array[Dictionary]:
	var out: Array[Dictionary] = events.duplicate()
	events.clear()
	return out


func advance_time(dt: float) -> void:
	if mode == "play" and not paused:
		level_time += dt


# ── 输入/操作 ─────────────────────────────────────────────────────
func set_hover(cell: Vector2i) -> bool:
	var c := Vector2i(clampi(cell.x, 0, BOARD_W - 1), clampi(cell.y, 0, BOARD_H - 1))
	if c == hover_cell:
		return false
	hover_cell = c
	return true


func move_hover(dx: int, dz: int) -> bool:
	return set_hover(hover_cell + Vector2i(dx, dz))


func rotate_selected(dir: int) -> bool:
	if selected_slot < 0 or mode != "play":
		return false
	if is_slot_placed(selected_slot):
		return false
	cursor_rot = posmod(cursor_rot + (1 if dir >= 0 else -1), 4)
	_ev("rotate", {"dir": 1 if dir >= 0 else -1, "rot": cursor_rot, "slot": selected_slot})
	return true


func select_cycle(dir: int) -> bool:
	if selected_slot < 0 or mode != "play":
		return false
	var pool: Array[int] = []
	for i in slots.size():
		if not bool(slots[i]["placed"]):
			pool.append(i)
	if pool.size() <= 1:
		return false
	var stepper: int = 1 if dir >= 0 else -1
	var pos_in_pool: int = pool.find(selected_slot)
	if pos_in_pool < 0:
		pos_in_pool = 0 if stepper > 0 else pool.size() - 1
	var nxt: int = pool[posmod(pos_in_pool + stepper, pool.size())]
	return select_slot(nxt)


func select_slot(idx: int) -> bool:
	if mode != "play" or idx < 0 or idx >= slots.size():
		return false
	if idx == selected_slot or bool(slots[idx]["placed"]):
		return false
	selected_slot = idx
	hover_cell = slot_target_origin(idx)
	cursor_rot = 0
	_ev("select", {"slot": idx, "piece": str(slots[idx]["piece"])})
	return true


# ── 吸附 / 合法性 / 放置 ──────────────────────────────────────────
func _snap_origin(raw: Vector2i, slot_idx: int) -> Dictionary:
	var t_origin: Vector2i = slot_target_origin(slot_idx)
	var t_cells: Array[Vector2i] = slot_target_cells(slot_idx)
	var snapped: bool = false
	for c in t_cells:
		if absi(raw.x - c.x) <= 1 and absi(raw.y - c.y) <= 1:
			snapped = true
			break
	return {"origin": t_origin if snapped else raw, "snapped": snapped}


func preview() -> Dictionary:
	if mode != "play" or selected_slot < 0 or selected_slot >= slots.size():
		return {}
	if bool(slots[selected_slot]["placed"]):
		return {}
	var snap: Dictionary = _snap_origin(hover_cell, selected_slot)
	return evaluate_at(selected_slot, snap["origin"], cursor_rot, bool(snap["snapped"]))


func _neighbors(c: Vector2i) -> Array[Vector2i]:
	return [Vector2i(c.x + 1, c.y), Vector2i(c.x - 1, c.y), Vector2i(c.x, c.y + 1), Vector2i(c.x, c.y - 1)]


func _blocked(c: Vector2i) -> bool:
	return occupied.has(c) or seed_set.has(c)

func _in_bounds(c: Vector2i) -> bool:
	return c.x >= 0 and c.x < BOARD_W and c.y >= 0 and c.y < BOARD_H

func _touches_structure(cells: Array[Vector2i]) -> bool:
	for c in cells:
		for n in _neighbors(c):
			if occupied.has(n) or seed_set.has(n):
				return true
	return false


func _touches_shore(cells: Array[Vector2i]) -> bool:
	for c in cells:
		for n in _neighbors(c):
			if cell_terrain_v(n) == "land" or occupied.has(n) or seed_set.has(n):
				return true
	return false


func _is_support(c: Vector2i) -> bool:
	if not _in_bounds(c):
		return false
	return cell_terrain_v(c) == "land" or occupied.has(c) or seed_set.has(c)


func _fail(res: Dictionary, code: String, reason: String, status: String = "invalid") -> Dictionary:
	res["ok"] = false
	res["status"] = status
	res["code"] = code
	res["reason"] = reason
	res["score_preview"] = 0
	return res


func evaluate_at(slot_idx: int, origin: Vector2i, rot: int, snapped: bool = false) -> Dictionary:
	var slot: Dictionary = slots[slot_idx]
	var piece_id: String = str(slot["piece"])
	var def: Dictionary = PIECE_DEFS[piece_id]
	var w: int = int(def["w"])
	var h: int = int(def["h"])
	var r: int = posmod(rot, 4)
	var cells: Array[Vector2i] = footprint_cells(w, h, origin, r)
	var t_origin: Vector2i = slot_target_origin(slot_idx)
	var t_rot: int = slot_target_rot(slot_idx)
	var anchor: bool = origin == t_origin
	var rotation_ok: bool = r == t_rot
	var delta: int = posmod(t_rot - r, 4)
	var res: Dictionary = {
		"ok": false,
		"status": "invalid",
		"code": "",
		"reason": "",
		"origin": origin,
		"rot": r,
		"cells": cells,
		"snapped": snapped,
		"anchor": anchor,
		"rotation_ok": rotation_ok,
		"delta_rot": delta,
		"score_preview": 0,
		"slot": slot_idx,
		"piece": piece_id,
		"front": front_vec(r),
		"target_front": front_vec(t_rot),
		"target_origin": t_origin,
		"target_rot": t_rot,
	}
	# 0) 已吸附到蓝图锚点但朝向不对 → 先提示旋转（错朝向的落点不报地形/越界）
	if anchor and not rotation_ok:
		res["status"] = "snap_wrong_rot"
		return _fail(res, "rotation", "锚点已吸附 · 还差 %d 步朝向（按 Q / E 旋转）" % delta, "snap_wrong_rot")
	# 1) 边界
	for c in cells:
		if not _in_bounds(c):
			return _fail(res, "bounds", "超出小屿边界了")
	var is_bridge: bool = bool(def.get("bridge", false))
	var axis: Vector2i = rot_offset(1, 0, r)
	var end_a: Vector2i = origin - axis
	var end_b: Vector2i = origin + axis * w
	if is_bridge:
		if not _in_bounds(end_a) or not _in_bounds(end_b):
			return _fail(res, "bounds", "拱桥两端要落在小屿范围内")
	# 2) 地形
	var terrain_rule: String = str(def.get("terrain", "land"))
	if terrain_rule == "land":
		for c in cells:
			if cell_terrain_v(c) != "land":
				return _fail(res, "terrain", "地形不符：这块积木只能放在陆地")
	elif terrain_rule == "water":
		for c in cells:
			if cell_terrain_v(c) != "water":
				return _fail(res, "terrain", "地形不符：这块积木只能放在水面")
	if is_bridge:
		if not (_is_support(end_a) and _is_support(end_b)):
			return _fail(res, "bridge_ends", "拱桥两端都要接上岸或已有石台")
	# 3) 重叠（已放积木 + 石基）
	for c in cells:
		if _blocked(c):
			return _fail(res, "overlap", "和已放置的积木重叠了")
	# 4) 贴水（灯塔）
	if bool(def.get("water_edge", false)):
		var near_water: bool = false
		for c in cells:
			for n in _neighbors(c):
				if cell_terrain_v(n) == "water":
					near_water = true
		if not near_water:
			return _fail(res, "water_edge", "灯塔要建在岸边：必须紧邻水面")
	# 5) 连接规则
	var touch: String = str(def.get("touch", "placed"))
	if touch == "placed":
		if not _touches_structure(cells):
			return _fail(res, "touch", "要先挨着已有积木或石基")
	elif touch == "shore":
		if not _touches_shore(cells):
			return _fail(res, "shore", "栈桥要有一头连着岸或已放好的码头")
	# 6) 锚点朝向（能走到这里说明 anchor 且朝向已对）
	if anchor:
		res["ok"] = true
		res["status"] = "exact"
		res["code"] = "exact"
		res["reason"] = "完美对接 · 蓝图归位 + 朝向正确（+100）"
		res["score_preview"] = 100
		return res
	res["ok"] = true
	res["status"] = "legal_free"
	res["code"] = "free"
	res["reason"] = "位置合法 · 自由摆放（不契合蓝图，+25）"
	res["score_preview"] = 25
	return res


func place_preview() -> bool:
	if mode != "play" or selected_slot < 0:
		return false
	var snap: Dictionary = _snap_origin(hover_cell, selected_slot)
	return place_at(snap["origin"], cursor_rot, bool(snap["snapped"]))


func place_at(origin: Vector2i, rot: int, snapped: bool = false) -> bool:
	if mode != "play" or selected_slot < 0:
		return false
	var si: int = selected_slot
	if bool(slots[si]["placed"]):
		return false
	var res: Dictionary = evaluate_at(si, origin, rot, snapped)
	if not bool(res["ok"]):
		invalid_attempts += 1
		last_reason = str(res["reason"])
		_ev("invalid", {
			"code": str(res["code"]),
			"reason": str(res["reason"]),
			"origin": origin,
			"rot": posmod(rot, 4),
			"cells": res["cells"],
			"slot": si,
		})
		return false
	var exact: bool = str(res["status"]) == "exact"
	var r: int = posmod(rot, 4)
	var cells: Array[Vector2i] = res["cells"]
	var slot: Dictionary = slots[si]
	slot["placed"] = true
	slot["exact"] = exact
	slot["matched"] = exact
	slot["placed_origin"] = origin
	slot["placed_rot"] = r
	for c in cells:
		occupied[c] = si
	turns += 1
	var gain: int = 100 if exact else 25
	score += gain
	last_gain = gain
	if exact:
		matched_count += 1
	else:
		free_placements += 1
	var rec: Dictionary = {
		"slot": si,
		"piece": str(slot["piece"]),
		"origin": origin,
		"rot": r,
		"exact": exact,
		"gain": gain,
		"cells": cells,
	}
	placed.append(rec)
	_ev("place_exact" if exact else "place_free", {
		"slot": si,
		"piece": str(slot["piece"]),
		"origin": origin,
		"rot": r,
		"gain": gain,
		"exact": exact,
		"cells": cells,
	})
	last_reason = ""
	if matched_count == slots.size():
		complete = true
		perfect = free_placements == 0 and undos == 0
		completion_bonus = 200 + (100 if perfect else 0)
		score += completion_bonus
		mode = "complete"
		solved[level_index] = true
		unlocked_level = clampi(maxi(unlocked_level, level_index + 1), 0, LEVELS.size() - 1)
		selected_slot = -1
		_ev("complete", {
			"level": level_index,
			"score": score,
			"turns": turns,
			"perfect": perfect,
			"bonus": completion_bonus,
			"time": level_time,
		})
	else:
		_advance_selection_after_place(si)
	return true


func _advance_selection_after_place(from_idx: int) -> void:
	var n: int = slots.size()
	for step in range(1, n + 1):
		var i: int = (from_idx + step) % n
		if not bool(slots[i]["placed"]):
			selected_slot = i
			hover_cell = slot_target_origin(i)
			cursor_rot = 0
			return
	selected_slot = -1


func undo() -> bool:
	if mode != "play" or placed.is_empty():
		return false
	var rec: Dictionary = placed.pop_back()
	var si: int = int(rec["slot"])
	var slot: Dictionary = slots[si]
	for c in rec["cells"]:
		occupied.erase(c)
	slot["placed"] = false
	slot["matched"] = false
	slot["exact"] = false
	turns = maxi(0, turns - 1)
	score = maxi(0, score - int(rec["gain"]))
	if bool(rec["exact"]):
		matched_count = maxi(0, matched_count - 1)
	else:
		free_placements = maxi(0, free_placements - 1)
	undos += 1
	selected_slot = si
	hover_cell = slot_target_origin(si)
	cursor_rot = int(rec["rot"])
	_ev("undo", {"slot": si, "piece": str(slot["piece"]), "score": score})
	return true
