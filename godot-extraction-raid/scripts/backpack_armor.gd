extends RefCounted
## B2「背包即护甲」纯逻辑判定（S2 §8.2 · GTL v0.1.0 S4 · T-20261219-013）。
##
## 确定性规则（每发弹丸命中玩家时）：
##   1) 近战不挡 → 调用方直接走 player.take_damage（本模块不参与）。
##   2) 取 from_dir = (来源位置 − 玩家位置).normalized() 与 aim_dir 的夹角 θ：
##        θ ≤ 90°（dot ≥ 0）→ 正面半区 = 背包行 0–1；θ > 90° → 背侧半区 = 背包行 2–3。
##   3) 半区内按「行序（正 0→1 / 背 3→2）→ 列 0→5」扫描第 1 个被物品占据的格：
##        找到 → 该物品挡下这一发：HP 不减、耐久 −1（耐久 0 → 损毁并从背包移除）；
##        12 格全空 → 未挡下（调用方按原规则扣血）。
##   4) 耐久 = max(1, 占格数)：1×1=1 / 2×1=2 / 2×2=4；单局状态（entry["dur"] / entry["dur_max"]），
##      不写入 user:// 存档。三连发逐发重扫（每发调用一次 apply_hit，读当前背包）。
##   5) 挡弹不触发受击无敌帧（调用方不得在挡下时调用 take_damage）。

const ItemsScript = preload("res://scripts/items.gd")

const HALF_FRONT := "front"
const HALF_BACK := "back"
const FRONT_ROWS := [0, 1]
const BACK_ROWS := [3, 2]
const COLS := 6


static func durability_max(id: String) -> int:
	var d: Vector2i = ItemsScript.dims(id)
	return maxi(1, d.x * d.y)


static func half_for(from_dir: Vector2, aim_dir: Vector2) -> String:
	if from_dir.length_squared() < 0.000001 or aim_dir.length_squared() < 0.000001:
		return HALF_FRONT
	var dot := from_dir.normalized().dot(aim_dir.normalized())
	return HALF_FRONT if dot >= 0.0 else HALF_BACK


static func row_order(half: String) -> Array:
	return BACK_ROWS if half == HALF_BACK else FRONT_ROWS


## 扫描半区，返回 {found, cell: Vector2i, index: int}。
static func scan(inv, half: String) -> Dictionary:
	var out := {"found": false, "cell": Vector2i(-1, -1), "index": -1}
	if inv == null:
		return out
	for row in row_order(half):
		for col in range(COLS):
			var idx: int = inv.entry_index_at_cell(col, row)
			if idx >= 0:
				out["found"] = true
				out["cell"] = Vector2i(col, row)
				out["index"] = idx
				return out
	return out


static func entry_max(entry: Dictionary) -> int:
	if entry.has("dur_max"):
		return maxi(1, int(entry["dur_max"]))
	return durability_max(str(entry.get("id", "")))


static func entry_dur(entry: Dictionary) -> int:
	if entry.has("dur"):
		return clampi(int(entry["dur"]), 0, entry_max(entry))
	return entry_max(entry)


## 背包条目快照（含耐久；cells 形如 inventory.entries，可给 HUD toast/测试读布局）。
static func snapshot_layout(inv) -> Array:
	var out: Array = []
	if inv == null:
		return out
	for e in inv.entries:
		out.append({
			"id": str(e["id"]), "count": int(e["count"]),
			"x": int(e["x"]), "y": int(e["y"]),
			"dur": entry_dur(e), "dur_max": entry_max(e),
		})
	return out


## 命中判定：只做扫描判定与扣耐久/损毁移除，不碰玩家 HP/无敌帧。
## 返回 {blocked, half, cell, item_id, durability_before, durability_after, destroyed,
##       destroyed_entry: {id, count, value}, cells: 判定前布局快照（含被损毁件，供反馈层绘制）}。
static func apply_hit(inv, from_dir: Vector2, aim_dir: Vector2) -> Dictionary:
	var half := half_for(from_dir, aim_dir)
	var result := {
		"blocked": false, "half": half, "cell": Vector2i(-1, -1), "item_id": "",
		"durability_before": 0, "durability_after": 0, "destroyed": false,
		"destroyed_entry": {}, "cells": snapshot_layout(inv),
	}
	if inv == null:
		return result
	var sc: Dictionary = scan(inv, half)
	if not bool(sc["found"]):
		return result
	var idx: int = int(sc["index"])
	if idx < 0 or idx >= inv.entries.size():
		return result
	var e: Dictionary = inv.entries[idx]
	var id := str(e["id"])
	var before: int = entry_dur(e)
	var after: int = before - 1
	result["blocked"] = true
	result["cell"] = sc["cell"]
	result["item_id"] = id
	result["durability_before"] = before
	result["durability_after"] = after
	if after <= 0:
		var item: Dictionary = ItemsScript.get_item(id)
		var count := int(e.get("count", 1))
		result["destroyed"] = true
		result["destroyed_entry"] = {
			"id": id, "count": count,
			"value": int(item.get("value", 0)) * count,
		}
		inv.remove_at(idx)
	else:
		e["dur"] = after
	return result
