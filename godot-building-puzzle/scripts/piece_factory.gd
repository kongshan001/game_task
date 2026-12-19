extends RefCounted
# 《屿光拼筑》原创程序化积木工厂：全部几何/配色/细节由代码生成（零外部模型/贴图）。
# 局部坐标：锚点格 (0,0) 中心在原点，占格 w×h 覆盖 x∈[-0.5, w-0.5]、z∈[-0.5, h-0.5]，+Z 为「正面」。

const MB = preload("res://scripts/mesh_builder.gd")

const C_CREAM := Color("f5ead0")
const C_CREAM_L := Color("fbf3e1")
const C_CREAM_D := Color("e4d3b0")
const C_WALL_WHITE := Color("f8f0dd")
const C_TERRA := Color("d8784b")
const C_TERRA_D := Color("b65c38")
const C_TERRA_L := Color("eb9a6c")
const C_TEAL := Color("3f8f8a")
const C_TEAL_D := Color("2e6d6c")
const C_TEAL_L := Color("6bb7ac")
const C_GOLD := Color("e9b85e")
const C_GLOW := Color("ffe08a")
const C_WINDOW := Color("ffd97d")
const C_GLASS := Color("8fc9bf")
const C_WOOD := Color("c88c55")
const C_WOOD_D := Color("9a6538")
const C_WOOD_L := Color("e0ac72")
const C_STONE := Color("d5cdb8")
const C_STONE_D := Color("aea590")
const C_STONE_L := Color("e8e1cf")
const C_LEAF := Color("72a660")
const C_LEAF_D := Color("4f7f4e")
const C_LEAF_L := Color("98c378")
const C_PINK := Color("eaa5a0")
const C_YELLOW := Color("f1d58a")
const C_BLUE := Color("73a7bf")
const C_BLUE_D := Color("52839a")
const C_MINT := Color("b9dcc4")
const C_ROSE := Color("e3a3a0")
const C_CORAL := Color("e07f5d")
const C_PEACH := Color("f0c6a3")
const C_GREEN_ROOF := Color("5fa98c")
const C_NAVY := Color("466a83")
const C_SAIL := Color("f8f0de")
const C_SAND := Color("ead7a8")

# HUD 缩略图配色（kind: house/tower/stall/bench/sign/cart/pot/tree/dock/boat/buoy/lamp/crate/rocks/net/bridge）
const SWATCHES := {
	"flower_shop": {"kind": "house", "roof": C_TERRA, "wall": C_CREAM, "accent": C_TEAL},
	"flower_annex": {"kind": "house", "roof": C_TERRA, "wall": C_CREAM, "accent": C_TEAL},
	"stall": {"kind": "stall", "roof": C_CORAL, "wall": C_WOOD, "accent": C_CREAM_L},
	"bench": {"kind": "bench", "roof": C_LEAF, "wall": C_WOOD, "accent": C_ROSE},
	"sign": {"kind": "sign", "roof": C_LEAF_D, "wall": C_WOOD, "accent": C_CREAM_L},
	"cart": {"kind": "cart", "roof": C_CORAL, "wall": C_WOOD, "accent": C_GOLD},
	"planter": {"kind": "pot", "roof": C_ROSE, "wall": C_TERRA_L, "accent": C_GOLD},
	"tree": {"kind": "tree", "roof": C_LEAF_L, "wall": C_LEAF, "accent": C_WOOD_D},
	"lighthouse": {"kind": "tower", "roof": C_TERRA, "wall": C_WALL_WHITE, "accent": C_TEAL},
	"keeper_cottage": {"kind": "house", "roof": C_TERRA, "wall": C_CREAM, "accent": C_TEAL_D},
	"dock": {"kind": "dock", "roof": C_WOOD_L, "wall": C_WOOD, "accent": C_WOOD_D},
	"boat": {"kind": "boat", "roof": C_SAIL, "wall": C_CORAL, "accent": C_WOOD_D},
	"buoy": {"kind": "buoy", "roof": C_CORAL, "wall": C_CREAM_L, "accent": C_TEAL_D},
	"lamp": {"kind": "lamp", "roof": C_TEAL_D, "wall": C_GLOW, "accent": C_GOLD},
	"crate": {"kind": "crate", "roof": C_WOOD_L, "wall": C_WOOD, "accent": C_TEAL},
	"rocks": {"kind": "rocks", "roof": C_STONE_L, "wall": C_STONE, "accent": C_LEAF},
	"net_rack": {"kind": "net", "roof": C_CREAM_D, "wall": C_WOOD_D, "accent": C_CORAL},
	"bridge": {"kind": "bridge", "roof": C_STONE_L, "wall": C_STONE, "accent": C_STONE_D},
	"harbor_house_a": {"kind": "house", "roof": C_TERRA, "wall": C_PINK, "accent": C_TEAL},
	"harbor_house_b": {"kind": "house", "roof": C_BLUE, "wall": C_YELLOW, "accent": C_TEAL_D},
	"harbor_house_c": {"kind": "house", "roof": C_GREEN_ROOF, "wall": C_CREAM_L, "accent": C_TEAL_D},
	"harbor_house_d": {"kind": "house", "roof": C_TERRA, "wall": C_PEACH, "accent": C_TEAL_D},
	"sailboat": {"kind": "boat", "roof": C_SAIL, "wall": C_CORAL, "accent": C_WOOD_D},
	"rowboat": {"kind": "boat", "roof": C_CREAM_L, "wall": C_CREAM_D, "accent": C_CORAL},
}


static func swatch(piece_id: String) -> Dictionary:
	return SWATCHES.get(piece_id, {"kind": "crate", "roof": C_TERRA, "wall": C_CREAM, "accent": C_TEAL})


static func build_piece_mesh(piece_id: String) -> ArrayMesh:
	var mb: RefCounted = MB.new()
	match piece_id:
		"flower_shop":
			_house(mb, 2, 2, {
				"wall": C_CREAM, "trim": C_CREAM_L, "roof": C_TERRA, "door": C_TEAL_D, "shutter": C_TEAL,
				"plinth_h": 0.12, "wall_h": 1.32, "rise": 0.56, "ridge_x": true, "rows": 4, "two_rows": true,
				"door_dx": -0.42, "door_h": 0.60, "awning": true, "awning_a": C_TEAL, "awning_b": C_CREAM_L,
				"awning_y": 0.86, "awning_w": 1.66, "chimney": true, "hanging_sign": true,
				"windows": [
					{"face": "+Z", "u": 0.34, "y": 0.46, "size": Vector2(0.50, 0.44), "shutters": false, "flowers": true},
					{"face": "+Z", "u": -0.46, "y": 1.08, "size": Vector2(0.30, 0.32), "shutters": true, "flowers": true},
					{"face": "+Z", "u": 0.0, "y": 1.08, "size": Vector2(0.30, 0.32), "shutters": true, "flowers": false},
					{"face": "+Z", "u": 0.46, "y": 1.08, "size": Vector2(0.30, 0.32), "shutters": true, "flowers": true},
					{"face": "+X", "u": -0.30, "y": 0.46, "size": Vector2(0.34, 0.38), "shutters": true, "flowers": true},
					{"face": "+X", "u": 0.30, "y": 1.06, "size": Vector2(0.30, 0.32), "shutters": true, "flowers": false},
				],
			})
		"flower_annex":
			_house(mb, 1, 2, {
				"wall": C_CREAM, "trim": C_CREAM_L, "roof": C_TERRA, "door": C_TEAL_D, "shutter": C_TEAL,
				"plinth_h": 0.10, "wall_h": 0.90, "rise": 0.46, "ridge_x": false, "rows": 3,
				"door_dx": 0.0, "door_h": 0.56, "awning": true, "awning_a": C_TEAL, "awning_b": C_CREAM_L,
				"awning_y": 0.68, "awning_w": 0.74, "awning_depth": 0.30, "chimney": false, "gable_dot": true,
				"windows": [
					{"face": "+X", "u": -0.38, "y": 0.44, "size": Vector2(0.30, 0.34), "shutters": true, "flowers": true},
					{"face": "+X", "u": 0.38, "y": 0.44, "size": Vector2(0.30, 0.34), "shutters": true, "flowers": true},
				],
			})
		"keeper_cottage":
			_house(mb, 2, 1, {
				"wall": C_CREAM, "trim": C_CREAM_L, "roof": C_TERRA, "door": C_TEAL, "shutter": C_TEAL_D,
				"plinth_h": 0.12, "wall_h": 0.88, "rise": 0.48, "ridge_x": true, "rows": 3,
				"door_dx": 0.40, "door_h": 0.56, "chimney": true,
				"windows": [
					{"face": "+Z", "u": -0.42, "y": 0.44, "size": Vector2(0.34, 0.34), "shutters": true, "flowers": true},
					{"face": "+Z", "u": -0.02, "y": 0.44, "size": Vector2(0.34, 0.34), "shutters": true, "flowers": false},
					{"face": "+X", "u": 0.0, "y": 0.44, "size": Vector2(0.30, 0.32), "shutters": true, "flowers": false},
				],
			})
		"harbor_house_a":
			_house(mb, 2, 2, {
				"wall": C_PINK, "trim": C_CREAM_L, "roof": C_TERRA, "door": C_TEAL, "shutter": C_TEAL_D,
				"plinth_h": 0.30, "wall_h": 1.12, "rise": 0.56, "ridge_x": true, "rows": 4, "two_rows": true,
				"door_dx": -0.34, "door_h": 0.60, "chimney": true, "hanging_sign": true,
				"windows": [
					{"face": "+Z", "u": 0.30, "y": 0.36, "size": Vector2(0.40, 0.36), "shutters": false, "flowers": true},
					{"face": "+Z", "u": -0.44, "y": 0.84, "size": Vector2(0.28, 0.30), "shutters": true, "flowers": true},
					{"face": "+Z", "u": 0.0, "y": 0.84, "size": Vector2(0.28, 0.30), "shutters": true, "flowers": false},
					{"face": "+Z", "u": 0.44, "y": 0.84, "size": Vector2(0.28, 0.30), "shutters": true, "flowers": true},
					{"face": "+X", "u": -0.30, "y": 0.38, "size": Vector2(0.30, 0.34), "shutters": true, "flowers": true},
					{"face": "+X", "u": 0.30, "y": 0.84, "size": Vector2(0.28, 0.28), "shutters": true, "flowers": false},
				],
			})
		"harbor_house_b":
			_house(mb, 2, 2, {
				"wall": C_YELLOW, "trim": C_CREAM_L, "roof": C_BLUE, "door": C_TEAL_D, "shutter": C_TEAL,
				"plinth_h": 0.42, "wall_h": 1.10, "rise": 0.56, "ridge_x": true, "rows": 4, "two_rows": true,
				"door_dx": 0.34, "door_h": 0.58, "chimney": true,
				"windows": [
					{"face": "+Z", "u": -0.30, "y": 0.36, "size": Vector2(0.40, 0.36), "shutters": false, "flowers": true},
					{"face": "+Z", "u": -0.44, "y": 0.84, "size": Vector2(0.28, 0.30), "shutters": true, "flowers": true},
					{"face": "+Z", "u": 0.0, "y": 0.84, "size": Vector2(0.28, 0.30), "shutters": true, "flowers": false},
					{"face": "+Z", "u": 0.44, "y": 0.84, "size": Vector2(0.28, 0.30), "shutters": true, "flowers": true},
					{"face": "+X", "u": -0.30, "y": 0.38, "size": Vector2(0.30, 0.34), "shutters": true, "flowers": false},
					{"face": "+X", "u": 0.30, "y": 0.84, "size": Vector2(0.28, 0.28), "shutters": true, "flowers": true},
				],
			})
		"harbor_house_c":
			_house(mb, 1, 2, {
				"wall": C_CREAM_L, "trim": C_CREAM, "roof": C_GREEN_ROOF, "door": C_TEAL_D, "shutter": C_TEAL_D,
				"plinth_h": 0.36, "wall_h": 1.00, "rise": 0.50, "ridge_x": false, "rows": 3,
				"door_dx": 0.0, "door_h": 0.58, "awning": true, "awning_a": C_TEAL, "awning_b": C_CREAM_L,
				"awning_y": 0.72, "awning_w": 0.74, "awning_depth": 0.30, "chimney": true, "gable_dot": true,
				"windows": [
					{"face": "+X", "u": -0.38, "y": 0.42, "size": Vector2(0.30, 0.34), "shutters": true, "flowers": true},
					{"face": "+X", "u": 0.38, "y": 0.42, "size": Vector2(0.30, 0.34), "shutters": true, "flowers": true},
				],
			})
		"harbor_house_d":
			_house(mb, 2, 1, {
				"wall": C_PEACH, "trim": C_CREAM_L, "roof": C_TERRA, "door": C_TEAL_D, "shutter": C_TEAL,
				"plinth_h": 0.24, "wall_h": 0.92, "rise": 0.50, "ridge_x": true, "rows": 3,
				"door_dx": 0.36, "door_h": 0.56, "chimney": true,
				"windows": [
					{"face": "+Z", "u": -0.42, "y": 0.44, "size": Vector2(0.34, 0.34), "shutters": true, "flowers": true},
					{"face": "+Z", "u": -0.02, "y": 0.44, "size": Vector2(0.34, 0.34), "shutters": true, "flowers": false},
					{"face": "+X", "u": 0.0, "y": 0.44, "size": Vector2(0.30, 0.32), "shutters": true, "flowers": true},
				],
			})
		"stall":
			_stall(mb)
		"bench":
			_bench(mb)
		"sign":
			_sign(mb)
		"cart":
			_cart(mb)
		"planter":
			_planter(mb)
		"tree":
			_tree(mb)
		"lighthouse":
			_lighthouse(mb)
		"dock":
			_dock(mb)
		"boat", "sailboat":
			_boat(mb, true, C_CORAL)
		"rowboat":
			_boat(mb, false, C_CREAM_L)
		"buoy":
			_buoy(mb)
		"lamp":
			_lamp(mb)
		"crate":
			_crate(mb)
		"rocks":
			_rocks(mb)
		"net_rack":
			_net_rack(mb)
		"bridge":
			_bridge(mb)
		_:
			mb.add_box(Vector3(0, 0.25, 0), Vector3(0.6, 0.5, 0.6), C_TERRA)
	return mb.commit()


static func build_seed_mesh(seed_kind: String) -> ArrayMesh:
	var mb: RefCounted = MB.new()
	match seed_kind:
		"flower_plinth":
			mb.add_box(Vector3(0, 0.08, 0), Vector3(0.82, 0.16, 0.82), C_STONE)
			mb.add_box(Vector3(0, 0.17, 0), Vector3(0.68, 0.06, 0.68), C_STONE_L)
			mb.add_box(Vector3(0, 0.20, 0), Vector3(0.56, 0.03, 0.56), Color("8f7d5d"))
			_bloom_cluster(mb, Vector3(0.02, 0.22, 0.0), 0.30)
			mb.add_box(Vector3(-0.36, 0.27, -0.34), Vector3(0.06, 0.38, 0.06), C_WOOD_D)
			mb.add_box(Vector3(-0.36, 0.46, -0.34), Vector3(0.28, 0.20, 0.05), C_TEAL_D)
			_flower_emblem(mb, Vector3(-0.36, 0.46, -0.365), Vector3(0, 0, -1))
		"tide_bollard":
			mb.add_box(Vector3(0, 0.07, 0), Vector3(0.82, 0.14, 0.82), C_STONE)
			mb.add_box(Vector3(0, 0.165, 0), Vector3(0.70, 0.05, 0.70), C_STONE_L)
			mb.add_cylinder(Vector3(0.05, 0.36, -0.04), 0.16, 0.13, 0.42, 12, C_STONE_D)
			mb.add_cylinder(Vector3(0.05, 0.58, -0.04), 0.17, 0.17, 0.06, 12, C_STONE_L)
			mb.add_cylinder(Vector3(0.05, 0.30, -0.04), 0.185, 0.185, 0.07, 12, C_TEAL)
			mb.add_sphere(Vector3(-0.24, 0.19, 0.22), 0.13, C_LEAF, 10, 5, Vector3(1.1, 0.8, 1.0))
			mb.add_sphere(Vector3(-0.10, 0.21, 0.28), 0.10, C_LEAF_L, 10, 5, Vector3(1.0, 0.8, 1.0))
			mb.add_sphere(Vector3(0.26, 0.17, 0.24), 0.09, C_STONE_L, 9, 5, Vector3(1.1, 0.7, 1.0))
		"harbor_steps":
			mb.add_box(Vector3(0.02, 0.08, 0.02), Vector3(0.84, 0.16, 0.84), C_STONE)
			mb.add_box(Vector3(0.02, 0.24, -0.04), Vector3(0.62, 0.16, 0.62), C_STONE_L)
			mb.add_box(Vector3(-0.22, 0.16, 0.28), Vector3(0.30, 0.12, 0.26), C_STONE_D)
			mb.add_cylinder(Vector3(0.24, 0.38, -0.20), 0.035, 0.03, 0.42, 8, C_WOOD_D)
			mb.add_box(Vector3(0.24, 0.58, -0.30), Vector3(0.05, 0.17, 0.20), C_CORAL)
			mb.add_sphere(Vector3(-0.22, 0.36, -0.18), 0.12, C_LEAF, 10, 5, Vector3(1.1, 0.9, 1.0))
			mb.add_sphere(Vector3(0.18, 0.34, 0.20), 0.10, C_LEAF_L, 10, 5, Vector3(1.0, 0.9, 1.0))
			mb.add_sphere(Vector3(0.20, 0.41, 0.22), 0.04, C_GOLD, 8, 4)
		_:
			mb.add_box(Vector3(0, 0.12, 0), Vector3(0.8, 0.24, 0.8), C_STONE)
	return mb.commit()


# ── 通用小屋 ──────────────────────────────────────────────────────
static func _house(mb: RefCounted, w: int, d: int, o: Dictionary) -> void:
	var c := Vector3((w - 1) * 0.5, 0.0, (d - 1) * 0.5)
	var wall: Color = o.get("wall", C_CREAM)
	var trim: Color = o.get("trim", C_CREAM_L)
	var roof: Color = o.get("roof", C_TERRA)
	var door_col: Color = o.get("door", C_TEAL)
	var shutter_col: Color = o.get("shutter", C_TEAL_D)
	var base_col: Color = o.get("base", C_STONE)
	var plinth_h: float = float(o.get("plinth_h", 0.10))
	var wall_h: float = float(o.get("wall_h", 0.92))
	var rise: float = float(o.get("rise", 0.52))
	var ridge_x: bool = bool(o.get("ridge_x", true))
	var rows: int = int(o.get("rows", 3))
	var two_rows: bool = bool(o.get("two_rows", false))
	var door_dx: float = float(o.get("door_dx", 0.0))
	var door_h: float = float(o.get("door_h", 0.58))
	var door_w: float = 0.32
	var wall_w: float = float(w) * 0.78
	var wall_d: float = float(d) * 0.76
	var front_z: float = c.z + wall_d * 0.5
	var right_x: float = c.x + wall_w * 0.5
	var eave_y: float = plinth_h + wall_h
	# 石基
	mb.add_box(Vector3(c.x, plinth_h * 0.5, c.z), Vector3(float(w) * 0.92, plinth_h, float(d) * 0.90), base_col, 0, 0, 0, 0.96)
	if plinth_h > 0.05:
		mb.add_box(Vector3(c.x, plinth_h + 0.012, c.z), Vector3(float(w) * 0.86, 0.03, float(d) * 0.84), C_STONE_L)
	# 墙体
	mb.add_box(Vector3(c.x, plinth_h + wall_h * 0.5, c.z), Vector3(wall_w, wall_h, wall_d), wall)
	# 角柱 + 顶带 + 腰线
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			mb.add_box(Vector3(c.x + sx * (wall_w * 0.5 - 0.02), plinth_h + wall_h * 0.5, c.z + sz * (wall_d * 0.5 - 0.02)), Vector3(0.075, wall_h + 0.02, 0.075), trim)
	mb.add_box(Vector3(c.x, eave_y - 0.045, c.z), Vector3(wall_w + 0.06, 0.09, wall_d + 0.06), trim)
	if two_rows:
		mb.add_box(Vector3(c.x, plinth_h + wall_h * 0.50, c.z), Vector3(wall_w + 0.04, 0.06, wall_d + 0.04), trim.darkened(0.05))
	# 台阶
	if plinth_h > 0.2:
		mb.add_box(Vector3(c.x, plinth_h * 0.33, front_z + 0.18), Vector3(0.54, plinth_h * 0.66, 0.28), C_STONE_L)
		mb.add_box(Vector3(c.x, plinth_h * 0.76, front_z + 0.06), Vector3(0.46, plinth_h * 0.44, 0.16), C_STONE)
	else:
		mb.add_box(Vector3(c.x + door_dx, 0.05, front_z + 0.13), Vector3(0.50, 0.10, 0.24), C_STONE_L)
	# 门
	var dx: float = c.x + door_dx
	var dz: float = front_z
	var door_bottom: float = plinth_h
	mb.add_box(Vector3(dx, door_bottom + door_h * 0.5 + 0.03, dz + 0.032), Vector3(door_w + 0.11, door_h + 0.11, 0.055), trim)
	mb.add_box(Vector3(dx, door_bottom + door_h * 0.5, dz + 0.056), Vector3(door_w, door_h, 0.04), door_col)
	mb.add_box(Vector3(dx, door_bottom + door_h * 0.74, dz + 0.080), Vector3(door_w * 0.62, door_h * 0.30, 0.016), door_col.lightened(0.14))
	mb.add_box(Vector3(dx, door_bottom + door_h * 0.30, dz + 0.080), Vector3(door_w * 0.62, door_h * 0.30, 0.016), door_col.darkened(0.08))
	mb.add_sphere(Vector3(dx + door_w * 0.29, door_bottom + door_h * 0.50, dz + 0.088), 0.032, C_GOLD, 8, 4)
	mb.add_box(Vector3(dx, door_bottom + door_h + 0.085, dz + 0.05), Vector3(door_w + 0.17, 0.07, 0.08), trim.lightened(0.04))
	# 窗
	var wins: Array = o.get("windows", [])
	for wd in wins:
		_window(mb, c, wall_w, wall_d, wd, trim, shutter_col)
	# 小屋遮阳棚
	if bool(o.get("awning", false)):
		var aw_y: float = plinth_h + float(o.get("awning_y", 0.84))
		var aw_w: float = float(o.get("awning_w", wall_w + 0.06))
		var aw_d: float = float(o.get("awning_depth", 0.40))
		_awning(mb, c.x, aw_y, front_z, aw_w, aw_d, o.get("awning_a", C_TEAL), o.get("awning_b", C_CREAM_L), 7)
	# 屋顶
	var along: float = wall_w if ridge_x else wall_d
	var span: float = wall_d if ridge_x else wall_w
	mb.add_gable_roof(Vector3(c.x, eave_y, c.z), along, span, rise, ridge_x, roof, wall, rows, 0.12, 0.11, 0.10)
	# 山墙小圆窗（+Z 或 +X 可见山墙）
	if bool(o.get("gable_dot", false)) or ridge_x:
		var gy: float = eave_y + rise * 0.34
		if not ridge_x:
			mb.add_box(Vector3(c.x, gy, front_z + 0.024), Vector3(0.25, 0.25, 0.05), trim)
			mb.add_box(Vector3(c.x, gy, front_z + 0.050), Vector3(0.15, 0.15, 0.035), C_WINDOW)
		else:
			mb.add_box(Vector3(right_x + 0.024, gy, c.z), Vector3(0.05, 0.22, 0.22), trim)
			mb.add_box(Vector3(right_x + 0.050, gy, c.z), Vector3(0.035, 0.13, 0.13), C_WINDOW)
	# 烟囱
	if bool(o.get("chimney", true)):
		var ccol: Color = o.get("chimney_col", C_CREAM_D)
		var cx: float
		var cz: float
		if ridge_x:
			cx = c.x + along * 0.26
			cz = c.z - span * 0.16
		else:
			cx = c.x - span * 0.16
			cz = c.z + along * 0.26
		var cy: float = eave_y + rise * 0.54 + 0.12
		mb.add_box(Vector3(cx, cy, cz), Vector3(0.20, 0.46, 0.20), ccol)
		mb.add_box(Vector3(cx, cy + 0.24, cz), Vector3(0.28, 0.075, 0.28), ccol.darkened(0.10))
		mb.add_box(Vector3(cx, cy + 0.30, cz), Vector3(0.16, 0.06, 0.16), roof.darkened(0.06))
	# 悬挂花牌
	if bool(o.get("hanging_sign", false)):
		var sx0: float = right_x - 0.10
		var sy0: float = plinth_h + wall_h * 0.58
		mb.add_box(Vector3(sx0 + 0.10, sy0 + 0.16, front_z + 0.05), Vector3(0.26, 0.055, 0.055), C_WOOD_D)
		mb.add_box(Vector3(sx0 + 0.10, sy0 + 0.12, front_z + 0.14), Vector3(0.045, 0.24, 0.045), C_WOOD_D)
		mb.add_box(Vector3(sx0 + 0.10, sy0 - 0.02, front_z + 0.14), Vector3(0.30, 0.30, 0.06), C_CREAM_L)
		mb.add_box(Vector3(sx0 + 0.10, sy0 - 0.02, front_z + 0.175), Vector3(0.24, 0.24, 0.03), C_TEAL)
		_flower_emblem(mb, Vector3(sx0 + 0.10, sy0 - 0.02, front_z + 0.20), Vector3(0, 0, 1), 0.085)


static func _window(mb: RefCounted, c: Vector3, wall_w: float, wall_d: float, wd: Dictionary, trim: Color, shutter_col: Color) -> void:
	var face: String = str(wd.get("face", "+Z"))
	var u: float = float(wd.get("u", 0.0))
	var y: float = float(wd.get("y", 0.45))
	var size: Vector2 = wd.get("size", Vector2(0.31, 0.34))
	var ww: float = size.x
	var wh: float = size.y
	var fw: float = ww + 0.11
	var fh: float = wh + 0.11
	var shutters: bool = bool(wd.get("shutters", true))
	var flowers: bool = bool(wd.get("flowers", false))
	var glass: Color = C_WINDOW if bool(wd.get("glow", true)) else C_GLASS
	if face == "+Z":
		var z: float = c.z + wall_d * 0.5
		mb.add_box(Vector3(c.x + u, y, z + 0.026), Vector3(fw, fh, 0.055), trim)
		mb.add_box(Vector3(c.x + u, y, z + 0.054), Vector3(ww, wh, 0.035), glass)
		mb.add_box(Vector3(c.x + u, y, z + 0.076), Vector3(0.026, wh, 0.025), trim)
		mb.add_box(Vector3(c.x + u, y, z + 0.076), Vector3(ww, 0.026, 0.025), trim)
		mb.add_box(Vector3(c.x + u, y - fh * 0.5 - 0.03, z + 0.045), Vector3(fw + 0.10, 0.055, 0.11), trim)
		if shutters:
			mb.add_box(Vector3(c.x + u - fw * 0.5 - 0.06, y, z + 0.035), Vector3(0.09, fh * 0.92, 0.045), shutter_col)
			mb.add_box(Vector3(c.x + u + fw * 0.5 + 0.06, y, z + 0.035), Vector3(0.09, fh * 0.92, 0.045), shutter_col)
		if flowers:
			_flower_box(mb, Vector3(c.x + u, y - fh * 0.5 - 0.13, z + 0.10), fw * 0.92, true)
	else:
		var x: float = c.x + wall_w * 0.5
		mb.add_box(Vector3(x + 0.026, y, c.z + u), Vector3(0.055, fh, fw), trim)
		mb.add_box(Vector3(x + 0.054, y, c.z + u), Vector3(0.035, wh, ww), glass)
		mb.add_box(Vector3(x + 0.076, y, c.z + u), Vector3(0.025, wh, 0.026), trim)
		mb.add_box(Vector3(x + 0.076, y, c.z + u), Vector3(0.025, 0.026, ww), trim)
		mb.add_box(Vector3(x + 0.045, y - fh * 0.5 - 0.03, c.z + u), Vector3(0.11, 0.055, fw + 0.10), trim)
		if shutters:
			mb.add_box(Vector3(x + 0.035, y, c.z + u - fw * 0.5 - 0.06), Vector3(0.045, fh * 0.92, 0.09), shutter_col)
			mb.add_box(Vector3(x + 0.035, y, c.z + u + fw * 0.5 + 0.06), Vector3(0.045, fh * 0.92, 0.09), shutter_col)
		if flowers:
			_flower_box_side(mb, Vector3(x + 0.10, y - fh * 0.5 - 0.13, c.z + u), fw * 0.92)


static func _flower_box(mb: RefCounted, pos: Vector3, length: float, along_x: bool) -> void:
	mb.add_box(pos, Vector3(length, 0.11, 0.15), C_WOOD)
	mb.add_box(pos + Vector3(0, 0.06, 0), Vector3(length * 0.86, 0.035, 0.11), Color("6b5a3d"))
	var cols: Array = [C_ROSE, C_GOLD, C_CREAM_L, C_CORAL, C_LEAF_L]
	for i in 4:
		mb.add_sphere(pos + Vector3(-length * 0.32 + length * 0.213 * i, 0.11, 0.01), 0.065, cols[i], 8, 4)
		mb.add_sphere(pos + Vector3(-length * 0.24 + length * 0.20 * i, 0.065, -0.02), 0.045, C_LEAF, 8, 4)


static func _flower_box_side(mb: RefCounted, pos: Vector3, length: float) -> void:
	mb.add_box(pos, Vector3(0.15, 0.11, length), C_WOOD)
	mb.add_box(pos + Vector3(0, 0.06, 0), Vector3(0.11, 0.035, length * 0.86), Color("6b5a3d"))
	var cols: Array = [C_ROSE, C_GOLD, C_CREAM_L, C_CORAL, C_LEAF_L]
	for i in 4:
		mb.add_sphere(pos + Vector3(0.01, 0.11, -length * 0.32 + length * 0.213 * i), 0.065, cols[i], 8, 4)
		mb.add_sphere(pos + Vector3(-0.02, 0.065, -length * 0.24 + length * 0.20 * i), 0.045, C_LEAF, 8, 4)


static func _awning(mb: RefCounted, cx: float, y: float, front_z: float, width: float, depth: float, col_a: Color, col_b: Color, stripes: int) -> void:
	var sw: float = width / float(stripes)
	var tilt: float = 0.42
	for i in stripes:
		var x: float = cx - width * 0.5 + sw * (float(i) + 0.5)
		var col: Color = col_a if i % 2 == 0 else col_b
		mb.add_box(Vector3(x, y - 0.04, front_z + depth * 0.40), Vector3(sw * 0.96, 0.055, depth), col, tilt, 0.0, 0.0)
		mb.add_box(Vector3(x, y - 0.17, front_z + depth * 0.84), Vector3(sw * 0.96, 0.12, 0.045), col_a if i % 2 == 1 else col_b)
	# 两侧支架
	mb.add_box(Vector3(cx - width * 0.5 + 0.02, y - 0.03, front_z + depth * 0.34), Vector3(0.05, 0.05, depth * 0.9), C_WOOD_D, tilt, 0, 0)
	mb.add_box(Vector3(cx + width * 0.5 - 0.02, y - 0.03, front_z + depth * 0.34), Vector3(0.05, 0.05, depth * 0.9), C_WOOD_D, tilt, 0, 0)


static func _flower_emblem(mb: RefCounted, pos: Vector3, normal: Vector3, scale_f: float = 0.11) -> void:
	var is_x: bool = absf(normal.x) > 0.5
	for i in 5:
		var a: float = TAU * float(i) / 5.0 + 0.3
		var off := Vector3(0, cos(a) * scale_f, 0) + (Vector3(0, 0, sin(a) * scale_f) if is_x else Vector3(sin(a) * scale_f, 0, 0))
		mb.add_sphere(pos + off, scale_f * 0.52, C_ROSE, 8, 4, Vector3(1.0, 1.0, 0.55))
	mb.add_sphere(pos, scale_f * 0.42, C_GOLD, 8, 4)


# ── 花圃/摊位/小车等小件 ──────────────────────────────────────────
static func _bloom_cluster(mb: RefCounted, pos: Vector3, radius: float) -> void:
	var cols: Array = [C_ROSE, C_GOLD, C_CREAM_L, C_CORAL, C_PINK]
	var offs: Array = [Vector3(-0.16, 0.02, 0.05), Vector3(0.06, 0.04, -0.14), Vector3(0.15, 0.04, 0.08), Vector3(-0.03, 0.12, 0.02), Vector3(-0.08, 0.02, -0.12)]
	for i in offs.size():
		var p: Vector3 = pos + (offs[i] as Vector3) * (radius / 0.30)
		mb.add_sphere(p, radius * 0.24, cols[i % cols.size()], 8, 4)
		mb.add_sphere(p + Vector3(0, -0.07, 0), radius * 0.20, C_LEAF, 7, 4, Vector3(1.1, 0.8, 1.1))


static func _stall(mb: RefCounted) -> void:
	# 木柜台
	mb.add_box(Vector3(0, 0.17, 0.10), Vector3(0.78, 0.34, 0.50), C_WOOD_D)
	mb.add_box(Vector3(0, 0.37, 0.10), Vector3(0.84, 0.08, 0.56), C_WOOD_L)
	# 正面板条
	for i in 3:
		mb.add_box(Vector3(0, 0.07 + 0.10 * i, 0.355), Vector3(0.74, 0.065, 0.03), C_WOOD if i % 2 == 0 else C_WOOD_L)
	# 四柱
	for sx in [-0.38, 0.38]:
		for sz in [-0.22, 0.30]:
			mb.add_box(Vector3(sx, 0.62, sz), Vector3(0.06, 0.62, 0.06), C_WOOD_D)
	# 条纹顶棚
	var stripes: int = 6
	var sw: float = 0.90 / float(stripes)
	for i in stripes:
		var col: Color = C_CORAL if i % 2 == 0 else C_CREAM_L
		var x: float = -0.45 + sw * (float(i) + 0.5)
		mb.add_box(Vector3(x, 0.98, 0.05), Vector3(sw * 0.97, 0.055, 0.70), col, 0.24, 0, 0)
		mb.add_box(Vector3(x, 0.86, 0.39), Vector3(sw * 0.97, 0.12, 0.045), C_CORAL if i % 2 == 1 else C_CREAM_L)
	# 货品：木箱 + 花束 + 小罐
	mb.add_box(Vector3(-0.22, 0.49, 0.10), Vector3(0.24, 0.15, 0.22), C_WOOD_L)
	mb.add_box(Vector3(0.20, 0.48, 0.14), Vector3(0.26, 0.13, 0.24), C_WOOD)
	var cols: Array = [C_ROSE, C_GOLD, C_CREAM_L, C_CORAL, C_PINK, C_LEAF_L]
	for i in 6:
		mb.add_sphere(Vector3(-0.30 + 0.12 * i, 0.63 + 0.03 * (i % 2), 0.08 + 0.03 * (i % 3)), 0.075, cols[i], 8, 4)
	mb.add_cylinder(Vector3(0.24, 0.52, -0.10), 0.08, 0.10, 0.16, 10, C_TEAL_L)
	for i in 3:
		mb.add_sphere(Vector3(0.20 + 0.04 * i, 0.64, -0.10 + 0.03 * (i % 2)), 0.055, cols[i], 8, 4)
	# 挂着的小花环
	mb.add_sphere(Vector3(0.455, 0.66, 0.36), 0.09, C_LEAF, 8, 4)
	mb.add_sphere(Vector3(0.455, 0.68, 0.44), 0.045, C_GOLD, 8, 4)


static func _bench(mb: RefCounted) -> void:
	var cx: float = 0.5
	# 椅面 3 条木板
	for i in 3:
		mb.add_box(Vector3(cx, 0.26, -0.14 + 0.14 * i), Vector3(1.28, 0.06, 0.125), C_WOOD if i % 2 == 0 else C_WOOD_L)
	# 靠背
	for i in 2:
		mb.add_box(Vector3(cx, 0.48 + 0.15 * i, -0.26), Vector3(1.28, 0.11, 0.055), C_WOOD_L if i == 0 else C_WOOD)
	# 扶手与腿
	for sx in [-0.56, 0.56]:
		mb.add_box(Vector3(cx + sx, 0.20, 0.10), Vector3(0.07, 0.40, 0.07), C_WOOD_D)
		mb.add_box(Vector3(cx + sx, 0.20, -0.24), Vector3(0.07, 0.48, 0.07), C_WOOD_D)
		mb.add_box(Vector3(cx + sx, 0.42, -0.06), Vector3(0.07, 0.06, 0.40), C_WOOD_D)
	# 两端花盆
	for sx in [-0.32, 1.32]:
		mb.add_cylinder(Vector3(sx, 0.15, 0.04), 0.12, 0.16, 0.26, 10, C_TERRA_L)
		mb.add_cylinder(Vector3(sx, 0.29, 0.04), 0.17, 0.17, 0.045, 10, C_TERRA)
		mb.add_sphere(Vector3(sx, 0.40, 0.04), 0.12, C_LEAF, 8, 4, Vector3(1.0, 0.85, 1.0))
		mb.add_sphere(Vector3(sx - 0.05, 0.48, 0.06), 0.055, C_ROSE, 8, 4)
		mb.add_sphere(Vector3(sx + 0.05, 0.47, 0.02), 0.05, C_GOLD, 8, 4)


static func _sign(mb: RefCounted) -> void:
	mb.add_box(Vector3(-0.24, 0.38, 0.0), Vector3(0.06, 0.74, 0.06), C_WOOD_D, 0, 0, 0.14)
	mb.add_box(Vector3(0.24, 0.38, 0.0), Vector3(0.06, 0.74, 0.06), C_WOOD_D, 0, 0, -0.14)
	mb.add_box(Vector3(0.0, 0.46, 0.055), Vector3(0.60, 0.56, 0.055), C_WOOD, -0.16, 0, 0)
	mb.add_box(Vector3(0.0, 0.46, 0.088), Vector3(0.50, 0.46, 0.025), C_LEAF_D, -0.16, 0, 0)
	mb.add_box(Vector3(0.0, 0.46, -0.055), Vector3(0.60, 0.56, 0.055), C_WOOD_D, 0.16, 0, 0)
	# 正面花朵徽记 + 两行「字迹」
	_flower_emblem(mb, Vector3(0.0, 0.62, 0.155), Vector3(0, 0.16, 1), 0.075)
	mb.add_box(Vector3(0.0, 0.38, 0.145), Vector3(0.34, 0.045, 0.02), C_CREAM_L, -0.16, 0, 0)
	mb.add_box(Vector3(0.0, 0.31, 0.132), Vector3(0.26, 0.04, 0.02), C_CREAM_L, -0.16, 0, 0)
	# 脚下小花
	mb.add_sphere(Vector3(0.30, 0.10, 0.26), 0.11, C_LEAF, 8, 4, Vector3(1.0, 0.8, 1.0))
	mb.add_sphere(Vector3(0.34, 0.18, 0.28), 0.05, C_GOLD, 8, 4)


static func _cart(mb: RefCounted) -> void:
	# 车身
	mb.add_box(Vector3(0, 0.42, 0.0), Vector3(0.62, 0.26, 0.42), C_WOOD)
	mb.add_box(Vector3(0, 0.56, 0.0), Vector3(0.68, 0.06, 0.48), C_WOOD_L)
	# 板条
	for i in 3:
		mb.add_box(Vector3(0, 0.33 + 0.08 * i, 0.215), Vector3(0.60, 0.05, 0.03), C_WOOD_L if i == 1 else C_WOOD_D)
	# 车轮（轴沿 X）
	for sx in [-0.34, 0.34]:
		mb.add_cylinder(Vector3(sx, 0.23, -0.06), 0.21, 0.21, 0.09, 14, C_WOOD_D, "x")
		mb.add_cylinder(Vector3(sx, 0.23, -0.06), 0.11, 0.11, 0.11, 12, C_WOOD_L, "x")
		mb.add_cylinder(Vector3(sx, 0.23, -0.06), 0.045, 0.045, 0.13, 8, C_GOLD, "x")
	# 顶棚支架
	for sx in [-0.30, 0.30]:
		for sz in [-0.19, 0.19]:
			mb.add_box(Vector3(sx, 0.82, sz), Vector3(0.045, 0.52, 0.045), C_WOOD_D)
	# 条纹小棚
	for i in 5:
		var col: Color = C_CORAL if i % 2 == 0 else C_CREAM_L
		mb.add_box(Vector3(-0.32 + 0.16 * i, 1.09, 0.0), Vector3(0.155, 0.055, 0.56), col, 0.20, 0, 0)
		mb.add_box(Vector3(-0.32 + 0.16 * i, 0.99, 0.27), Vector3(0.155, 0.10, 0.04), C_CORAL if i % 2 == 1 else C_CREAM_L)
	# 车上花盆花束
	var cols: Array = [C_ROSE, C_GOLD, C_CREAM_L, C_CORAL, C_PINK]
	for i in 5:
		mb.add_cylinder(Vector3(-0.22 + 0.11 * i, 0.64, -0.07 + 0.10 * (i % 2)), 0.075, 0.095, 0.15, 9, C_TERRA_L)
		mb.add_sphere(Vector3(-0.22 + 0.11 * i, 0.77, -0.07 + 0.10 * (i % 2)), 0.085, C_LEAF, 8, 4)
		mb.add_sphere(Vector3(-0.20 + 0.11 * i, 0.84, -0.05 + 0.10 * (i % 2)), 0.06, cols[i], 8, 4)
	# 推把
	mb.add_box(Vector3(0.40, 0.44, -0.10), Vector3(0.045, 0.045, 0.44), C_WOOD_D, 0.45, 0, 0)
	mb.add_box(Vector3(0.40, 0.36, -0.34), Vector3(0.34, 0.045, 0.045), C_WOOD_D)


static func _planter(mb: RefCounted) -> void:
	# 三只陶盆
	var pots: Array = [
		[Vector3(0.02, 0.22, -0.02), 0.25, 0.33, 0.34],
		[Vector3(-0.28, 0.13, 0.22), 0.16, 0.21, 0.22],
		[Vector3(0.27, 0.12, 0.20), 0.15, 0.20, 0.20],
	]
	for p in pots:
		var pos: Vector3 = p[0]
		var rb: float = p[1]
		var rt: float = p[2]
		var h: float = p[3]
		mb.add_cylinder(pos, rb, rt, h, 12, C_TERRA_L)
		mb.add_cylinder(pos + Vector3(0, h * 0.5 + 0.015, 0), rt + 0.025, rt + 0.025, 0.075, 12, C_TERRA)
		mb.add_cylinder(pos + Vector3(0, h * 0.5 + 0.045, 0), rt - 0.04, rt - 0.04, 0.035, 12, Color("7b6547"))
	# 花丛
	var cols: Array = [C_ROSE, C_GOLD, C_CREAM_L, C_CORAL, C_PINK, C_GOLD, C_CREAM_L]
	var offs: Array = [Vector3(0.0, 0.58, 0.0), Vector3(-0.22, 0.44, 0.22), Vector3(0.22, 0.42, 0.20), Vector3(0.08, 0.62, -0.16), Vector3(-0.16, 0.55, -0.18), Vector3(-0.32, 0.40, 0.20), Vector3(0.30, 0.38, 0.18)]
	for i in offs.size():
		var q: Vector3 = offs[i]
		mb.add_sphere(q + Vector3(0, -0.10, 0), 0.11, C_LEAF, 8, 4, Vector3(1.0, 0.8, 1.0))
		mb.add_sphere(q, 0.085, cols[i], 8, 4)
		mb.add_cylinder(q + Vector3(0, -0.18, 0), 0.022, 0.022, 0.22, 6, C_LEAF_D)


static func _tree(mb: RefCounted) -> void:
	mb.add_cylinder(Vector3(0, 0.34, 0), 0.13, 0.08, 0.64, 10, C_WOOD_D)
	mb.add_cylinder(Vector3(0, 0.08, 0), 0.20, 0.15, 0.16, 10, C_WOOD_D)
	mb.add_sphere(Vector3(-0.17, 0.84, 0.06), 0.32, C_LEAF, 12, 6, Vector3(1.0, 0.92, 1.0))
	mb.add_sphere(Vector3(0.17, 0.94, -0.05), 0.33, C_LEAF_D, 12, 6, Vector3(1.0, 0.92, 1.0))
	mb.add_sphere(Vector3(0.0, 1.14, 0.08), 0.31, C_LEAF_L, 12, 6, Vector3(1.0, 0.95, 1.0))
	mb.add_sphere(Vector3(-0.04, 0.78, -0.22), 0.23, C_LEAF_D, 10, 5, Vector3(1.05, 0.85, 1.0))
	mb.add_sphere(Vector3(0.20, 1.30, -0.02), 0.13, C_LEAF_L, 8, 4)
	mb.add_sphere(Vector3(-0.22, 1.02, 0.18), 0.07, C_GOLD, 7, 4)
	mb.add_sphere(Vector3(0.28, 0.86, 0.15), 0.06, C_ROSE, 7, 4)
	# 树下小花
	mb.add_sphere(Vector3(0.30, 0.12, 0.28), 0.10, C_LEAF, 8, 4, Vector3(1.0, 0.8, 1.0))
	mb.add_sphere(Vector3(0.33, 0.20, 0.30), 0.045, C_ROSE, 7, 4)


static func _lighthouse(mb: RefCounted) -> void:
	var cx: float = 0.5
	var cz: float = 0.5
	# 石台
	mb.add_cylinder(Vector3(cx, 0.055, cz), 0.88, 0.86, 0.11, 18, C_STONE_D)
	mb.add_cylinder(Vector3(cx, 0.12, cz), 0.80, 0.78, 0.08, 18, C_STONE)
	mb.add_cylinder(Vector3(cx, 0.16, cz), 0.70, 0.70, 0.03, 18, C_SAND)
	# 塔身分带（白/青条纹，向上收分）
	var bands: Array = [
		[0.30, C_WALL_WHITE], [0.18, C_TEAL], [0.28, C_WALL_WHITE], [0.18, C_TEAL],
		[0.26, C_WALL_WHITE], [0.16, C_TEAL], [0.16, C_CREAM],
	]
	var total_h: float = 0.0
	for b in bands:
		total_h += float(b[0])
	var y0: float = 0.16
	var r_b0: float = 0.60
	var r_b1: float = 0.43
	var acc: float = 0.0
	for b in bands:
		var bh: float = float(b[0])
		var rb: float = lerpf(r_b0, r_b1, acc / total_h)
		var rt: float = lerpf(r_b0, r_b1, (acc + bh) / total_h)
		mb.add_cylinder(Vector3(cx, y0 + acc + bh * 0.5, cz), rb, rt, bh, 18, b[1])
		acc += bh
	var top_y: float = y0 + total_h
	# 塔门（朝 +Z）+ 台阶
	mb.add_box(Vector3(cx, y0 + 0.33, cz + 0.585), Vector3(0.46, 0.62, 0.07), C_CREAM_L)
	mb.add_box(Vector3(cx, y0 + 0.30, cz + 0.625), Vector3(0.34, 0.48, 0.05), C_TEAL_D)
	mb.add_box(Vector3(cx, y0 + 0.44, cz + 0.655), Vector3(0.20, 0.12, 0.02), C_GLOW)
	mb.add_sphere(Vector3(cx + 0.11, y0 + 0.26, cz + 0.66), 0.032, C_GOLD, 8, 4)
	mb.add_box(Vector3(cx, 0.22, cz + 0.72), Vector3(0.52, 0.14, 0.24), C_STONE_L)
	# 塔窗（暖光）
	var wins: Array = [
		[Vector3(cx, 0.92, cz + 0.535), Vector3(0.16, 0.24, 0.05)],
		[Vector3(cx + 0.515, 1.30, cz), Vector3(0.05, 0.24, 0.16)],
		[Vector3(cx, 1.46, cz + 0.485), Vector3(0.16, 0.22, 0.05)],
		[Vector3(cx - 0.505, 0.96, cz), Vector3(0.05, 0.24, 0.16)],
	]
	for wv in wins:
		var p: Vector3 = wv[0]
		var sz: Vector3 = wv[1]
		mb.add_box(p, sz * 1.45, C_CREAM_L)
		mb.add_box(p + Vector3(0, 0, 0.02) if sz.z > sz.x else p + Vector3(0.02, 0, 0), sz, C_GLOW)
	# 观景台
	mb.add_cylinder(Vector3(cx, top_y + 0.05, cz), 0.60, 0.60, 0.10, 18, C_TEAL_D)
	mb.add_cylinder(Vector3(cx, top_y + 0.11, cz), 0.55, 0.55, 0.05, 18, C_CREAM_L)
	# 栏杆（10 根立柱 + 切向扶手）
	for i in 10:
		var a: float = TAU * float(i) / 10.0
		var px: float = cx + cos(a) * 0.54
		var pz: float = cz + sin(a) * 0.54
		mb.add_box(Vector3(px, top_y + 0.24, pz), Vector3(0.05, 0.26, 0.05), C_TEAL_D)
		var a2: float = TAU * (float(i) + 0.5) / 10.0
		mb.add_box(Vector3(cx + cos(a2) * 0.54, top_y + 0.35, cz + sin(a2) * 0.54), Vector3(0.31, 0.045, 0.055), C_TEAL, 0.0, -(a2 + PI * 0.5), 0.0)
	# 灯室
	var lamp_y: float = top_y + 0.14
	mb.add_cylinder(Vector3(cx, lamp_y + 0.19, cz), 0.34, 0.33, 0.38, 16, C_GLOW)
	for i in 8:
		var a: float = TAU * float(i) / 8.0
		mb.add_box(Vector3(cx + cos(a) * 0.345, lamp_y + 0.19, cz + sin(a) * 0.345), Vector3(0.055, 0.38, 0.055), C_TEAL_D)
	mb.add_cylinder(Vector3(cx, lamp_y + 0.40, cz), 0.50, 0.50, 0.07, 18, C_TERRA_D)
	# 叠层橘色塔顶
	var ry: float = lamp_y + 0.46
	var radii: Array = [0.50, 0.40, 0.29, 0.17]
	for i in radii.size():
		mb.add_cylinder(Vector3(cx, ry + 0.05 + 0.085 * i, cz), float(radii[i]), float(radii[i]) - 0.015, 0.085, 18, C_TERRA if i % 2 == 0 else C_TERRA_L)
	var top_cap: float = ry + 0.05 + 0.085 * radii.size()
	mb.add_sphere(Vector3(cx, top_cap + 0.04, cz), 0.075, C_GOLD, 10, 5)
	# 小旗
	mb.add_cylinder(Vector3(cx, top_cap + 0.20, cz), 0.018, 0.014, 0.34, 6, C_WOOD_D)
	mb.add_box(Vector3(cx + 0.11, top_cap + 0.31, cz), Vector3(0.22, 0.14, 0.025), C_CORAL)
	# 塔基周围小石与花丛
	mb.add_sphere(Vector3(0.13, 0.20, 0.68), 0.14, C_STONE_L, 10, 5, Vector3(1.1, 0.75, 1.0))
	mb.add_sphere(Vector3(0.95, 0.19, 0.82), 0.12, C_STONE, 10, 5, Vector3(1.0, 0.8, 1.0))
	mb.add_sphere(Vector3(0.22, 0.22, 0.86), 0.08, C_LEAF, 8, 4)
	mb.add_sphere(Vector3(0.26, 0.27, 0.88), 0.045, C_ROSE, 7, 4)


static func _dock(mb: RefCounted) -> void:
	# 木板（沿 X 7 块）
	for i in 7:
		var x: float = -0.33 + 0.277 * i
		mb.add_box(Vector3(x, 0.22, 0.0), Vector3(0.255, 0.075, 0.88), C_WOOD if i % 2 == 0 else C_WOOD_L)
	# 桩柱
	for sx in [-0.36, 0.5, 1.36]:
		for sz in [-0.36, 0.36]:
			mb.add_box(Vector3(sx, 0.19, sz), Vector3(0.10, 0.50, 0.10), C_WOOD_D)
			mb.add_box(Vector3(sx, 0.46, sz), Vector3(0.135, 0.055, 0.135), C_WOOD_L)
	# 侧绳
	mb.add_box(Vector3(0.5, 0.41, -0.37), Vector3(1.62, 0.035, 0.035), C_CREAM_D)
	mb.add_box(Vector3(0.5, 0.41, 0.37), Vector3(1.62, 0.035, 0.035), C_CREAM_D)
	# 系缆桩 + 小木箱 + 救生圈
	mb.add_box(Vector3(1.18, 0.36, 0.20), Vector3(0.24, 0.20, 0.22), C_WOOD_L, 0, 0.18, 0)
	mb.add_cylinder(Vector3(-0.20, 0.31, -0.28), 0.09, 0.09, 0.11, 10, C_CORAL)
	mb.add_cylinder(Vector3(-0.20, 0.32, -0.28), 0.095, 0.095, 0.045, 10, C_CREAM_L)
	mb.add_box(Vector3(0.58, 0.30, -0.30), Vector3(0.09, 0.20, 0.09), C_WOOD_D)
	mb.add_box(Vector3(0.58, 0.40, -0.30), Vector3(0.16, 0.05, 0.16), C_WOOD_D)


static func _boat(mb: RefCounted, sail: bool, hull_col: Color) -> void:
	# 船体（朝向 +Z）
	mb.add_box(Vector3(0, 0.14, 0.0), Vector3(0.36, 0.20, 0.54), hull_col)
	mb.add_box(Vector3(0, 0.22, 0.0), Vector3(0.40, 0.055, 0.62), C_CREAM_L)
	mb.add_box(Vector3(0, 0.24, 0.02), Vector3(0.26, 0.035, 0.42), C_WOOD_L)
	# 船头三角
	var bow_a: Vector3 = Vector3(0.18, 0.05, 0.26)
	var bow_b: Vector3 = Vector3(-0.18, 0.05, 0.26)
	var bow_top_a: Vector3 = Vector3(0.20, 0.25, 0.26)
	var bow_top_b: Vector3 = Vector3(-0.20, 0.25, 0.26)
	var tip_b: Vector3 = Vector3(0.0, 0.08, 0.56)
	var tip_t: Vector3 = Vector3(0.0, 0.27, 0.50)
	mb.add_quad(Vector3(0.18, 0.05, 0.26), Vector3(0.20, 0.25, 0.26), tip_t, tip_b, hull_col, Vector3(1, 0.2, 0.3))
	mb.add_quad(Vector3(-0.18, 0.05, 0.26), Vector3(-0.20, 0.25, 0.26), tip_t, tip_b, hull_col, Vector3(-1, 0.2, 0.3))
	mb.add_tri(Vector3(0.20, 0.25, 0.26), Vector3(-0.20, 0.25, 0.26), tip_t, C_CREAM_L, Vector3.UP)
	if not sail:
		# 划艇：座板 + 双桨
		mb.add_box(Vector3(0, 0.27, 0.04), Vector3(0.30, 0.05, 0.16), C_WOOD)
		mb.add_box(Vector3(0, 0.27, -0.16), Vector3(0.30, 0.05, 0.12), C_WOOD)
		for sx in [-0.28, 0.28]:
			mb.add_box(Vector3(sx, 0.33, 0.02), Vector3(0.045, 0.04, 0.62), C_WOOD_D, 0.25, sx * 0.4, 0.0)
			mb.add_box(Vector3(sx + sx * 0.16, 0.28, 0.32), Vector3(0.10, 0.03, 0.22), C_WOOD_L, 0.25, sx * 0.4, 0.0)
		# 船身条纹
		mb.add_box(Vector3(0, 0.17, 0.0), Vector3(0.365, 0.055, 0.545), C_CORAL)
		return
	# 桅杆 + 主帆 + 前帆
	mb.add_cylinder(Vector3(0, 0.98, 0.02), 0.028, 0.022, 1.50, 8, C_WOOD_D)
	mb.add_cylinder(Vector3(0, 0.60, 0.02), 0.02, 0.02, 0.62, 6, C_WOOD_L, "z")
	# 主帆（YZ 平面，法线 ±X）
	var m1: Vector3 = Vector3(0.03, 0.50, 0.0)
	var m2: Vector3 = Vector3(0.03, 1.62, 0.0)
	var m3: Vector3 = Vector3(0.03, 0.52, -0.44)
	mb.add_tri(m1, m2, m3, C_SAIL, Vector3(1, 0, 0))
	# 帆面条纹
	mb.add_quad(Vector3(0.036, 0.66, -0.025), Vector3(0.036, 0.78, -0.025), Vector3(0.036, 0.78, -0.24), Vector3(0.036, 0.67, -0.17), C_CORAL, Vector3(1, 0, 0), 1.0)
	# 前帆
	var j1: Vector3 = Vector3(0.0, 0.46, 0.20)
	var j2: Vector3 = Vector3(0.0, 1.38, 0.20)
	var j3: Vector3 = Vector3(0.0, 0.52, 0.60)
	mb.add_tri(j1, j2, j3, C_CREAM_L, Vector3(1, 0, 0))
	# 桅顶小旗
	mb.add_box(Vector3(0.04, 1.72, -0.09), Vector3(0.025, 0.14, 0.22), C_CORAL)


static func _buoy(mb: RefCounted) -> void:
	mb.add_cylinder(Vector3(0, 0.10, 0), 0.24, 0.22, 0.16, 14, C_CORAL)
	mb.add_cylinder(Vector3(0, 0.19, 0), 0.228, 0.22, 0.06, 14, C_CREAM_L)
	mb.add_cylinder(Vector3(0, 0.27, 0), 0.13, 0.10, 0.10, 12, C_CORAL)
	mb.add_cylinder(Vector3(0, 0.48, 0), 0.022, 0.02, 0.36, 6, C_WOOD_D)
	mb.add_sphere(Vector3(0, 0.68, 0), 0.065, C_GLOW, 8, 4)
	mb.add_box(Vector3(0.10, 0.62, 0), Vector3(0.20, 0.12, 0.025), C_TEAL)
	# 水面小波纹座
	mb.add_cylinder(Vector3(0, 0.015, 0), 0.30, 0.30, 0.03, 14, C_TEAL_L)


static func _lamp(mb: RefCounted) -> void:
	mb.add_cylinder(Vector3(0, 0.07, 0), 0.19, 0.16, 0.14, 12, C_STONE)
	mb.add_cylinder(Vector3(0, 0.16, 0), 0.13, 0.11, 0.06, 12, C_STONE_L)
	mb.add_cylinder(Vector3(0, 0.68, 0), 0.065, 0.045, 1.02, 10, C_TEAL_D)
	mb.add_cylinder(Vector3(0, 0.24, 0), 0.10, 0.09, 0.08, 10, C_GOLD)
	mb.add_cylinder(Vector3(0, 1.22, 0), 0.24, 0.24, 0.05, 12, C_TEAL_D)
	mb.add_box(Vector3(0, 1.40, 0), Vector3(0.24, 0.30, 0.24), C_GLOW)
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			mb.add_box(Vector3(sx * 0.115, 1.40, sz * 0.115), Vector3(0.035, 0.32, 0.035), C_TEAL_D)
	mb.add_cylinder(Vector3(0, 1.63, 0), 0.21, 0.05, 0.16, 10, C_TEAL_D)
	mb.add_sphere(Vector3(0, 1.74, 0), 0.045, C_GOLD, 8, 4)
	# 小挂牌
	mb.add_box(Vector3(0.075, 1.02, 0.0), Vector3(0.03, 0.20, 0.24), C_CREAM_L)
	mb.add_sphere(Vector3(0.10, 1.03, 0.0), 0.045, C_CORAL, 7, 4)


static func _crate(mb: RefCounted) -> void:
	# 两只木箱
	mb.add_box(Vector3(-0.04, 0.19, 0.02), Vector3(0.56, 0.38, 0.52), C_WOOD)
	for i in 3:
		mb.add_box(Vector3(-0.04, 0.07 + 0.12 * i, 0.285), Vector3(0.56, 0.045, 0.03), C_WOOD_L)
		mb.add_box(Vector3(0.245, 0.07 + 0.12 * i, 0.02), Vector3(0.03, 0.045, 0.52), C_WOOD_D)
	mb.add_box(Vector3(0.06, 0.55, -0.06), Vector3(0.42, 0.32, 0.40), C_WOOD_L, 0.0, 0.28, 0.0)
	mb.add_box(Vector3(0.06, 0.55, -0.06), Vector3(0.36, 0.05, 0.44), C_WOOD, 0.0, 0.28, 0.0)
	# 花桶
	mb.add_cylinder(Vector3(-0.28, 0.18, 0.26), 0.12, 0.15, 0.28, 10, C_TEAL_L)
	mb.add_sphere(Vector3(-0.28, 0.40, 0.26), 0.14, C_LEAF, 8, 4)
	mb.add_sphere(Vector3(-0.33, 0.47, 0.26), 0.06, C_ROSE, 7, 4)
	mb.add_sphere(Vector3(-0.22, 0.46, 0.28), 0.055, C_GOLD, 7, 4)
	mb.add_sphere(Vector3(-0.28, 0.44, 0.34), 0.05, C_CREAM_L, 7, 4)


static func _rocks(mb: RefCounted) -> void:
	mb.add_sphere(Vector3(-0.02, 0.18, 0.0), 0.34, C_STONE, 9, 5, Vector3(1.15, 0.68, 0.95))
	mb.add_sphere(Vector3(-0.26, 0.13, 0.22), 0.22, C_STONE_D, 8, 4, Vector3(1.1, 0.72, 1.0))
	mb.add_sphere(Vector3(0.28, 0.12, -0.12), 0.22, C_STONE_L, 8, 4, Vector3(1.0, 0.70, 1.1))
	mb.add_sphere(Vector3(0.06, 0.30, -0.26), 0.17, C_STONE_D, 8, 4, Vector3(1.1, 0.75, 1.0))
	# 石缝里的草与小花
	mb.add_sphere(Vector3(-0.30, 0.28, -0.18), 0.11, C_LEAF, 8, 4, Vector3(1.2, 0.65, 1.0))
	mb.add_sphere(Vector3(0.30, 0.26, 0.24), 0.10, C_LEAF_L, 8, 4, Vector3(1.1, 0.65, 1.0))
	mb.add_sphere(Vector3(0.32, 0.32, 0.26), 0.045, C_GOLD, 7, 4)


static func _net_rack(mb: RefCounted) -> void:
	for sx in [-0.36, 0.36]:
		mb.add_box(Vector3(sx, 0.50, 0.0), Vector3(0.075, 1.0, 0.075), C_WOOD_D)
		mb.add_box(Vector3(sx, 0.04, 0.0), Vector3(0.16, 0.08, 0.30), C_WOOD)
	mb.add_box(Vector3(0, 0.94, 0.0), Vector3(0.90, 0.07, 0.07), C_WOOD)
	# 网绳（竖 4 + 横 3），像晾晒的渔网
	for i in 4:
		var x: float = -0.27 + 0.18 * i
		mb.add_box(Vector3(x, 0.66, 0.03), Vector3(0.022, 0.50, 0.022), C_CREAM_D)
	for i in 3:
		mb.add_box(Vector3(0, 0.48 + 0.17 * i, 0.035), Vector3(0.68, 0.022, 0.022), C_CREAM_D)
	# 网上的浮子
	var cols: Array = [C_CORAL, C_CREAM_L, C_TEAL_L, C_CORAL]
	for i in 4:
		mb.add_sphere(Vector3(-0.27 + 0.18 * i, 0.46, 0.09), 0.075, cols[i], 8, 4)
	# 旁挂救生圈
	mb.add_cylinder(Vector3(0.36, 0.62, 0.12), 0.15, 0.15, 0.055, 14, C_CORAL, "z")
	mb.add_cylinder(Vector3(0.36, 0.62, 0.14), 0.085, 0.085, 0.06, 14, C_BG_HOLE, "z")
	mb.add_cylinder(Vector3(0.36, 0.62, 0.175), 0.15, 0.15, 0.025, 14, C_CREAM_L, "z")
	mb.add_cylinder(Vector3(0.36, 0.62, 0.195), 0.085, 0.085, 0.03, 14, C_BG_HOLE, "z")


const C_BG_HOLE := Color("4f6b58")


static func _bridge(mb: RefCounted) -> void:
	# 石拱桥：2×1 占格跨水，视觉向两端石岸略作延伸。
	var cx: float = 0.5
	var segs: int = 8
	for i in segs:
		var t: float = (float(i) + 0.5) / float(segs)
		var a: float = PI * t
		var px: float = cx - cos(a) * 0.95
		var py: float = 0.10 + sin(a) * 0.50
		var ang: float = PI * 0.5 - a
		var col: Color = C_STONE_L if i % 2 == 0 else C_STONE
		mb.add_box(Vector3(px, py, 0.0), Vector3(0.40, 0.17, 0.88), col, 0.0, 0.0, ang)
	# 两侧桥台
	for sx in [-0.66, 0.66]:
		mb.add_box(Vector3(cx + sx, 0.20, 0.0), Vector3(0.44, 0.40, 0.92), C_STONE_D)
	# 桥面（沿拱顶曲线 7 块石板）
	for i in 7:
		var t: float = (float(i) + 0.5) / 7.0
		var px: float = cx + lerpf(-0.90, 0.90, t)
		var q: float = (px - cx) / 0.95
		var py: float = 0.66 + 0.05 * sqrt(maxf(0.0, 1.0 - q * q))
		mb.add_box(Vector3(px, py, 0.0), Vector3(0.29, 0.10, 0.90), C_STONE_L if i % 2 == 0 else C_STONE)
		# 栏杆小柱
		for sz in [-0.40, 0.40]:
			mb.add_box(Vector3(px, py + 0.16, sz), Vector3(0.075, 0.22, 0.075), C_STONE)
	# 栏杆扶手（两段斜向，近似拱形）
	for sz in [-0.40, 0.40]:
		mb.add_box(Vector3(cx - 0.46, 0.88, sz), Vector3(0.84, 0.06, 0.075), C_STONE_L, 0, 0, -0.30)
		mb.add_box(Vector3(cx + 0.46, 0.88, sz), Vector3(0.84, 0.06, 0.075), C_STONE_L, 0, 0, 0.30)
	# 水面桥墩装饰石
	for sx in [-0.78, 0.78]:
		mb.add_sphere(Vector3(cx + sx, 0.12, 0.30), 0.16, C_STONE, 9, 5, Vector3(1.0, 0.7, 1.0))
		mb.add_sphere(Vector3(cx + sx, 0.10, -0.28), 0.13, C_STONE_D, 9, 5, Vector3(1.0, 0.7, 1.0))
