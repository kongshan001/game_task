extends RefCounted
# 顶点色低模网格构建器：唯一光照来源是烘焙进顶点的「左上暖光」明暗（unshaded 材质直接显示）。
# 所有几何均为程序化生成，无贴图/外部模型。cull_disabled 材质下绕序不影响可见性。

const LIGHT_DIR := Vector3(-0.45, 0.82, 0.36)

var st: SurfaceTool


func _init() -> void:
	st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)


func shade(c: Color, n: Vector3, boost: float = 1.0) -> Color:
	var d: float = clampf(n.normalized().dot(LIGHT_DIR.normalized()), -1.0, 1.0)
	var k: float = (0.78 + 0.27 * (d * 0.5 + 0.5)) * boost
	var warm: float = 0.035 * maxf(n.normalized().y, 0.0)
	return Color(
		clampf(c.r * k + warm * 0.45, 0.0, 1.0),
		clampf(c.g * k + warm * 0.30, 0.0, 1.0),
		clampf(c.b * k, 0.0, 1.0),
		c.a
	)


func _tri(a: Vector3, b: Vector3, c: Vector3, col: Color) -> void:
	st.set_color(col)
	st.add_vertex(a)
	st.add_vertex(b)
	st.add_vertex(c)


func _quad_colored(a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color) -> void:
	_tri(a, b, c, col)
	_tri(a, c, d, col)


func add_flat_tri(a: Vector3, b: Vector3, c: Vector3, col: Color) -> void:
	_tri(a, b, c, col)
	_tri(a, c, b, col)


func add_flat_quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color) -> void:
	_quad_colored(a, b, c, d, col)
	_quad_colored(d, c, b, a, col)


func add_tri(a: Vector3, b: Vector3, c: Vector3, color: Color, normal: Vector3 = Vector3.UP, boost: float = 1.0) -> void:
	var col: Color = shade(color, normal, boost)
	_tri(a, b, c, col)
	_tri(a, c, b, shade(color, -normal, boost))


func add_quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, color: Color, normal: Vector3 = Vector3.UP, boost: float = 1.0) -> void:
	var col: Color = shade(color, normal, boost)
	_quad_colored(a, b, c, d, col)
	_quad_colored(d, c, b, a, shade(color, -normal, boost * 0.94))


func add_box(center: Vector3, size: Vector3, color: Color, rot_x: float = 0.0, rot_y: float = 0.0, rot_z: float = 0.0, boost: float = 1.0) -> void:
	var basis := Basis.IDENTITY
	if rot_x != 0.0 or rot_y != 0.0 or rot_z != 0.0:
		basis = Basis.from_euler(Vector3(rot_x, rot_y, rot_z))
	add_box_basis(center, size, color, basis, boost)


func add_box_basis(center: Vector3, size: Vector3, color: Color, basis: Basis, boost: float = 1.0) -> void:
	var hx: float = size.x * 0.5
	var hy: float = size.y * 0.5
	var hz: float = size.z * 0.5
	var faces: Array = [
		[Vector3(0, 0, 1), [Vector3(-hx, -hy, hz), Vector3(hx, -hy, hz), Vector3(hx, hy, hz), Vector3(-hx, hy, hz)]],
		[Vector3(0, 0, -1), [Vector3(hx, -hy, -hz), Vector3(-hx, -hy, -hz), Vector3(-hx, hy, -hz), Vector3(hx, hy, -hz)]],
		[Vector3(1, 0, 0), [Vector3(hx, -hy, hz), Vector3(hx, -hy, -hz), Vector3(hx, hy, -hz), Vector3(hx, hy, hz)]],
		[Vector3(-1, 0, 0), [Vector3(-hx, -hy, -hz), Vector3(-hx, -hy, hz), Vector3(-hx, hy, hz), Vector3(-hx, hy, -hz)]],
		[Vector3(0, 1, 0), [Vector3(-hx, hy, hz), Vector3(hx, hy, hz), Vector3(hx, hy, -hz), Vector3(-hx, hy, -hz)]],
		[Vector3(0, -1, 0), [Vector3(-hx, -hy, -hz), Vector3(hx, -hy, -hz), Vector3(hx, -hy, hz), Vector3(-hx, -hy, hz)]],
	]
	for f in faces:
		var n: Vector3 = basis * (f[0] as Vector3)
		var pts: Array = f[1]
		var a: Vector3 = center + basis * (pts[0] as Vector3)
		var b: Vector3 = center + basis * (pts[1] as Vector3)
		var c: Vector3 = center + basis * (pts[2] as Vector3)
		var d: Vector3 = center + basis * (pts[3] as Vector3)
		_quad_colored(a, b, c, d, shade(color, n, boost))


func add_cylinder(center: Vector3, r_bottom: float, r_top: float, height: float, segs: int, color: Color, axis: String = "y", cap_top: bool = true, cap_bottom: bool = false, boost: float = 1.0) -> void:
	var basis := Basis.IDENTITY
	match axis:
		"x":
			basis = Basis(Vector3(0, 0, 1), -PI * 0.5)
		"z":
			basis = Basis(Vector3(1, 0, 0), PI * 0.5)
	var hy: float = height * 0.5
	var slope: float = (r_bottom - r_top) / maxf(height, 0.001)
	for i in segs:
		var a0: float = TAU * float(i) / float(segs)
		var a1: float = TAU * float(i + 1) / float(segs)
		var am: float = (a0 + a1) * 0.5
		var b0 := Vector3(cos(a0) * r_bottom, -hy, sin(a0) * r_bottom)
		var b1 := Vector3(cos(a1) * r_bottom, -hy, sin(a1) * r_bottom)
		var t0 := Vector3(cos(a0) * r_top, hy, sin(a0) * r_top)
		var t1 := Vector3(cos(a1) * r_top, hy, sin(a1) * r_top)
		var ln := Vector3(cos(am), slope, sin(am)).normalized()
		var wn: Vector3 = basis * ln
		var col: Color = shade(color, wn, boost)
		var wb0: Vector3 = center + basis * b0
		var wb1: Vector3 = center + basis * b1
		var wt0: Vector3 = center + basis * t0
		var wt1: Vector3 = center + basis * t1
		_quad_colored(wb0, wb1, wt1, wt0, col)
		_quad_colored(wt0, wt1, wb1, wb0, shade(color, -wn, boost * 0.9))
	if cap_top and r_top > 0.001:
		var cn: Vector3 = basis * Vector3.UP
		var cc: Color = shade(color, cn, boost * 1.04)
		for i in segs:
			var a0: float = TAU * float(i) / float(segs)
			var a1: float = TAU * float(i + 1) / float(segs)
			var p0: Vector3 = center + basis * Vector3(cos(a0) * r_top, hy, sin(a0) * r_top)
			var p1: Vector3 = center + basis * Vector3(cos(a1) * r_top, hy, sin(a1) * r_top)
			var pc: Vector3 = center + basis * Vector3(0, hy, 0)
			_tri(pc, p1, p0, cc)
			_tri(pc, p0, p1, shade(color, -cn, boost * 0.9))
	if cap_bottom and r_bottom > 0.001:
		var cnb: Vector3 = basis * Vector3.DOWN
		var ccb: Color = shade(color, cnb, boost * 0.9)
		for i in segs:
			var a0: float = TAU * float(i) / float(segs)
			var a1: float = TAU * float(i + 1) / float(segs)
			var p0: Vector3 = center + basis * Vector3(cos(a0) * r_bottom, -hy, sin(a0) * r_bottom)
			var p1: Vector3 = center + basis * Vector3(cos(a1) * r_bottom, -hy, sin(a1) * r_bottom)
			var pc: Vector3 = center + basis * Vector3(0, -hy, 0)
			_tri(pc, p1, p0, ccb)


func add_sphere(center: Vector3, radius: float, color: Color, segs: int = 12, rings: int = 6, squash: Vector3 = Vector3.ONE, boost: float = 1.0) -> void:
	var prev_ring: Array = []
	for r in rings + 1:
		var lat: float = -PI * 0.5 + PI * float(r) / float(rings)
		var ring: Array = []
		var cl: float = cos(lat)
		var sl: float = sin(lat)
		for s in segs + 1:
			var lon: float = TAU * float(s) / float(segs)
			var dir := Vector3(cos(lon) * cl, sl, sin(lon) * cl)
			ring.append({"p": center + Vector3(dir.x * squash.x, dir.y * squash.y, dir.z * squash.z) * radius, "n": Vector3(dir.x / maxf(squash.x, 0.01), dir.y / maxf(squash.y, 0.01), dir.z / maxf(squash.z, 0.01)).normalized()})
		if r > 0:
			for s in segs:
				var a: Dictionary = prev_ring[s]
				var b: Dictionary = prev_ring[s + 1]
				var c: Dictionary = ring[s + 1]
				var d: Dictionary = ring[s]
				var n: Vector3 = ((a["n"] as Vector3) + (b["n"] as Vector3) + (c["n"] as Vector3) + (d["n"] as Vector3)).normalized()
				var col: Color = shade(color, n, boost)
				_quad_colored(a["p"], b["p"], c["p"], d["p"], col)
				_quad_colored(d["p"], c["p"], b["p"], a["p"], shade(color, -n, boost * 0.9))
		prev_ring = ring


func add_rounded_slab(center_top: Vector3, half_w: float, half_d: float, radius: float, thickness: float, top_color: Color, side_color: Color, corner_segs: int = 5, boost: float = 1.0) -> void:
	var pts: Array[Vector2] = []
	var r: float = minf(radius, minf(half_w, half_d) - 0.001)
	var cx: float = half_w - r
	var cz: float = half_d - r
	# 4 个圆角，按俯视逆时针顺序
	var corners: Array = [
		[Vector2(cx, cz), 0.0],
		[Vector2(-cx, cz), PI * 0.5],
		[Vector2(-cx, -cz), PI],
		[Vector2(cx, -cz), PI * 1.5],
	]
	for c in corners:
		var ctr: Vector2 = c[0]
		var a0: float = c[1]
		for i in corner_segs + 1:
			var ang: float = a0 + (PI * 0.5) * float(i) / float(corner_segs)
			pts.append(Vector2(ctr.x + cos(ang) * r, ctr.y + sin(ang) * r))
	var y_top: float = center_top.y
	var y_bot: float = center_top.y - thickness
	var top_col: Color = shade(top_color, Vector3.UP, boost * 1.0)
	for i in pts.size():
		var p0: Vector2 = pts[i]
		var p1: Vector2 = pts[(i + 1) % pts.size()]
		var a := Vector3(center_top.x + p0.x, y_top, center_top.z + p0.y)
		var b := Vector3(center_top.x + p1.x, y_top, center_top.z + p1.y)
		var cbot := Vector3(center_top.x + p1.x, y_bot, center_top.z + p1.y)
		var dbot := Vector3(center_top.x + p0.x, y_bot, center_top.z + p0.y)
		var mid: Vector2 = (p0 + p1) * 0.5
		var n := Vector3(mid.x, 0.25, mid.y).normalized()
		var scol: Color = shade(side_color, n, boost)
		_quad_colored(a, b, cbot, dbot, scol)
		_quad_colored(dbot, cbot, b, a, scol)
		# 顶面扇形（中心点）
		var ctr_top := Vector3(center_top.x, y_top, center_top.z)
		_tri(ctr_top, b, a, top_col)
		_tri(ctr_top, a, b, top_col)
		# 底面
		var cb := shade(Color(side_color.r * 0.7, side_color.g * 0.7, side_color.b * 0.7), Vector3.DOWN, boost)
		var ctr_bot := Vector3(center_top.x, y_bot, center_top.z)
		_tri(ctr_bot, a, b, cb)
		_tri(ctr_bot, b, a, cb)


# 人字坡屋顶（局部 helper 坐标：u 沿屋脊、v 垂直屋脊、y 向上；再按 ridge_along_x 映射到世界）。
func add_gable_roof(center_base: Vector3, along_len: float, span_width: float, rise: float, ridge_along_x: bool, roof_col: Color, gable_col: Color, rows: int = 3, eave_overhang: float = 0.11, gable_overhang: float = 0.10, thickness: float = 0.10) -> void:
	var half_along: float = along_len * 0.5 + gable_overhang
	var half_span: float = span_width * 0.5 + eave_overhang
	var wall_half_along: float = along_len * 0.5
	var wall_half_span: float = span_width * 0.5
	# 映射 helper -> 世界
	var map_p := func(u: float, y: float, v: float) -> Vector3:
		if ridge_along_x:
			return center_base + Vector3(u, y, v)
		return center_base + Vector3(v, y, u)
	var map_n := func(nu: float, ny: float, nv: float) -> Vector3:
		if ridge_along_x:
			return Vector3(nu, ny, nv)
		return Vector3(nv, ny, nu)
	# 两坡顶面 + 底面（厚 t）
	for side in [1.0, -1.0]:
		var slope_n: Vector3 = (map_n.call(0.0, half_span, side * rise) as Vector3).normalized()
		var zr: float = 0.0
		var ze: float = side * half_span
		var top_ridge_a: Vector3 = map_p.call(-half_along, rise, zr)
		var top_ridge_b: Vector3 = map_p.call(half_along, rise, zr)
		var top_eave_b: Vector3 = map_p.call(half_along, 0.0, ze)
		var top_eave_a: Vector3 = map_p.call(-half_along, 0.0, ze)
		add_quad(top_ridge_a, top_ridge_b, top_eave_b, top_eave_a, roof_col, slope_n, 1.06)
		# 屋檐侧面厚度
		var bot_ridge_a: Vector3 = map_p.call(-half_along, rise - thickness, zr)
		var bot_ridge_b: Vector3 = map_p.call(half_along, rise - thickness, zr)
		var bot_eave_b: Vector3 = map_p.call(half_along, -thickness, ze)
		var bot_eave_a: Vector3 = map_p.call(-half_along, -thickness, ze)
		var eave_n: Vector3 = (map_n.call(0.0, -0.4, side) as Vector3).normalized()
		add_quad(top_eave_a, top_eave_b, bot_eave_b, bot_eave_a, roof_col.darkened(0.16), eave_n, 0.98)
		add_quad(bot_ridge_a, bot_ridge_b, bot_eave_b, bot_eave_a, roof_col.darkened(0.26), -slope_n, 0.92)
		# 屋瓦横带（略高于坡面，沿坡向等距）
		for r in rows:
			var f0: float = float(r + 1) / float(rows + 1)
			var f1: float = f0 + 0.38 / float(rows + 1)
			var y0: float = rise * (1.0 - f0)
			var y1: float = rise * (1.0 - f1)
			var v0: float = ze * f0
			var v1: float = ze * f1
			var nudge: Vector3 = slope_n * 0.018
			var p0: Vector3 = (map_p.call(-half_along + 0.05, y0, v0) as Vector3) + nudge
			var p1: Vector3 = (map_p.call(half_along - 0.05, y0, v0) as Vector3) + nudge
			var p2: Vector3 = (map_p.call(half_along - 0.05, y1, v1) as Vector3) + nudge
			var p3: Vector3 = (map_p.call(-half_along + 0.05, y1, v1) as Vector3) + nudge
			var tile_col: Color = roof_col.lightened(0.10) if r % 2 == 0 else roof_col.darkened(0.07)
			add_quad(p0, p1, p2, p3, tile_col, slope_n, 1.08)
	# 屋脊盖板
	var cap_c: Vector3 = map_p.call(0.0, rise + 0.015, 0.0)
	if ridge_along_x:
		add_box(cap_c + Vector3(0, 0.02, 0), Vector3(half_along * 2.0 + 0.06, 0.085, 0.17), roof_col.lightened(0.12), 0, 0, 0, 1.06)
	else:
		add_box(cap_c + Vector3(0, 0.02, 0), Vector3(0.17, 0.085, half_along * 2.0 + 0.06), roof_col.lightened(0.12), 0, 0, 0, 1.06)
	# 山墙三角（±u 两端，位于墙体范围内）
	var ga: Vector3 = map_p.call(-wall_half_along, 0.0, -wall_half_span)
	var gb: Vector3 = map_p.call(-wall_half_along, 0.0, wall_half_span)
	var gt: Vector3 = map_p.call(-wall_half_along, rise * (wall_half_span / half_span), 0.0)
	var gn: Vector3 = map_n.call(-1.0, 0.0, 0.0) as Vector3
	add_tri(ga, gb, gt, gable_col, gn, 1.0)
	var ga2: Vector3 = map_p.call(wall_half_along, 0.0, -wall_half_span)
	var gb2: Vector3 = map_p.call(wall_half_along, 0.0, wall_half_span)
	var gt2: Vector3 = map_p.call(wall_half_along, rise * (wall_half_span / half_span), 0.0)
	var gn2: Vector3 = map_n.call(1.0, 0.0, 0.0) as Vector3
	add_tri(ga2, gb2, gt2, gable_col, gn2, 1.0)


func commit() -> ArrayMesh:
	return st.commit()
