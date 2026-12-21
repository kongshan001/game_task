extends SceneTree
## S5 QA 独立性能探针 · B2「背包即护甲」（T-20261220-001 · game-qa-lead）。
##
## 与 tools/perf_extraction.gd 同一协议（vsync off / max_fps=0 / fresh 进程 / 预热 2s / 10s 采样 /
## 同一 raid 场景 demo_stage_combat + demo_god），但：
##   1) 输出写 docs/team/v0.1.0/S5_qa_perf.json（不改 Engineer 的 docs/perf.json）；
##   2) 额外加一段「B2 反馈激活」采样（5s，每 1.5s 一次 3 连发挡弹，真实触发 toast/高亮/碎裂/世界层 FX），
##      补 S4 perf 场景（demo_god=true，无挡弹开销）的盲区。
## 用法：godot --path godot-extraction-raid --resolution 1280x720 -s docs/team/v0.1.0/qa_perf.gd
## 末行：QA_PERF_OK 或 QA_PERF_LOW

const OUT := "res://docs/team/v0.1.0/S5_qa_perf.json"
const SAVE := "user://qa_perf_save.json"
const TARGET_AVG_FPS := 30.0
const TARGET_P95_MS := 33.333
const BASE_AVG := 51.04
const BASE_P95 := 28.46
const BASE_DC_MAX := 230

var main
var _base_samples: Array = []
var _raid_samples: Array = []
var _b2_samples: Array = []


func _initialize() -> void:
	call_deferred("_run")


func _stats(samples: Array) -> Dictionary:
	var n := samples.size()
	if n == 0:
		return {}
	var sorted: Array = samples.duplicate()
	sorted.sort()
	var total := 0.0
	for s in sorted:
		total += float(s)
	var mean: float = total / float(n)
	var slow_n: int = maxi(1, int(n * 0.01))
	var slow_total := 0.0
	for i in range(n - slow_n, n):
		slow_total += float(sorted[i])
	var slow_mean: float = slow_total / float(slow_n)
	var p50: float = sorted[int(n * 0.50)]
	var p95: float = sorted[mini(n - 1, int(n * 0.95))]
	var p99: float = sorted[mini(n - 1, int(n * 0.99))]
	return {
		"frames": n,
		"frame_ms_avg": snappedf(mean, 0.01),
		"frame_ms_p50": snappedf(p50, 0.01),
		"frame_ms_p95": snappedf(p95, 0.01),
		"frame_ms_p99": snappedf(p99, 0.01),
		"fps_avg": snappedf(1000.0 / mean, 0.01),
		"fps_median": snappedf(1000.0 / p50, 0.01),
		"fps_1pct_low": snappedf(1000.0 / slow_mean, 0.01),
		"fps_worst_frame": snappedf(1000.0 / float(sorted[n - 1]), 0.01),
	}


func _loadavg() -> String:
	var out_arr: Array = []
	var code := OS.execute("sysctl", ["-n", "vm.loadavg"], out_arr)
	if code == 0 and out_arr.size() > 0:
		return str(out_arr[0]).strip_edges()
	return ""


func _l1() -> Array:
	return [
		{"id": "scope_mini", "count": 1, "x": 0, "y": 0},
		{"id": "medgel", "count": 3, "x": 2, "y": 0},
		{"id": "signal_core", "count": 2, "x": 4, "y": 0},
		{"id": "tape_reel", "count": 2, "x": 0, "y": 2},
		{"id": "master_plate", "count": 1, "x": 2, "y": 2},
	]


func _run() -> void:
	var load_before := _loadavg()
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	main.demo_use_save_path(SAVE)
	main.demo_seed_state()
	await create_timer(1.0).timeout

	# 1) base 3s
	var t0 := Time.get_ticks_usec()
	var last := t0
	while float(Time.get_ticks_usec() - t0) / 1000000.0 < 3.0:
		await process_frame
		var now := Time.get_ticks_usec()
		_base_samples.append(float(now - last) / 1000.0)
		last = now

	# 2) raid（与 tools/perf_extraction.gd 同场景：demo_stage_combat + demo_god）
	main.demo_start_raid()
	main.demo_set_god(true)
	await create_timer(0.6).timeout
	main.demo_stage_combat()
	await create_timer(2.0).timeout
	var draws_max := 0
	var draws_sum := 0
	var draw_count := 0
	var start := Time.get_ticks_usec()
	last = start
	while true:
		await process_frame
		var now2 := Time.get_ticks_usec()
		_raid_samples.append(float(now2 - last) / 1000.0)
		last = now2
		var d := int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
		draws_max = maxi(draws_max, d)
		draws_sum += d
		draw_count += 1
		if float(now2 - start) / 1000000.0 >= 10.0:
			break
	var objects := int(Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME))
	var nodes := int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))

	# 3) B2 反馈激活（5s）：每 1.5s 一次 3 连发挡弹（0.12s 间隔）→ toast / 高亮 / 碎裂 / 世界层 FX
	var player = main.demo_get_player()
	player.demo_aim_at(player.global_position + Vector2(300, 0))
	main.demo_b2_set_layout(_l1())
	var b2_draws_max := 0
	var b2_draws_sum := 0
	var b2_draw_count := 0
	var b2_start := Time.get_ticks_usec()
	var b2_last := b2_start
	var next_burst := 0.0
	var next_shot := 0.0
	var burst_left := 0
	var bursts := 0
	var shots := 0
	var blocks_start := int(main.demo_b2_get_block_log().get("blocked", 0))
	while true:
		await process_frame
		var now3 := Time.get_ticks_usec()
		_b2_samples.append(float(now3 - b2_last) / 1000.0)
		b2_last = now3
		b2_draw_count += 1
		var dd := int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
		b2_draws_max = maxi(b2_draws_max, dd)
		b2_draws_sum += dd
		var elapsed := float(now3 - b2_start) / 1000000.0
		if elapsed >= next_burst and burst_left == 0:
			main.demo_b2_set_layout(_l1())
			player.demo_aim_at(player.global_position + Vector2(300, 0))
			burst_left = 3
			next_shot = elapsed
			next_burst = elapsed + 1.5
			bursts += 1
		if burst_left > 0 and elapsed >= next_shot:
			main.demo_b2_fire_at_player(Vector2(1, 0), 9.0)
			burst_left -= 1
			shots += 1
			next_shot = elapsed + 0.12
		if elapsed >= 5.0:
			break
	var blocks_end := int(main.demo_b2_get_block_log().get("blocked", 0))
	var load_after := _loadavg()

	var raid_stats := _stats(_raid_samples)
	var base_stats := _stats(_base_samples)
	var b2_stats := _stats(_b2_samples)
	var avg_ok: bool = float(raid_stats.get("fps_avg", 0.0)) >= TARGET_AVG_FPS
	var p95_ok: bool = float(raid_stats.get("frame_ms_p95", 999.0)) <= TARGET_P95_MS
	var avg_vs_base: bool = float(raid_stats.get("fps_avg", 0.0)) >= BASE_AVG * 0.90
	var p95_vs_base: bool = float(raid_stats.get("frame_ms_p95", 999.0)) <= BASE_P95 * 1.10
	var b2_avg_ok: bool = float(b2_stats.get("fps_avg", 0.0)) >= TARGET_AVG_FPS
	var b2_p95_ok: bool = float(b2_stats.get("frame_ms_p95", 999.0)) <= TARGET_P95_MS
	var passed: bool = avg_ok and p95_ok and avg_vs_base and p95_vs_base

	var data := {
		"probe": "S5 QA 独立性能探针（T-20261220-001 · game-qa-lead）",
		"project": "godot-extraction-raid",
		"measured_at": Time.get_datetime_string_from_system(true),
		"engine": "Godot %s" % Engine.get_version_info()["string"],
		"renderer": "GL Compatibility",
		"gpu": RenderingServer.get_video_adapter_name(),
		"cpu": OS.get_processor_name(),
		"window": "1280x720",
		"vsync": "off",
		"max_fps": 0,
		"warmup_s": 2.0,
		"sample_s": 10.0,
		"loadavg_before": load_before,
		"loadavg_after": load_after,
		"loadavg": load_after,
		"raid": raid_stats,
		"raid_draw_calls": {"max": draws_max, "avg": snappedf(float(draws_sum) / maxf(1.0, float(draw_count)), 0.1)},
		"base": base_stats,
		"objects_in_frame": objects,
		"node_count": nodes,
		"b2_active": {
			"note": "同 raid 场景 + demo_stage_combat；每 1.5s 一次 3 连发挡弹（0.12s 间隔），真实触发 HUD toast / 背包高亮 / 碎裂 / 世界层 FX；5s 采样",
			"stats": b2_stats,
			"draw_calls": {"max": b2_draws_max, "avg": snappedf(float(b2_draws_sum) / maxf(1.0, float(b2_draw_count)), 0.1)},
			"bursts": bursts,
			"shots": shots,
			"blocked_delta": blocks_end - blocks_start,
			"sample_s": 5.0,
		},
		"baseline_v0_0_0": {"fps_avg": BASE_AVG, "p95_ms": BASE_P95, "dc_max": BASE_DC_MAX, "loadavg": "{ 6.57 5.83 6.26 }"},
		"thresholds": {
			"avg_min": TARGET_AVG_FPS,
			"p95_max": TARGET_P95_MS,
			"avg_min_vs_base_90pct": snappedf(BASE_AVG * 0.90, 0.01),
			"p95_max_vs_base_110pct": snappedf(BASE_P95 * 1.10, 0.01),
			"dc_max": 280,
			"b2_active_avg_min": TARGET_AVG_FPS,
			"b2_active_p95_max": TARGET_P95_MS,
		},
		"checks": {
			"avg_ge_30": avg_ok, "p95_le_33_33": p95_ok,
			"avg_ge_base_90pct": avg_vs_base, "p95_le_base_110pct": p95_vs_base,
			"b2_active_avg_ge_30": b2_avg_ok, "b2_active_p95_le_33_33": b2_p95_ok,
		},
		"passed": passed,
	}
	var abs_path := ProjectSettings.globalize_path(OUT)
	DirAccess.make_dir_recursive_absolute(abs_path.get_base_dir())
	var f := FileAccess.open(abs_path, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(data, "\t"))
		f.close()
	DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE))
	print("QA_PERF raid_avg=%.2f p95=%.2fms 1pct_low=%.2f draws_max=%d nodes=%d b2_active_avg=%.2f b2_active_p95=%.2fms b2_active_draws_max=%d b2_shots=%d b2_blocked=%d loadavg=%s" % [
		float(raid_stats.get("fps_avg", 0.0)), float(raid_stats.get("frame_ms_p95", 0.0)),
		float(raid_stats.get("fps_1pct_low", 0.0)), draws_max, nodes,
		float(b2_stats.get("fps_avg", 0.0)), float(b2_stats.get("frame_ms_p95", 0.0)),
		b2_draws_max, shots, blocks_end - blocks_start, load_after,
	])
	print("QA_PERF_OK" if passed else "QA_PERF_LOW")
	main.free()
	await process_frame
	quit(0)
