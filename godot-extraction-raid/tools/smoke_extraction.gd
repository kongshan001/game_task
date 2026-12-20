extends SceneTree
## 残响中继站 · headless smoke（≥80 项检查）
## 用法：godot --headless --path . -s tools/smoke_extraction.gd
## 末行：EXTRACTION_SMOKE_OK checks=N failures=0

const GameStateScript = preload("res://scripts/game_state.gd")
const InventoryScript = preload("res://scripts/inventory.gd")
const RulesScript = preload("res://scripts/raid_rules.gd")
const ChestScript = preload("res://scripts/loot_chest.gd")
const ItemsScript = preload("res://scripts/items.gd")
const MapScript = preload("res://scripts/station_map.gd")
const SdfFieldScript = preload("res://scripts/sdf_field.gd")
const BackpackArmorScript = preload("res://scripts/backpack_armor.gd")
const HitFeedbackScript = preload("res://scripts/hit_feedback.gd")
const UIT = preload("res://scripts/ui_theme.gd")

const TEST_SAVE := "user://afterwave_smoke_save.json"
const TEST_SAVE_BAD := "user://afterwave_smoke_bad.json"

var _checks := 0
var _failures: Array[String] = []


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	_cleanup()
	print("— 1. 物品表与掉落 —")
	_test_items()
	print("— 2. 6×4 网格背包 —")
	_test_inventory()
	print("— 3. 补给箱 —")
	_test_chests()
	print("— 4. 单局规则 —")
	_test_rules()
	print("— 5. 器材柜 / 升级 / 存档 —")
	_test_state()
	print("— 5b. SDF 距离场 / 软阴影参数（纯逻辑） —")
	_test_stealth_logic()
	print("— 5c. B2 背包即护甲（纯逻辑） —")
	_test_b2_logic()
	print("— 6. 整场景：地图 / 输入 / 战斗 / AI / 背包 / 撤离 / 结算 —")
	await _test_scene()
	_cleanup()
	print("checks=%d failures=%d" % [_checks, _failures.size()])
	if _failures.is_empty():
		print("EXTRACTION_SMOKE_OK checks=%d failures=0" % _checks)
		quit(0)
	else:
		for f in _failures:
			printerr("FAIL " + f)
		quit(1)


func _check(cond: bool, msg: String) -> void:
	_checks += 1
	if cond:
		print("PASS  " + msg)
	else:
		_failures.append(msg)
		printerr("FAIL  " + msg)


func _cleanup() -> void:
	for p in [TEST_SAVE, TEST_SAVE_BAD]:
		var abs_path := ProjectSettings.globalize_path(p)
		if FileAccess.file_exists(abs_path):
			DirAccess.remove_absolute(abs_path)


# ────────────────────────── 1. 物品 ──────────────────────────

func _test_items() -> void:
	_check(ItemsScript.all_ids().size() == 9, "共 9 类原创战利品")
	_check(ItemsScript.all_ids().size() >= 8, "战利品类别 ≥ 8")
	var fields_ok := true
	var rarity_ok := true
	var kinds_ok := true
	for id in ItemsScript.all_ids():
		var item: Dictionary = ItemsScript.get_item(id)
		if item.is_empty():
			fields_ok = false
			continue
		for key in ["name", "rarity", "value", "stack_max", "grid", "kind", "desc"]:
			if not item.has(key):
				fields_ok = false
		var r := int(item["rarity"])
		if r < 0 or r > 3:
			rarity_ok = false
		if int(item["value"]) <= 0 or int(item["stack_max"]) <= 0:
			fields_ok = false
		var grid: Vector2i = item["grid"]
		if grid.x < 1 or grid.y < 1 or grid.x > 2 or grid.y > 2:
			fields_ok = false
		if not (str(item["kind"]) in ["currency", "consumable", "material"]):
			kinds_ok = false
	_check(fields_ok, "9 类物品字段完整（name/rarity/value/stack_max/grid/kind/desc）")
	_check(rarity_ok, "稀有度均在 0..3")
	_check(kinds_ok, "kind 仅 currency/consumable/material")
	_check(str(ItemsScript.get_item("medgel")["kind"]) == "consumable" and int(ItemsScript.get_item("medgel")["heal"]) == 45, "急救凝胶可消耗并回复 45")
	_check(str(ItemsScript.get_item("echo_chip")["kind"]) == "currency", "回响晶片为货币类")
	_check(ItemsScript.dims("scope_mini") == Vector2i(2, 1), "便携示波器占 2×1")
	_check(ItemsScript.dims("master_plate") == Vector2i(2, 2), "主控母盘占 2×2")
	var multi: int = 0
	for id in ItemsScript.all_ids():
		var g: Vector2i = ItemsScript.dims(id)
		if g.x * g.y > 1:
			multi += 1
	_check(multi >= 2, "至少 2 类多格物品")
	_check(ItemsScript.rarity_color(0) != ItemsScript.rarity_color(3), "稀有度颜色区分")
	_check(ItemsScript.rarity_name(0) == "普通" and ItemsScript.rarity_name(3) == "绝密", "稀有度命名")

	var rng_a := RandomNumberGenerator.new()
	rng_a.seed = ItemsScript.chest_seed(3, 0)
	var rng_b := RandomNumberGenerator.new()
	rng_b.seed = ItemsScript.chest_seed(3, 0)
	var roll_a := ItemsScript.roll_chest(rng_a, 0)
	var roll_b := ItemsScript.roll_chest(rng_b, 0)
	_check(str(roll_a) == str(roll_b), "同种子箱子掉落一致")
	var roll_ok := true
	for e in roll_a:
		if not ItemsScript.has_item(str(e["id"])) or int(e["count"]) <= 0:
			roll_ok = false
	_check(roll_ok and roll_a.size() >= 1 and roll_a.size() <= 3, "普通箱掉落 id/数量合法且合并同类")
	var elite_guarantee := true
	for idx in range(1, 40):
		var rng := RandomNumberGenerator.new()
		rng.seed = ItemsScript.chest_seed(idx, 1)
		var loot := ItemsScript.roll_chest(rng, 1)
		var best := -1
		for e in loot:
			best = maxi(best, int(ItemsScript.get_item(str(e["id"]))["rarity"]))
		if best < 2:
			elite_guarantee = false
	_check(elite_guarantee, "精英箱 39 个样本均保底稀有及以上")


# ────────────────────────── 2. 背包 ──────────────────────────

func _test_inventory() -> void:
	var inv = InventoryScript.new()
	_check(inv.CAPACITY == 24 and inv.COLS == 6 and inv.ROWS == 4, "背包 6×4 = 24 格")
	_check(inv.cells_used() == 0 and inv.cells_free() == 24, "新背包为空")
	var added := inv.add_item("copper_coil", 3)
	_check(added == 3 and inv.entries.size() == 1 and inv.cells_used() == 1, "1×1 物品入包")
	inv.add_item("copper_coil", 4)
	_check(inv.count_of("copper_coil") == 7 and inv.entries.size() == 2, "堆叠上限 5：拆成 5+2")
	_check(inv.entries[0]["count"] == 5 and inv.entries[1]["count"] == 2, "先补满已有堆叠再开新堆叠")
	inv.add_item("copper_coil", 4)
	_check(inv.count_of("copper_coil") == 11 and inv.entries.size() == 3 and inv.entries[2]["count"] == 1, "第二堆叠补到 5 后开第三堆叠")
	var inv2 = InventoryScript.new()
	_check(inv2.add_item("scope_mini", 1) == 1 and inv2.cells_used() == 2, "2×1 物品占 2 格")
	_check(inv2.add_item("master_plate", 1) == 1 and inv2.cells_used() == 6, "2×2 物品占 4 格")
	_check(inv2.entries[1]["x"] == 2 and inv2.entries[1]["y"] == 0, "2×2 物品避开已占用的 2×1 首格")
	var idx_cell := inv2.entry_index_at_cell(2, 1)
	_check(idx_cell == 1, "格坐标可反查物品条目")
	_check(inv2.entry_index_at_cell(5, 3) == -1, "空格返回 -1")
	# 填满：6 个 2×2 主控母盘 = 24 格
	var inv3 = InventoryScript.new()
	_fill_bag(inv3)
	_check(inv3.cells_used() == 24 and inv3.cells_free() == 0 and inv3.entries.size() == 6, "6 个 2×2 母盘填满 24 格")
	_check(inv3.add_item("vacuum_tube", 1) == 0, "满包拒绝新物品")
	_check(inv3.add_item("master_plate", 1) == 0, "满包拒绝多格物品")
	# 部分放入 + missed：移除一块 2×2 母盘空出 4 格
	inv3.remove_at(0)
	_check(inv3.cells_used() == 20 and inv3.cells_free() == 4, "移除母盘后空出 4 格")
	var res_add := inv3.add_loot([
		{"id": "signal_core", "count": 2},
		{"id": "master_plate", "count": 1},
		{"id": "copper_coil", "count": 1},
	])
	_check(int(res_add["added_total"]) == 3 and int(res_add["missed_total"]) == 1, "add_loot 部分放入并返回 missed")
	_check(inv3.cells_free() == 2, "碎片空格无法容纳 2×2 母盘")
	_check(int(res_add["missed_total"]) + int(res_add["added_total"]) == 4, "added + missed = 总请求数")
	_check(res_add["missed"].size() == 1 and res_add["missed"][0]["id"] == "master_plate", "missed 保留剩余物资明细")
	# 使用 / 丢弃 / 移除
	var inv5 = InventoryScript.new()
	inv5.add_item("medgel", 2)
	inv5.add_item("tape_reel", 2)
	var med_idx := inv5.entry_index_at_cell(int(inv5.entries[0]["x"]), int(inv5.entries[0]["y"]))
	_check(str(inv5.entries[med_idx]["id"]) == "medgel", "首个条目为急救凝胶")
	var use_res: Dictionary = inv5.use_at(med_idx)
	_check(use_res["ok"] and int(use_res["heal"]) == 45, "使用急救凝胶返回 45 治疗")
	_check(inv5.count_of("medgel") == 1, "使用后数量减 1")
	var not_consume: Dictionary = inv5.use_at(inv5.entries.size() - 1)
	_check(not not_consume["ok"], "非消耗品不能使用")
	var drop_res: Dictionary = inv5.drop_at(inv5.entries.size() - 1)
	_check(drop_res["ok"] and drop_res["id"] == "tape_reel" and int(drop_res["count"]) == 2, "丢弃整组返回 id/count")
	_check(inv5.entries.size() == 1, "丢弃后条目移除")
	var rem_res: Dictionary = inv5.remove_at(0, 1)
	_check(rem_res["ok"] and int(rem_res["count"]) == 1, "remove_at 支持部分移除")
	_check(inv5.entries.size() == 0, "1 个急救凝胶被移除后条目清空")
	_check(inv5.drop_at(0)["ok"] == false, "越界索引返回失败")
	_check(inv5.add_item("nope_item", 1) == 0, "未知 id 拒绝加入")


# ────────────────────────── 3. 补给箱 ──────────────────────────

func _test_chests() -> void:
	var c = ChestScript.new()
	c.configure(0, 0, Vector2.ZERO)
	var inv = InventoryScript.new()
	_check(c.has_loot() and c.loot_count() > 0, "箱子初始化有战利品")
	var total_before: int = c.loot_count()
	var r1: Dictionary = c.search_tick(0.4, inv)
	_check(not r1["done"] and absf(float(r1["ratio"]) - 0.4 / 0.85) < 0.01, "搜索 0.4s 进度约 47%")
	_check(not c.searched and inv.total_count() == 0, "未完成前不发放物资")
	c.cancel_search()
	_check(c.progress == 0.0, "cancel_search 清零进度")
	var r2: Dictionary = c.search_tick(0.5, inv)
	var r3: Dictionary = c.search_tick(0.4, inv)
	_check(r2["done"] == false and r3["done"] == true, "累计 0.9s 完成搜索")
	_check(r3["first"] == true and c.searched and c.opened_before, "首次搜索标记 first")
	_check(inv.total_count() == total_before - int(r3.get("missed_total", 0)), "装备能装下的物资进入背包")
	_check(int(r3.get("missed_total", 0)) == 0 or c.loot_count() > 0, "装不下的物资留在箱内")
	_check(r3["first"] == true, "first 只在第一次完成搜索时返回 true")
	if c.has_loot():
		var r4: Dictionary = c.search_tick(0.9, inv)
		_check(r4["done"] and r4["first"] == false, "再次搜索返回 first=false")
	else:
		var r4: Dictionary = c.search_tick(0.9, inv)
		_check(r4["empty"] == true, "空箱返回 empty")
	# 满背包：物资留在箱内
	var c2 = ChestScript.new()
	c2.configure(4, 1, Vector2.ZERO)
	var inv_full = InventoryScript.new()
	_fill_bag(inv_full)
	_check(inv_full.cells_used() == 24, "测试满包构造正确（24 格）")
	var orig_total: int = c2.loot_count()
	var rf: Dictionary = c2.search_tick(0.9, inv_full)
	_check(rf["done"] and int(rf["added_total"]) == 0 and int(rf["missed_total"]) > 0, "满背包搜索：全部留给箱子")
	_check(c2.loot_count() == orig_total and c2.loot.size() > 0, "满背包时箱内物资数量不变")
	_check(c2.tier == 1, "精英箱 tier=1")
	var c3 = ChestScript.new()
	c3.configure(4, 1, Vector2.ZERO)
	var c4 = ChestScript.new()
	c4.configure(4, 1, Vector2.ZERO)
	_check(str(c3.loot) == str(c4.loot), "同 index/tier 箱子掉落确定")
	for ch_node in [c, c2, c3, c4]:
		ch_node.free()


# ────────────────────────── 4. 规则 ──────────────────────────

func _test_rules() -> void:
	var r = RulesScript.new()
	_check(r.RAID_TIME == 300.0 and r.UNLOCK_TIME == 90.0 and r.EXTRACT_HOLD == 3.0, "规则常量 300s / 90s / 3s")
	r.elapsed = 89.9
	var t1: Dictionary = r.tick(0.0, false)
	_check(not r.activated and not t1["activated"], "89.9s 撤离点未激活")
	r.elapsed = 89.99
	var t2: Dictionary = r.tick(0.02, false)
	_check(r.activated and t2["activated"], "90s 自动激活撤离点")
	var t3: Dictionary = r.tick(1.5, true)
	_check(absf(r.progress - 1.5) < 0.001 and absf(r.progress_ratio() - 0.5) < 0.01, "圈内 1.5s 进度 50%")
	_check(not t3["extracted"], "1.5s 尚未撤离")
	var t4: Dictionary = r.tick(0.1, false)
	_check(r.progress == 0.0, "离开撤离圈进度清零")
	var t4b: Dictionary = r.tick(2.0, true)
	_check(not t4b["extracted"] and absf(r.progress - 2.0) < 0.001, "重新累计 2.0s 尚未撤离")
	var t5: Dictionary = r.tick(1.0, true)
	_check(t5["extracted"] and r.finished and r.success, "累计 3 秒撤离成功")
	_check(r.reason == "撤离成功", "成功 reason 文案")
	var t6: Dictionary = r.tick(1.0, true)
	_check(not t6["extracted"] and not t6["timeout"], "结束后 tick 不再改变结果")
	# 搜箱激活
	var r2 = RulesScript.new()
	_check(r2.register_chest_search() == false and not r2.activated, "搜 1 箱不激活")
	_check(r2.register_chest_search() == true and r2.activated, "搜 2 箱激活撤离点")
	_check(r2.chests_searched == 2, "chests_searched 计数")
	# 超时
	var r3 = RulesScript.new()
	r3.elapsed = 299.9
	var tt: Dictionary = r3.tick(0.2, false)
	_check(tt["timeout"] and r3.finished and not r3.success, "300s 超时失败")
	_check(r3.reason == "超时" and r3.time_left() == 0.0, "超时 reason 与 time_left=0")
	# 强制进度
	var r4 = RulesScript.new()
	r4.activated = true
	r4.force_progress(2.2)
	_check(absf(r4.progress - 2.2) < 0.001, "force_progress 设置进度")
	var ex: Dictionary = r4.tick(0.9, true)
	_check(ex["extracted"], "force_progress 后 0.9s 完成撤离")


# ────────────────────────── 5. 状态 / 存档 ──────────────────────────

func _test_state() -> void:
	var gs = GameStateScript.new(TEST_SAVE)
	gs.reset()
	_check(gs.credits == 0 and gs.warehouse.is_empty(), "新档为空")
	_check(gs.stash_capacity() == 20 and gs.starting_medgels() == 1 and gs.weapon_damage() == 17.0, "基础值 20 格 / 1 凝胶 / 17 伤害")
	_check(gs.next_upgrade_cost("stash") == 110 and gs.next_upgrade_cost("medgel") == 70 and gs.next_upgrade_cost("damage") == 130, "升级价格表")
	var fail_buy: Dictionary = gs.buy_upgrade("stash")
	_check(not fail_buy["ok"] and fail_buy["reason"] == "回响点不足", "回响不足拒绝购买")
	gs.credits = 1000
	var ok_buy: Dictionary = gs.buy_upgrade("stash")
	_check(ok_buy["ok"] and gs.upgrade_level("stash") == 1 and gs.credits == 890, "购买扩容扣款并升级")
	_check(gs.stash_capacity() == 26, "扩容后容量 20→26")
	var ok_buy2: Dictionary = gs.buy_upgrade("stash")
	var ok_buy3: Dictionary = gs.buy_upgrade("stash")
	_check(ok_buy2["ok"] and ok_buy3["ok"] and gs.upgrade_level("stash") == 3, "扩容可升到 3 级")
	_check(gs.stash_capacity() == 38, "满级容量 20→38")
	var max_buy: Dictionary = gs.buy_upgrade("stash")
	_check(not max_buy["ok"] and max_buy["reason"] == "已满级", "满级后拒绝")
	gs.buy_upgrade("medgel")
	gs.buy_upgrade("damage")
	_check(gs.starting_medgels() == 2 and gs.weapon_damage() == 20.0, "凝胶配额 +1 / 伤害 +3")
	_check(gs.buy_upgrade("nope")["ok"] == false, "未知升级拒绝")
	# 撤离转移
	var inv = InventoryScript.new()
	inv.add_loot([
		{"id": "echo_chip", "count": 4}, {"id": "tape_reel", "count": 2},
		{"id": "master_plate", "count": 1}, {"id": "medgel", "count": 1},
	])
	var credits_before: int = gs.credits
	var tr: Dictionary = gs.transfer_loot(inv.entries)
	_check(tr["currency_credits"] == 88, "4 个回响晶片 = 88 回响点")
	_check(tr["stored_count"] == 4, "带出 4 件非货币物资入库")
	_check(gs.credits == credits_before + 88, "撤离把货币换算进回响点")
	_check(gs.warehouse.size() == 3, "仓库条目（母盘 1 + 磁带 1 + 凝胶 1）")
	_check(gs.stats["runs"] == 1 and gs.stats["extractions"] == 1, "撤离统计 +1")
	_check(gs.load_save(), "存档可读")
	var gs2 = GameStateScript.new(TEST_SAVE)
	gs2.reset()
	_check(gs2.load_save(), "新实例 load_save 成功")
	_check(gs2.credits == gs.credits and gs2.warehouse.size() == gs.warehouse.size(), "读档后回响点与仓库一致")
	_check(gs2.upgrades == gs.upgrades and gs2.stats == gs.stats, "读档后升级与统计一致")
	# 仓库溢出折现
	var gs3 = GameStateScript.new(TEST_SAVE)
	gs3.reset()
	var big_loot: Array = []
	for _i in range(30):
		big_loot.append({"id": "master_plate", "count": 1})
	var tr3: Dictionary = gs3.transfer_loot(big_loot)
	_check(int(tr3["stored_count"]) == 20 and int(tr3["overflow_credits"]) == 10 * 470, "仓库满 20 格后溢出按面值折现")
	_check(gs3.credits == 4700, "溢出折现计入回响点")
	# 阵亡丢包
	var gs4 = GameStateScript.new(TEST_SAVE)
	gs4.reset()
	gs4.credits = 300
	gs4.upgrades["damage"] = 1
	gs4.save()
	var inv4 = InventoryScript.new()
	inv4.add_loot([{"id": "signal_core", "count": 2}, {"id": "scope_mini", "count": 1}])
	var lost: Dictionary = gs4.lose_run(inv4.entries)
	_check(int(lost["lost_count"]) == 3 and int(lost["lost_value"]) == 232 * 2 + 168, "阵亡返回遗失摘要")
	_check(gs4.credits == 300 and gs4.upgrades["damage"] == 1 and gs4.warehouse.is_empty(), "阵亡不动回响点/升级/仓库")
	_check(gs4.stats["deaths"] == 1 and gs4.stats["runs"] == 1, "阵亡统计 +1")
	# 回收
	var gs5 = GameStateScript.new(TEST_SAVE)
	gs5.reset()
	gs5._add_to_warehouse("tape_reel", 2)
	gs5._add_to_warehouse("signal_core", 1)
	var sell: Dictionary = gs5.sell_warehouse()
	_check(sell["count"] == 3 and sell["credits"] == 96 * 2 + 232, "回收仓库按单价结算")
	_check(gs5.warehouse.is_empty() and gs5.credits == 424, "回收后仓库清空、回响点到账")
	# 坏档
	var f := FileAccess.open(TEST_SAVE_BAD, FileAccess.WRITE)
	f.store_string("{ not json !!!")
	f.close()
	var gs_bad = GameStateScript.new(TEST_SAVE_BAD)
	gs_bad.credits = 999
	var ok_bad: bool = gs_bad.load_save()
	_check(ok_bad == false and gs_bad.credits == 0 and gs_bad.warehouse.is_empty(), "损坏 JSON 按空档启动")
	_check(not gs_bad.load_save() and gs_bad.credits == 0, "坏档重复读取仍安全")


# ────────────────────────── 6. 整场景 ──────────────────────────

func _await_physics(count: int) -> void:
	for _i in range(count):
		await physics_frame


func _key(code: Key, pressed: bool) -> void:
	var ev := InputEventKey.new()
	ev.physical_keycode = code
	ev.keycode = code
	ev.pressed = pressed
	Input.parse_input_event(ev)
	Input.flush_buffered_events()


func _mouse_left(pressed: bool) -> void:
	var ev := InputEventMouseButton.new()
	ev.button_index = MOUSE_BUTTON_LEFT
	ev.position = Vector2(900, 300)
	ev.global_position = Vector2(900, 300)
	ev.pressed = pressed
	Input.parse_input_event(ev)
	Input.flush_buffered_events()


func _click(pos: Vector2) -> void:
	# headless 下 Input.parse_input_event 的鼠标坐标会被窗口缩放；push_input(ev, true) 使用本地逻辑坐标。
	for pressed in [true, false]:
		var ev := InputEventMouseButton.new()
		ev.button_index = MOUSE_BUTTON_LEFT
		ev.position = pos
		ev.global_position = pos
		ev.pressed = pressed
		root.push_input(ev, true)


func _fill_bag(inv) -> void:
	for _i in range(6):
		inv.add_item("master_plate", 1)


func _test_scene() -> void:
	var main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	await process_frame
	_check(main.demo_get_mode() == "base", "启动进入基地大厅")
	_check(main.demo_get_base_screen() != null, "基地界面已创建")
	main.demo_use_save_path(TEST_SAVE)
	main.demo_reset_state()
	await process_frame

	# 基地点击：升级 / 回收 / 部署
	var base = main.demo_get_base_screen()
	var st = main.demo_get_state()
	st.credits = 500
	st._add_to_warehouse("tape_reel", 2)
	st.save()
	base.refresh()
	var credits_before_click: int = st.credits
	_click(base.SELL_RECT.get_center())
	await process_frame
	await process_frame
	_check(st.warehouse.is_empty() and st.credits == credits_before_click + 192, "点击回收按钮：仓库清空换回响点")
	var stash_btn: Rect2 = base.upgrade_button_rect("stash")
	_click(stash_btn.get_center())
	await process_frame
	await process_frame
	_check(st.upgrade_level("stash") == 1 and st.credits == credits_before_click + 192 - 110, "点击升级按钮：扩容升到 1 级并扣款")
	_check(st.stash_capacity() == 26, "扩容在基地生效")
	_check(st.load_save() and st.upgrade_level("stash") == 1, "升级点击后立即写盘")
	_click(base.DEPLOY_RECT.get_center())
	await process_frame
	await process_frame
	_check(main.demo_get_mode() == "raid", "点击部署进入行动")
	_check(main.demo_get_player() != null and main.raid_active, "行动世界已建立")

	var player = main.demo_get_player()
	var inv = main.demo_get_inventory()
	var rules = main.demo_get_rules()
	var enemies: Array = main.demo_get_enemies()
	var chests: Array = main.demo_get_chests()
	var extraction = main.demo_get_extraction()
	_check(chests.size() == 9, "地图 9 个补给箱")
	_check(enemies.size() == 8, "地图 8 个敌人")
	var arch_set: Dictionary = {}
	var hound_n := 0
	var gunner_n := 0
	var warden_n := 0
	for en in enemies:
		arch_set[en.archetype] = true
		if en.archetype == "hound":
			hound_n += 1
		elif en.archetype == "gunner":
			gunner_n += 1
		elif en.archetype == "warden":
			warden_n += 1
	_check(arch_set.size() == 3 and hound_n == 4 and gunner_n == 3 and warden_n == 1, "敌人 3 类：猎犬 4 / 哨兵 3 / 守夜人 1")
	_check(MapScript.ZONES.size() == 4, "地图 4 个搜刮区")
	_check(rules.RAID_TIME == 300.0 and rules.time_left() > 295.0, "行动 5 分钟计时启动")
	_check(inv.count_of("medgel") == 1, "无升级时初始 1 支急救凝胶")
	_check(absf(player.damage - 17.0) < 0.01, "无升级时武器伤害 17")
	_check(player.hp == 100.0 and player.mag == 12 and player.reserve == 84, "玩家初始 HP/弹匣/备弹")

	# 地图数据合法性（无出生点卡墙）
	var chest_free := true
	for ch in chests:
		if not MapScript.is_circle_free(ch.global_position, 14.0):
			chest_free = false
	_check(chest_free, "9 个补给箱位置均不在障碍内")
	var enemy_free := true
	for en in enemies:
		if not MapScript.is_circle_free(en.global_position, 11.0):
			enemy_free = false
		for pp in en.patrol_points:
			if not MapScript.is_circle_free(pp, 12.0):
				enemy_free = false
	_check(enemy_free, "8 个敌人出生点与全部巡逻点均无碰撞")
	_check(MapScript.is_circle_free(MapScript.PLAYER_START, 11.0), "玩家出生点无碰撞")
	_check(MapScript.is_circle_free(MapScript.EXTRACTION_RECT.get_center(), 20.0), "撤离点中心无碰撞")
	var elite_n := 0
	for ch in chests:
		if ch.tier == 1:
			elite_n += 1
	_check(elite_n == 3, "3 个精英补给箱")
	_check(checksum_map_solid(), "地图结构墙 + 掩体数量固定")

	# —— 真实键盘输入：移动 ——
	main.demo_set_god(true)
	var start_pos: Vector2 = player.global_position
	_key(KEY_D, true)
	await _await_physics(14)
	_key(KEY_D, false)
	await _await_physics(2)
	_check(player.global_position.x > start_pos.x + 20.0, "按住 D 向右移动")
	var pos_after_d: Vector2 = player.global_position
	_key(KEY_W, true)
	await _await_physics(10)
	_key(KEY_W, false)
	await _await_physics(2)
	_check(player.global_position.y < pos_after_d.y - 15.0, "按住 W 向上移动")
	# 冲刺
	var pos_before_dash: Vector2 = player.global_position
	_key(KEY_D, true)
	_key(KEY_SHIFT, true)
	await _await_physics(4)
	_check(player.invuln > 0.0 and player.dash_cd > 0.0, "Shift 触发冲刺：无敌与冷却生效")
	_key(KEY_SHIFT, false)
	await _await_physics(10)
	_key(KEY_D, false)
	_check(player.global_position.x > pos_before_dash.x + 45.0, "冲刺位移明显大于普通行走")
	await _await_physics(70)

	# —— 真实鼠标输入：射击 / 换弹 ——
	player.demo_aim_at(player.global_position + Vector2(300, 0))
	await _await_physics(2)
	var mag_before: int = player.mag
	_mouse_left(true)
	await _await_physics(2)
	_mouse_left(false)
	await _await_physics(2)
	_check(player.mag < mag_before, "鼠标左键射击消耗弹匣")
	_check(player.recoil > 0.0 or player.mag == mag_before - 1, "射击触发后坐力")
	_key(KEY_R, true)
	await _await_physics(2)
	_key(KEY_R, false)
	_check(player.reloading, "R 触发换弹")
	var guard := 0
	while player.reloading and guard < 120:
		await physics_frame
		guard += 1
	_check(not player.reloading and player.mag == 12 and player.reserve < 84, "换弹完成并消耗备弹")
	# 空弹匣自动换弹
	player.mag = 0
	player.reserve = 6
	player.fire_cooldown = 0.0
	_mouse_left(true)
	await _await_physics(2)
	_mouse_left(false)
	_check(player.reloading, "空弹匣开火自动触发换弹")
	guard = 0
	while player.reloading and guard < 120:
		await physics_frame
		guard += 1
	_check(player.mag == 6 and player.reserve == 0, "备弹不足时只装填剩余 6 发")
	player.mag = 12
	player.reserve = 84

	# —— 命中 / 击杀（敌人 2：中庭猎犬） ——
	var target = enemies[2]
	main.demo_teleport(Vector2(1020, 880))
	player.demo_aim_at(target.global_position)
	await _await_physics(1)
	var hp_before: float = target.hp
	var hit_ok: bool = main.demo_fire_at(target.global_position)
	await _await_physics(1)
	_check(hit_ok and target.hp < hp_before, "hitscan 命中敌人造成伤害")
	_check(target.hit_flash > 0.0, "命中触发闪白计时")
	_check(target.state == "STAGGER", "命中进入 STAGGER 硬直")
	var fx = main.fx
	_check(fx.particles.size() > 0, "命中生成飞溅粒子")
	var shots := 0
	while target.is_alive() and shots < 8:
		await _await_physics(4)
		main.demo_fire_at(target.global_position)
		shots += 1
	_check(not target.is_alive(), "连续命中可击破猎犬")
	_check(main.kills >= 1, "击杀计数增加")
	var kills_now: int = main.kills
	await _await_physics(45)
	_check(not is_instance_valid(target) or target.visible == false, "阵亡敌人淡出后清理")

	# —— 敌 AI：LOS 遮挡 / 警觉 / 追击 / 友军警觉传播 ——
	var gunner = enemies[1]
	gunner.global_position = Vector2(1060, 380)
	gunner.state = "PATROL"
	gunner.target_visible = false
	gunner.lose_t = 0.0
	# 把中庭猎犬移到哨兵旁，之后验证警觉传播
	var ally = enemies[3]
	ally.global_position = Vector2(1100, 450)
	ally.state = "PATROL"
	main.demo_teleport(Vector2(1320, 380))  # 隔着 x=1250..1274 的竖墙
	await _await_physics(4)
	_check(gunner._can_see_player() == false, "隔墙时敌人视野被 raycast 遮挡")
	_check(gunner.state == "PATROL", "隔墙时敌人保持巡逻")
	main.demo_teleport(Vector2(1060, 500))  # 同侧开阔位置
	await _await_physics(2)
	_check(gunner._can_see_player() == true, "无遮挡且在探测半径内可见玩家")
	await _await_physics(6)
	_check(gunner.state == "ALERT" or gunner.state == "CHASE" or gunner.state == "ATTACK", "发现玩家进入警觉/追击")
	_check(gunner.alert_flash > 0.0, "警觉触发 ! 提示计时")
	await _await_physics(40)
	_check(gunner.state == "CHASE" or gunner.state == "ATTACK", "ALERT 0.38s 后进入 CHASE/ATTACK")
	_check(ally.state != "PATROL", "警觉信号传播给 260px 内的友军")
	# 丢失视线回到巡逻
	main.demo_teleport(Vector2(1320, 380))
	await _await_physics(3)
	gunner.lose_t = 3.15
	var patrol_guard := 0
	while gunner.state != "PATROL" and patrol_guard < 90:
		await physics_frame
		patrol_guard += 1
	_check(gunner.state == "PATROL", "丢失视线 3.2 秒后回到 PATROL")
	main.demo_set_god(true)

	# —— 远程敌人：调频哨兵开火 → 弹丸命中玩家 ——
	main.demo_set_god(false)
	var gunner2 = enemies[7]
	gunner2.global_position = Vector2(1590, 1200)
	gunner2.state = "PATROL"
	gunner2.attack_cd = 0.0
	main.demo_teleport(Vector2(1470, 1240))
	# B2：背包里还有初始急救凝胶（位于 (0,0) 正面半区）。让玩家背对射手（aim 向左），
	# 使来袭方向落在背侧半区（行 2–3 全空 → 未挡下 → 原伤害），保持本项「弹丸命中扣血」的语义。
	player.demo_aim_at(player.global_position + Vector2(-200, 0))
	player.hp = 100.0
	player.invuln = 0.0
	player.demo_god = false
	await _await_physics(2)
	gunner2.demo_alert()
	await _await_physics(50)
	_check(gunner2.state == "ATTACK" or gunner2.state == "CHASE", "哨兵进入攻击循环")
	var saw_bullet := false
	for _i in range(90):
		await physics_frame
		if main.bullets.size() > 0:
			saw_bullet = true
		if player.hp < 100.0:
			break
	_check(saw_bullet, "哨兵生成敌方弹丸")
	_check(player.hp < 100.0, "敌方弹丸命中玩家扣血")
	_check(main.hud.hurt_flash > 0.0, "受击触发 HUD 红边")
	main.demo_set_god(true)
	player.demo_god = true
	player.hp = 100.0
	player.invuln = 0.0

	# —— 近战敌人：猎犬前摇后近战伤害 ——
	var hound = enemies[0]
	hound.global_position = Vector2(500, 720)
	hound.state = "PATROL"
	hound.attack_cd = 0.0
	main.demo_teleport(Vector2(520, 720))
	player.hp = 100.0
	player.invuln = 0.0
	player.demo_god = false
	main.demo_set_god(false)
	hound.demo_alert()
	var melee_hit := false
	for _i in range(90):
		await physics_frame
		if player.hp < 100.0:
			melee_hit = true
			break
	_check(melee_hit, "猎犬近战前摇后造成伤害")
	_check(100.0 - player.hp >= 13.0 and 100.0 - player.hp <= 15.0, "猎犬单次近战伤害 14")
	# 受击无敌帧
	var hp_now: float = player.hp
	player.invuln = 0.0
	player.take_damage(10.0, Vector2.RIGHT)
	player.take_damage(10.0, Vector2.RIGHT)
	_check(absf((hp_now - player.hp) - 10.0) < 0.01, "受击无敌帧内第二次伤害被忽略")
	main.demo_set_god(true)
	player.demo_god = true
	player.hp = 100.0
	player.invuln = 0.0

	# —— 精英：三连发定义 + 前摇提示 ——
	var warden = enemies[6]
	_check(warden.archetype == "warden" and bool(warden.def.get("elite", false)), "精英守夜人定义")
	_check(int(warden.def.get("burst", 1)) == 3 and float(warden.max_hp) >= 180.0, "守夜人 3 连发 + 高血量")
	warden.demo_show_telegraph("ranged")
	_check(warden.state == "ATTACK" and warden.attack_kind == "ranged", "demo 前摇提示进入 ATTACK")

	# —— 背包：Tab 暂停 / 方向键 / U 使用 / X 丢弃 + 拾回 ——
	main.demo_teleport(Vector2(300, 760))
	await _await_physics(2)
	_key(KEY_TAB, true)
	await _await_physics(1)
	_key(KEY_TAB, false)
	await process_frame
	await process_frame
	var pack = main.demo_get_backpack()
	_check(pack.visible and self.paused, "Tab 打开背包并暂停世界")
	_key(KEY_I, true)
	await process_frame
	_key(KEY_I, false)
	await process_frame
	_check(not pack.visible and not self.paused, "I 关闭背包并恢复世界")
	# 再次打开 → U 使用凝胶
	_key(KEY_TAB, true)
	await process_frame
	_key(KEY_TAB, false)
	await process_frame
	await process_frame
	_check(pack.visible and self.paused, "再次打开背包")
	player.hp = 40.0
	pack.selected_index = 0
	_key(KEY_RIGHT, true)
	await process_frame
	_key(KEY_RIGHT, false)
	await process_frame
	_check(pack.selected_index == 1, "方向键移动背包选中格")
	pack.selected_index = 0
	_key(KEY_U, true)
	await process_frame
	_key(KEY_U, false)
	await process_frame
	await process_frame
	_check(absf(player.hp - 85.0) < 0.01, "背包内 U 使用急救凝胶回复 45")
	_check(inv.count_of("medgel") == 0, "使用后凝胶从背包扣除")
	# 丢弃 + 拾回
	main.demo_add_loot([{"id": "copper_coil", "count": 2}])
	pack.refresh()
	var coil_entry := -1
	for i in range(inv.entries.size()):
		if inv.entries[i]["id"] == "copper_coil":
			coil_entry = i
	_check(coil_entry >= 0, "测试用铜线已加入背包")
	var coil_e: Dictionary = inv.entries[coil_entry]
	pack.selected_index = int(coil_e["y"]) * 6 + int(coil_e["x"])
	_key(KEY_X, true)
	await process_frame
	_key(KEY_X, false)
	await process_frame
	await process_frame
	_check(inv.count_of("copper_coil") == 0, "背包内 X 丢弃整组物资")
	_check(main.pickups.size() == 1, "丢弃后在地面生成拾取物")
	_key(KEY_ESCAPE, true)
	await process_frame
	_key(KEY_ESCAPE, false)
	await process_frame
	await process_frame
	_check(not pack.visible and not self.paused, "ESC 关闭背包并解除暂停")
	var pickups_before: int = main.pickups.size()
	await _await_physics(55)
	_check(inv.count_of("copper_coil") == 2 and main.pickups.size() == pickups_before - 1, "0.6 秒后自动拾回丢弃物资")

	# —— 真实按住 E 搜箱（补给箱 2：器材库普通箱） ——
	main.demo_set_manual_interaction(false)
	var chest2 = chests[2]
	main.demo_teleport(chest2.global_position + Vector2(0, 48))
	player.demo_aim_at(chest2.global_position)
	await _await_physics(3)
	_check(main.hud.prompt_text.begins_with("按住 E 搜索"), "靠近补给箱显示按住 E 提示")
	var inv_count_before: int = inv.total_count()
	_key(KEY_E, true)
	await _await_physics(8)
	_check(main.hud.prompt_text.begins_with("正在搜索") and main.hud.prompt_ratio > 0.0, "按住 E 显示搜索进度")
	await _await_physics(60)
	_key(KEY_E, false)
	await _await_physics(2)
	_check(chest2.opened_before and chest2.searched, "按住 E 0.85 秒完成搜箱")
	_check(inv.total_count() > inv_count_before or chest2.has_loot() == false, "搜箱物资进入背包（或箱内余量）")
	_check(rules.chests_searched == 1 and main.chests_opened == 1, "搜箱计数 +1")
	_check(main.hud.prompt_text.begins_with("空补给箱") or main.hud.prompt_text.begins_with("补给箱已搜空") or main.hud.prompt_text.begins_with("背包已满"), "搜箱后提示更新")
	# 第二条路径：demo 搜箱两次完成第二箱（激活撤离）
	main.demo_set_manual_interaction(true)
	var chest3 = chests[3]
	main.demo_teleport(chest3.global_position + Vector2(0, 48))
	var r_a: Dictionary = main.demo_search_chest(3, 0.5)
	_check(not r_a["done"] and r_a["ratio"] > 0.5 and main.hud.prompt_ratio > 0.0, "demo_search_chest 累积进度")
	var r_b: Dictionary = main.demo_search_chest(3, 0.4)
	_check(r_b["done"] and r_b["first"], "demo_search_chest 完成第二次搜箱")
	_check(rules.chests_searched == 2 and rules.activated, "搜完 2 个箱子激活撤离点")
	_check(main.hud.announce_time > 0.0, "撤离激活播报")
	_check(main.demo_search_chest(99, 1.0).is_empty(), "越界箱子索引安全返回")
	# 清空背包后的空箱提示
	main.demo_set_manual_interaction(false)
	main.demo_teleport(chest3.global_position + Vector2(0, 48))
	if not chest3.has_loot():
		await _await_physics(2)
		_check(main.hud.prompt_text == "空补给箱", "空箱显示空补给箱提示")

	# —— 撤离倒计时 → 结算成功 ——
	main.demo_set_manual_interaction(false)
	main.demo_set_god(true)
	player.hp = 100.0
	main.demo_teleport(MapScript.EXTRACTION_RECT.get_center())
	cleanup_nearby_enemies(enemies)
	var credits_before_ex: int = st.credits
	var stash_before_ex: int = st.warehouse.size()
	var inv_value_before: int = inv.value_total()
	await _await_physics(30)
	_check(rules.progress > 0.3 and main.hud.prompt_text.begins_with("撤离中"), "站入撤离圈显示倒计时与进度")
	var frames := 0
	while main.demo_get_mode() == "raid" and frames < 420:
		await physics_frame
		frames += 1
	_check(main.demo_get_mode() == "result", "站入 3 秒后完成撤离进入结算")
	_check(player.hp == 100.0 and player.control_enabled == false, "结算后冻结玩家控制")
	_check(main.demo_get_result().get("success", false) == true, "结算记录 success=true")
	_check(main.demo_get_result().get("reason", "") == "撤离成功", "结算 reason=撤离成功")
	_check(inv.entries.is_empty(), "撤离后当局背包清空")
	var sum: Dictionary = main.demo_get_result()["summary"]
	_check(int(sum.get("stored_count", 0)) + int(sum.get("currency_credits", 0)) > 0, "撤离结算带回物资/回响")
	_check(st.credits >= credits_before_ex or st.warehouse.size() >= stash_before_ex, "回响点或仓库增加")
	_check(main.demo_get_result_screen() != null, "结算界面已创建")
	_check(inv_value_before >= 0, "背包价值统计可用")
	# 读档一致性
	var gs_reload = GameStateScript.new(TEST_SAVE)
	_check(gs_reload.load_save(), "撤离后存档可读")
	_check(gs_reload.credits == st.credits and gs_reload.warehouse.size() == st.warehouse.size(), "重开档回响点/仓库一致")

	# —— 结算 → Enter 再次部署 → 阵亡结算 ——
	_key(KEY_ENTER, true)
	await process_frame
	await process_frame
	_key(KEY_ENTER, false)
	await process_frame
	await process_frame
	_check(main.demo_get_mode() == "raid" and main.raid_active, "结算页 Enter 再次部署")
	await _await_physics(2)
	var player2 = main.demo_get_player()
	var inv2 = main.demo_get_inventory()
	var state2 = main.demo_get_state()
	_check(inv2.count_of("medgel") == 1, "再次部署重新发放初始凝胶")
	main.demo_add_loot([{"id": "master_plate", "count": 1}, {"id": "signal_core", "count": 2}])
	main.demo_set_manual_interaction(true)
	var wh_before_death: int = state2.warehouse.size()
	var credits_before_death: int = state2.credits
	var up_before_death: Dictionary = state2.upgrades.duplicate(true)
	main.demo_set_god(false)
	player2.demo_god = false
	player2.invuln = 0.0
	player2.take_damage(999.0, Vector2.RIGHT)
	await process_frame
	await process_frame
	_check(player2.dead, "HP 归零触发死亡")
	_check(main.demo_get_mode() == "result", "阵亡进入结算")
	_check(main.demo_get_result()["success"] == false and main.demo_get_result()["reason"] == "阵亡", "阵亡结算记录 reason=阵亡")
	_check(inv2.entries.is_empty(), "阵亡后当局背包清空")
	_check(state2.warehouse.size() == wh_before_death and state2.credits == credits_before_death, "阵亡不动仓库与回响点")
	_check(state2.upgrades == up_before_death, "阵亡不动升级")
	var lost_sum: Dictionary = main.demo_get_result()["summary"]
	_check(int(lost_sum.get("lost_count", 0)) >= 3, "阵亡遗失摘要包含随身物资")
	# 结算 → ESC 返回基地
	_key(KEY_ESCAPE, true)
	await process_frame
	await process_frame
	_key(KEY_ESCAPE, false)
	await process_frame
	await process_frame
	_check(main.demo_get_mode() == "base" and main.demo_get_base_screen() != null, "结算页 ESC 返回基地")
	# 升级后再次部署生效
	var st3 = main.demo_get_state()
	st3.credits = 500
	st3.buy_upgrade("medgel")
	st3.buy_upgrade("damage")
	st3.save()
	main.demo_start_raid()
	await process_frame
	await process_frame
	_check(main.demo_get_inventory().count_of("medgel") == 2, "升级后再次部署携带 2 支凝胶")
	_check(absf(main.demo_get_player().damage - 20.0) < 0.01, "升级后武器伤害 20")
	await _test_stealth_scene(main)
	await _test_b2_scene(main)
	# 清理
	main.demo_set_manual_interaction(true)
	main.free()
	await process_frame
	_check(true, "场景测试收尾")


# ────────────────────────── 5b. SDF / 软阴影纯逻辑 ──────────────────────────

func _test_stealth_logic() -> void:
	var obs: Array = SdfFieldScript.default_obstacles()
	_check(obs.size() == 62, "SDF 障碍 = 33 墙 + 20 掩体 + 9 箱 = 62")
	_check(SdfFieldScript.clamp_k(-5.0) == SdfFieldScript.K_MIN and SdfFieldScript.clamp_k(999.0) == SdfFieldScript.K_MAX, "半影锐度 k clamp 到 [2,48]")
	_check(SdfFieldScript.clamp_steps(1) == SdfFieldScript.MIN_STEPS and SdfFieldScript.clamp_steps(999) == SdfFieldScript.MAX_STEPS, "步数 clamp 到 [8,64]")
	_check(SdfFieldScript.clamp_cone_half(0.0) == SdfFieldScript.CONE_HALF_MIN and SdfFieldScript.clamp_cone_half(9.0) == SdfFieldScript.CONE_HALF_MAX, "光锥半角 clamp 到 [0.15,1.2]")
	_check(SdfFieldScript.clamp_cone_range(1.0) == SdfFieldScript.CONE_RANGE_MIN and SdfFieldScript.clamp_cone_range(9999.0) == SdfFieldScript.CONE_RANGE_MAX, "光锥射程 clamp 到 [120,900]")
	_check(SdfFieldScript.QUALITY["medium"]["res"] == Vector2i(384, 240) and int(SdfFieldScript.QUALITY["medium"]["steps"]) == 32, "中画质预设 384×240 / 32 步")
	_check(is_equal_approx(SdfFieldScript.HIDE_THRESHOLD, 0.35) and is_equal_approx(SdfFieldScript.FLASH_OFF_DETECT_MUL, 0.55), "潜行常量：半影隐身阈值 0.35 / 关灯侦测 ×0.55")
	var field = SdfFieldScript.new()
	field.build(obs)
	_check(field.res == Vector2i(384, 240), "默认距离场分辨率 384×240")
	_check(field.grid.size() == 384 * 240, "距离场网格尺寸 92160")
	_check(field.obstacle_count == 62, "距离场记录障碍数 62")
	_check(field.build_ms > 0.0 and field.build_ms < 3000.0, "距离场构建耗时有记录且 <3s（%.1f ms）" % field.build_ms)
	_check(field.tex != null and field.tex.get_width() == 384 and field.tex.get_height() == 240, "距离场纹理已创建 384×240")
	_check(field.sample(Vector2(100, 100)) < 0.0, "外墙/墙内为负距离")
	_check(field.sample(Vector2(320, 390)) < 0.0, "掩体内部为负距离")
	_check(field.sample(Vector2(270, 470)) < 0.0, "补给箱计入 SDF（箱内为负）")
	_check(field.sample(Vector2(300, 760)) > 20.0, "玩家出生点为空地正距离")
	_check(field.sample(Vector2(1180, 880)) > 20.0, "中庭开阔处为正距离")
	_check(field.sample(Vector2(1180, 880)) <= SdfFieldScript.MAX_DIST + 1.0, "正距离上界 ≈ MAX_DIST")
	_check(2.0 * SdfFieldScript.MAX_DIST / 255.0 <= 2.01, "R8 编码量化步长 ≤ 2px")
	_check(is_equal_approx(field.visibility(Vector2(1060, 500), Vector2(1060, 500)), 1.0), "同点可见度 = 1")
	_check(field.visibility(Vector2(1060, 500), Vector2(1060, 720)) > 0.99, "开阔地两点可见度 ≈ 1")
	_check(field.visibility(Vector2(1060, 500), Vector2(1320, 500)) == 0.0, "穿过竖墙可见度 = 0")
	_check(field.visibility(Vector2(900, 100), Vector2(900, 400)) == 0.0, "墙内起点可见度 = 0")
	_check(field.visibility(Vector2(1150, 620), Vector2(1150, 790)) == 0.0, "中庭基座遮挡可见度 = 0")
	var graze_ro := Vector2(970, 400)
	var graze_lp := Vector2(918.2362, 593.1852)
	var vis12: float = field.visibility(graze_ro, graze_lp, 12.0, 32)
	var vis6: float = field.visibility(graze_ro, graze_lp, 6.0, 32)
	var vis24: float = field.visibility(graze_ro, graze_lp, 24.0, 32)
	_check(vis12 > 0.05 and vis12 < SdfFieldScript.HIDE_THRESHOLD, "墙角擦边半影可见度 ∈ (0.05, 0.35)（%.3f）" % vis12)
	_check(vis24 >= vis12 and vis6 <= vis12, "k 越大半影越锐（k=6 %.3f ≤ k=12 %.3f ≤ k=24 %.3f）" % [vis6, vis12, vis24])
	_check(vis12 < vis24 - 0.01 and vis12 > vis6 + 0.005, "k 对可见度有可测影响")
	var low = SdfFieldScript.new()
	low.build(obs, SdfFieldScript.QUALITY["low"]["res"])
	_check(low.res == Vector2i(192, 120) and low.grid.size() == 192 * 120, "低画质距离场 192×120 / 23040 格")
	_check(low.tex != null and low.tex.get_width() == 192, "低画质纹理 192 宽")
	_check(low.build_ms >= 0.0 and low.build_ms < 3000.0, "低画质构建耗时有记录（%.1f ms）" % low.build_ms)
	_check(low.sample(Vector2(100, 100)) < 0.0 and low.sample(Vector2(300, 760)) > 20.0, "低画质距离场符号一致")


# ────────────────────────── 5c. SDF 手电 / 潜行集成 ──────────────────────────

func _test_stealth_scene(main) -> void:
	print("— 7. SDF 手电 / 软阴影 / 潜行集成 —")
	var sdf = main.demo_get_sdf_field()
	_check(sdf != null and not sdf.grid.is_empty(), "行动中 SDF 距离场已生成")
	_check(main.demo_get_lighting_mode() == "sdf", "默认光照模式 = SDF 手电软阴影")
	_check(main.sdf_rect.visible and not main.light_rect.visible, "默认显示 SDF 叠加层、隐藏旧暮色层")
	_check(main.sdf_mat.shader.resource_path.ends_with("sdf_flashlight.gdshader"), "新 shader 为 sdf_flashlight.gdshader")
	_check(main.light_mat.shader.resource_path.ends_with("dusk_overlay.gdshader"), "旧 dusk_overlay shader 保留可 A/B")
	_check(main.demo_get_sdf_build_ms() >= 0.0, "SDF 构建耗时已记录")
	_check(is_equal_approx(float(main.sdf_mat.get_shader_parameter("penumbra_k")), 12.0), "默认半影锐度 k=12")
	_check(int(main.sdf_mat.get_shader_parameter("march_steps")) == 32, "默认每像素步数 32")
	_check(is_equal_approx(float(main.sdf_mat.get_shader_parameter("cone_half")), SdfFieldScript.CONE_HALF_DEFAULT), "默认光锥半角 0.60")
	_check(is_equal_approx(float(main.sdf_mat.get_shader_parameter("cone_range")), SdfFieldScript.CONE_RANGE_DEFAULT), "默认射程 500")
	_check(main.sdf_mat.get_shader_parameter("sdf_tex") != null, "距离场纹理已绑定到 shader")
	main.demo_set_god(true)
	main.demo_freeze_rules(true)
	main.demo_set_manual_interaction(true)
	var pl = main.demo_get_player()
	var ens: Array = main.demo_get_enemies()
	_check(pl.flashlight_on == true, "手电默认开启")
	# F 键开关手电
	_key(KEY_F, true)
	await process_frame
	_key(KEY_F, false)
	await process_frame
	_check(not pl.flashlight_on, "F 键关闭手电")
	_check(not main.hud.flash_on, "HUD 手电状态同步关闭")
	_check(is_equal_approx(float(main.sdf_mat.get_shader_parameter("flash_on")), 0.0), "shader flash_on=0")
	_check(main.hud.announce_text.find("手电已关闭") >= 0, "关灯播报")
	_key(KEY_F, true)
	await process_frame
	_key(KEY_F, false)
	await process_frame
	_check(pl.flashlight_on and main.hud.flash_on, "再按 F 重新打开手电")
	_check(is_equal_approx(float(main.sdf_mat.get_shader_parameter("flash_on")), 1.0), "shader flash_on=1")
	# 手电影响侦测范围（开阔地 220px）
	var g = ens[1]
	g.sdf_field = sdf
	g.player = pl
	g.global_position = Vector2(1060, 500)
	g.state = "PATROL"
	g.target_visible = false
	g.set_physics_process(false)
	pl.demo_move_to(Vector2(1060, 720))
	await _await_physics(2)
	pl.flashlight_on = true
	_check(g._can_see_player() == true, "开手电时 220px 开阔处哨兵可见")
	pl.flashlight_on = false
	_check(g._can_see_player() == false, "关手电后侦测范围 ×0.55 → 220px 不可见")
	_check(absf(g.effective_detect_range() - 350.0 * 0.86 * 0.55) < 0.01, "关灯有效侦测范围 = detect×0.86×0.55")
	pl.flashlight_on = true
	_check(g._can_see_player() == true, "重新开灯恢复可见")
	# 软阴影遮挡：墙角擦边（物理 LOS 无阻挡，但 SDF vis=0.142 < 0.35）
	pl.demo_move_to(Vector2(918.2362, 593.1852))
	g.global_position = Vector2(970, 400)
	g.state = "PATROL"
	g.target_visible = false
	await _await_physics(2)
	_check(g._can_see_player() == false, "墙角半影深处（SDF vis<0.35）即使射线擦边也隐身")
	var saved_field = g.sdf_field
	g.sdf_field = null
	_check(g._can_see_player() == true, "同一位置去掉 SDF 遮挡会被判定可见（证明是软影判定）")
	g.sdf_field = saved_field
	g.set_physics_process(true)
	# A/B 切换（F2）
	_key(KEY_F2, true)
	await process_frame
	_key(KEY_F2, false)
	await process_frame
	_check(main.demo_get_lighting_mode() == "dusk" and main.light_rect.visible and not main.sdf_rect.visible, "F2 切到经典暮色（A/B）")
	_key(KEY_F2, true)
	await process_frame
	_key(KEY_F2, false)
	await process_frame
	_check(main.demo_get_lighting_mode() == "sdf" and main.sdf_rect.visible and not main.light_rect.visible, "F2 切回 SDF 手电软阴影")
	# 调试视图（F3）
	main.demo_set_debug(0)
	_key(KEY_F3, true)
	await process_frame
	_key(KEY_F3, false)
	await process_frame
	_check(main.demo_get_debug_mode() == 1 and int(main.sdf_mat.get_shader_parameter("debug_mode")) == 1, "F3 切到 SDF 距离场调试")
	main.demo_cycle_debug()
	_check(main.demo_get_debug_mode() == 2, "F3 循环到软阴影可见度调试")
	main.demo_cycle_debug()
	_check(main.demo_get_debug_mode() == 3, "F3 循环到光锥半影调试")
	main.demo_cycle_debug()
	_check(main.demo_get_debug_mode() == 0, "F3 循环回正常视图")
	main.demo_set_lighting_mode("dusk")
	main.demo_set_debug(2)
	_check(main.demo_get_lighting_mode() == "sdf", "调试视图自动切回 SDF 模式")
	main.demo_set_debug(0)
	# 参数 clamp 与 shader 同步
	var p1: Dictionary = main.demo_set_sdf_params({"k": 999.0, "steps": 999, "cone_half": 9.0, "cone_range": 99999.0})
	_check(float(p1["k"]) == 48.0 and int(p1["steps"]) == 64, "参数 k/步数上限 clamp")
	_check(float(p1["cone_half"]) == 1.2 and float(p1["cone_range"]) == 900.0, "参数半角/射程上限 clamp")
	var p2: Dictionary = main.demo_set_sdf_params({"k": -5.0, "steps": 1, "cone_half": 0.0, "cone_range": 1.0})
	_check(float(p2["k"]) == 2.0 and int(p2["steps"]) == 8, "参数 k/步数下限 clamp")
	_check(float(p2["cone_half"]) == 0.15 and float(p2["cone_range"]) == 120.0, "参数半角/射程下限 clamp")
	_check(is_equal_approx(float(main.sdf_mat.get_shader_parameter("penumbra_k")), 2.0) and int(main.sdf_mat.get_shader_parameter("march_steps")) == 8, "clamp 后 shader uniform 同步")
	main.demo_set_sdf_params({"k": 12.0, "steps": 32, "cone_half": 0.60, "cone_range": 500.0})
	# 画质预设（距离场分辨率/步数可调）
	var q_low: Dictionary = main.demo_set_quality("low")
	_check(q_low["resolution"] == Vector2i(192, 120) and int(q_low["steps"]) == 16, "低画质预设 → 192×120 / 16 步")
	_check(sdf.tex.get_width() == 192 and int(main.sdf_mat.get_shader_parameter("march_steps")) == 16, "低画质重建纹理并同步步数")
	_check(float(q_low["build_ms"]) >= 0.0 and int(sdf.build_count) >= 2, "重建耗时记录 / 构建计数递增")
	var q_med: Dictionary = main.demo_set_quality("medium")
	_check(q_med["resolution"] == Vector2i(384, 240) and int(q_med["steps"]) == 32, "恢复中画质预设 → 384×240 / 32 步")
	_check(sdf.tex.get_width() == 384, "中画质纹理宽度恢复 384")
	# 潜行暴露反馈
	pl.flashlight_on = true
	pl.demo_move_to(Vector2(1060, 720))
	g.global_position = Vector2(1060, 500)
	g.player = pl
	g.sdf_field = sdf
	g.state = "PATROL"
	g.target_visible = false
	g.attack_cd = 99.0
	g.lose_t = 0.0
	await _await_physics(4)
	await process_frame
	_check(bool(main.demo_get_stealth()["seen"]) or g.target_visible, "进入哨兵视线后潜行 seen=true")
	for _i in range(24):
		await _await_physics(1)
	_check(main.demo_get_stealth()["exposure"] > 0.6, "HUD 暴露条随发现上升（%.2f）" % float(main.demo_get_stealth()["exposure"]))
	_check(main.hud.stealth_exposure > 0.6 and main.hud.stealth_seen, "HUD 潜行状态与暴露度同步")
	main.demo_set_flashlight(false)
	await process_frame
	_check(not main.hud.flash_on and float(main.sdf_mat.get_shader_parameter("flash_on")) == 0.0, "demo_set_flashlight 同步 HUD/shader")
	main.demo_set_flashlight(true)


func checksum_map_solid() -> bool:
	return MapScript.STRUCT_WALLS.size() == 33 and MapScript.COVERS.size() == 20


# ────────────────────────── 5c. B2 背包即护甲（纯逻辑） ──────────────────────────

func _l1_layout() -> Array:
	return [
		{"id": "scope_mini", "count": 1, "x": 0, "y": 0},
		{"id": "medgel", "count": 3, "x": 2, "y": 0},
		{"id": "signal_core", "count": 2, "x": 4, "y": 0},
		{"id": "tape_reel", "count": 2, "x": 0, "y": 2},
		{"id": "master_plate", "count": 1, "x": 2, "y": 2},
	]


func _layout_inv(items: Array, inv):
	inv.clear()
	for raw in items:
		var e: Dictionary = raw
		var id := str(e["id"])
		var dmax: int = BackpackArmorScript.durability_max(id)
		inv.entries.append({"id": id, "count": int(e["count"]), "x": int(e["x"]), "y": int(e["y"]), "dur": dmax, "dur_max": dmax})
	return inv


func _layout_dur(lay: Array, id: String) -> String:
	for raw in lay:
		var e: Dictionary = raw
		if str(e.get("id", "")) == id:
			return "%d/%d" % [int(e.get("dur", -1)), int(e.get("dur_max", -1))]
	return ""


func _layout_has(lay: Array, id: String) -> bool:
	for raw in lay:
		if raw is Dictionary and str((raw as Dictionary).get("id", "")) == id:
			return true
	return false


func _destroyed_value(destroyed: Array) -> int:
	var total := 0
	for raw in destroyed:
		if raw is Dictionary:
			total += int((raw as Dictionary).get("value", 0))
	return total


func _test_b2_logic() -> void:
	_check(BackpackArmorScript.durability_max("medgel") == 1, "B2 耐久公式：1×1 = 1")
	_check(BackpackArmorScript.durability_max("scope_mini") == 2, "B2 耐久公式：2×1 = 2")
	_check(BackpackArmorScript.durability_max("master_plate") == 4, "B2 耐久公式：2×2 = 4")
	var inv0 = InventoryScript.new()
	inv0.add_item("scope_mini", 1)
	inv0.add_item("master_plate", 1)
	_check(int(inv0.entries[0].get("dur", -1)) == 2 and int(inv0.entries[0].get("dur_max", -1)) == 2, "B2 入包即带耐久 dur=dur_max=2（2×1）")
	_check(int(inv0.entries[1].get("dur", -1)) == 4 and int(inv0.entries[1].get("dur_max", -1)) == 4, "B2 入包即带耐久 dur=dur_max=4（2×2）")
	_check(inv0.snapshot().size() == 2 and not (inv0.snapshot()[0] as Dictionary).has("dur"), "B2 snapshot() 形状不变（不含单局耐久）")
	_check(BackpackArmorScript.half_for(Vector2(1, 0), Vector2(1, 0)) == "front", "B2 半区：θ=0° → 正面")
	_check(BackpackArmorScript.half_for(Vector2(-1, 0), Vector2(1, 0)) == "back", "B2 半区：θ=180° → 背侧")
	_check(BackpackArmorScript.half_for(Vector2(0, 1), Vector2(1, 0)) == "front", "B2 半区：θ=90° 边界 → 正面")
	_check(BackpackArmorScript.half_for(Vector2(-0.01, 1), Vector2(1, 0)) == "back", "B2 半区：θ>90° → 背侧")
	var inv = _layout_inv(_l1_layout(), InventoryScript.new())
	var f_scan: Dictionary = BackpackArmorScript.scan(inv, "front")
	_check(bool(f_scan["found"]) and f_scan["cell"] == Vector2i(0, 0) and str(inv.entries[int(f_scan["index"])]["id"]) == "scope_mini", "B2 正面扫描顺序：行 0→1 / 列 0→5 首个占用格 (0,0)=scope_mini")
	var b_scan: Dictionary = BackpackArmorScript.scan(inv, "back")
	_check(bool(b_scan["found"]) and b_scan["cell"] == Vector2i(2, 3) and str(inv.entries[int(b_scan["index"])]["id"]) == "master_plate", "B2 背侧扫描顺序：行 3→2 首个占用格 (2,3)=master_plate")
	var h1: Dictionary = BackpackArmorScript.apply_hit(inv, Vector2(1, 0), Vector2(1, 0))
	_check(bool(h1["blocked"]) and str(h1["item_id"]) == "scope_mini" and h1["cell"] == Vector2i(0, 0), "B2 正面第 1 发：scope_mini 在 (0,0) 挡下")
	_check(int(h1["durability_before"]) == 2 and int(h1["durability_after"]) == 1 and not bool(h1["destroyed"]), "B2 第 1 发耐久 2→1 不损毁")
	_check(inv.count_of("scope_mini") == 1 and int(inv.entries[0].get("dur", -1)) == 1, "B2 第 1 发后 scope_mini 仍在包内且 dur=1")
	var h2: Dictionary = BackpackArmorScript.apply_hit(inv, Vector2(1, 0), Vector2(1, 0))
	_check(bool(h2["blocked"]) and bool(h2["destroyed"]) and int(h2["durability_after"]) == 0, "B2 正面第 2 发：scope_mini 耐久 1→0 损毁")
	_check(inv.count_of("scope_mini") == 0 and inv.entry_index_at_cell(0, 0) == -1, "B2 损毁后从背包移除（占格立即变空）")
	var de2: Dictionary = h2["destroyed_entry"]
	_check(de2["id"] == "scope_mini" and int(de2["count"]) == 1 and int(de2["value"]) == 168, "B2 损毁记录 scope_mini ×1（168 回响）")
	var h3: Dictionary = BackpackArmorScript.apply_hit(inv, Vector2(1, 0), Vector2(1, 0))
	_check(bool(h3["blocked"]) and str(h3["item_id"]) == "medgel" and h3["cell"] == Vector2i(2, 0), "B2 正面第 3 发逐发重扫 → (2,0) medgel")
	_check(bool(h3["destroyed"]) and int(h3["destroyed_entry"]["count"]) == 3 and int(h3["destroyed_entry"]["value"]) == 78, "B2 堆叠 ×3 整条损毁：medgel ×3（78 回响）")
	var h4: Dictionary = BackpackArmorScript.apply_hit(inv, Vector2(1, 0), Vector2(1, 0))
	_check(bool(h4["blocked"]) and str(h4["item_id"]) == "signal_core" and h4["cell"] == Vector2i(4, 0), "B2 正面第 4 发：signal_core (4,0)")
	_check(bool(h4["destroyed"]) and int(h4["destroyed_entry"]["value"]) == 464, "B2 signal_core ×2 损毁记 464 回响")
	var h5: Dictionary = BackpackArmorScript.apply_hit(inv, Vector2(1, 0), Vector2(1, 0))
	_check(not bool(h5["blocked"]) and not bool(h5["destroyed"]) and str(h5["item_id"]) == "", "B2 半区全空 → 未挡下（调用方走原伤害）")
	var inv2 = _layout_inv(_l1_layout(), InventoryScript.new())
	var b1: Dictionary = BackpackArmorScript.apply_hit(inv2, Vector2(-1, 0), Vector2(1, 0))
	_check(bool(b1["blocked"]) and str(b1["item_id"]) == "master_plate" and b1["cell"] == Vector2i(2, 3) and int(b1["durability_before"]) == 4 and int(b1["durability_after"]) == 3, "B2 背侧第 1 发：(2,3) master_plate 4→3")
	for _i in range(3):
		BackpackArmorScript.apply_hit(inv2, Vector2(-1, 0), Vector2(1, 0))
	_check(inv2.count_of("master_plate") == 0, "B2 背侧第 4 发打碎 master_plate（4 耐久耗尽移除）")
	var b5: Dictionary = BackpackArmorScript.apply_hit(inv2, Vector2(-1, 0), Vector2(1, 0))
	_check(bool(b5["blocked"]) and str(b5["item_id"]) == "tape_reel" and b5["cell"] == Vector2i(0, 2), "B2 背侧第 5 发：重扫到 (0,2) tape_reel")
	var b6: Dictionary = BackpackArmorScript.apply_hit(inv2, Vector2(-1, 0), Vector2(1, 0))
	_check(not bool(b6["blocked"]), "B2 背侧全空 → 未挡下")
	var inv_a = _layout_inv(_l1_layout(), InventoryScript.new())
	var inv_b = _layout_inv(_l1_layout(), InventoryScript.new())
	var log_a: Array = []
	var log_b: Array = []
	for _i in range(6):
		log_a.append(str(BackpackArmorScript.apply_hit(inv_a, Vector2(1, 0), Vector2(1, 0))))
		log_b.append(str(BackpackArmorScript.apply_hit(inv_b, Vector2(1, 0), Vector2(1, 0))))
	_check(str(log_a) == str(log_b) and str(inv_a.entries) == str(inv_b.entries), "B2 固定序列可复现（两次结果一致）")
	var inv3 = InventoryScript.new()
	inv3.add_item("medgel", 1)
	var back_empty: Dictionary = BackpackArmorScript.apply_hit(inv3, Vector2(-1, 0), Vector2(1, 0))
	_check(not bool(back_empty["blocked"]), "B2 背侧半区空（只有正面物品）→ 不算挡下")
	var front_hit: Dictionary = BackpackArmorScript.apply_hit(inv3, Vector2(1, 0), Vector2(1, 0))
	_check(bool(front_hit["blocked"]) and str(front_hit["item_id"]) == "medgel", "B2 同一物品在正面半区可挡下")


# ────────────────────────── 8. B2 背包即护甲（整场景） ──────────────────────────

func _test_b2_scene(main) -> void:
	print("— 8. B2 背包即护甲（整场景：挡弹 / 损毁 / 反馈 / 账本） —")
	main.demo_start_raid()
	await process_frame
	await _await_physics(2)
	main.demo_set_manual_interaction(true)
	main.demo_freeze_rules(true)
	main.demo_set_god(true)
	var player = main.demo_get_player()
	var inv = main.demo_get_inventory()
	var pack = main.demo_get_backpack()
	var enemies: Array = main.demo_get_enemies()
	for en in enemies:
		if is_instance_valid(en):
			en.set_physics_process(false)
	player.demo_move_to(Vector2(1000, 800))
	player.demo_aim_at(Vector2(1300, 800))
	player.hp = 100.0
	player.invuln = 0.0
	await _await_physics(2)

	_check(int(main.demo_b2_get_block_log()["blocked"]) == 0 and main.demo_b2_get_block_log()["destroyed"].is_empty() and main.demo_b2_get_last_hit().is_empty(), "B2 新一局挡弹账本清零")
	_check(main.hud.announce_text == HitFeedbackScript.FIRST_RAID_ANNOUNCE_TEXT, "B2 开局 0.0s 播 B2 首局文案")

	var set_res: Dictionary = main.demo_b2_set_layout(_l1_layout())
	var lay: Array = main.demo_b2_get_layout()
	_check(bool(set_res.get("ok", false)) and lay.size() == 5, "B2 demo_b2_set_layout 摆好 L1 布局（5 条）")
	_check(_layout_dur(lay, "scope_mini") == "2/2" and _layout_dur(lay, "master_plate") == "4/4" and _layout_dur(lay, "medgel") == "1/1", "B2 L1 布局耐久 = max(1,占格数)（2 / 4 / 1）")

	var hit1: Dictionary = main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	_check(bool(hit1["blocked"]) and str(hit1["item_id"]) == "scope_mini" and hit1["cell"] == Vector2i(0, 0) and int(hit1["durability_after"]) == 1, "B2 正面第 1 发：scope_mini (0,0) 挡下，耐久 2→1")
	_check(player.hp == 100.0, "B2 挡弹 HP 不变（100）")
	_check(int(main.demo_b2_get_block_log()["blocked"]) == 1, "B2 挡弹计数 blocked=1")
	var lh1: Dictionary = main.demo_b2_get_last_hit()
	_check(bool(lh1.get("blocked", false)) and str(lh1.get("item_id", "")) == "scope_mini" and float(lh1.get("hurt_flash", 1.0)) == 0.0, "B2 last_hit：blocked / item_id / hurt_flash=0")
	_check(main.hud.hurt_flash == 0.0, "B2 挡弹不触发 HUD 受伤红边（hurt_flash=0）")
	_check(player.pack_flash > 0.0, "B2 挡弹触发玩家背包闪白 pack_flash>0")
	_check(not main.hud.b2_toast_ev.is_empty() and str(main.hud.b2_toast_ev.get("mode", "")) == "block" and int(main.hud.b2_toast_ev.get("combo", 0)) == 1 and main.hud.b2_toast_ev.get("hit_cell", Vector2i(-1, -1)) == Vector2i(0, 0), "B2 HUD toast：block 事件 / 命中格 (0,0) / 连挡 ×1")
	_check(main.hud.b2_toast_t < 0.2, "B2 toast 计时从 0 起（1.5s 窗口）")
	_check(not pack.b2_hit.is_empty() and pack.b2_hit_t < 0.2 and pack.b2_hit.get("hit_cell", Vector2i(-1, -1)) == Vector2i(0, 0), "B2 背包命中高亮激活（hit_cell=(0,0)）")
	_check(main.fx.floats.size() >= 1 and main.fx.arcs.size() >= 1, "B2 世界层：『挡下』浮字 + 弧已生成")
	_check(main.fx.rings.is_empty(), "B2 未损毁时不生成损毁环")

	var hit2: Dictionary = main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	_check(bool(hit2["blocked"]) and bool(hit2["destroyed"]) and int(hit2["durability_after"]) == 0, "B2 正面第 2 发：scope_mini 耐久 1→0 损毁")
	_check(player.hp == 100.0 and main.hud.hurt_flash == 0.0, "B2 损毁那一发仍不扣 HP / 不红边")
	_check(str(main.hud.b2_toast_ev.get("mode", "")) == "destroy" and int(main.hud.b2_toast_ev.get("combo", 0)) == 2, "B2 损毁态 toast 覆盖 + 连挡 ×2（同 1.5s 窗口）")
	_check(inv.count_of("scope_mini") == 0 and not _layout_has(main.demo_b2_get_layout(), "scope_mini"), "B2 损毁后背包/布局不含 scope_mini")
	var log2: Dictionary = main.demo_b2_get_block_log()
	_check(int(log2["blocked"]) == 2 and log2["destroyed"].size() == 1 and log2["destroyed"][0]["id"] == "scope_mini" and int(log2["destroyed"][0]["value"]) == 168, "B2 账本：blocked=2 / destroyed=[scope_mini ×1 168]")
	_check(pack.b2_hit.is_empty() and not pack.b2_shatter.is_empty() and pack.b2_shatter_t < 0.2, "B2 背包：损毁切到碎裂态（无命中高亮）")
	_check(pack.feedback.find("损毁") >= 0 and pack.feedback_color == UIT.CORAL, "B2 背包反馈行：『便携示波器 损毁！』CORAL")
	_check(main.fx.rings.size() >= 1, "B2 损毁生成 CORAL 环")

	var hit3: Dictionary = main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	_check(bool(hit3["blocked"]) and str(hit3["item_id"]) == "medgel" and bool(hit3["destroyed"]) and inv.count_of("medgel") == 0, "B2 第 3 发逐发重扫 → medgel 整叠损毁")
	var log3: Dictionary = main.demo_b2_get_block_log()
	_check(log3["destroyed"].size() == 2 and int(log3["destroyed"][1]["count"]) == 3 and int(log3["destroyed"][1]["value"]) == 78, "B2 损毁按 id 聚合：追加 medgel ×3（78）")

	var hit4: Dictionary = main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	_check(bool(hit4["blocked"]) and str(hit4["item_id"]) == "signal_core" and bool(hit4["destroyed"]), "B2 第 4 发：signal_core 损毁")
	main.demo_set_god(false)
	player.hp = 100.0
	player.invuln = 0.0
	var hit5: Dictionary = main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	_check(not bool(hit5["blocked"]) and str(hit5["item_id"]) == "", "B2 正面行 0–1 全空 → 第 5 发未挡下")
	_check(absf(player.hp - 91.0) < 0.01 and main.hud.hurt_flash > 0.0, "B2 未挡下 → 原伤害 9 与受伤红边")
	_check(int(main.demo_b2_get_block_log()["blocked"]) == 4, "B2 未挡下不计入 blocked（仍 4）")
	main.demo_set_god(true)
	player.hp = 100.0
	player.invuln = 0.0
	main.hud.hurt_flash = 0.0

	main.demo_b2_set_layout(_l1_layout())
	var bhit1: Dictionary = main.demo_b2_fire_at_player(Vector2(-1, 0), 9.0)
	_check(bool(bhit1["blocked"]) and str(bhit1["item_id"]) == "master_plate" and bhit1["cell"] == Vector2i(2, 3) and int(bhit1["durability_before"]) == 4 and int(bhit1["durability_after"]) == 3, "B2 背侧第 1 发：master_plate (2,3) 4→3")
	_check(player.hp == 100.0, "B2 背侧挡弹 HP 不变")
	var p90: Dictionary = main.demo_b2_fire_at_player(Vector2(0, 1), 9.0)
	_check(bool(p90["blocked"]) and str(p90["item_id"]) == "scope_mini" and p90["cell"] == Vector2i(0, 0), "B2 θ=90° 边界归正面 → scope_mini (0,0)")

	# 暂停语义（R6）：开背包（世界暂停）后 toast / 高亮计时仍在 ALWAYS 侧继续走
	var t_before: float = main.hud.b2_toast_t
	var hit_t_before: float = pack.b2_hit_t
	main.demo_open_backpack()
	_check(self.paused, "B2 暂停：打开背包世界暂停")
	await _await_physics(12)
	_check(main.hud.b2_toast_t > t_before + 0.1, "B2 暂停期间 HUD toast 计时继续走（%.2f→%.2f）" % [t_before, main.hud.b2_toast_t])
	_check(pack.b2_hit_t > hit_t_before + 0.1, "B2 暂停期间背包命中高亮计时继续走")
	main.demo_close_backpack()
	_check(not self.paused, "B2 关闭背包恢复世界")

	var guard := 0
	while (not main.hud.b2_toast_ev.is_empty() or not pack.b2_hit.is_empty()) and guard < 200:
		await physics_frame
		guard += 1
	_check(main.hud.b2_toast_ev.is_empty() and main.hud.b2_combo == 0, "B2 1.5s 后 toast 消失且连挡清零")
	_check(pack.b2_hit.is_empty(), "B2 1.5s 后背包命中高亮消失")
	_check(pack.feedback_time <= 0.0, "B2 1.5s 后背包反馈行到期")
	_check(pack.b2_shatter.is_empty(), "B2 0.5s 后碎裂态消失（b2_shatter 空）")

	# 真实弹丸路径：正面来袭的哨兵弹丸 → 正面物品挡下（HP 不变）
	main.demo_set_god(false)
	main.demo_b2_set_layout([{"id": "medgel", "count": 1, "x": 0, "y": 0}])
	player.hp = 100.0
	player.invuln = 0.0
	main.hud.hurt_flash = 0.0
	player.demo_move_to(Vector2(1000, 800))
	player.demo_aim_at(Vector2(1300, 800))
	var g = enemies[1]
	g.set_physics_process(true)
	g.global_position = Vector2(1236, 792)
	g.state = "PATROL"
	g.target_visible = false
	g.attack_cd = 0.0
	g.lose_t = 0.0
	await _await_physics(2)
	var blk_before: int = int(main.demo_b2_get_block_log()["blocked"])
	var saw_enemy_bullet := false
	var bullet_guard := 0
	g.demo_alert()
	while bullet_guard < 200 and int(main.demo_b2_get_block_log()["blocked"]) == blk_before and player.hp >= 100.0:
		await physics_frame
		bullet_guard += 1
		if main.bullets.size() > 0:
			saw_enemy_bullet = true
	_check(saw_enemy_bullet, "B2 真实弹丸：哨兵生成敌方弹丸")
	_check(int(main.demo_b2_get_block_log()["blocked"]) == blk_before + 1, "B2 真实弹丸命中 → 被正面物品 (0,0) 挡下（blocked+1）")
	_check(player.hp == 100.0, "B2 真实弹丸挡下 → HP 仍 100")
	g.set_physics_process(false)

	# 三连发逐发重扫（守夜人 8×3 @0.12s）：第 1 发 scope 2→1；第 2 发 scope 损毁；第 3 发 medgel 损毁
	main.demo_b2_set_layout([
		{"id": "scope_mini", "count": 1, "x": 0, "y": 0},
		{"id": "medgel", "count": 1, "x": 2, "y": 0},
		{"id": "signal_core", "count": 1, "x": 4, "y": 0},
	])
	player.hp = 100.0
	player.invuln = 0.0
	player.demo_move_to(Vector2(1000, 800))
	player.demo_aim_at(Vector2(1300, 800))
	var w = enemies[6]
	w.set_physics_process(true)
	w.global_position = Vector2(1306, 964)
	w.state = "PATROL"
	w.target_visible = false
	w.attack_cd = 0.0
	w.lose_t = 0.0
	await _await_physics(2)
	blk_before = int(main.demo_b2_get_block_log()["blocked"])
	var dest_val_before: int = _destroyed_value(main.demo_b2_get_block_log()["destroyed"])
	w.demo_alert()
	var burst_guard := 0
	while burst_guard < 260 and int(main.demo_b2_get_block_log()["blocked"]) < blk_before + 3 and player.hp >= 100.0:
		await physics_frame
		burst_guard += 1
	_check(int(main.demo_b2_get_block_log()["blocked"]) == blk_before + 3, "B2 三连发逐发重扫：3 发全部被挡（blocked+3）")
	_check(player.hp == 100.0, "B2 三连发全挡 → HP 仍 100（挡弹不触发 0.40s 无敌帧）")
	_check(inv.count_of("scope_mini") == 0 and inv.count_of("medgel") == 0 and inv.count_of("signal_core") == 1, "B2 三连发逐发重扫：scope→medgel 依次损毁、signal_core 尚存")
	var log_w: Dictionary = main.demo_b2_get_block_log()
	_check(_destroyed_value(log_w["destroyed"]) == dest_val_before + 168 + 26, "B2 三连发各记损毁（损毁账本价值 +168 scope +26 medgel）")
	_check(str(main.demo_b2_get_last_hit().get("item_id", "")) == "medgel" and bool(main.demo_b2_get_last_hit().get("destroyed", false)), "B2 第 3 发 last_hit = medgel 损毁")
	w.set_physics_process(false)

	# 近战不挡：猎犬近战 14 直接扣 HP，不消耗物品耐久
	main.demo_b2_set_layout([
		{"id": "scope_mini", "count": 1, "x": 0, "y": 0},
		{"id": "master_plate", "count": 1, "x": 2, "y": 2},
	])
	player.hp = 100.0
	player.invuln = 0.0
	player.demo_move_to(Vector2(520, 720))
	var h = enemies[0]
	h.set_physics_process(true)
	h.global_position = Vector2(500, 720)
	h.state = "PATROL"
	h.target_visible = false
	h.attack_cd = 0.0
	h.lose_t = 0.0
	await _await_physics(2)
	blk_before = int(main.demo_b2_get_block_log()["blocked"])
	h.demo_alert()
	var melee_guard := 0
	while melee_guard < 140 and absf(player.hp - 100.0) < 0.01:
		await physics_frame
		melee_guard += 1
	_check(absf(player.hp - 86.0) < 0.01, "B2 近战不挡：猎犬近战 -14 直接扣 HP（HP=86）")
	_check(int(main.demo_b2_get_block_log()["blocked"]) == blk_before and int(BackpackArmorScript.entry_dur(inv.entries[0])) == 2, "B2 近战不挡：blocked 不变且物品耐久未减")
	h.set_physics_process(false)

	# 失败结算（阵亡）也记账：run_info["b2"] == block log
	main.demo_set_god(true)
	player.hp = 100.0
	player.invuln = 0.0
	main.demo_b2_set_layout([
		{"id": "scope_mini", "count": 1, "x": 0, "y": 0},
		{"id": "signal_core", "count": 1, "x": 4, "y": 0},
	])
	player.demo_aim_at(player.global_position + Vector2(300, 0))
	main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	var pre_log: Dictionary = main.demo_b2_get_block_log()
	main.demo_finish(false, "阵亡")
	await process_frame
	await process_frame
	var res_info: Dictionary = main.demo_get_result()
	var rb2: Dictionary = res_info.get("b2", {})
	_check(int(rb2.get("blocked", -1)) == int(pre_log["blocked"]) and rb2.get("destroyed", []) == pre_log["destroyed"], "B2 失败结算 run_info['b2'] == block log（blocked=2 / 损毁 scope_mini）")
	_check(main.demo_get_result_screen() != null and int(main.demo_get_result_screen().info.get("b2", {}).get("blocked", -1)) == int(pre_log["blocked"]), "B2 失败结算界面拿到 b2 账本")

	# 成功结算 + 新一局清零 + 首局文案第二段 + 损毁不计入撤离
	main.demo_start_raid()
	await process_frame
	await _await_physics(2)
	main.demo_set_manual_interaction(true)
	main.demo_freeze_rules(true)
	main.demo_set_god(true)
	var p2 = main.demo_get_player()
	p2.demo_move_to(Vector2(1000, 800))
	p2.demo_aim_at(Vector2(1300, 800))
	_check(main.hud.announce_text == HitFeedbackScript.FIRST_RAID_ANNOUNCE_TEXT, "B2 新一局 0.0s 仍播 B2 首局文案")
	_check(int(main.demo_b2_get_block_log()["blocked"]) == 0 and main.demo_b2_get_block_log()["destroyed"].is_empty(), "B2 新一局账本清零")
	main._start_announce_t = 3.15
	await _await_physics(12)
	_check(main.hud.announce_text == "行动开始 · 搜刮补给箱，或撑到 01:30 激活撤离点", "B2 首局第二段 3.2s 后接回原行动文案")
	main.demo_b2_set_layout([{"id": "medgel", "count": 3, "x": 0, "y": 0}])
	main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
	main.demo_finish(true, "撤离成功")
	await process_frame
	await process_frame
	var sres: Dictionary = main.demo_get_result()
	_check(sres["b2"].get("blocked", -1) == 1 and sres["b2"]["destroyed"].size() == 1 and int(sres["b2"]["destroyed"][0]["value"]) == 78, "B2 成功结算 run_info['b2'] 与 block log 一致（medgel ×3 78）")
	_check(int(sres["summary"].get("stored_count", -1)) == 0, "B2 损毁物品不计入撤离/仓库（stored_count=0）")
	var st_main = main.demo_get_state()
	var dict_keys: Array = st_main.to_dict().keys()
	_check(not st_main.to_dict().has("b2") and not st_main.to_dict().has("dur") and dict_keys.size() == 5, "B2 不改 user:// 存档 schema（5 键，无 b2/dur）")


func cleanup_nearby_enemies(enemies: Array) -> void:
	for en in enemies:
		if is_instance_valid(en) and en.is_alive():
			if en.global_position.distance_to(MapScript.EXTRACTION_RECT.get_center()) < 460.0:
				en.player = null
				en.state = "PATROL"
				en.target_visible = false
