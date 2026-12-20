extends RefCounted
## S3b · B2「背包即护甲」纯视觉反馈层（T-20261219-012 · GTL v0.1.0）。
## 合同：docs/team/v0.1.0/S3a_art_brief.md §3.5 A/B/C/D/E。
##
## 约束：
##   - 0 新 hex：语义色全部取自 ui_theme.gd / items.gd 既有常量；
##   - 0 新节点 / 0 新贴图：画进既有 hud._draw / backpack_panel._draw / result_screen._draw / fx 池；
##   - 纯视觉：只有静态常量与静态绘制函数；不触碰 hurt_flash / 震屏 / 任何判定与数值。
## S4 接线：
##   - main.gd 命中路径 → apply_world_hit(fx, player.global_position, from_angle, destroyed)
##   - hud.gd _draw → draw_hud_toast(self, ev, t)
##   - backpack_panel.gd _draw（顺序：占用物品/选中 → draw_backpack_hit → draw_durability_pips →
##     draw_destroy_shards → draw_feedback_line → 详情卡；draw_half_labels / draw_bottom_tip 位置任意）
##     → draw_durability_pips 必须在 draw_backpack_hit 之后，否则 3px 命中框会盖住 (290,234) 的 CORAL 耐久点（V4）
##   - result_screen.gd _draw → draw_result_ledger / draw_result_items_header

const UI = preload("res://scripts/ui_theme.gd")
const ItemsScript = preload("res://scripts/items.gd")
const ItemArt = preload("res://scripts/item_art.gd")

# ── 色义表（P0-4 · 新增 0 hex，全部复用既有常量）──────────────────────────
#   挡下 = UI.MINT；损毁 / 受损耐久 = UI.CORAL；完整耐久 = UI.TEXT；
#   空耐久槽 / 迷你格空位 = UI.BORDER_SOFT；受伤红边只属于 HP 扣减（本模块不触碰）。
#   层序（重叠时）：命中 > 选中 > 稀有度 > 普通。

# ── 时段 / 节奏（§3.4 节奏）──────────────────────────────────────────────
const HIGHLIGHT_HOLD := 1.1
const HIGHLIGHT_FADE := 0.4
const HIGHLIGHT_TOTAL := 1.5
const TOAST_HOLD := 1.25
const TOAST_FADE := 0.25
const TOAST_TOTAL := 1.5
const DESTROY_SHATTER := 0.5
const DESTROY_FADE_TAIL := 0.25
const LEDGER_FADE_IN := 0.4
const FEEDBACK_DURATION := 1.5
const PULSE_HZ := 2.5
const PULSE_BASE := 0.40
const PULSE_AMP := 0.06

# ── A. 世界层（复用 fx 池）────────────────────────────────────────────────
const FLOAT_BLOCK_TEXT := "挡下"
const FLOAT_DESTROY_TEXT := "损毁"
const FLOAT_SIZE := 15
const FLOAT_BLOCK_OFFSET := Vector2(0, -26)
const FLOAT_DESTROY_OFFSET := Vector2(0, -46)
const ARC_RADIUS := 26.0
const ARC_SPREAD := 1.0
const ARC_WIDTH := 4.0
const ARC_DUR := 0.22
const RING_RADIUS := 30.0
const RING_WIDTH := 2.5
const RING_DUR := 0.30
const SHARD_COUNT := 8
const SHARD_SPEED := 160.0

# ── B. HUD 受击 toast（hud._draw 追加）────────────────────────────────────
const TOAST_RECT := Rect2(24, 566, 318, 44)
const TOAST_CUT := 8.0
const TOAST_FILL := Color(0.07, 0.065, 0.12, 0.94)
const TOAST_BORDER_W := 1.5
const MINI_ORIGIN := Vector2(38, 574)
const MINI_CELL := 6.0
const MINI_GAP := 2.0
const MINI_COLS := 6
const MINI_ROWS := 4
const MINI_OCC_ALPHA := 0.45
const MINI_DESTROY_OTHER_ALPHA := 0.55
const TOAST_ICON_RECT := Rect2(92, 577, 22, 22)
const TOAST_MAIN_POS := Vector2(122, 588)
const TOAST_MAIN_SIZE := 14
const TOAST_SUB_POS := Vector2(122, 603)
const TOAST_SUB_SIZE := 11
const TOAST_COMBO_RECT := Rect2(230, 570, 100, 18)
const TOAST_COMBO_SIZE := 12

# ── C. 背包面板（backpack_panel._draw 追加）────────────────────────────────
const OTHER_CELL_ALPHA := 0.28
const HIT_BORDER_W := 3.0
const HIT_TICK_LEN := 16.0
const HIT_TICK_W := 2.5
const HIT_TICK_GROW := 3.0
const HIT_CHAMFER := 8.0
const DUR_PIP_SIZE := 4.0
const DUR_PIP_GAP := 2.0
const DUR_PIP_MARGIN_X := 6.0
const DUR_PIP_BOTTOM := 10.0
const HALF_FRONT_POS := Vector2(258, 212)
const HALF_BACK_POS := Vector2(258, 360)
const HALF_SEP_FROM := Vector2(282, 319)
const HALF_SEP_TO := Vector2(720, 319)
const HALF_SEP_COLOR := Color(0.6, 0.58, 0.8, 0.30)
const BOTTOM_TIP_TEXT := "小提示：打开背包时世界暂停 · 受击半区：行 0–1 正 / 行 2–3 背"
const BOTTOM_TIP_POS := Vector2(282, 572)
const BOTTOM_TIP_SIZE := 12
const BOTTOM_TIP_COLOR := Color(0.62, 0.6, 0.76, 0.9)
const FEEDBACK_POS := Vector2(282, 604)
const FEEDBACK_SIZE := 15
const SHATTER_FRAME_W := 2.5
const SHATTER_LINE_W := 2.0
const SHATTER_LINE_LEN := 10.0
const DETAIL_DUR_POS := Vector2(870, 302)
const DETAIL_PIP_SIZE := 6.0
const DETAIL_PIP_GAP := 2.0
const DETAIL_PIP_RIGHT := 996.0
const DETAIL_PIP_Y := 292.0
const DETAIL_SEP_Y := 322.0
const DETAIL_TITLE_Y := 346.0
const DETAIL_BODY_Y := 368.0

# ── D. 结算「背包挡弹」账本（result_screen._draw 追加）─────────────────────
const LEDGER_RECT := Rect2(250, 496, 412, 60)
const LEDGER_CUT := 8.0
const LEDGER_FILL_ALPHA := 0.06
const LEDGER_BORDER_ALPHA := 0.40
const LEDGER_TITLE_POS := Vector2(264, 519)
const LEDGER_SUMMARY_RECT := Rect2(380, 503, 268, 22)
const LEDGER_SUMMARY_SIZE := 14
const LEDGER_LIST_POS := Vector2(264, 543)
const LEDGER_LIST_SIZE := 12
const LEDGER_ICON_SIZE := 18.0
const LEDGER_ICON_GAP := 4.0
const LEDGER_MAX_ITEMS := 2
const ITEMS_EXTRA_RECT := Rect2(480, 230, 182, 24)
const MAX_ITEM_ROWS := 6

# ── E. S4 接线用文案 / P2-1 参数 ───────────────────────────────────────────
const FIRST_RAID_ANNOUNCE_TEXT := "背包格会替你挡子弹 · 受击先打最靠边的物品格"
const FIRST_RAID_ANNOUNCE_DURATION := 3.2
const RAID_START_ANNOUNCE_DURATION := 3.2
const PACK_FLASH_DURATION := 0.15
const PACK_FLASH_DECAY := 6.67


# ─────────────────────────── 时间包络 ───────────────────────────

static func highlight_alpha(t: float) -> float:
	if t < 0.0 or t >= HIGHLIGHT_TOTAL:
		return 0.0
	if t <= HIGHLIGHT_HOLD:
		return 1.0
	return clampf(1.0 - (t - HIGHLIGHT_HOLD) / HIGHLIGHT_FADE, 0.0, 1.0)


static func toast_alpha(t: float) -> float:
	if t < 0.0 or t >= TOAST_TOTAL:
		return 0.0
	if t <= TOAST_HOLD:
		return 1.0
	return clampf(1.0 - (t - TOAST_HOLD) / TOAST_FADE, 0.0, 1.0)


static func ledger_alpha(t: float) -> float:
	if t <= 0.0:
		return 0.0
	var x := clampf(t / LEDGER_FADE_IN, 0.0, 1.0)
	return 1.0 - (1.0 - x) * (1.0 - x)


static func destroy_alpha(t: float) -> float:
	if t < 0.0 or t >= DESTROY_SHATTER:
		return 0.0
	return clampf((DESTROY_SHATTER - t) / DESTROY_FADE_TAIL, 0.0, 1.0)


static func hit_fill_alpha(t: float) -> float:
	return PULSE_BASE + PULSE_AMP * sin(TAU * PULSE_HZ * t)


# ─────────────────────────── A. 世界层 ───────────────────────────

## 挡下 / 损毁的世界层纯视觉调用（复用 fx 池，不触碰 hurt_flash / 震屏）。
## from_angle = (来源位置 − 玩家位置).angle()；sparks 朝来源方向（= −弹丸飞行方向）。
static func apply_world_hit(fx, player_pos: Vector2, from_angle: float, destroyed: bool) -> void:
	if fx == null:
		return
	fx.add_float(player_pos + FLOAT_BLOCK_OFFSET, FLOAT_BLOCK_TEXT, UI.MINT, FLOAT_SIZE)
	fx.add_arc(player_pos, from_angle, ARC_SPREAD, ARC_RADIUS, UI.MINT, ARC_WIDTH, ARC_DUR)
	if destroyed:
		fx.add_float(player_pos + FLOAT_DESTROY_OFFSET, FLOAT_DESTROY_TEXT, UI.CORAL, FLOAT_SIZE)
		fx.add_ring(player_pos, RING_RADIUS, UI.CORAL, RING_WIDTH, RING_DUR)
		fx.spawn_sparks(player_pos, Vector2.from_angle(from_angle), UI.CORAL, SHARD_COUNT, SHARD_SPEED)


# ─────────────────────────── B. HUD toast ───────────────────────────

static func mini_cell_rect(cx: int, cy: int) -> Rect2:
	return Rect2(
		MINI_ORIGIN + Vector2(float(cx) * (MINI_CELL + MINI_GAP), float(cy) * (MINI_CELL + MINI_GAP)),
		Vector2(MINI_CELL, MINI_CELL))


static func _cell_entry(cells: Array, cx: int, cy: int) -> Dictionary:
	for raw in cells:
		if not (raw is Dictionary):
			continue
		var e: Dictionary = raw
		var d: Vector2i = ItemsScript.dims(str(e.get("id", "")))
		if d.x <= 0:
			continue
		var ex := int(e.get("x", -99))
		var ey := int(e.get("y", -99))
		if cx >= ex and cx < ex + d.x and cy >= ey and cy < ey + d.y:
			return e
	return {}


## ev = {mode: "block"|"destroy", item_id, durability_before, durability_after,
##       hit_cell: Vector2i, cells: Array（当前/损毁前 layout，形如 inventory.entries）, combo: int}
## t = 距最新事件的秒数（新事件重置；损毁态优先；1.5s 后不再绘制）。
static func draw_hud_toast(canvas: CanvasItem, ev: Dictionary, t: float) -> void:
	var a := toast_alpha(t)
	if a <= 0.0 or ev.is_empty():
		return
	var destroyed := str(ev.get("mode", "block")) == "destroy"
	var accent: Color = UI.CORAL if destroyed else UI.MINT
	var item_id := str(ev.get("item_id", ""))
	var item: Dictionary = ItemsScript.get_item(item_id)
	var item_name := str(ev.get("name", str(item.get("name", item_id))))
	var hit_cell: Vector2i = ev.get("hit_cell", Vector2i.ZERO)
	var cells: Array = ev.get("cells", [])
	var combo := int(ev.get("combo", 1))
	# 面板
	var fill: Color = TOAST_FILL
	fill.a = TOAST_FILL.a * a
	UI.draw_panel(canvas, TOAST_RECT, fill, Color(accent.r, accent.g, accent.b, 0.85 * a), TOAST_CUT, TOAST_BORDER_W)
	# 6×4 迷你格
	for cy in range(MINI_ROWS):
		for cx in range(MINI_COLS):
			var col: Color = UI.BORDER_SOFT
			var entry := _cell_entry(cells, cx, cy)
			if cx == hit_cell.x and cy == hit_cell.y:
				col = accent
			elif not entry.is_empty():
				if destroyed:
					col = Color(UI.CORAL.r, UI.CORAL.g, UI.CORAL.b, MINI_DESTROY_OTHER_ALPHA)
				else:
					var it: Dictionary = ItemsScript.get_item(str(entry.get("id", "")))
					var rc: Color = ItemsScript.rarity_color(int(it.get("rarity", 0)))
					col = Color(rc.r, rc.g, rc.b, MINI_OCC_ALPHA)
			canvas.draw_rect(mini_cell_rect(cx, cy), Color(col.r, col.g, col.b, col.a * a), true)
	# 图标 + 主行 + 次行
	if item_id != "":
		ItemArt.draw_icon(canvas, item_id, TOAST_ICON_RECT, a)
	var main_text := "%s · %s" % [("损毁" if destroyed else "挡下"), item_name]
	UI.draw_text(canvas, TOAST_MAIN_POS, main_text, TOAST_MAIN_SIZE, Color(accent.r, accent.g, accent.b, a), true)
	var sub_text := ""
	if destroyed:
		sub_text = "耐久 %d→0 · 已从背包移除" % int(ev.get("durability_before", 1))
	else:
		sub_text = "耐久 %d→%d" % [int(ev.get("durability_before", 0)), int(ev.get("durability_after", 0))]
	UI.draw_text(canvas, TOAST_SUB_POS, sub_text, TOAST_SUB_SIZE, Color(UI.DIM.r, UI.DIM.g, UI.DIM.b, a))
	# 连挡
	if combo >= 2:
		UI.draw_text_right(canvas, TOAST_COMBO_RECT, "连挡 ×%d" % combo, TOAST_COMBO_SIZE, Color(UI.MINT.r, UI.MINT.g, UI.MINT.b, a), true)


# ─────────────────────────── C. 背包面板 ───────────────────────────

## 命中高亮（1.5s）：整件外包 3.0px MINT 切角边 + 角标 grow(3)/16/2.5；
## 扫描命中格填充 MINT(0.40±0.06·sin)；同件其余占格 MINT α 0.28·a；t≥1.5 不画。
## cell_rects = 该物品全部占格 rect；hit_cell_rect = 扫描到的第 1 格 rect。
static func draw_backpack_hit(canvas: CanvasItem, entry_rect: Rect2, hit_cell_rect: Rect2, cell_rects: Array, t: float) -> void:
	var a := highlight_alpha(t)
	if a <= 0.0:
		return
	for raw in cell_rects:
		var cr: Rect2 = raw
		if cr.is_equal_approx(hit_cell_rect):
			continue
		canvas.draw_colored_polygon(UI.chamfer_points(cr, HIT_CHAMFER), Color(UI.MINT.r, UI.MINT.g, UI.MINT.b, OTHER_CELL_ALPHA * a))
	canvas.draw_colored_polygon(UI.chamfer_points(hit_cell_rect, HIT_CHAMFER), Color(UI.MINT.r, UI.MINT.g, UI.MINT.b, hit_fill_alpha(t) * a))
	# 3.0px 外框：沿内缩 1.5px 的路径描 3px，使顶边 3 行像素落在 rect 内（V3 采样 y=175 为实心 MINT）
	var inset: Rect2 = entry_rect.grow(-HIT_BORDER_W * 0.5)
	canvas.draw_polyline(UI.closed_polyline(UI.chamfer_points(inset, HIT_CHAMFER)), Color(UI.MINT.r, UI.MINT.g, UI.MINT.b, a), HIT_BORDER_W, true)
	UI.draw_corner_ticks(canvas, entry_rect.grow(HIT_TICK_GROW), Color(UI.MINT.r, UI.MINT.g, UI.MINT.b, a), HIT_TICK_LEN, HIT_TICK_W)


## 耐久点（常显）：外包 rect 左下 (rect.x+6, rect.end.y−10)，4×4、间距 2；
## 完整 UI.TEXT；受损（current < maximum）剩余点 UI.CORAL；空槽 UI.BORDER。
static func draw_durability_pips(canvas: CanvasItem, entry_rect: Rect2, current: int, maximum: int) -> void:
	if maximum <= 0:
		return
	var origin := Vector2(entry_rect.position.x + DUR_PIP_MARGIN_X, entry_rect.end.y - DUR_PIP_BOTTOM)
	for i in range(maximum):
		var col: Color = UI.BORDER
		if i < current:
			col = UI.CORAL if current < maximum else UI.TEXT
		canvas.draw_rect(Rect2(origin + Vector2(float(i) * (DUR_PIP_SIZE + DUR_PIP_GAP), 0.0), Vector2(DUR_PIP_SIZE, DUR_PIP_SIZE)), col, true)


## 半区字标 + 行 1|2 分隔线（1px 线居中于 y=319.5 → 实占像素行 319，供 V5 采样）。
static func draw_half_labels(canvas: CanvasItem) -> void:
	UI.draw_text(canvas, HALF_FRONT_POS, "正", 11, UI.DIM, true)
	UI.draw_text(canvas, HALF_BACK_POS, "背", 11, UI.DIM, true)
	canvas.draw_line(HALF_SEP_FROM + Vector2(0.0, 0.5), HALF_SEP_TO + Vector2(0.0, 0.5), HALF_SEP_COLOR, 1.0)


## 底部提示行（替换 y=572 原句）。
static func draw_bottom_tip(canvas: CanvasItem) -> void:
	UI.draw_text(canvas, BOTTOM_TIP_POS, BOTTOM_TIP_TEXT, BOTTOM_TIP_SIZE, BOTTOM_TIP_COLOR)


static func block_feedback_text(item_name: String, before: int, after: int) -> String:
	return "挡下 · %s 耐久 %d→%d" % [item_name, before, after]


static func destroy_feedback_text(item_name: String) -> String:
	return "%s 损毁！" % item_name


static func feedback_alpha(t_left: float) -> float:
	return clampf(t_left / 0.3, 0.0, 1.0)


## 反馈行 (282, 604) 15px bold（复用 set_feedback，时长 1.5s；alpha 为末 0.3s 淡出后的值）。
static func draw_feedback_line(canvas: CanvasItem, text: String, color: Color, alpha := 1.0) -> void:
	if text == "" or alpha <= 0.0:
		return
	UI.draw_text(canvas, FEEDBACK_POS, text, FEEDBACK_SIZE, Color(color.r, color.g, color.b, alpha), true)


## 损毁碎裂（0.5s）：CORAL 2.5px 外框 + 8 条 45° 向外 10px 碎片线 + 原图标 α 0.8→0。
static func draw_destroy_shards(canvas: CanvasItem, entry_rect: Rect2, item_id: String, t: float) -> void:
	var a := destroy_alpha(t)
	if a <= 0.0:
		return
	var fade_icon := clampf(1.0 - t / DESTROY_SHATTER, 0.0, 1.0)
	if item_id != "":
		ItemArt.draw_icon(canvas, item_id, entry_rect.grow(-10.0), 0.8 * fade_icon)
	canvas.draw_polyline(UI.closed_polyline(UI.chamfer_points(entry_rect, HIT_CHAMFER)), Color(UI.CORAL.r, UI.CORAL.g, UI.CORAL.b, a), SHATTER_FRAME_W, true)
	var center := entry_rect.get_center()
	var reach := 6.0 + 30.0 * clampf(t / DESTROY_SHATTER, 0.0, 1.0)
	for i in range(8):
		var dir := Vector2.from_angle(float(i) * TAU / 8.0)
		var p0 := center + dir * reach
		var p1 := p0 + dir * SHATTER_LINE_LEN
		canvas.draw_line(p0, p1, Color(UI.CORAL.r, UI.CORAL.g, UI.CORAL.b, a), SHATTER_LINE_W, true)


## 详情卡耐久行：「耐久 a / b」(870,302) 12px DIM + 右缘 x=996、y=292..298 的 6×6 pips。
## 分隔线 y=322 / 说明 y=346 / 正文 y=368 由 caller 用 DETAIL_SEP_Y / DETAIL_TITLE_Y / DETAIL_BODY_Y 排。
static func draw_detail_durability(canvas: CanvasItem, current: int, maximum: int) -> void:
	UI.draw_text(canvas, DETAIL_DUR_POS, "耐久 %d / %d" % [current, maximum], 12, UI.DIM)
	if maximum <= 0:
		return
	var total_w := float(maximum) * DETAIL_PIP_SIZE + float(maximum - 1) * DETAIL_PIP_GAP
	var x0 := DETAIL_PIP_RIGHT - total_w
	for i in range(maximum):
		var col: Color = UI.BORDER
		if i < current:
			col = UI.CORAL if current < maximum else UI.TEXT
		canvas.draw_rect(Rect2(x0 + float(i) * (DETAIL_PIP_SIZE + DETAIL_PIP_GAP), DETAIL_PIP_Y, DETAIL_PIP_SIZE, DETAIL_PIP_SIZE), col, true)


# ─────────────────────────── D. 结算账本 ───────────────────────────

## b2 = {"blocked": int, "destroyed": [{"id","count","value"}]}；alpha = ledger_alpha(t)（0.4s ease-out）。
## 成功 / 失败两屏同一账本带。值缺失时 value = 单价 × 数量。
static func draw_result_ledger(canvas: CanvasItem, b2: Dictionary, alpha := 1.0) -> void:
	var a := clampf(alpha, 0.0, 1.0)
	if a <= 0.0:
		return
	var blocked := int(b2.get("blocked", 0))
	var destroyed: Array = b2.get("destroyed", [])
	var m := destroyed.size()
	var mint_c := Color(UI.MINT.r, UI.MINT.g, UI.MINT.b, a)
	var coral_c := Color(UI.CORAL.r, UI.CORAL.g, UI.CORAL.b, a)
	var dim_c := Color(UI.DIM.r, UI.DIM.g, UI.DIM.b, a)
	# 账本带
	UI.draw_panel(canvas, LEDGER_RECT, Color(UI.MINT.r, UI.MINT.g, UI.MINT.b, LEDGER_FILL_ALPHA * a),
		Color(UI.MINT.r, UI.MINT.g, UI.MINT.b, LEDGER_BORDER_ALPHA * a), LEDGER_CUT, 1.0)
	# 标题
	UI.draw_text(canvas, LEDGER_TITLE_POS, "背包挡弹", 12, mint_c, true)
	# 摘要：右对齐「挡下 N 发 · 损毁 M 件」（0 值用 DIM）
	var s1 := "挡下 %d 发" % blocked
	var s2 := " · "
	var s3 := "损毁 %d 件" % m
	var w1 := UI.text_size(s1, LEDGER_SUMMARY_SIZE, true).x
	var w2 := UI.text_size(s2, LEDGER_SUMMARY_SIZE, true).x
	var w3 := UI.text_size(s3, LEDGER_SUMMARY_SIZE, true).x
	var sx := LEDGER_SUMMARY_RECT.end.x - (w1 + w2 + w3)
	var sy := LEDGER_SUMMARY_RECT.position.y + LEDGER_SUMMARY_RECT.size.y * 0.5 + float(LEDGER_SUMMARY_SIZE) * 0.36
	UI.draw_text(canvas, Vector2(sx, sy), s1, LEDGER_SUMMARY_SIZE, mint_c if blocked > 0 else dim_c, true)
	UI.draw_text(canvas, Vector2(sx + w1, sy), s2, LEDGER_SUMMARY_SIZE, dim_c, true)
	UI.draw_text(canvas, Vector2(sx + w1 + w2, sy), s3, LEDGER_SUMMARY_SIZE, coral_c if m > 0 else dim_c, true)
	# 损毁列表
	if m == 0:
		var empty_text := "本局背包没有替你挡下子弹" if blocked == 0 else "本局没有物品被击毁"
		UI.draw_text(canvas, LEDGER_LIST_POS, empty_text, LEDGER_LIST_SIZE, dim_c)
		return
	var max_x := LEDGER_RECT.end.x - 12.0
	var icon_y := LEDGER_LIST_POS.y - 15.0
	var x := LEDGER_LIST_POS.x
	var shown := 0
	for i in range(destroyed.size()):
		var d: Dictionary = destroyed[i]
		var id := str(d.get("id", ""))
		var item: Dictionary = ItemsScript.get_item(id)
		var count := int(d.get("count", 1))
		var value := int(d.get("value", int(item.get("value", 0)) * count))
		var entry_text := "%s ×%d（%d 回响）" % [str(item.get("name", id)), count, value]
		var sep_w := 0.0 if shown == 0 else UI.text_size(" · ", LEDGER_LIST_SIZE, false).x
		var entry_w := sep_w + LEDGER_ICON_SIZE + LEDGER_ICON_GAP + UI.text_size(entry_text, LEDGER_LIST_SIZE, false).x
		var remaining_after := destroyed.size() - shown - 1
		var tail_w := 0.0
		if remaining_after > 0:
			tail_w = UI.text_size(" …另有 %d 件" % remaining_after, LEDGER_LIST_SIZE, false).x
		if shown >= LEDGER_MAX_ITEMS or x + entry_w + tail_w > max_x:
			break
		if shown > 0:
			UI.draw_text(canvas, Vector2(x, LEDGER_LIST_POS.y), " · ", LEDGER_LIST_SIZE, dim_c)
			x += sep_w
		ItemArt.draw_icon(canvas, id, Rect2(x, icon_y, LEDGER_ICON_SIZE, LEDGER_ICON_SIZE), a)
		x += LEDGER_ICON_SIZE + LEDGER_ICON_GAP
		UI.draw_text(canvas, Vector2(x, LEDGER_LIST_POS.y), entry_text, LEDGER_LIST_SIZE, dim_c)
		x += UI.text_size(entry_text, LEDGER_LIST_SIZE, false).x
		shown += 1
	var more := destroyed.size() - shown
	if more > 0:
		UI.draw_text(canvas, Vector2(x, LEDGER_LIST_POS.y), " …另有 %d 件" % more, LEDGER_LIST_SIZE, dim_c)


## 左列物资超过 MAX_ITEM_ROWS 时表头右侧「另有 N 项」。
static func draw_result_items_header(canvas: CanvasItem, extra_count: int) -> void:
	if extra_count <= 0:
		return
	UI.draw_text_right(canvas, ITEMS_EXTRA_RECT, "另有 %d 项" % extra_count, 12, UI.DIM)
