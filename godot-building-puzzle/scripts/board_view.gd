extends Node3D
# 《屿光拼筑》3D 棋盘视图：程序化棋盘 / 蓝图锚点标记 / 已放积木 / ghost 预览 / 3D 光标 / 软影 / 彩纸粒子。
# 光照：全 unshaded（顶点色烘焙明暗 = GT-R17 fallback），无灯光/阴影节点；贴地软影用代码生成的径向纹理。
# 坐标：格 (x, z)∈[0,7]；格中心世界坐标 = (x - 3.5, 0, z - 3.5)；积木局部原点 = 锚点格中心，+Z 为正面。

const PieceFactory = preload("res://scripts/piece_factory.gd")
const MB = preload("res://scripts/mesh_builder.gd")

const BOARD := 8
const HALF := 3.5
const TILE_TOP := 0.365
const FX_PER_LAYER := 24
const FX_COLORS := [Color("f2c35c"), Color("e07f5d"), Color("5fb0a6"), Color("fbf3e1")]

var _vc_mat: StandardMaterial3D
var _sel_mat: StandardMaterial3D
var _ghost_mat: StandardMaterial3D
var _cursor_mat: StandardMaterial3D
var _shadow_mat: StandardMaterial3D
var _fx_mats: Array[StandardMaterial3D] = []
var _mesh_cache: Dictionary = {}
var _seed_cache: Dictionary = {}
var _shadow_quad: QuadMesh

var _board_mi: MeshInstance3D
var _markers_mi: MeshInstance3D
var _sel_mi: MeshInstance3D
var _pieces_root: Node3D
var _seed_root: Node3D
var _ghost_mi: MeshInstance3D
var _cursor_frame: MeshInstance3D
var _cursor_arrow: MeshInstance3D
var _fx_root: Node3D
var _fx_mmi: Array[MultiMeshInstance3D] = []
var _fx_parts: Array = []
var _fx_alive: bool = false

var _piece_recs: Array[Dictionary] = []
var _board_key: String = ""
var _rng := RandomNumberGenerator.new()
var _burst_count: int = 0
var _celebrate_t0: float = -1.0
var _sel_visible: bool = false


static func cell_center(x: int, z: int) -> Vector3:
	return Vector3(float(x) - HALF, 0.0, float(z) - HALF)


static func origin_world(origin: Vector2i) -> Vector3:
	return Vector3(float(origin.x) - HALF, 0.0, float(origin.y) - HALF)


static func world_to_cell(w: Vector3) -> Vector2i:
	return Vector2i(
		clampi(int(round(w.x + HALF)), 0, BOARD - 1),
		clampi(int(round(w.z + HALF)), 0, BOARD - 1)
	)


func build(sim_ref: RefCounted) -> void:
	_vc_mat = _make_unshaded(true, true)
	_ghost_mat = _make_unshaded(true, true)
	_ghost_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_ghost_mat.albedo_color = Color(1, 1, 1, 0.6)
	_cursor_mat = _make_unshaded(true, true)
	_cursor_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_cursor_mat.albedo_color = Color(0.93, 0.88, 0.76, 0.9)
	_sel_mat = _make_unshaded(true, false)
	_sel_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_sel_mat.albedo_color = Color(0.98, 0.80, 0.36, 0.9)
	_shadow_quad = QuadMesh.new()
	_shadow_quad.size = Vector2(1, 1)
	_shadow_mat = _make_shadow_mat()

	_board_mi = _new_mi("Board", _vc_mat)
	_markers_mi = _new_mi("Markers", _vc_mat)
	_sel_mi = _new_mi("SelFrame", _sel_mat)
	_pieces_root = Node3D.new()
	_pieces_root.name = "Pieces"
	add_child(_pieces_root)
	_seed_root = Node3D.new()
	_seed_root.name = "Seeds"
	add_child(_seed_root)
	_ghost_mi = _new_mi("Ghost", _ghost_mat)
	_ghost_mi.visible = false
	_build_cursor()
	_build_fx()
	_add_board_shadow()
	load_level(sim_ref)


func _make_unshaded(use_vc: bool, cull_off: bool) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	if use_vc:
		m.vertex_color_use_as_albedo = true
	if cull_off:
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m


func _make_shadow_mat() -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = Color(0.10, 0.16, 0.12, 0.24)
	m.albedo_texture = _make_radial_tex()
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m


func _make_radial_tex() -> ImageTexture:
	var size: int = 64
	var img: Image = Image.create(size, size, false, Image.FORMAT_RGBA8)
	for y in size:
		for x in size:
			var dx: float = (float(x) + 0.5) / float(size) * 2.0 - 1.0
			var dy: float = (float(y) + 0.5) / float(size) * 2.0 - 1.0
			var r: float = sqrt(dx * dx + dy * dy)
			var a: float = clampf(1.0 - r, 0.0, 1.0)
			a = a * a * (3.0 - 2.0 * a)
			img.set_pixel(x, y, Color(1, 1, 1, a))
	return ImageTexture.create_from_image(img)


func _new_mi(nm: String, mat: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = nm
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	return mi


func _add_board_shadow() -> void:
	var sh := MeshInstance3D.new()
	sh.name = "BoardShadow"
	sh.mesh = _shadow_quad
	sh.material_override = _shadow_mat
	sh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sh.rotation.x = -PI * 0.5
	sh.position = Vector3(0.55, -0.075, 0.65)
	sh.scale = Vector3(15.0, 15.0, 1.0)
	add_child(sh)


func _piece_mesh(piece: String) -> ArrayMesh:
	if not _mesh_cache.has(piece):
		_mesh_cache[piece] = PieceFactory.build_piece_mesh(piece)
	return _mesh_cache[piece]


func _seed_mesh(kind: String) -> ArrayMesh:
	if not _seed_cache.has(kind):
		_seed_cache[kind] = PieceFactory.build_seed_mesh(kind)
	return _seed_cache[kind]


# ── 关卡 / 棋盘 ────────────────────────────────────────────────────
func load_level(sim: RefCounted) -> void:
	for rec in _piece_recs:
		_free_rec(rec)
	_piece_recs.clear()
	_celebrate_t0 = -1.0
	for c in _seed_root.get_children():
		c.queue_free()
	_build_board(sim)
	_build_seeds(sim)
	refresh_markers(sim)
	_ghost_mi.visible = false


func rebuild_from_sim(sim: RefCounted, t_now: float) -> void:
	load_level(sim)
	for i in sim.slots.size():
		if bool(sim.slots[i]["placed"]):
			spawn_piece(sim, i, t_now - 10.0)
	refresh_markers(sim)


func _build_board(sim: RefCounted) -> void:
	var lv: Dictionary = sim.level_data()
	var key: String = str(lv["id"])
	if key == _board_key:
		return
	_board_key = key
	var mb: RefCounted = MB.new()
	# 厚底座 + 主台（圆角）
	mb.add_rounded_slab(Vector3(0, 0.10, 0), 4.62, 4.62, 0.42, 0.16, Color("e6d8bd"), Color("648560"), 6, 1.0)
	mb.add_rounded_slab(Vector3(0, 0.285, 0), 4.50, 4.50, 0.36, 0.34, Color("f0e5cf"), Color("7e9d73"), 6, 1.0)
	var land_cols: Array = [Color("b6cf90"), Color("b1cb8b"), Color("bad395"), Color("aec987"), Color("b4ce8e")]
	var water_cols: Array = [Color("8fd3c6"), Color("88cdc0"), Color("97d8cb"), Color("84c8bb"), Color("8fd3c6")]
	var rows: Array = sim.terrain_rows
	var lv_idx: int = int(sim.level_index)
	for z in BOARD:
		var row: String = str(rows[z])
		for x in BOARD:
			var is_water: bool = x < row.length() and row[x] == "W"
			var cols: Array = water_cols if is_water else land_cols
			var h: int = posmod(x * 37 + z * 91 + lv_idx * 13, 5)
			var base_col: Color = cols[h]
			var cx: float = float(x) - HALF
			var cz: float = float(z) - HALF
			mb.add_box(Vector3(cx, 0.305, cz), Vector3(0.92, 0.09, 0.92), base_col, 0.0, 0.0, 0.0, 1.0)
			mb.add_box(Vector3(cx, 0.352, cz), Vector3(0.84, 0.018, 0.84), base_col.lightened(0.09), 0.0, 0.0, 0.0, 1.0)
			if is_water and (x + z) % 3 == 0:
				# 水面小波纹：两条浅色弧线板
				mb.add_box(Vector3(cx - 0.12, 0.362, cz + 0.10), Vector3(0.34, 0.008, 0.045), Color("d3f1ea"), 0.0, 0.5, 0.0, 1.0)
				mb.add_box(Vector3(cx + 0.16, 0.362, cz - 0.14), Vector3(0.26, 0.008, 0.04), Color("c7ebe3"), 0.0, -0.4, 0.0, 1.0)
	_board_mi.mesh = mb.commit()


func _build_seeds(sim: RefCounted) -> void:
	var lv: Dictionary = sim.level_data()
	var kind: String = str(lv.get("seed_kind", "flower_plinth"))
	var mesh: ArrayMesh = _seed_mesh(kind)
	for c in sim.seed_cells:
		var cell: Vector2i = c
		var node := Node3D.new()
		node.position = Vector3(float(cell.x) - HALF, TILE_TOP, float(cell.y) - HALF)
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.material_override = _vc_mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(mi)
		_seed_root.add_child(node)
		var sh := MeshInstance3D.new()
		sh.mesh = _shadow_quad
		sh.material_override = _shadow_mat
		sh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		sh.rotation.x = -PI * 0.5
		sh.position = Vector3(float(cell.x) - HALF + 0.14, TILE_TOP + 0.005, float(cell.y) - HALF + 0.18)
		sh.scale = Vector3(1.25, 1.25, 1.0)
		_seed_root.add_child(sh)


func refresh_markers(sim: RefCounted) -> void:
	var y: float = TILE_TOP + 0.008
	var mb: RefCounted = MB.new()
	for i in sim.slots.size():
		if bool(sim.slots[i]["placed"]):
			continue
		var is_sel: bool = i == sim.selected_slot
		var col: Color = Color("f7e2ae") if is_sel else Color("e9dcc0")
		var cells: Array[Vector2i] = sim.slot_target_cells(i)
		for c in cells:
			_flat_cell_frame(mb, float(c.x) - HALF, float(c.y) - HALF, y, 0.085, 0.05, col)
		var o: Vector2i = sim.slot_target_origin(i)
		var f: Vector2i = sim.front_vec(sim.slot_target_rot(i))
		_flat_chevron(mb, float(o.x) - HALF + float(f.x) * 0.34, float(o.y) - HALF + float(f.y) * 0.34,
			Vector2(float(f.x), float(f.y)), y + 0.002, col)
	_markers_mi.mesh = mb.commit()
	# 选中槽位：金色外框（材质做呼吸）
	var sb: RefCounted = MB.new()
	_sel_visible = false
	if sim.selected_slot >= 0 and sim.selected_slot < sim.slots.size() and not bool(sim.slots[sim.selected_slot]["placed"]):
		var cells2: Array[Vector2i] = sim.slot_target_cells(sim.selected_slot)
		var minx: int = 99
		var maxx: int = -99
		var minz: int = 99
		var maxz: int = -99
		for c in cells2:
			minx = mini(minx, c.x)
			maxx = maxi(maxx, c.x)
			minz = mini(minz, c.y)
			maxz = maxi(maxz, c.y)
		var pad: float = 0.43
		_flat_world_frame(sb, float(minx) - HALF - pad, float(minz) - HALF - pad, float(maxx) - HALF + pad, float(maxz) - HALF + pad, 0.07, y + 0.004, Color(1, 1, 1, 1))
		for sxs in [minx - 1, maxx + 1]:
			for szs in [minz - 1, maxz + 1]:
				_hquad(sb, float(sxs) - HALF - 0.09, float(szs) - HALF - 0.09, float(sxs) - HALF + 0.09, float(szs) - HALF + 0.09, y + 0.004, Color(1, 1, 1, 1))
		_sel_visible = true
	_sel_mi.mesh = sb.commit()
	_sel_mi.visible = _sel_visible


func _hquad(mb: RefCounted, x0: float, z0: float, x1: float, z1: float, y: float, col: Color) -> void:
	mb.add_flat_quad(Vector3(x0, y, z0), Vector3(x1, y, z0), Vector3(x1, y, z1), Vector3(x0, y, z1), col)


func _flat_cell_frame(mb: RefCounted, cx: float, cz: float, y: float, inset: float, th: float, col: Color) -> void:
	var a: float = cx - 0.5 + inset
	var b: float = cx + 0.5 - inset
	var c: float = cz - 0.5 + inset
	var d: float = cz + 0.5 - inset
	_hquad(mb, a, c, b, c + th, y, col)
	_hquad(mb, a, d - th, b, d, y, col)
	_hquad(mb, a, c + th, a + th, d - th, y, col)
	_hquad(mb, b - th, c + th, b, d - th, y, col)


func _flat_world_frame(mb: RefCounted, x0: float, z0: float, x1: float, z1: float, th: float, y: float, col: Color) -> void:
	_hquad(mb, x0, z0, x1, z0 + th, y, col)
	_hquad(mb, x0, z1 - th, x1, z1, y, col)
	_hquad(mb, x0, z0 + th, x0 + th, z1 - th, y, col)
	_hquad(mb, x1 - th, z0 + th, x1, z1 - th, y, col)


func _flat_chevron(mb: RefCounted, wx: float, wz: float, dir: Vector2, y: float, col: Color) -> void:
	var p := Vector2(-dir.y, dir.x)
	var tip: Vector2 = Vector2(wx, wz) + dir * 0.15
	var bl: Vector2 = Vector2(wx, wz) - dir * 0.11 + p * 0.12
	var br: Vector2 = Vector2(wx, wz) - dir * 0.11 - p * 0.12
	mb.add_flat_tri(Vector3(tip.x, y, tip.y), Vector3(bl.x, y, bl.y), Vector3(br.x, y, br.y), col)


# ── 光标 ───────────────────────────────────────────────────────────
func _build_cursor() -> void:
	var mb: RefCounted = MB.new()
	# 单位格框（1×1，内缩 0.06，线宽 0.06）+ 四角块
	var col := Color(1, 1, 1, 1)
	var a: float = -0.44
	var b: float = 0.44
	var th: float = 0.06
	_hquad(mb, a, a, b, a + th, 0.0, col)
	_hquad(mb, a, b - th, b, b, 0.0, col)
	_hquad(mb, a, a + th, a + th, b - th, 0.0, col)
	_hquad(mb, b - th, a + th, b, b - th, 0.0, col)
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			_hquad(mb, sx * 0.47 - 0.065, sz * 0.47 - 0.065, sx * 0.47 + 0.065, sz * 0.47 + 0.065, 0.002, col)
	_cursor_frame = MeshInstance3D.new()
	_cursor_frame.name = "CursorFrame"
	_cursor_frame.mesh = mb.commit()
	_cursor_frame.material_override = _cursor_mat
	_cursor_frame.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_cursor_frame)

	var ab: RefCounted = MB.new()
	ab.add_flat_tri(Vector3(0, 0, 0.20), Vector3(-0.13, 0, -0.05), Vector3(0.13, 0, -0.05), Color(1, 1, 1, 1))
	_cursor_arrow = MeshInstance3D.new()
	_cursor_arrow.name = "CursorArrow"
	_cursor_arrow.mesh = ab.commit()
	_cursor_arrow.material_override = _cursor_mat
	_cursor_arrow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_cursor_arrow)


# ── 积木节点 ───────────────────────────────────────────────────────
func spawn_piece(sim: RefCounted, slot_idx: int, t_now: float) -> void:
	var sl: Dictionary = sim.slots[slot_idx]
	var piece: String = str(sl["piece"])
	var origin: Vector2i = sl["placed_origin"]
	var rot: int = int(sl["placed_rot"])
	var def: Dictionary = sim.piece_def(piece)
	var w: int = int(def["w"])
	var h: int = int(def["h"])
	var node := Node3D.new()
	node.name = "Piece_%s" % piece
	node.position = Vector3(float(origin.x) - HALF, TILE_TOP, float(origin.y) - HALF)
	node.rotation.y = -float(rot) * PI * 0.5
	var mi := MeshInstance3D.new()
	mi.mesh = _piece_mesh(piece)
	mi.material_override = _vc_mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.add_child(mi)
	_pieces_root.add_child(node)
	# 足迹 AABB → 软影
	var cells: Array[Vector2i] = sim.footprint_cells(w, h, origin, rot)
	var minx: int = 99
	var maxx: int = -99
	var minz: int = 99
	var maxz: int = -99
	for c in cells:
		minx = mini(minx, c.x)
		maxx = maxi(maxx, c.x)
		minz = mini(minz, c.y)
		maxz = maxi(maxz, c.y)
	var sx: float = float(maxx - minx + 1) + 0.85
	var sz: float = float(maxz - minz + 1) + 0.85
	var cen: Vector3 = Vector3((float(minx) + float(maxx)) * 0.5 - HALF, TILE_TOP + 0.005, (float(minz) + float(maxz)) * 0.5 - HALF)
	var sh := MeshInstance3D.new()
	sh.mesh = _shadow_quad
	sh.material_override = _shadow_mat
	sh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sh.rotation.x = -PI * 0.5
	sh.position = cen + Vector3(0.18, 0.0, 0.24)
	sh.scale = Vector3(sx, sz, 1.0)
	_pieces_root.add_child(sh)
	_piece_recs.append({
		"node": node, "shadow": sh, "piece": piece, "slot": slot_idx,
		"origin": origin, "rot": rot, "t0": t_now, "exact": bool(sl["exact"]),
	})


func remove_last_piece() -> void:
	if _piece_recs.is_empty():
		return
	var rec: Dictionary = _piece_recs.pop_back()
	_free_rec(rec)


func _free_rec(rec: Dictionary) -> void:
	var n: Node = rec["node"]
	if is_instance_valid(n):
		n.queue_free()
	var s: Node = rec["shadow"]
	if is_instance_valid(s):
		s.queue_free()


func piece_count() -> int:
	return _piece_recs.size()


func celebrate(t_now: float) -> void:
	_celebrate_t0 = t_now
	fx_confetti()


# ── 粒子（确定性 MultiMesh 彩纸） ──────────────────────────────────
func _build_fx() -> void:
	_fx_root = Node3D.new()
	_fx_root.name = "Fx"
	add_child(_fx_root)
	var box := BoxMesh.new()
	box.size = Vector3(0.13, 0.016, 0.08)
	for li in FX_COLORS.size():
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.albedo_color = FX_COLORS[li]
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		_fx_mats.append(mat)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = box
		mm.instance_count = FX_PER_LAYER
		for i in FX_PER_LAYER:
			mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ZERO), Vector3(0, -50, 0)))
		var mmi := MultiMeshInstance3D.new()
		mmi.name = "Fx%d" % li
		mmi.multimesh = mm
		mmi.material_override = mat
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mmi.visible = false
		_fx_root.add_child(mmi)
		_fx_mmi.append(mmi)
		_fx_parts.append([])


func _spawn_particle(layer: int, pos: Vector3, vel: Vector3, life: float) -> void:
	var arr: Array = _fx_parts[layer]
	var p: Dictionary = {
		"pos": pos, "vel": vel,
		"rot": Vector3(_rng.randf() * TAU, _rng.randf() * TAU, _rng.randf() * TAU),
		"spin": Vector3(_rng.randf_range(-7.0, 7.0), _rng.randf_range(-7.0, 7.0), _rng.randf_range(-7.0, 7.0)),
		"life": life, "max": life,
	}
	if arr.size() >= FX_PER_LAYER:
		arr[_rng.randi_range(0, FX_PER_LAYER - 1)] = p
	else:
		arr.append(p)


func fx_confetti() -> void:
	_burst_count += 1
	_rng.seed = _burst_count * 7919 + 17
	var centers: Array = [
		Vector3(0.0, 2.3, 0.0), Vector3(-2.4, 1.9, -2.2), Vector3(2.4, 1.9, -2.2),
		Vector3(-2.4, 1.9, 2.2), Vector3(2.4, 1.9, 2.2), Vector3(0.0, 2.8, 0.0),
	]
	for ci in centers.size():
		var c: Vector3 = centers[ci]
		var n: int = 8 if ci < 5 else 10
		for i in n:
			var ang: float = _rng.randf() * TAU
			var spd: float = _rng.randf_range(0.4, 1.5)
			var vel := Vector3(cos(ang) * spd, _rng.randf_range(2.6, 4.4), sin(ang) * spd)
			_spawn_particle(_rng.randi_range(0, FX_COLORS.size() - 1), c + Vector3(_rng.randf_range(-0.2, 0.2), 0, _rng.randf_range(-0.2, 0.2)), vel, _rng.randf_range(1.5, 2.5))


func fx_puff(pos: Vector3, n: int = 7) -> void:
	_burst_count += 1
	_rng.seed = _burst_count * 7919 + 17
	for i in n:
		var ang: float = TAU * float(i) / float(n) + _rng.randf_range(-0.3, 0.3)
		var vel := Vector3(cos(ang) * _rng.randf_range(0.5, 1.1), _rng.randf_range(0.7, 1.3), sin(ang) * _rng.randf_range(0.5, 1.1))
		var layer: int = 3 if i % 2 == 0 else 0
		_spawn_particle(layer, pos + Vector3(cos(ang) * 0.3, 0.1, sin(ang) * 0.3), vel, _rng.randf_range(0.35, 0.6))


func _update_fx(delta: float) -> void:
	var any_alive: bool = false
	for li in _fx_parts.size():
		var arr: Array = _fx_parts[li]
		if arr.is_empty():
			_fx_mmi[li].visible = false
			continue
		for p in arr:
			var life: float = float(p["life"])
			if life > 0.0:
				life -= delta
				p["life"] = life
				if life > 0.0:
					var pos: Vector3 = p["pos"]
					var vel: Vector3 = p["vel"]
					vel.y -= 7.5 * delta
					vel.x *= (1.0 - 1.6 * delta)
					vel.z *= (1.0 - 1.6 * delta)
					pos += vel * delta
					p["pos"] = pos
					p["vel"] = vel
					var rot: Vector3 = p["rot"]
					var spin: Vector3 = p["spin"]
					rot += spin * delta
					p["rot"] = rot
		if not _layer_has_alive(arr):
			if _fx_mmi[li].visible:
				_fx_mmi[li].visible = false
				var mm0: MultiMesh = _fx_mmi[li].multimesh
				for i0 in FX_PER_LAYER:
					mm0.set_instance_transform(i0, Transform3D(Basis.from_scale(Vector3.ZERO), Vector3(0, -50, 0)))
			continue
		var mm: MultiMesh = _fx_mmi[li].multimesh
		var k: int = 0
		for p in arr:
			var life2: float = float(p["life"])
			if life2 > 0.0 and k < FX_PER_LAYER:
				var s: float = clampf(life2 / 0.35, 0.0, 1.0) * (0.8 + 0.4 * sin(float(p["rot"].x) * 1.7))
				s = maxf(s, 0.15)
				var b: Basis = Basis.from_euler(p["rot"] as Vector3).scaled(Vector3(s, s, s))
				mm.set_instance_transform(k, Transform3D(b, p["pos"] as Vector3))
				k += 1
		while k < FX_PER_LAYER:
			mm.set_instance_transform(k, Transform3D(Basis.from_scale(Vector3.ZERO), Vector3(0, -50, 0)))
			k += 1
		_fx_mmi[li].visible = true
		any_alive = true
	_fx_alive = any_alive


func _layer_has_alive(arr: Array) -> bool:
	for p in arr:
		if float(p["life"]) > 0.0:
			return true
	return false


# ── 每帧更新：光标 / ghost / 积木动画 ──────────────────────────────
func update(delta: float, sim: RefCounted, preview: Dictionary, t_now: float) -> void:
	_update_cursor_and_ghost(sim, preview, t_now)
	_update_pieces(t_now)
	_update_fx(delta)
	if _sel_visible:
		var a: float = 0.68 + 0.24 * sin(t_now * 4.2)
		_sel_mat.albedo_color = Color(0.98, 0.80, 0.36, a)


func _update_cursor_and_ghost(sim: RefCounted, preview: Dictionary, t_now: float) -> void:
	if sim.mode != "play" or preview.is_empty():
		_cursor_frame.visible = false
		_cursor_arrow.visible = false
		_ghost_mi.visible = false
		return
	var origin: Vector2i = preview["origin"]
	var rot: int = int(preview["rot"])
	var cells: Array[Vector2i] = preview["cells"]
	var status: String = str(preview["status"])
	var ok: bool = bool(preview["ok"])
	var minx: int = 99
	var maxx: int = -99
	var minz: int = 99
	var maxz: int = -99
	for c in cells:
		minx = mini(minx, c.x)
		maxx = maxi(maxx, c.x)
		minz = mini(minz, c.y)
		maxz = maxi(maxz, c.y)
	var sx: float = float(maxx - minx + 1)
	var sz: float = float(maxz - minz + 1)
	var cxw: float = (float(minx) + float(maxx)) * 0.5 - HALF
	var czw: float = (float(minz) + float(maxz)) * 0.5 - HALF
	var pulse: float = 1.0 + 0.025 * sin(t_now * 4.6)
	_cursor_frame.visible = true
	_cursor_frame.position = Vector3(cxw, TILE_TOP + 0.022, czw)
	_cursor_frame.scale = Vector3(sx * pulse, 1.0, sz * pulse)
	var front: Vector2i = preview["front"]
	_cursor_arrow.visible = true
	_cursor_arrow.position = Vector3(float(origin.x) - HALF + float(front.x) * 0.60, TILE_TOP + 0.026, float(origin.y) - HALF + float(front.y) * 0.60)
	_cursor_arrow.rotation.y = atan2(float(front.x), float(front.y))
	var cc: Color
	var gt: Color
	match status:
		"exact":
			cc = Color(1.0, 0.83, 0.42, 0.95)
			gt = Color(1.0, 0.97, 0.82, 0.74)
		"legal_free":
			cc = Color(0.56, 0.88, 0.74, 0.92)
			gt = Color(0.78, 1.0, 0.88, 0.58)
		"snap_wrong_rot":
			cc = Color(1.0, 0.66, 0.30, 0.95)
			gt = Color(1.0, 0.82, 0.46, 0.66)
		_:
			cc = Color(0.92, 0.38, 0.32, 0.95)
			gt = Color(1.0, 0.44, 0.38, 0.42)
	if not ok and status != "snap_wrong_rot":
		cc = Color(0.92, 0.38, 0.32, 0.95)
	_cursor_mat.albedo_color = cc
	var piece: String = sim.selected_piece()
	if piece != "":
		_ghost_mi.mesh = _piece_mesh(piece)
		_ghost_mat.albedo_color = gt
		_ghost_mi.visible = true
		_ghost_mi.position = Vector3(float(origin.x) - HALF, TILE_TOP + 0.07 + 0.025 * sin(t_now * 3.0), float(origin.y) - HALF)
		_ghost_mi.rotation.y = -float(rot) * PI * 0.5
	else:
		_ghost_mi.visible = false


func _update_pieces(t_now: float) -> void:
	for i in _piece_recs.size():
		var rec: Dictionary = _piece_recs[i]
		var node: Node3D = rec["node"]
		if not is_instance_valid(node):
			continue
		var age: float = t_now - float(rec["t0"])
		var k: float = clampf(age / 0.26, 0.0, 1.0)
		var e: float = 1.0 - pow(1.0 - k, 3.0)
		var s: float = 0.86 + 0.14 * e + 0.07 * sin(k * PI) * (1.0 - k)
		var sy: float = s + 0.06 * sin(k * PI) * (1.0 - k)
		var y: float = TILE_TOP + 0.22 * (1.0 - e)
		if _celebrate_t0 >= 0.0:
			var ct: float = _celebrate_t0 + 0.05 * float(i)
			var u: float = clampf((t_now - ct) / 0.5, 0.0, 1.0)
			if u > 0.0 and u < 1.0:
				var pulse: float = 1.0 + 0.10 * sin(u * PI) * (1.0 - u)
				s *= pulse
				sy *= pulse
				y += 0.06 * sin(u * PI)
		node.scale = Vector3(s, sy, s)
		node.position.y = y
