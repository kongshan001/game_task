extends Control
# 《屿光拼筑》HUD：单 Control + _draw() 自绘（米色纸卡 + 陶土橙 + 海青 + 暖金）。
# 标题 / 关卡图鉴 / 游玩 HUD / 完工结算 / 暂停与操作说明 / toast 全部在这里；命中区每次 _draw 刷新。

const PieceFactory = preload("res://scripts/piece_factory.gd")

const SANS := ["PingFang SC", "Hiragino Sans GB", "Noto Sans SC", "Microsoft YaHei", "sans-serif"]
const SERIF := ["Songti SC", "Noto Serif SC", "STSong", "SimSun", "serif"]

const C_INK := Color("3d382f")
const C_MUTED := Color("7b7263")
const C_CARD := Color("fbf7ee")
const C_CARD_B := Color("e2d7c2")
const C_TERRA := Color("d8784b")
const C_TEAL := Color("3f8f8a")
const C_GOLD := Color("e9b85e")
const C_GOLD_D := Color("8a5f1e")
const C_GOOD := Color("3f8a5f")
const C_BAD := Color("b34a3a")
const C_WARN := Color("b07722")
const C_TRACK := Color("e9e0ce")
const C_DIM := Color(0.969, 0.945, 0.902, 0.62)

var sim: RefCounted
var modal: String = ""            # "" | "help" | "worlds"
var paused: bool = false
var toast_text: String = ""
var toast_kind: String = "info"
var toast_t: float = 0.0
var flash: float = 0.0
var _pop_text: String = ""
var _pop_t: float = 0.0

var _font: SystemFont
var _font_b: SystemFont
var _font_title: SystemFont
var _glow_tex: ImageTexture
var _sb_cache: Dictionary = {}
var _tw_cache: Dictionary = {}
var _regs: Array = []             # [[name, Rect2], ...] 绘制顺序


func setup(sim_ref: RefCounted) -> void:
	sim = sim_ref
	_font = SystemFont.new()
	_font.font_names = PackedStringArray(SANS)
	_font.allow_system_fallback = true
	_font_b = SystemFont.new()
	_font_b.font_names = PackedStringArray(SANS)
	_font_b.font_weight = 700
	_font_b.allow_system_fallback = true
	_font_title = SystemFont.new()
	_font_title.font_names = PackedStringArray(SERIF)
	_font_title.font_weight = 700
	_font_title.allow_system_fallback = true
	_glow_tex = _make_glow_tex()
	position = Vector2.ZERO
	size = Vector2(1280, 720)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


# 标题背景暖光：一次全屏贴图（替代 5 次大圆 alpha 叠加，Intel HD 6000 上省 fillrate）
func _make_glow_tex() -> ImageTexture:
	var size: int = 96
	var img: Image = Image.create(size, size, false, Image.FORMAT_RGBA8)
	for y in size:
		for x in size:
			var dx: float = (float(x) + 0.5) / float(size) * 2.0 - 1.0
			var dy: float = (float(y) + 0.5) / float(size) * 2.0 - 1.0
			var r: float = sqrt(dx * dx + dy * dy)
			var a: float = clampf(1.0 - r, 0.0, 1.0)
			a = a * a * 0.16
			img.set_pixel(x, y, Color(1.0, 0.95, 0.80, a))
	return ImageTexture.create_from_image(img)


func set_toast(text: String, kind: String = "info", dur: float = 2.2) -> void:
	toast_text = text
	toast_kind = kind
	toast_t = dur


func pop_score(text: String) -> void:
	_pop_text = text
	_pop_t = 0.9


func clear_pop() -> void:
	_pop_t = 0.0


func tick(delta: float) -> void:
	toast_t = maxf(0.0, toast_t - delta)
	_pop_t = maxf(0.0, _pop_t - delta)
	flash = maxf(0.0, flash - delta * 3.5)


func hit_test(p: Vector2) -> String:
	for i in range(_regs.size() - 1, -1, -1):
		var entry: Array = _regs[i]
		var r: Rect2 = entry[1]
		if r.has_point(p):
			return str(entry[0])
	return ""


func _reg(name: String, r: Rect2) -> void:
	_regs.append([name, r])


# ── 绘图基础 ──────────────────────────────────────────────────────
func _sb(color: Color, radius: int, border: Color = Color(0, 0, 0, 0), bw: int = 0) -> StyleBoxFlat:
	var key: String = "%s|%d|%s|%d" % [color.to_html(true), radius, border.to_html(true), bw]
	if _sb_cache.has(key):
		return _sb_cache[key]
	var s := StyleBoxFlat.new()
	s.bg_color = color
	s.set_corner_radius_all(radius)
	if bw > 0:
		s.border_color = border
		s.set_border_width_all(bw)
	_sb_cache[key] = s
	return s


func _rr(rect: Rect2, color: Color, radius: int = 14, border: Color = Color(0, 0, 0, 0), bw: int = 0, shadow: bool = true) -> void:
	if shadow:
		draw_style_box(_sb(Color(0.18, 0.13, 0.08, 0.16), radius), Rect2(rect.position + Vector2(0, 4), rect.size))
	draw_style_box(_sb(color, radius, border, bw), rect)


func _font_of(bold: bool, title: bool) -> Font:
	if title:
		return _font_title
	return _font_b if bold else _font


func _tw(text: String, size: int, bold: bool = true, title: bool = false) -> float:
	var key: String = "%s|%d|%d|%d" % [text, size, 1 if bold else 0, 1 if title else 0]
	if _tw_cache.has(key):
		return float(_tw_cache[key])
	var w: float = _font_of(bold, title).get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	_tw_cache[key] = w
	return w


func _txt(pos: Vector2, text: String, size: int, color: Color, bold: bool = true, title: bool = false) -> void:
	draw_string(_font_of(bold, title), pos, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, color)


func _tc(center: Vector2, text: String, size: int, color: Color, bold: bool = true, title: bool = false) -> void:
	var w: float = _tw(text, size, bold, title)
	_txt(Vector2(center.x - w * 0.5, center.y + float(size) * 0.36), text, size, color, bold, title)


func _tr(right_x: float, baseline_y: float, text: String, size: int, color: Color, bold: bool = true) -> void:
	_txt(Vector2(right_x - _tw(text, size, bold), baseline_y), text, size, color, bold)


func _with_a(c: Color, a: float) -> Color:
	return Color(c.r, c.g, c.b, c.a * a)


func _pill(x: float, y: float, text: String, size: int, fg: Color, bg: Color, pad_x: float = 14.0, h: float = 32.0, border: Color = Color(0, 0, 0, 0), bw: int = 0, bold: bool = true, radius: int = 10) -> Rect2:
	var w: float = _tw(text, size, bold) + pad_x * 2.0
	var r := Rect2(x, y, w, h)
	_rr(r, bg, radius, border, bw, false)
	_txt(Vector2(x + pad_x, y + h * 0.5 + float(size) * 0.36), text, size, fg, bold)
	return r


func _cbtn(center_x: float, y: float, text: String, size: int, fg: Color, bg: Color, pad_x: float = 18.0, h: float = 36.0, border: Color = C_CARD_B, bw: int = 1, bold: bool = true, radius: int = 12) -> Rect2:
	var w: float = _tw(text, size, bold) + pad_x * 2.0
	var r := Rect2(center_x - w * 0.5, y, w, h)
	_rr(r, bg, radius, border, bw, true)
	_tc(Vector2(center_x, y + h * 0.5), text, size, fg, bold)
	return r


# 逐字换行（中文友好）。返回下一行的 baseline y。
func _para(x: float, baseline_y: float, text: String, size: int, color: Color, max_w: float, bold: bool = false, line_h: float = 17.0) -> float:
	var line: String = ""
	var y: float = baseline_y
	for i in text.length():
		var ch: String = text.substr(i, 1)
		if ch == "\n":
			_txt(Vector2(x, y), line, size, color, bold)
			line = ""
			y += line_h
			continue
		var cand: String = line + ch
		if _tw(cand, size, bold) > max_w and line != "":
			_txt(Vector2(x, y), line, size, color, bold)
			line = ch
			y += line_h
		else:
			line = cand
	if line != "":
		_txt(Vector2(x, y), line, size, color, bold)
		y += line_h
	return y


func _bar(rect: Rect2, frac: float, fill: Color, radius: int = 7) -> void:
	draw_style_box(_sb(C_TRACK, radius), rect)
	var f: float = clampf(frac, 0.0, 1.0)
	if f > 0.0:
		draw_style_box(_sb(fill, radius), Rect2(rect.position, Vector2(maxf(float(rect.size.y), rect.size.x * f), rect.size.y)))


# ── 总入口 ────────────────────────────────────────────────────────
func _draw() -> void:
	_regs.clear()
	var m: String = str(sim.mode)
	match m:
		"title":
			_draw_title()
		"play":
			_draw_play()
		"complete":
			_draw_complete()
		_:
			_draw_play()
	if paused:
		_draw_help_card(true)
	elif modal == "help":
		_draw_help_card(false)
	elif modal == "worlds":
		_draw_worlds_card()
	if not paused and modal == "":
		_draw_toast()
	if flash > 0.0:
		draw_rect(Rect2(0, 0, 1280, 720), Color(1.0, 0.93, 0.72, 0.22 * flash))


# ── 标题 ──────────────────────────────────────────────────────────
func _draw_title() -> void:
	# 柔和底光圈（纸面暖光：单张径向贴图，限制覆盖面积省 fillrate）
	draw_texture_rect(_glow_tex, Rect2(180, -60, 920, 920), false)
	_tc(Vector2(640, 96), "屿光拼筑", 74, C_INK, true, true)
	_tc(Vector2(640, 150), "I S L E T   L I G H T", 14, C_GOLD_D, true)
	_tc(Vector2(640, 186), "三座小屿 · 把积木一块块拼回晨光里", 17, C_MUTED, false)

	var cw: float = 296.0
	var gap: float = 22.0
	var x0: float = (1280.0 - (cw * 3.0 + gap * 2.0)) * 0.5
	var cy: float = 218.0
	var ch: float = 190.0
	for i in 3:
		var lv: Dictionary = sim.LEVELS[i]
		var unlocked: bool = sim.is_level_unlocked(i)
		var solved: bool = bool(sim.solved[i])
		var x: float = x0 + (cw + gap) * float(i)
		var r := Rect2(x, cy, cw, ch)
		var bg: Color = C_CARD if unlocked else Color("f2ecdf")
		var border: Color = C_GOLD if solved else (C_CARD_B if unlocked else Color("e4dccb"))
		_rr(r, bg, 18, border, 2 if solved else 1, true)
		_txt(Vector2(x + 22, cy + 40), str(lv["index_label"]), 18, C_GOLD if unlocked else C_MUTED, true)
		var st_text: String = "已唤醒" if solved else ("可拼筑" if unlocked else "未解锁")
		var st_fg: Color = C_GOOD if solved else (C_TERRA if unlocked else C_MUTED)
		var st_bg: Color = Color("e7f1e4") if solved else (Color("fbeadf") if unlocked else Color("ebe5d8"))
		var pw: float = _tw(st_text, 11, true) + 20.0
		_pill(x + cw - 18 - pw, cy + 22, st_text, 11, st_fg, st_bg, 10.0, 24.0, st_fg, 0, true, 8)
		_txt(Vector2(x + 22, cy + 86), str(lv["name"]), 27, C_INK if unlocked else Color("6f675b"), true, true)
		_txt(Vector2(x + 22, cy + 110), str(lv["tagline"]), 12, C_MUTED, false)
		_para(x + 22, cy + 134, str(lv["objective"]), 12, C_MUTED if unlocked else Color("9a9182"), cw - 44.0, false, 17.0)
		if unlocked:
			_txt(Vector2(x + 22, cy + ch - 16), "点击进入这一屿" if not solved else "点击再拼一次", 12, C_TEAL, true)
			_reg("level:%d" % i, r)

	# 主按钮
	var pr := _cbtn(640.0, 446.0, "开始拼筑", 24, Color("fff9ee"), C_TERRA, 46.0, 58.0, Color("b65c38"), 2, true, 18)
	_reg("start", pr)
	_tc(Vector2(640, 522), "Enter / 空格 / 点击 · 或直接点上面的一座小屿", 12, C_MUTED, false)

	var hr := _cbtn(640.0, 540.0, "操作说明", 14, C_INK, C_CARD, 22.0, 34.0, C_CARD_B, 1, true, 12)
	_reg("help", hr)

	# 底部操作条
	var hint: String = "左键 移动 / 放置 · Q/E 旋转 · Tab 换块 · Z 撤销 · 右键拖拽 环绕 · 滚轮 缩放 · 中键 平移"
	var hw: float = _tw(hint, 12, false) + 44.0
	_rr(Rect2(640.0 - hw * 0.5, 614.0, hw, 38.0), _with_a(C_CARD, 0.9), 19, C_CARD_B, 1, false)
	_tc(Vector2(640, 633), hint, 12, C_MUTED, false)
	_tc(Vector2(640, 690), "原创程序化 3D 美术 · 代码合成音效 · Godot 4.6 GL Compatibility · 1280×720", 11, Color("988f7f"), false)


# ── 游玩中 ────────────────────────────────────────────────────────
func _draw_play() -> void:
	var lv: Dictionary = sim.level_data()
	# 顶部标题签
	var title: String = "屿光拼筑 · ISLET LIGHT"
	var tw: float = _tw(title, 14, true) + 34.0
	_rr(Rect2(640.0 - tw * 0.5, 12.0, tw, 30.0), _with_a(C_CARD, 0.88), 15, C_CARD_B, 1, false)
	_tc(Vector2(640, 27), title, 14, C_INK, true)

	# 左上：关卡卡
	var lr := Rect2(24, 18, 372, 126)
	_rr(lr, _with_a(C_CARD, 0.94), 16, C_CARD_B, 1, true)
	_txt(Vector2(44, 50), "%s · %s" % [str(lv["index_label"]), str(lv["name"])], 22, C_INK, true)
	_tr(376, 50, str(lv["tagline"]), 11, C_MUTED, false)
	_para(44, 74, str(lv["objective"]), 12, C_MUTED, 332.0, false, 17.0)
	var prog: float = sim.progress()
	_bar(Rect2(44, 102, 240, 8), prog, C_TEAL, 4)
	_tr(376, 112, "归位 %d / %d · %d%%" % [int(sim.matched_count), sim.slots.size(), int(sim.completion_pct())], 12, C_TEAL, true)

	# 右上：回合 / 状态
	var tr_rect := Rect2(1028, 18, 228, 104)
	_rr(tr_rect, _with_a(C_CARD, 0.94), 16, C_CARD_B, 1, true)
	_txt(Vector2(1048, 42), "回合 · TURNS", 11, C_MUTED, false)
	_txt(Vector2(1048, 86), str(sim.turns), 36, C_INK, true)
	var st_text: String = "完工" if sim.complete else "拼筑中"
	var st_fg: Color = C_GOOD if sim.complete else C_TERRA
	var sw: float = _tw(st_text, 12, true) + 20.0
	_pill(1236.0 - sw, 28.0, st_text, 12, st_fg, Color("e7f1e4") if sim.complete else Color("fbeadf"), 10.0, 26.0, st_fg, 0, true, 9)
	_tr(1236, 110, "已唤醒 %d / 3 屿 · 得分 %d" % [_awake_count(), int(sim.score)], 11, C_MUTED, false)

	# 左下：当前积木卡
	var piece: String = sim.selected_piece()
	var pr := Rect2(24, 558, 372, 138)
	_rr(pr, _with_a(C_CARD, 0.94), 16, C_CARD_B, 1, true)
	if piece != "":
		var sw2: Dictionary = PieceFactory.swatch(piece)
		var def: Dictionary = sim.piece_def(piece)
		_draw_swatch(Rect2(42, 574, 78, 78), sw2)
		_txt(Vector2(134, 600), str(def.get("name", piece)), 21, C_INK, true)
		var terr: String = str(def.get("terrain", "land"))
		_txt(Vector2(134, 620), "%d×%d 格 · %s" % [int(def["w"]), int(def["h"]), "水面" if terr == "water" else "陆地"], 11, C_MUTED, false)
		# 规则说明
		_txt(Vector2(42, 674), sim.rule_text(piece), 12, C_MUTED, false)
		# 预览状态行
		var pv: Dictionary = sim.preview()
		var line: String = ""
		var col: Color = C_INK
		if pv.is_empty():
			line = "朝向：%s · 按 Q / E 旋转" % sim.facing_name(sim.cursor_rot)
			col = C_MUTED
		else:
			match str(pv["status"]):
				"exact":
					line = "完美对接 · 朝向正确（+100）"
					col = C_GOOD
				"snap_wrong_rot":
					line = "锚点已吸附 · 还差 %d 步朝向（Q / E 旋转）" % int(pv["delta_rot"])
					col = C_WARN
				"legal_free":
					line = "位置合法 · 自由摆放（+25，不计完成度）"
					col = C_TEAL
				_:
					line = "不可放置：%s" % str(pv["reason"])
					col = C_BAD
		_txt(Vector2(42, 690), line, 13, col, true)
		_txt(Vector2(42, 668), "", 11, C_MUTED, false)
		# 朝向小字（右上角）
		_tr(378, 592, "当前朝向：%s" % sim.facing_name(sim.cursor_rot), 11, C_MUTED, false)
	else:
		_txt(Vector2(44, 618), "本屿积木已全部放下", 17, C_INK, true)
		_txt(Vector2(44, 646), "按 Z 可撤销重新调整；回到图鉴可切换小屿。", 12, C_MUTED, false)

	# 右下：得分卡
	var sr := Rect2(1004, 558, 252, 138)
	_rr(sr, _with_a(C_CARD, 0.94), 16, C_CARD_B, 1, true)
	_txt(Vector2(1024, 582), "得分 · SCORE", 11, C_MUTED, false)
	_tr(1236, 582, "自由摆放 %d" % int(sim.free_placements), 11, C_MUTED, false)
	_tr(1236, 632, str(sim.score), 40, C_INK, true)
	if _pop_t > 0.0:
		var a: float = clampf(_pop_t / 0.35, 0.0, 1.0)
		_txt(Vector2(1024, 618), _pop_text, 22, _with_a(C_GOLD_D, a), true)
	var bu := _cbtn(1078.0, 650.0, "撤销 Z", 13, C_INK, Color("f6f0e2"), 12.0, 32.0, C_CARD_B, 1, true, 10)
	_reg("undo", bu)
	var br := _cbtn(1186.0, 650.0, "重置 R", 13, C_INK, Color("f6f0e2"), 12.0, 32.0, C_CARD_B, 1, true, 10)
	_reg("reset", br)

	# 中下：快捷按钮 + 提示
	var labels: Array = [["视角复位 F", "cam_reset"], ["操作说明", "help"], ["关卡图鉴", "worlds"]]
	var widths: Array = []
	var total: float = 0.0
	for it in labels:
		var w: float = _tw(str(it[0]), 13, true) + 28.0
		widths.append(w)
		total += w
	total += 10.0 * float(labels.size() - 1)
	var bx: float = 640.0 - total * 0.5
	for i in labels.size():
		var bw: float = float(widths[i])
		var r := Rect2(bx, 662.0, bw, 34.0)
		_rr(r, _with_a(C_CARD, 0.92), 12, C_CARD_B, 1, true)
		_tc(Vector2(bx + bw * 0.5, 679.0), str(labels[i][0]), 13, C_INK, true)
		_reg(str(labels[i][1]), r)
		bx += bw + 10.0
	_tc(Vector2(640, 648), "左键 放置 · Q/E 旋转 · Tab 换块 · Z 撤销 · 右键拖拽 环绕 · 滚轮 缩放", 12, C_MUTED, false)

	# 自由摆放卡住提示
	if not sim.complete and sim.selected_slot < 0 and sim.placed.size() >= sim.slots.size():
		var msg: String = "有 %d 块是自由摆放 · 按 Z 撤销后归位到蓝图" % int(sim.free_placements)
		var mw: float = _tw(msg, 14, true) + 40.0
		_rr(Rect2(640.0 - mw * 0.5, 150.0, mw, 38.0), Color("fbf1dc"), 19, Color("e2c48f"), 1, true)
		_tc(Vector2(640, 169), msg, 14, C_WARN, true)


func _awake_count() -> int:
	var n: int = 0
	for v in sim.solved:
		if bool(v):
			n += 1
	return n


# ── 完工结算 ──────────────────────────────────────────────────────
func _draw_complete() -> void:
	draw_rect(Rect2(0, 0, 1280, 720), C_DIM)
	var lv: Dictionary = sim.level_data()
	var r := Rect2(356, 140, 568, 440)
	_rr(r, C_CARD, 24, C_GOLD, 2, true)
	var cw: float = _tw("完工 · COMPLETE", 13, true) + 34.0
	_pill(640.0 - cw * 0.5, 164.0, "完工 · COMPLETE", 13, C_GOLD_D, Color("f8e8c2"), 17.0, 30.0, C_GOLD, 1, true, 15)
	_tc(Vector2(640, 244), str(lv["name"]), 40, C_INK, true, true)
	_tc(Vector2(640, 278), str(lv["wake_line"]), 15, C_MUTED, false)
	draw_line(Vector2(410, 298), Vector2(870, 298), C_CARD_B, 1.0)

	# 2×2 统计
	var cols: Array = [410.0, 660.0]
	var rows_y: Array = [334.0, 386.0]
	_txt(Vector2(cols[0], rows_y[0]), "得分", 12, C_MUTED, false)
	_txt(Vector2(cols[0], rows_y[0] + 30), str(sim.score), 30, C_INK, true)
	_txt(Vector2(cols[0] + 78, rows_y[0] + 28), "归位 %d×100 · 完工 +%d" % [int(sim.matched_count), int(sim.completion_bonus) - (100 if sim.perfect else 0)], 11, C_MUTED, false)
	_txt(Vector2(cols[1], rows_y[0]), "回合", 12, C_MUTED, false)
	_txt(Vector2(cols[1], rows_y[0] + 30), str(sim.turns), 30, C_INK, true)
	_txt(Vector2(cols[0], rows_y[1]), "用时", 12, C_MUTED, false)
	_txt(Vector2(cols[0], rows_y[1] + 30), "%.1f s" % float(sim.level_time), 26, C_INK, true)
	_txt(Vector2(cols[1], rows_y[1]), "评价", 12, C_MUTED, false)
	if bool(sim.perfect):
		_txt(Vector2(cols[1], rows_y[1] + 30), "完美无瑕 +100", 24, C_GOOD, true)
	else:
		_txt(Vector2(cols[1], rows_y[1] + 30), "自由摆放 %d 处" % int(sim.free_placements), 24, C_WARN, true)

	# 已唤醒进度
	var dots_x0: float = 520.0
	_txt(Vector2(410, 462), "已唤醒 %d / 3 屿" % _awake_count(), 13, C_INK, true)
	for i in 3:
		var cx: float = dots_x0 + 32.0 * float(i)
		draw_circle(Vector2(cx, 457), 8.0, C_GOLD if bool(sim.solved[i]) else Color("e5dbc8"))
		if bool(sim.solved[i]):
			draw_circle(Vector2(cx, 457), 3.5, Color("fff7e6"))

	# 按钮
	var has_next: bool = int(sim.level_index) + 1 < sim.LEVELS.size()
	var labels: Array = []
	var names: Array = []
	if has_next:
		var nxt: Dictionary = sim.LEVELS[int(sim.level_index) + 1]
		labels.append("下一屿 · %s" % str(nxt["name"]))
		names.append("next")
	else:
		labels.append("回到图鉴")
		names.append("worlds")
	labels.append("再拼一次")
	names.append("replay")
	labels.append("回到图鉴")
	names.append("title")
	var widths: Array = []
	var total: float = 0.0
	for i in labels.size():
		var fs: int = 16 if i == 0 else 14
		var w: float = _tw(str(labels[i]), fs, true) + 36.0
		widths.append(w)
		total += w
	total += 12.0 * float(labels.size() - 1)
	var bx: float = 640.0 - total * 0.5
	for i in labels.size():
		var bw: float = float(widths[i])
		var fs2: int = 16 if i == 0 else 14
		var bg: Color = C_TERRA if i == 0 else Color("f6f0e2")
		var fg: Color = Color("fff9ee") if i == 0 else C_INK
		var bd: Color = Color("b65c38") if i == 0 else C_CARD_B
		var rr := Rect2(bx, 500.0, bw, 48.0)
		_rr(rr, bg, 14, bd, 1, true)
		_tc(Vector2(bx + bw * 0.5, 524.0), str(labels[i]), fs2, fg, true)
		_reg(str(names[i]), rr)
		bx += bw + 12.0
	_tc(Vector2(640, 566), "按 Enter 继续 · R 再拼一次 · Esc 回到图鉴", 11, C_MUTED, false)


# ── 暂停 / 操作说明 ────────────────────────────────────────────────
func _draw_help_card(is_paused: bool) -> void:
	draw_rect(Rect2(0, 0, 1280, 720), C_DIM)
	var r := Rect2(296, 78, 688, 564)
	_rr(r, C_CARD, 22, C_CARD_B, 1, true)
	_txt(Vector2(336, 126), "已暂停 · 拼筑指南" if is_paused else "操作说明 · 拼筑指南", 26, C_INK, true)
	_txt(Vector2(336, 150), "《屿光拼筑》· 3D 建筑拼接", 12, C_MUTED, false)
	if not is_paused:
		var xr := Rect2(928, 100, 32, 32)
		_rr(xr, Color("f3ecde"), 10, C_CARD_B, 1, false)
		_tc(Vector2(944, 116), "×", 18, C_INK, true)
		_reg("close_help", xr)

	var rows: Array = [
		["左键 / 空格", "把当前积木放到光标处（在蓝图上就归位）"],
		["Q / E", "逆时针 / 顺时针旋转 90°（吸附后看提示还差几步）"],
		["Tab / Shift+Tab", "切换下一块 / 上一块未归位积木"],
		["Z / R", "撤销上一块 / 重置本屿"],
		["右键拖拽 / 滚轮", "环绕镜头 / 缩放（F 复位，中键或 Shift+右键平移）"],
		["1 / 2 / 3 · Esc", "切换已解锁的小屿 · 暂停 / 关闭面板"],
	]
	var y: float = 182.0
	for row in rows:
		var kt: String = str(row[0])
		var kw: float = maxf(112.0, _tw(kt, 12, true) + 26.0)
		_rr(Rect2(336, y - 15, kw, 24), Color("f3ecde"), 8, C_CARD_B, 1, false)
		_tc(Vector2(336 + kw * 0.5, y - 3), kt, 12, C_INK, true)
		_txt(Vector2(336 + kw + 14, y + 2), str(row[1]), 13, C_INK, false)
		y += 32.0

	draw_line(Vector2(336, 392), Vector2(944, 392), C_CARD_B, 1.0)
	_txt(Vector2(336, 418), "拼筑规则", 15, C_INK, true)
	var rules: Array = [
		"· 地形：积木只能放在对应地形（陆地 / 水面），不能与已放积木或石基重叠。",
		"· 连接：除浮标外都要挨着已有积木或石基；栈桥要接岸；灯塔要贴岸；拱桥两端都要接岸或石台。",
		"· 归位：光标靠近蓝图锚点会自动吸附；转对朝向 = 完美归位，+100 并计入完成度。",
		"· 自由：位置合法但不在蓝图 = 自由摆放，+25 但不计完成度，可按 Z 撤销重放。",
		"· 完工：蓝图全部完美归位 +200；零自由摆放且零撤销再 +100。回合越少越漂亮。",
	]
	var ry: float = 444.0
	for rr in rules:
		ry = _para(336, ry, str(rr), 12, C_MUTED, 608.0, false, 18.0) + 3.0

	if is_paused:
		var labels: Array = [["继续拼筑", "resume", true], ["重置本屿 R", "pause_restart", false], ["回到标题", "pause_title", false]]
		var widths: Array = []
		var total: float = 0.0
		for it in labels:
			var w: float = _tw(str(it[0]), 15, true) + 34.0
			widths.append(w)
			total += w
		total += 12.0 * float(labels.size() - 1)
		var bx: float = 640.0 - total * 0.5
		for i in labels.size():
			var bw: float = float(widths[i])
			var pri: bool = bool(labels[i][2])
			var rr2 := Rect2(bx, 588.0, bw, 42.0)
			_rr(rr2, C_TERRA if pri else Color("f6f0e2"), 13, Color("b65c38") if pri else C_CARD_B, 1, true)
			_tc(Vector2(bx + bw * 0.5, 609.0), str(labels[i][0]), 15, Color("fff9ee") if pri else C_INK, true)
			_reg(str(labels[i][1]), rr2)
			bx += bw + 12.0
	else:
		var cr := _cbtn(640.0, 592.0, "知道了", 15, Color("fff9ee"), C_TERRA, 34.0, 38.0, Color("b65c38"), 1, true, 12)
		_reg("close_help", cr)


# ── 关卡图鉴 ──────────────────────────────────────────────────────
func _draw_worlds_card() -> void:
	draw_rect(Rect2(0, 0, 1280, 720), C_DIM)
	var r := Rect2(336, 104, 608, 500)
	_rr(r, C_CARD, 22, C_CARD_B, 1, true)
	_txt(Vector2(372, 152), "小屿图鉴", 26, C_INK, true)
	_txt(Vector2(372, 176), "已唤醒 %d / 3 屿 · 点击已解锁的小屿前往" % _awake_count(), 12, C_MUTED, false)
	var xr := Rect2(894, 122, 32, 32)
	_rr(xr, Color("f3ecde"), 10, C_CARD_B, 1, false)
	_tc(Vector2(910, 138), "×", 18, C_INK, true)
	_reg("close_worlds", xr)

	for i in 3:
		var lv: Dictionary = sim.LEVELS[i]
		var unlocked: bool = sim.is_level_unlocked(i)
		var solved: bool = bool(sim.solved[i])
		var y: float = 200.0 + 116.0 * float(i)
		var rr := Rect2(368, y, 544, 100)
		_rr(rr, Color("f7f1e5") if unlocked else Color("f1ebde"), 16, C_GOLD if solved else C_CARD_B, 2 if solved else 1, false)
		_txt(Vector2(390, y + 40), str(lv["index_label"]), 18, C_GOLD if unlocked else C_MUTED, true)
		_txt(Vector2(434, y + 42), str(lv["name"]), 23, C_INK if unlocked else Color("6f675b"), true)
		_txt(Vector2(434, y + 64), str(lv["tagline"]), 12, C_MUTED, false)
		_txt(Vector2(434, y + 84), str(lv["objective"]), 11, C_MUTED if unlocked else Color("9a9182"), false)
		var st_text: String = "已唤醒" if solved else ("可拼筑" if unlocked else "未解锁")
		var st_fg: Color = C_GOOD if solved else (C_TERRA if unlocked else C_MUTED)
		var sw: float = _tw(st_text, 11, true) + 20.0
		_pill(896.0 - sw, y + 14, st_text, 11, st_fg, Color("e7f1e4") if solved else (Color("fbeadf") if unlocked else Color("ebe5d8")), 10.0, 22.0, st_fg, 0, true, 8)
		if unlocked:
			var br := Rect2(820, y + 54, 76, 32)
			_rr(br, C_TEAL, 10, Color("2e6d6c"), 1, false)
			_tc(Vector2(858, y + 70), "前往", 13, Color("fff9ee"), true)
			_reg("level:%d" % i, br)
		else:
			_txt(Vector2(820, y + 74), "先唤醒上一屿", 11, C_MUTED, false)
	_tc(Vector2(640, 576), "Esc 关闭 · 解锁后按 1 / 2 / 3 也可直接切换", 11, C_MUTED, false)


# ── toast ─────────────────────────────────────────────────────────
func _draw_toast() -> void:
	if toast_t <= 0.0 or toast_text == "":
		return
	var a: float = clampf(toast_t / 0.25, 0.0, 1.0)
	var bg := C_CARD
	var bd := C_CARD_B
	var fg := C_INK
	match toast_kind:
		"bad":
			bg = Color("fbe9e4")
			bd = Color("e2a69c")
			fg = Color("a3402f")
		"ok":
			bg = Color("eef6ea")
			bd = Color("a9cf9f")
			fg = Color("2f6b47")
		"warn":
			bg = Color("fbf1dc")
			bd = Color("e2c48f")
			fg = Color("8a5f1e")
	var w: float = _tw(toast_text, 15, true) + 44.0
	var r := Rect2(640.0 - w * 0.5, 56.0, w, 38.0)
	draw_style_box(_sb(Color(0.18, 0.13, 0.08, 0.14 * a), 19), Rect2(r.position + Vector2(0, 3), r.size))
	draw_style_box(_sb(_with_a(bg, a), 19, _with_a(bd, a), 1), r)
	_tc(Vector2(640, 75), toast_text, 15, _with_a(fg, a), true)


# ── 积木缩略图 ────────────────────────────────────────────────────
func _draw_swatch(r: Rect2, sw: Dictionary) -> void:
	_rr(r, Color("f4ecdc"), 14, C_CARD_B, 1, false)
	var roof: Color = sw.get("roof", C_TERRA)
	var wall: Color = sw.get("wall", Color("f5ead0"))
	var accent: Color = sw.get("accent", C_TEAL)
	var cx: float = r.position.x + r.size.x * 0.5
	var by: float = r.position.y + r.size.y - 13.0
	match str(sw.get("kind", "house")):
		"house":
			draw_rect(Rect2(cx - 20, by - 24, 40, 24), wall)
			draw_colored_polygon(PackedVector2Array([Vector2(cx - 28, by - 24), Vector2(cx, by - 46), Vector2(cx + 28, by - 24)]), roof)
			draw_rect(Rect2(cx - 5, by - 16, 10, 16), accent)
			draw_rect(Rect2(cx + 10, by - 18, 7, 8), Color("ffd97d"))
		"tower":
			draw_rect(Rect2(cx - 13, by - 44, 26, 44), wall)
			draw_rect(Rect2(cx - 13, by - 36, 26, 6), accent)
			draw_rect(Rect2(cx - 13, by - 22, 26, 5), accent)
			draw_colored_polygon(PackedVector2Array([Vector2(cx - 19, by - 44), Vector2(cx, by - 56), Vector2(cx + 19, by - 44)]), roof)
			draw_rect(Rect2(cx - 4, by - 12, 8, 12), accent.darkened(0.2))
		"stall":
			draw_rect(Rect2(cx - 22, by - 20, 44, 20), wall)
			for i in 5:
				draw_rect(Rect2(cx - 25 + 10 * i, by - 38, 10, 16), roof if i % 2 == 0 else Color("fbf3e1"))
			draw_rect(Rect2(cx - 22, by - 22, 4, 22), accent.darkened(0.15))
			draw_rect(Rect2(cx + 18, by - 22, 4, 22), accent.darkened(0.15))
		"bench":
			draw_rect(Rect2(cx - 26, by - 18, 52, 6), roof)
			draw_rect(Rect2(cx - 26, by - 30, 52, 5), wall)
			draw_rect(Rect2(cx - 22, by - 12, 5, 12), accent)
			draw_rect(Rect2(cx + 17, by - 12, 5, 12), accent)
		"sign":
			draw_rect(Rect2(cx - 4, by - 30, 8, 30), accent)
			draw_rect(Rect2(cx - 20, by - 42, 40, 24), wall)
			draw_rect(Rect2(cx - 14, by - 36, 28, 4), roof)
			draw_rect(Rect2(cx - 10, by - 28, 20, 4), accent)
		"cart":
			draw_rect(Rect2(cx - 20, by - 30, 40, 16), wall)
			draw_colored_polygon(PackedVector2Array([Vector2(cx - 24, by - 30), Vector2(cx - 18, by - 42), Vector2(cx + 18, by - 42), Vector2(cx + 24, by - 30)]), roof)
			draw_circle(Vector2(cx - 13, by - 9), 8.0, accent)
			draw_circle(Vector2(cx + 13, by - 9), 8.0, accent)
			draw_circle(Vector2(cx - 13, by - 9), 3.0, wall)
			draw_circle(Vector2(cx + 13, by - 9), 3.0, wall)
		"pot":
			draw_colored_polygon(PackedVector2Array([Vector2(cx - 18, by - 22), Vector2(cx + 18, by - 22), Vector2(cx + 12, by), Vector2(cx - 12, by)]), roof)
			draw_rect(Rect2(cx - 20, by - 26, 40, 6), accent)
			draw_circle(Vector2(cx - 8, by - 34), 8.0, Color("72a660"))
			draw_circle(Vector2(cx + 8, by - 36), 9.0, Color("98c378"))
			draw_circle(Vector2(cx, by - 44), 6.0, Color("eaa5a0"))
		"tree":
			draw_rect(Rect2(cx - 4, by - 22, 8, 22), accent)
			draw_circle(Vector2(cx - 10, by - 30), 13.0, Color("72a660"))
			draw_circle(Vector2(cx + 10, by - 32), 14.0, Color("4f7f4e"))
			draw_circle(Vector2(cx, by - 42), 12.0, Color("98c378"))
		"dock":
			for i in 4:
				draw_rect(Rect2(cx - 26 + 13 * i, by - 16, 11, 5), roof if i % 2 == 0 else wall)
			draw_rect(Rect2(cx - 22, by - 11, 5, 11), accent)
			draw_rect(Rect2(cx + 17, by - 11, 5, 11), accent)
			draw_rect(Rect2(cx - 26, by - 19, 52, 3), accent)
		"boat":
			draw_colored_polygon(PackedVector2Array([Vector2(cx - 24, by - 14), Vector2(cx + 24, by - 14), Vector2(cx + 14, by), Vector2(cx - 14, by)]), wall)
			draw_rect(Rect2(cx - 2, by - 44, 4, 30), accent)
			draw_colored_polygon(PackedVector2Array([Vector2(cx + 3, by - 42), Vector2(cx + 20, by - 20), Vector2(cx + 3, by - 20)]), roof)
		"buoy":
			draw_rect(Rect2(cx - 12, by - 20, 24, 14), roof)
			draw_rect(Rect2(cx - 8, by - 26, 16, 6), wall)
			draw_rect(Rect2(cx - 2, by - 40, 4, 14), accent)
			draw_circle(Vector2(cx, by - 42), 4.0, Color("ffe08a"))
		"lamp":
			draw_rect(Rect2(cx - 3, by - 34, 6, 34), accent)
			draw_rect(Rect2(cx - 10, by - 50, 20, 16), Color("ffe08a"))
			draw_rect(Rect2(cx - 12, by - 54, 24, 4), roof)
			draw_rect(Rect2(cx - 9, by - 34, 18, 4), roof)
		"crate":
			draw_rect(Rect2(cx - 20, by - 26, 30, 26), wall)
			draw_line(Vector2(cx - 20, by - 26), Vector2(cx + 10, by), roof, 2.0)
			draw_line(Vector2(cx + 10, by - 26), Vector2(cx - 20, by), roof, 2.0)
			draw_rect(Rect2(cx + 4, by - 16, 18, 16), roof)
		"rocks":
			draw_circle(Vector2(cx - 8, by - 12), 15.0, wall)
			draw_circle(Vector2(cx + 13, by - 9), 11.0, roof)
			draw_circle(Vector2(cx + 4, by - 24), 8.0, accent)
		"net":
			draw_rect(Rect2(cx - 22, by - 40, 5, 40), accent)
			draw_rect(Rect2(cx + 17, by - 40, 5, 40), accent)
			draw_rect(Rect2(cx - 22, by - 40, 44, 4), accent)
			for i in 3:
				draw_line(Vector2(cx - 14 + 14 * i, by - 34), Vector2(cx - 14 + 14 * i, by - 8), wall, 2.0)
			for i in 2:
				draw_line(Vector2(cx - 18, by - 28 + 14 * i), Vector2(cx + 18, by - 28 + 14 * i), wall, 2.0)
			draw_circle(Vector2(cx - 10, by - 20), 4.0, roof)
			draw_circle(Vector2(cx + 8, by - 22), 4.0, roof)
		"bridge":
			draw_colored_polygon(PackedVector2Array([Vector2(cx - 28, by - 20), Vector2(cx - 18, by - 36), Vector2(cx + 18, by - 36), Vector2(cx + 28, by - 20), Vector2(cx + 28, by - 12), Vector2(cx - 28, by - 12)]), wall)
			draw_rect(Rect2(cx - 30, by - 12, 60, 12), roof)
			draw_rect(Rect2(cx - 30, by - 44, 6, 20), accent)
			draw_rect(Rect2(cx + 24, by - 44, 6, 20), accent)
		_:
			draw_rect(Rect2(cx - 15, by - 28, 30, 28), wall)
