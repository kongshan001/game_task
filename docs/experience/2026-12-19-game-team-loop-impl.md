# 2026-12-19 · Game Team Loop 落地（T-20261219-004）

> 来源：T-20261219-003 设计的 follow-up（飞书 2026-12-19）。产出：`tools/game_team_loop.py`、`.claude/agents/game-market-researcher.md`、`docs/game-team/`（state/versions/看板/模板/演练与自检脚本）、cron `a98047d2`、`docs/task-plans/game-team.md`。说明：`docs/game-team/README.md`；差异：`docs/workflows/game-team-loop.md` §8.1。

## 5 条可复用结论

1. **`git add --ignore-errors` 遇不存在的 pathspec 返回 rc=128 且一个文件都不暂存**（实测）：`git_publisher` 按 `commit_paths` 调它 → 若 `commit_paths` 含未创建目录（如 `assets/`），任务会得到 `git.json: no_changes`（仍算「已发布」）而产物没入库。对策：`commit_paths` 只写「当前已存在路径」+ 已知必然生成的版本产物目录；在 tick 生成任务 JSON 时过滤。
2. **tick 的「先写 state 再 enqueue」+ missing-task 补发要可重建**：补发时不依赖把整个 task JSON 塞进 state，而是用同一 `(stage, task_id, attempt)` 从 state 确定性重建（`parent=last_done_task_id`、`root_task=version_root_task`、`context_paths` 由 stage+version 计算），pending 文件丢了也能幂等补发。
3. **失败任务不能当 `depends_on`**：dispatcher 的 `dep_ready` 只认 `done + git.json`。重试/修复重入若把 failed 任务 id 写进 `depends_on` 会永久卡死 → 用 `last_done_task_id`（仅 done+git 成功时更新）做依赖与 parent。
4. **streak 用 versions 历史重算而不是只靠 +1/-1 计数器**：`--user-verdict` 事后改判也能正确重算；但 `pivot` 必须记 `streak_reset_index`（versions 条数），否则 pivot 后一次 flat 会被重算成 streak=3 立刻再止损。`iterate` 故意不重置 streak，从而自然满足「iterate 仅 1 次，再非正反馈只许 pivot/stop」。
5. **状态机回归用隔离演练脚本最划算**：`GTL_ROOT` + `GTL_TASKS_DIR` + `GTL_ENQUEUE=file` 环境变量把 `init → tick → 队列生命周期(手动模拟 running/done/failed/git) → finalize → 止损/decide` 全链路在临时目录跑（106 checks、~10s、0 token、不碰真实 state 与 `~/.cc-connect/tasks`）；`active_hours` 在演练里改成 `[0,24]` 避免时段依赖。

## 其它细节

- `cc-connect cron add` 的 `--exec` 写入后为只读（`cron edit` 不能改 exec）→ 建错要 `cron del` 重建；给 `--exec` 用绝对路径 + `cd <repo> &&`（照抄 07e5d0de 风格）。
- 看板 `versions.html` 采用「模板 `versions.template.html` + `__GTL_DATA__` 内联 JSON」；Playwright 验证 `file://` 0 外链、空数据占位、mock 卡片/趋势/裁定按钮/390 无溢出。
- 日版本预算（≤1/日）落在「开新版本」时检查：发布 1 个 minor 后当天 tick 不再开下一版，跨天 rollover 自动恢复；flat/internal 版本不计入当日发布数。
