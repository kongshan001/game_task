# 2026-12-20 · GTL wall_min_today 跨夜记账 bug 修复（T-20261220-002）

> 现象：2026-12-20 08:07/09:07/10:07 GTL tick 全部 `skip: daily wall-time budget reached`（`wall_min_today=600.0 > 360`）。根因：`tools/game_team_loop.py` 的 `accrue_wall` 用 `now - enqueued_at`——S4（T-20261219-013）12-19 22:07 enqueue、22:24 完成（`status.json.finished`），23:07 tick 因 `active_hours [8,23)` 被 skip；次日 08:07 tick 先 `rollover_budget` 归零，再把 22:07→08:07 的 600 分钟整夜间隔记入 12-20 → 触碰 360 上限 → 当天死锁。

## 修复要点（`tools/game_team_loop.py`）

- `accrue_wall(state, inf, now, task_path=None, finished=None)`：优先取任务真实完成时间（done/failed 目录 `status.json.finished`，兜底 `result.json.finished`）算 `finished - min(enqueued_at, task.json.created)`；拿不到 `finished` 退化为 `now`。
- 新增 `active_window_minutes(start, end, active_hours)`：逐日切窗累加 `[h0:00, h1:00)` 内重叠分钟——跨夜/非活跃时段天然不计（旧实现把整夜算进去）。
- 单任务封顶：普通 stage 用 `stage_timeout_min`（45），`S8_release` 用 `exec_timeout_min`（10）。
- `reconcile_inflight` 的 done/failed 两个调用点传 task `path`；`rollover_budget` 与 `state` 字段语义不变。

## 3 条可复用结论

1. **预算类计时必须用「真实完成时间 + 活跃窗口裁剪」**：调度脚本按小时 tick + active_hours 时，`now - enqueued_at` 会把非活跃时段的等待算进当天，一次跨夜即永久卡死当天预算；有任务元数据（`status.json.finished`）就用它，没有就按 active_hours 切窗裁剪，并对单任务封顶（stage_timeout）。
2. **回归用例要能注入固定 `now`**：CLI tick 用真实时钟、无法测跨天场景；drill 在隔离 `GTL_ROOT`/`GTL_TASKS_DIR` 环境下 `import game_team_loop` 直接调 `tick_run(dry_run=False, now=datetime(2026,12,20,8,7))`，即可确定性复现「22:07 enqueue → 22:24 finished → 次日 08:07 tick → wall_min=17.0 且继续入队 S5」。
3. **演练脚本的夹具不要读会被迭代改动的真实文件**：drill 原先把真实 `godot-extraction-raid/docs/perf.json` 拷进 tmp 当基线，S4 一改真实 perf.json（raid.fps_avg 51.04 → 109.67）就在 check 1 预存失败；改为内置固定 v0.0.0 基线字典后演练恢复 hermetic。

## 验证

- `python3 -m py_compile tools/game_team_loop.py docs/game-team/tools/drill_game_team_loop.py` → OK
- `python3 docs/game-team/tools/drill_game_team_loop.py` → **114/114 checks passed**（原 106 + 新 8）
- 真实仓库 `tick --dry-run` → `wait: task T-20261220-001 running`（非 budget skip）；`state.json` md5 前后不变；未跑真实 tick、未动 S5 任务
