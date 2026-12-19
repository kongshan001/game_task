extends SceneTree
# 《屿光拼筑》headless smoke：只驱动纯逻辑 PuzzleSim（RefCounted，无视图），覆盖
#   积木目录/旋转数学/关卡数据 / 标题与开始 / 选择与旋转 / 吸附与预览 / 各类非法规则 /
#   放置（完美 +100 / 自由 +25）/ 撤销 / 完美与带撤销通关计分 / 三屿顺序自动通关 / 关卡解锁 / 重置 / 事件。
# 用法：godot --headless --path godot-building-puzzle -s tools/smoke_building_puzzle.gd
# 末行：BUILDING_PUZZLE_SMOKE_OK checks=N failures=0（或 FAIL + 非 0 退出）。

const PuzzleSim = preload("res://scripts/puzzle_sim.gd")
const PieceFactory = preload("res://scripts/piece_factory.gd")
const DT := 1.0 / 60.0

var _checks: int = 0
var _failures: Array[String] = []


func _initialize() -> void:
	call_deferred("_run")


func _check(cond: bool, msg: String) -> void:
	_checks += 1
	if not cond:
		_failures.append(msg)
		printerr("FAIL  " + msg)


func _eq(actual, expected, msg: String) -> void:
	_check(actual == expected, "%s (expected %s, got %s)" % [msg, str(expected), str(actual)])


func _run() -> void:
	_test_catalog_and_geometry()
	_test_level_data()
	_test_title_and_start()
	_test_selection_and_rotation()
	_test_snap_and_preview()
	_test_invalid_rules()
	_test_place_free_and_undo()
	_test_perfect_solve_level0()
	_test_less_perfect_run()
	_test_all_levels_progression()
	_test_locked_gating_and_reset()
	_report()


func _report() -> void:
	print("checks=%d failures=%d" % [_checks, _failures.size()])
	if _failures.is_empty():
		print("BUILDING_PUZZLE_SMOKE_OK checks=%d failures=0" % _checks)
		quit(0)
	else:
		for f in _failures:
			printerr("FAIL " + f)
		print("BUILDING_PUZZLE_SMOKE_FAIL checks=%d failures=%d" % [_checks, _failures.size()])
		quit(1)


# 让当前选中积木吸附到蓝图锚点并转到目标朝向；返回 [ok, steps]。
func _aim_selected(sim: RefCounted) -> Array:
	var si: int = int(sim.selected_slot)
	sim.set_hover(sim.slot_target_origin(si))
	var pv: Dictionary = sim.preview()
	var steps: int = 0
	var guard: int = 0
	while not pv.is_empty() and str(pv.get("status", "")) == "snap_wrong_rot" and guard < 8:
		var d: int = int(pv.get("delta_rot", 1))
		sim.rotate_selected(1 if d <= 2 else -1)
		pv = sim.preview()
		steps += 1
		guard += 1
	return [not pv.is_empty() and str(pv.get("status", "")) == "exact", steps]


func _solve_next(sim: RefCounted) -> Dictionary:
	var si: int = -1
	for i in sim.slots.size():
		if not bool(sim.slots[i]["placed"]):
			si = i
			break
	if si < 0:
		return {"ok": false, "slot": -1}
	if int(sim.selected_slot) != si:
		sim.select_slot(si)
	var aim: Array = _aim_selected(sim)
	var pv: Dictionary = sim.preview()
	var ok_place: bool = sim.place_preview()
	return {"ok": bool(aim[0]) and ok_place, "slot": si, "steps": int(aim[1]), "status": str(pv.get("status", ""))}


func _solve_level(sim: RefCounted) -> Dictionary:
	var order: Array = []
	var all_exact: bool = true
	var total_steps: int = 0
	var guard: int = 0
	while not sim.complete and guard < 40:
		var r: Dictionary = _solve_next(sim)
		if not bool(r.get("ok", false)):
			all_exact = false
			break
		order.append(int(r["slot"]))
		total_steps += int(r.get("steps", 0))
		guard += 1
	return {"exact_all": all_exact, "order": order, "steps": total_steps, "complete": sim.complete}


# ── 1. 目录 / 旋转数学 ─────────────────────────────────────────────
func _test_catalog_and_geometry() -> void:
	print("— 积木目录 / 旋转数学 —")
	_eq(PuzzleSim.PIECE_DEFS.size(), 24, "24 种积木")
	var ids: Array = PuzzleSim.PIECE_DEFS.keys()
	var names: Dictionary = {}
	var swatch_ok: bool = true
	var rule_ok: bool = true
	for pid in ids:
		var d: Dictionary = PuzzleSim.PIECE_DEFS[pid]
		var w: int = int(d.get("w", 0))
		var h: int = int(d.get("h", 0))
		_check(w >= 1 and w <= 2 and h >= 1 and h <= 2, "%s 占格 1–2" % str(pid))
		_check(str(d.get("name", "")) != "", "%s 有中文名" % str(pid))
		names[str(d.get("name", ""))] = true
		var terr: String = str(d.get("terrain", ""))
		_check(terr == "land" or terr == "water" or terr == "any", "%s 地形规则合法" % str(pid))
		if PuzzleSim.rule_text(pid) == "":
			rule_ok = false
		var sw: Dictionary = PieceFactory.swatch(pid)
		if sw.is_empty() or str(sw.get("kind", "")) == "":
			swatch_ok = false
	_eq(names.size(), 24, "24 个中文名不重复")
	_check(rule_ok, "24 条规则文案非空")
	_check(swatch_ok, "24 个 HUD 缩略配色齐全")
	var u_ids: Array = PuzzleSim.PIECE_DEFS.keys()
	_eq(u_ids.size(), 24, "目录键数 = 24")

	# rot_offset vs 顺时针旋转约定
	_eq(PuzzleSim.rot_offset(1, 0, 0), Vector2i(1, 0), "rot0 (1,0)")
	_eq(PuzzleSim.rot_offset(1, 0, 1), Vector2i(0, 1), "rot1 (1,0)→(0,1)")
	_eq(PuzzleSim.rot_offset(1, 0, 2), Vector2i(-1, 0), "rot2 (1,0)→(-1,0)")
	_eq(PuzzleSim.rot_offset(1, 0, 3), Vector2i(0, -1), "rot3 (1,0)→(0,-1)")
	_eq(PuzzleSim.rot_offset(0, 1, 1), Vector2i(-1, 0), "rot1 正面 +Z → -X")
	_eq(PuzzleSim.front_vec(0), Vector2i(0, 1), "front rot0 = +Z")
	_eq(PuzzleSim.front_vec(1), Vector2i(-1, 0), "front rot1 = -X")
	_eq(PuzzleSim.front_vec(2), Vector2i(0, -1), "front rot2 = -Z")
	_eq(PuzzleSim.front_vec(3), Vector2i(1, 0), "front rot3 = +X")
	var fn: Dictionary = {}
	for r in 4:
		fn[PuzzleSim.facing_name(r)] = true
	_eq(fn.size(), 4, "4 个朝向文案互不相同")

	# 旋转 4 次回到原位；footprint 无重复且数量 = w*h；旋转保持面积
	var rot_ok: bool = true
	for r in 4:
		if PuzzleSim.rot_offset(PuzzleSim.rot_offset(2, 1, r).x, PuzzleSim.rot_offset(2, 1, r).y, 4 - r) != Vector2i(2, 1):
			rot_ok = false
	_check(rot_ok, "rot_offset 可逆/4 次回原位")
	for pid in ["flower_shop", "flower_annex", "bench", "bridge", "stall"]:
		var d2: Dictionary = PuzzleSim.PIECE_DEFS[pid]
		var w2: int = int(d2["w"])
		var h2: int = int(d2["h"])
		for r2 in 4:
			var cells: Array[Vector2i] = PuzzleSim.footprint_cells(w2, h2, Vector2i(2, 2), r2)
			_eq(cells.size(), w2 * h2, "%s rot%d footprint 数量" % [pid, r2])
			var seen: Dictionary = {}
			for c in cells:
				seen[c] = true
			_eq(seen.size(), cells.size(), "%s rot%d footprint 无重复" % [pid, r2])
	_eq(PuzzleSim.footprint_cells(2, 1, Vector2i(0, 0), 1), [Vector2i(0, 0), Vector2i(0, 1)] as Array[Vector2i], "2×1 rot1 占格")
	_eq(PuzzleSim.level_count(), 3, "3 座小屿")
	_eq(PuzzleSim.piece_def("nonexistent").is_empty(), true, "未知积木返回空字典")
	_check(str(PuzzleSim.rule_text("bridge")).find("拱桥") >= 0 or str(PuzzleSim.rule_text("bridge")).find("跨水") >= 0, "拱桥规则文案")
	_check(str(PuzzleSim.rule_text("lighthouse")).find("贴岸") >= 0, "灯塔规则文案")
	_check(str(PuzzleSim.rule_text("dock")).find("接岸") >= 0, "栈桥规则文案")


# ── 2. 关卡数据完整性 ─────────────────────────────────────────────
func _test_level_data() -> void:
	print("— 关卡数据 —")
	var counts: Array = [8, 9, 12]
	var all_slots_ok: bool = true
	var all_terrain_ok: bool = true
	var all_seed_ok: bool = true
	for li in PuzzleSim.LEVELS.size():
		var lv: Dictionary = PuzzleSim.LEVELS[li]
		_eq(lv["slots"].size(), int(counts[li]), "关卡 %d 积木数" % li)
		_check(str(lv["name"]) != "" and str(lv["objective"]) != "" and str(lv["wake_line"]) != "", "关卡 %d 文案完整" % li)
		_eq(lv["terrain"].size(), 8, "关卡 %d 地形 8 行" % li)
		for row in lv["terrain"]:
			if str(row).length() != 8:
				all_terrain_ok = false
		for sc in lv["seed_cells"]:
			var s: Vector2i = sc
			if s.x < 0 or s.x > 7 or s.y < 0 or s.y > 7:
				all_seed_ok = false
			if str(lv["terrain"][s.y])[s.x] != "L":
				all_seed_ok = false
		var seen_piece: Dictionary = {}
		for sl in lv["slots"]:
			var pid: String = str(sl["piece"])
			if not PuzzleSim.PIECE_DEFS.has(pid):
				all_slots_ok = false
				continue
			if seen_piece.has(pid):
				all_slots_ok = false
			seen_piece[pid] = true
			var d: Dictionary = PuzzleSim.PIECE_DEFS[pid]
			var cells: Array[Vector2i] = PuzzleSim.footprint_cells(int(d["w"]), int(d["h"]), Vector2i(int(sl["x"]), int(sl["z"])), posmod(int(sl["rot"]), 4))
			for c in cells:
				if c.x < 0 or c.x > 7 or c.y < 0 or c.y > 7:
					all_slots_ok = false
					continue
				var row: String = str(lv["terrain"][c.y])
				var terr: String = "water" if row[c.x] == "W" else "land"
				var need: String = str(d.get("terrain", "land"))
				if need != "any" and terr != need:
					all_slots_ok = false
			if bool(d.get("bridge", false)):
				var axis: Vector2i = PuzzleSim.rot_offset(1, 0, posmod(int(sl["rot"]), 4))
				var o := Vector2i(int(sl["x"]), int(sl["z"]))
				var ea: Vector2i = o - axis
				var eb: Vector2i = o + axis * int(d["w"])
				for e in [ea, eb]:
					if e.x < 0 or e.x > 7 or e.y < 0 or e.y > 7:
						all_slots_ok = false
					elif str(lv["terrain"][e.y])[e.x] != "L":
						all_slots_ok = false
	_check(all_terrain_ok, "所有地形行宽 8")
	_check(all_seed_ok, "石基都在界内且位于陆地")
	_check(all_slots_ok, "所有蓝图槽位在界内 / 积木不重复 / 地形匹配 / 桥端接岸")
	var sim: RefCounted = PuzzleSim.new()
	_eq(sim.terrain_rows.size(), 8, "载入后 terrain_rows 8 行")
	_eq(sim.slots.size(), 8, "标题态默认载入第 1 屿")
	_eq(sim.slot_target_origin(0), Vector2i(3, 2), "第 1 屿 0 号槽原点")
	_eq(sim.slot_target_rot(1), 3, "花坊侧屋目标朝向 3")
	_eq(sim.slot_target_cells(0).size(), 4, "主屋 2×2 目标 4 格")
	_eq(sim.slot_piece(0), "flower_shop", "0 号槽积木 id")
	_eq(sim.seed_cells.size(), 1, "每关 1 个石基")
	_check(sim.seed_set.has(Vector2i(2, 2)), "石基坐标集合")


# ── 3. 标题 / 开始 / 计时 ─────────────────────────────────────────
func _test_title_and_start() -> void:
	print("— 标题 / 开始 / 计时 —")
	var sim: RefCounted = PuzzleSim.new()
	_eq(str(sim.mode), "title", "初始 mode=title")
	_eq(sim.paused, false, "初始不暂停")
	_eq(sim.selected_slot, 0, "初始选中 0 号槽")
	_eq(sim.cursor_rot, 3, "开局朝向故意差一步 (target-1)")
	_eq(sim.hover_cell, Vector2i(3, 2), "开局光标在锚点")
	_eq(sim.matched_count, 0, "初始归位 0")
	_eq(sim.score, 0, "初始得分 0")
	_eq(sim.progress(), 0.0, "初始进度 0")
	_eq(sim.completion_pct(), 0, "初始完成度 0%")
	_check(sim.is_anchor_hovered(), "开局即吸附锚点")
	_eq(sim.preview().is_empty(), true, "标题态 preview 为空")
	sim.advance_time(0.5)
	_eq(sim.level_time, 0.0, "标题态不计时")
	_eq(sim.rotate_selected(1), false, "标题态不能旋转")
	_eq(sim.select_cycle(1), false, "标题态不能换块")
	_eq(sim.place_preview(), false, "标题态不能放置")
	_eq(sim.undo(), false, "标题态不能撤销")
	_eq(sim.reset_level(), false, "标题态不能重置")
	_eq(sim.next_level(), false, "标题态不能下一关")

	_eq(sim.start_play(), true, "start_play 成功")
	_eq(str(sim.mode), "play", "start_play → play")
	_eq(sim.level_index, 0, "start_play → 第 0 屿")
	_eq(sim.cursor_rot, 3, "start_play 后朝向仍是 target-1")
	_eq(str(sim.preview().get("status", "")), "snap_wrong_rot", "开局预览=吸附但朝向不对")
	_eq(int(sim.preview().get("delta_rot", 0)), 1, "开局差 1 步朝向")
	var evs: Array = sim.take_events()
	var has_loaded: bool = false
	for e in evs:
		if str(e.get("type", "")) == "level_loaded":
			has_loaded = true
	_check(has_loaded, "start_play 发出 level_loaded 事件")
	_eq(sim.take_events().size(), 0, "take_events 后清空")
	sim.advance_time(1.25)
	_check(absf(float(sim.level_time) - 1.25) < 0.001, "游玩态计时累加")
	sim.paused = true
	sim.advance_time(1.0)
	_check(absf(float(sim.level_time) - 1.25) < 0.001, "暂停时不计时")
	sim.paused = false
	sim.advance_time(0.25)
	_check(absf(float(sim.level_time) - 1.5) < 0.001, "恢复后继续计时")
	_eq(sim.is_level_unlocked(0), true, "第 1 屿解锁")
	_eq(sim.is_level_unlocked(1), false, "第 2 屿初始锁定")
	_eq(sim.is_level_unlocked(2), false, "第 3 屿初始锁定")
	_eq(sim.is_level_unlocked(-1), false, "负索引未解锁")
	_eq(sim.is_level_unlocked(3), false, "越界未解锁")


# ── 4. 选择 / 旋转 ────────────────────────────────────────────────
func _test_selection_and_rotation() -> void:
	print("— 选择 / 旋转 —")
	var sim: RefCounted = PuzzleSim.new()
	sim.start_play()
	sim.take_events()
	_eq(sim.rotate_selected(1), true, "E 旋转成功")
	_eq(sim.cursor_rot, 0, "3 → 0 顺时针一步")
	_eq(str(sim.preview().get("status", "")), "exact", "转对后预览 exact")
	_eq(sim.rotate_selected(1), true, "继续旋转")
	_eq(sim.cursor_rot, 1, "0 → 1")
	_eq(sim.rotate_selected(-1), true, "Q 反向旋转")
	_eq(sim.cursor_rot, 0, "1 → 0")
	_eq(sim.matched_count, 0, "旋转不得分")
	_eq(sim.turns, 0, "旋转不算回合")
	var evs: Array = sim.take_events()
	_eq(evs.size(), 3, "3 次旋转 = 3 个 rotate 事件")
	_eq(str(evs[0].get("type", "")), "rotate", "事件类型 rotate")
	_eq(int(evs[0].get("rot", -1)), 0, "事件带 rot")

	_eq(sim.select_slot(2), true, "select_slot(2) 成功")
	_eq(sim.selected_slot, 2, "selected=2")
	_eq(sim.cursor_rot, 0, "换块后朝向归 0")
	_eq(sim.hover_cell, sim.slot_target_origin(2), "换块后光标到目标原点")
	_eq(sim.select_slot(2), false, "重复选择同一块返回 false")
	_eq(sim.select_slot(99), false, "越界槽位返回 false")
	_eq(sim.select_slot(-1), false, "负槽位返回 false")
	_eq(sim.select_cycle(1), true, "select_cycle(+1) 成功")
	_eq(sim.selected_slot, 3, "换到 3 号槽")
	_eq(sim.select_cycle(-1), true, "select_cycle(-1) 成功")
	_eq(sim.selected_slot, 2, "回到 2 号槽")
	_eq(str(sim.selected_piece()), "bench", "selected_piece = bench")

	# 放一块后 select_cycle 跳过已放块，select_slot 拒绝已放块
	sim.select_slot(0)
	_aim_selected(sim)
	_eq(sim.place_preview(), true, "放置 0 号槽")
	_eq(sim.selected_slot, 1, "放后自动选下一块 (1)")
	_eq(sim.select_slot(0), false, "已放块不能再选")
	var seen: Dictionary = {}
	for i in 7:
		sim.select_cycle(1)
		seen[sim.selected_slot] = true
	_check(not seen.has(0), "select_cycle 跳过已放块")
	_eq(seen.size(), 7, "select_cycle 能遍历全部 7 块未放块")
	_eq(sim.is_slot_placed(0), true, "is_slot_placed(0)")
	_eq(sim.is_slot_matched(0), true, "is_slot_matched(0)")
	_eq(sim.is_slot_placed(1), false, "is_slot_placed(1)=false")


# ── 5. 吸附 / 预览 ────────────────────────────────────────────────
func _test_snap_and_preview() -> void:
	print("— 吸附 / 预览 —")
	var sim: RefCounted = PuzzleSim.new()
	sim.start_play()
	sim.take_events()
	# 光标远离锚点：不吸附
	sim.set_hover(Vector2i(0, 7))
	_eq(sim.is_anchor_hovered(), false, "远处不吸附")
	_eq(sim.preview().get("snapped", true), false, "preview.snapped=false")
	_eq(str(sim.preview().get("status", "")), "invalid", "远处非法")
	_eq(str(sim.preview().get("code", "")), "touch", "远处原因是 touch")
	_eq(sim.set_hover(Vector2i(0, 7)), false, "same hover 返回 false")
	_eq(sim.move_hover(1, 0), true, "move_hover 生效")
	_eq(sim.hover_cell, Vector2i(1, 7), "hover = (1,7)")
	sim.move_hover(-99, -99)
	_eq(sim.hover_cell, Vector2i(0, 0), "move_hover 会 clamp 到 0")
	sim.move_hover(99, 99)
	_eq(sim.hover_cell, Vector2i(7, 7), "move_hover 会 clamp 到 7")
	# 贴近蓝图目标格（2×2 主屋的 (3,2)-(4,3)）1 格晕圈内 → 吸附
	sim.set_hover(Vector2i(5, 4))
	var pv: Dictionary = sim.preview()
	_eq(pv.get("snapped", false), true, "(5,4) 在晕圈内 → 吸附")
	_eq(pv.get("origin", Vector2i.ZERO), Vector2i(3, 2), "吸附后 origin = 目标原点")
	_eq(pv.get("cells", []).size(), 4, "预览 4 格")
	_eq(str(pv.get("status", "")), "snap_wrong_rot", "吸附但朝向错")
	_eq(int(pv.get("delta_rot", 0)), 1, "差 1 步")
	_eq(pv.get("ok", true), false, "朝向错 ok=false")
	_eq(str(pv.get("code", "")), "rotation", "code=rotation")
	_eq(pv.get("anchor", false), true, "anchor=true")
	_eq(pv.get("rotation_ok", true), false, "rotation_ok=false")
	_eq(pv.get("score_preview", -1), 0, "朝向错 score_preview=0")
	_eq(pv.get("front", Vector2i.ZERO), Vector2i(1, 0), "rot3 front=(1,0)")
	_eq(pv.get("target_front", Vector2i.ZERO), Vector2i(0, 1), "目标 front=(0,1)")
	_eq(pv.get("target_rot", -1), 0, "target_rot=0")
	# 光标移到锚点外 2 格 → 不吸附，落到原始格
	sim.cursor_rot = 0
	sim.set_hover(Vector2i(0, 0))
	var pv2: Dictionary = sim.preview()
	_eq(pv2.get("snapped", true), false, "(0,0) 不吸附")
	_eq(pv2.get("origin", Vector2i.ZERO), Vector2i(0, 0), "不吸附 origin=hover")
	_eq(str(pv2.get("code", "")), "touch", "不吸附且不挨结构 → touch")
	# 旋转到正确朝向
	sim.cursor_rot = 3
	sim.set_hover(Vector2i(3, 2))
	_eq(str(sim.preview().get("status", "")), "snap_wrong_rot", "回到锚点仍差 1 步")
	sim.rotate_selected(1)
	var pv3: Dictionary = sim.preview()
	_eq(str(pv3.get("status", "")), "exact", "转对 → exact")
	_eq(pv3.get("ok", false), true, "exact ok=true")
	_eq(pv3.get("anchor", false), true, "exact anchor")
	_eq(pv3.get("rotation_ok", false), true, "exact rotation_ok")
	_eq(pv3.get("score_preview", 0), 100, "exact 预览 +100")
	_eq(pv3.get("delta_rot", -1), 0, "delta_rot=0")
	_check(str(pv3.get("reason", "")) != "", "exact 有文案")
	# 合法自由位：不吸附、挨着石基、陆地 → legal_free
	sim.set_hover(Vector2i(1, 3))
	var pv4: Dictionary = sim.preview()
	_eq(pv4.get("snapped", true), false, "自由位不吸附")
	_eq(pv4.get("ok", false), true, "自由位合法")
	_eq(str(pv4.get("status", "")), "legal_free", "自由位 status=legal_free")
	_eq(pv4.get("score_preview", 0), 25, "自由位 +25")


# ── 6. 非法规则 ───────────────────────────────────────────────────
func _test_invalid_rules() -> void:
	print("— 非法规则 —")
	var sim: RefCounted = PuzzleSim.new()
	sim.start_play()
	sim.take_events()
	# bounds：主屋 2×2 放到 (-1,0) / (7,7)
	var rb: Dictionary = sim.evaluate_at(0, Vector2i(-1, 0), 0)
	_eq(rb.get("ok", true), false, "越界 ok=false")
	_eq(str(rb.get("code", "")), "bounds", "越界 code=bounds")
	var rb2: Dictionary = sim.evaluate_at(0, Vector2i(7, 7), 0)
	_eq(str(rb2.get("code", "")), "bounds", "2×2 在 (7,7) 越界")

	# touch：花坊侧屋在 (0,5) 不挨结构
	var rt: Dictionary = sim.evaluate_at(1, Vector2i(0, 5), 0)
	_eq(rt.get("ok", true), false, "不挨结构 ok=false")
	_eq(str(rt.get("code", "")), "touch", "不挨结构 code=touch")

	# 先放好 0 号槽，再测 overlap
	_aim_selected(sim)
	_eq(sim.place_preview(), true, "先放主屋")
	sim.set_hover(Vector2i(0, 5))
	var ro: Dictionary = sim.evaluate_at(1, Vector2i(3, 2), 3)
	_eq(str(ro.get("code", "")), "overlap", "与已放积木重叠 code=overlap")
	_eq(ro.get("ok", true), false, "重叠 ok=false")

	# 点击非法位：invalid_attempts++、不发 placed、事件带 code/reason
	_eq(sim.selected_slot, 1, "放完主屋自动选侧屋")
	sim.take_events()
	var before_placed: int = sim.placed.size()
	var before_inv: int = sim.invalid_attempts
	sim.set_hover(Vector2i(0, 5))
	_eq(sim.place_preview(), false, "非法放置返回 false")
	_eq(sim.invalid_attempts, before_inv + 1, "invalid_attempts +1")
	_eq(sim.placed.size(), before_placed, "非法放置不加入 placed")
	_check(str(sim.last_reason) != "", "last_reason 有文案")
	var evs: Array = sim.take_events()
	var inv_ev: Dictionary = {}
	for e in evs:
		if str(e.get("type", "")) == "invalid":
			inv_ev = e
	_eq(str(inv_ev.get("code", "")), "touch", "invalid 事件带 code")
	_check(str(inv_ev.get("reason", "")) != "", "invalid 事件带 reason")
	_eq(evs.size(), 1, "只发一个 invalid 事件")

	# terrain：第 2 屿（水面）
	var sim2: RefCounted = PuzzleSim.new()
	sim2.load_level(1, true)
	sim2.take_events()
	# 5 号槽是灯柱（陆地）→ 放到水面 (0,0)
	var rt2: Dictionary = sim2.evaluate_at(5, Vector2i(0, 0), 0)
	_eq(str(rt2.get("code", "")), "terrain", "陆地积木放水面 code=terrain")
	# 2 号槽是栈桥（水面）→ 放到从 (2,2) 起 2×1，全部陆地 → terrain
	var rt3: Dictionary = sim2.evaluate_at(2, Vector2i(2, 2), 0)
	_eq(str(rt3.get("code", "")), "terrain", "水面栈桥放陆地 code=terrain")
	# shore：栈桥放到远离岸的开阔水面 (0,0)
	var rs: Dictionary = sim2.evaluate_at(2, Vector2i(0, 0), 0)
	_eq(str(rs.get("code", "")), "shore", "栈桥不接岸 code=shore")
	# water_edge：把第 2 屿地形临时改成全陆地，灯塔（2×2）应报 water_edge
	var saved_rows: Array = sim2.terrain_rows
	var all_land: Array = []
	for z in 8:
		all_land.append("LLLLLLLL")
	sim2.terrain_rows = all_land
	var rw: Dictionary = sim2.evaluate_at(0, Vector2i(3, 2), 0)
	_eq(str(rw.get("code", "")), "water_edge", "灯塔不贴岸 code=water_edge")
	sim2.terrain_rows = saved_rows
	# 恢复后灯塔在 (3,2) 应 exact
	var rw2: Dictionary = sim2.evaluate_at(0, Vector2i(3, 2), 0)
	_eq(str(rw2.get("status", "")), "exact", "恢复地形后灯塔 exact")

	# bridge_ends：第 3 屿拱桥放到 (3,3) 两端是水
	var sim3: RefCounted = PuzzleSim.new()
	sim3.load_level(2, true)
	sim3.take_events()
	var rbr: Dictionary = sim3.evaluate_at(6, Vector2i(3, 3), 0)
	_eq(str(rbr.get("code", "")), "bridge_ends", "拱桥两端不接岸 code=bridge_ends")
	var rbr2: Dictionary = sim3.evaluate_at(6, Vector2i(3, 4), 0)
	_eq(str(rbr2.get("status", "")), "exact", "拱桥在 (3,4) exact")
	_eq(str(sim3.evaluate_at(6, Vector2i(3, 4), 1).get("code", "")), "rotation", "拱桥在锚点朝向错 → 先提示 rotation")

	# 非锚点的正确朝向 = legal_free（不是 exact）
	var sim4: RefCounted = PuzzleSim.new()
	sim4.start_play()
	sim4.take_events()
	var rl: Dictionary = sim4.evaluate_at(0, Vector2i(2, 3), 0)
	_eq(str(rl.get("status", "")), "legal_free", "非锚点合法位 = legal_free")
	_eq(rl.get("anchor", true), false, "非锚点 anchor=false")
	_eq(rl.get("ok", false), true, "非锚点 ok=true")


# ── 7. 自由摆放 / 撤销 ────────────────────────────────────────────
func _test_place_free_and_undo() -> void:
	print("— 自由摆放 / 撤销 —")
	var sim: RefCounted = PuzzleSim.new()
	sim.start_play()
	sim.take_events()
	_aim_selected(sim)
	_eq(sim.place_preview(), true, "主屋归位")
	_eq(sim.score, 100, "归位 +100")
	_eq(sim.matched_count, 1, "matched=1")
	_eq(sim.occupied.size(), 4, "主屋占 4 格")
	_eq(sim.selected_slot, 1, "自动选中侧屋")
	# 自由摆放：侧屋 1×2 放到 (4,4) rot0（陆地、挨着主屋 (4,3)、非锚点且在吸附晕圈外）
	sim.set_hover(Vector2i(4, 4))
	sim.cursor_rot = 0
	var pv: Dictionary = sim.preview()
	_eq(str(pv.get("status", "")), "legal_free", "侧屋自由位预览 legal_free")
	_eq(sim.place_preview(), true, "自由摆放成功")
	_eq(sim.score, 125, "自由摆放 +25 → 125")
	_eq(sim.matched_count, 1, "自由摆放不计 matched")
	_eq(sim.free_placements, 1, "free_placements=1")
	_eq(sim.turns, 2, "回合 = 2")
	_eq(sim.is_slot_placed(1), true, "自由摆放也算 placed")
	_eq(sim.is_slot_matched(1), false, "自由摆放 matched=false")
	_check(sim.occupied.has(Vector2i(4, 4)) and sim.occupied.has(Vector2i(4, 5)), "自由摆放占格写入 occupied")
	var evs: Array = sim.take_events()
	var has_free_ev: bool = false
	for e in evs:
		if str(e.get("type", "")) == "place_free":
			has_free_ev = true
			_eq(int(e.get("gain", 0)), 25, "place_free 事件 gain=25")
	_check(has_free_ev, "发出 place_free 事件")
	_eq(sim.complete, false, "自由摆放不触发完工")

	# 撤销
	_eq(sim.undo(), true, "undo 成功")
	_eq(sim.placed.size(), 1, "撤销后 placed=1")
	_eq(sim.score, 100, "撤销退回 25")
	_eq(sim.matched_count, 1, "matched 不变")
	_eq(sim.free_placements, 0, "free_placements 回 0")
	_eq(sim.undos, 1, "undos=1")
	_eq(sim.is_slot_placed(1), false, "侧屋回到未放")
	_check(not sim.occupied.has(Vector2i(4, 4)), "撤销清掉 occupied")
	_eq(sim.selected_slot, 1, "撤销后选中被撤的块")
	_eq(sim.cursor_rot, 0, "撤销后恢复该块放置朝向")
	_eq(sim.hover_cell, sim.slot_target_origin(1), "撤销后光标回目标原点")
	var evs2: Array = sim.take_events()
	var has_undo_ev: bool = false
	for e in evs2:
		if str(e.get("type", "")) == "undo":
			has_undo_ev = true
	_check(has_undo_ev, "发出 undo 事件")

	# 再把它正确归位
	var aim: Array = _aim_selected(sim)
	_eq(aim[0], true, "撤销后可重新瞄准 exact")
	_eq(sim.place_preview(), true, "侧屋重新归位")
	_eq(sim.matched_count, 2, "matched=2")
	_eq(sim.score, 200, "score=200")
	_eq(sim.undos, 1, "undos 保留 1")
	# 继续解完：因 undos=1，不是 perfect，bonus=200
	var r: Dictionary = _solve_level(sim)
	_eq(r["complete"], true, "带一次撤销也能完工")
	_eq(sim.mode, "complete", "mode=complete")
	_eq(sim.perfect, false, "有撤销 → 非完美")
	_eq(sim.completion_bonus, 200, "非完美完工奖励 200")
	_eq(sim.score, 8 * 100 + 200, "总分 1000（800+200）")

	# undo 空列表
	var sim5: RefCounted = PuzzleSim.new()
	sim5.start_play()
	_eq(sim5.undo(), false, "空 placed 撤销返回 false")
	# 完成态 undo 返回 false
	_eq(sim.undo(), false, "完工态撤销返回 false")


# ── 8. 完美通关第 1 屿 ────────────────────────────────────────────
func _test_perfect_solve_level0() -> void:
	print("— 第 1 屿完美通关 —")
	var sim: RefCounted = PuzzleSim.new()
	sim.start_play()
	sim.take_events()
	sim.advance_time(1.0)
	var r: Dictionary = _solve_level(sim)
	_eq(r["exact_all"], true, "8 块全部 exact")
	_eq(r["complete"], true, "通关")
	_eq(r["order"], [0, 1, 2, 3, 4, 5, 6, 7], "默认顺序可解")
	_eq(sim.matched_count, 8, "matched=8")
	_eq(sim.placed.size(), 8, "placed=8")
	_eq(sim.free_placements, 0, "无自由摆放")
	_eq(sim.undos, 0, "无撤销")
	_eq(sim.turns, 8, "8 回合")
	_eq(sim.perfect, true, "perfect=true")
	_eq(sim.completion_bonus, 300, "完美奖励 300（200+100）")
	_eq(sim.score, 1100, "总分 1100")
	_eq(sim.progress(), 1.0, "progress=1")
	_eq(sim.completion_pct(), 100, "完成度 100%")
	_eq(str(sim.mode), "complete", "mode=complete")
	_eq(sim.complete, true, "complete=true")
	_eq(sim.selected_slot, -1, "完工后不选中")
	_eq(sim.solved[0], true, "solved[0]=true")
	_eq(sim.unlocked_level, 1, "解锁第 2 屿")
	_eq(sim.is_level_unlocked(1), true, "第 2 屿解锁")
	_eq(sim.is_level_unlocked(2), false, "第 3 屿仍锁")
	_check(sim.occupied.size() == 4 + 2 + 2 + 1 + 1 + 1 + 1 + 1, "occupied 总格数 = 各积木面积和 (13)")
	_eq(sim.preview().is_empty(), true, "完工态 preview 为空")
	_eq(sim.rotate_selected(1), false, "完工态不能旋转")
	var evs: Array = sim.take_events()
	var comp_ev: Dictionary = {}
	var exact_evs: int = 0
	for e in evs:
		if str(e.get("type", "")) == "place_exact":
			exact_evs += 1
		elif str(e.get("type", "")) == "complete":
			comp_ev = e
	_eq(exact_evs, 8, "8 个 place_exact 事件")
	_eq(str(comp_ev.get("type", "")), "complete", "complete 事件")
	_eq(int(comp_ev.get("level", -1)), 0, "complete 事件 level=0")
	_eq(int(comp_ev.get("score", 0)), 1100, "complete 事件 score=1100")
	_eq(int(comp_ev.get("turns", 0)), 8, "complete 事件 turns=8")
	_eq(comp_ev.get("perfect", false), true, "complete 事件 perfect=true")
	_eq(int(comp_ev.get("bonus", 0)), 300, "complete 事件 bonus=300")
	_check(float(comp_ev.get("time", 0.0)) >= 1.0, "complete 事件带用时")


# ── 9. 带撤销的非完美通关（替代 perfect 路径） ────────────────────
func _test_less_perfect_run() -> void:
	print("— 非完美通关（第 1 屿）—")
	var sim: RefCounted = PuzzleSim.new()
	sim.start_play()
	sim.take_events()
	# 故意先放错一块再撤销，随后正常解
	sim.select_slot(0)
	sim.set_hover(Vector2i(1, 3))
	sim.cursor_rot = 0
	_eq(sim.place_preview(), true, "先自由摆放主屋")
	_eq(sim.matched_count, 0, "自由摆放主屋不计 matched")
	_eq(sim.selected_slot, 1, "自动到下一块")
	_eq(sim.undo(), true, "撤销主屋")
	_eq(sim.selected_slot, 0, "回到 0 号槽")
	_eq(sim.occupied.size(), 0, "撤销后无占格")
	var r: Dictionary = _solve_level(sim)
	_eq(r["complete"], true, "仍可通关")
	_eq(sim.perfect, false, "有撤销记录 → 非完美")
	_eq(sim.score, 8 * 100 + 200, "总分 1000")
	_eq(sim.turns, 8, "撤销不增加回合")
	_eq(sim.free_placements, 0, "free=0")
	_eq(sim.undos, 1, "undos=1")


# ── 10. 三屿连续通关（解锁链） ─────────────────────────────────────
func _test_all_levels_progression() -> void:
	print("— 三屿连续通关 —")
	var sim: RefCounted = PuzzleSim.new()
	sim.start_play()
	sim.take_events()
	var scores: Array = [1100, 1200, 1500]
	var turns_needed: Array = [8, 9, 12]
	for li in 3:
		_eq(sim.level_index, li, "当前关卡 = %d" % li)
		_eq(sim.slots.size(), turns_needed[li], "关卡 %d 槽位 %d" % [li, turns_needed[li]])
		var r: Dictionary = _solve_level(sim)
		_eq(r["exact_all"], true, "关卡 %d 顺序可解" % li)
		_eq(r["complete"], true, "关卡 %d 通关" % li)
		_eq(sim.perfect, true, "关卡 %d 完美" % li)
		_eq(sim.score, int(scores[li]), "关卡 %d 分数 %d" % [li, int(scores[li])])
		_eq(sim.turns, int(turns_needed[li]), "关卡 %d 回合" % li)
		_eq(sim.solved[li], true, "关卡 %d solved" % li)
		_eq(sim.completion_pct(), 100, "关卡 %d 完成度 100" % li)
		if li < 2:
			_eq(sim.next_level(), true, "关卡 %d → next_level 成功" % li)
			_eq(sim.mode, "play", "下一关 mode=play")
			_eq(sim.level_time, 0.0, "下一关计时清零")
			_eq(sim.placed.size(), 0, "下一关 placed 清空")
			_eq(sim.selected_slot, 0, "下一关选中 0 号槽")
			_eq(sim.matched_count, 0, "下一关 matched=0")
			_eq(sim.free_placements, 0, "下一关 free=0")
			_eq(sim.undos, 0, "下一关 undos=0")
			_eq(sim.score, 0, "下一关 score=0")
			_eq(sim.hover_cell, sim.slot_target_origin(0), "下一关光标到 0 号锚点")
		else:
			_eq(sim.next_level(), false, "最后一屿 next_level=false")
	_eq(sim.unlocked_level, 2, "全部解锁后 unlocked_level=2")
	_eq(sim.solved, [true, true, true], "三屿全 solved")
	# 第 2 屿地形：水格数量 > 0
	sim.load_level(1, true)
	var water_n: int = 0
	for z in 8:
		for x in 8:
			if sim.cell_terrain(x, z) == "water":
				water_n += 1
	_check(water_n > 0, "第 2 屿有水面")
	_eq(sim.cell_terrain(-1, 0), "void", "越界地形 = void")
	_eq(sim.cell_terrain(0, 9), "void", "越界地形 = void")
	# 第 3 屿：拱桥 2×1 在水面，两端接岸
	sim.load_level(2, true)
	_eq(sim.slot_piece(6), "bridge", "第 3 屿 6 号槽是拱桥")
	_eq(sim.cell_terrain(3, 4), "water", "(3,4) 是水")
	_eq(sim.cell_terrain(2, 4), "land", "(2,4) 是岸")
	_eq(sim.cell_terrain(5, 4), "land", "(5,4) 是岸")


# ── 11. 锁定门禁 / 重置 / 事件 ────────────────────────────────────
func _test_locked_gating_and_reset() -> void:
	print("— 锁定门禁 / 重置 —")
	var sim: RefCounted = PuzzleSim.new()
	_eq(sim.load_level(1), false, "未解锁不能 load_level(1)")
	_eq(sim.load_level(2), false, "未解锁不能 load_level(2)")
	_eq(sim.load_level(99), false, "越界 load_level false")
	_eq(sim.load_level(-1), false, "负索引 load_level false")
	_eq(sim.load_level(1, true), true, "force=true 可强制载入")
	_eq(sim.level_index, 1, "强制载入后 level_index=1")
	_eq(sim.slots.size(), 9, "第 2 屿 9 槽")
	# 重置：放两块后 reset
	var sim2: RefCounted = PuzzleSim.new()
	sim2.start_play()
	sim2.take_events()
	sim2.advance_time(2.0)
	sim2.select_slot(0)
	_aim_selected(sim2)
	sim2.place_preview()
	sim2.select_slot(1)
	_aim_selected(sim2)
	sim2.place_preview()
	_eq(sim2.matched_count, 2, "放 2 块")
	_eq(sim2.score, 200, "score=200")
	sim2.take_events()
	_eq(sim2.reset_level(), true, "reset_level 成功")
	_eq(sim2.mode, "play", "重置后仍 play")
	_eq(sim2.placed.size(), 0, "重置后 placed 空")
	_eq(sim2.occupied.size(), 0, "重置后 occupied 空")
	_eq(sim2.score, 0, "重置后 score=0")
	_eq(sim2.turns, 0, "重置后 turns=0")
	_eq(sim2.matched_count, 0, "重置后 matched=0")
	_eq(sim2.free_placements, 0, "重置后 free=0")
	_eq(sim2.undos, 0, "重置后 undos=0")
	_eq(sim2.level_time, 0.0, "重置后计时=0")
	_eq(sim2.selected_slot, 0, "重置后选 0 号槽")
	_eq(sim2.cursor_rot, 3, "重置后朝向回到 target-1")
	var evs: Array = sim2.take_events()
	var has_reset: bool = false
	for e in evs:
		if str(e.get("type", "")) == "reset":
			has_reset = true
	_check(has_reset, "reset 发出 reset 事件")
	_eq(sim2.reset_level(), true, "空局也能重置")
	_eq(sim2.mode, "play", "重置后 mode=play")

	# enter_title 清理
	var sim3: RefCounted = PuzzleSim.new()
	sim3.start_play()
	sim3.enter_title()
	_eq(str(sim3.mode), "title", "enter_title → title")
	_eq(sim3.level_index, 0, "enter_title 回到第 1 屿")
	_eq(sim3.placed.size(), 0, "enter_title 清空 placed")
	_eq(sim3.selected_slot, 0, "enter_title 选 0 号槽")
	_eq(sim3.cursor_rot, 3, "enter_title 朝向 target-1")

	# taken events helper
	var sim4: RefCounted = PuzzleSim.new()
	_eq(sim4.take_events().size(), 0, "新 sim 无事件")
	sim4.start_play()
	_check(sim4.take_events().size() >= 1, "start_play 有事件")
	_eq(sim4.take_events().size(), 0, "取走后为空")
