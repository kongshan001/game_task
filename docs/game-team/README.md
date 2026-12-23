# Game Team Loop（GTL）· 持续迭代游戏团队骨架

> 设计：`docs/workflows/game-team-loop.md`（T-20261219-003）· 落地：T-20261219-004 · 2026-12-19
> 一句话：**每小时 tick 检查状态 → 至多入队 1 个 stage 任务 → 秒级退出；每个版本只赌 1 个玩家可感知的假设，连续 2 版没改进就红队 + 人工 pivot/iterate/stop。**
> 当前状态：`state.json` 初始为 **paused**（装而先停）——人工 `--resume` 才会真正消耗 token。

## 效果展示

**版本看板（`versions.html`，单文件自包含 · 内联数据 · 0 外链 · file:// 可开）**

| 空状态（init 后 · 占位） | Mock 数据（v0.2.0 正反馈卡） |
| --- | --- |
| ![empty](shots/10-versions-empty-1440.png) | ![mock](shots/13-versions-mock-card-1440.png) |

![tour](shots/versions_tour.gif)

更多：`shots/12-versions-mock-1440.png`（趋势图 + 版本列表）、`shots/14-versions-mock-390.png`（移动端 390）、
`shots/11-versions-empty-390.png`；自检结果：`shots/versions_verification.json`（`pass: true`）。

## 文件清单

| 路径 | 作用 |
| --- | --- |
| `tools/game_team_loop.py` | 状态机 + 快速 `tick` 入口 + `finalize` + 人工命令（唯一需要执行的脚本） |
| `.claude/agents/game-market-researcher.md` | **新** agent：市场调研 / 深度玩家（S1 品类扫描 + S7 体验分复盘） |
| `docs/game-team/state.json` | 唯一状态源（原子写 + `state.json.bak`；当前 `paused: true`） |
| `docs/game-team/versions.json` | 版本数据（append-only；看板唯一数据源） |
| `docs/game-team/versions.html` | 版本看板（由 `versions.template.html` + 内联 JSON 生成；**不要手改**） |
| `docs/game-team/versions.template.html` | 看板模板（`__GTL_DATA__` 占位；`finalize` 内联写入） |
| `docs/game-team/VERSIONS.md` | 版本纯文本表 |
| `docs/game-team/backlog.md` | 下版 backlog（S7 复盘由 finalize 追加） |
| `docs/game-team/taste-rejections.md` | 已否决方案清单（S2 append-only 更新） |
| `docs/game-team/templates/` | S1–S8 / S0 红队 / VERSION / taste 模板（gate JSON 字段见各模板） |
| `docs/game-team/versions/<ver>/` | 每个版本发布后由 `finalize` 写 `VERSION.md` + `metrics.json` |
| `docs/game-team/tools/drill_game_team_loop.py` | 隔离演练脚本（临时目录跑全链路，不动真实 state/队列） |
| `docs/game-team/tools/verify_versions_html.js` | Playwright 自检（空数据占位 + mock 渲染） |
| `docs/task-plans/game-team.md` | GTL 任务记录（tick 追加 `## T-...` 块；dispatcher 自动更新状态） |

## 常用命令

```bash
# 首次/重置初始化（写 state.json paused + 看板占位 + backlog + taste + 计划文件）
python3 tools/game_team_loop.py --init --project godot-extraction-raid --category 2d-extraction-raid \
  --category-label "2D 俯视角搜打撤" --backlog "B2|背包即护甲|19; B9|假声源|19" --baseline-smoke 286

python3 tools/game_team_loop.py --status [--json]     # 当前版本/stage/in-flight/streak/预算
python3 tools/game_team_loop.py tick --dry-run        # 只看将要做的事（不写盘、不入队）
python3 tools/game_team_loop.py tick                  # cron 入口：秒级检查 + 至多入队 1 个任务
python3 tools/game_team_loop.py --pause [--reason "..."] / --resume
python3 tools/game_team_loop.py --decide pivot|iterate|stop [--hypothesis "..."] [--note "..."]
python3 tools/game_team_loop.py --user-verdict v0.1.0 positive|negative [--note "..."]
python3 tools/game_team_loop.py --abandon-version [--reason "..."]
python3 tools/game_team_loop.py --reset-budget
python3 tools/game_team_loop.py finalize --version v0.1.0   # 仅 S8 exec 任务调用（确定性、0 LLM）
python3 tools/game_team_loop.py digest                       # 每日摘要

# --- GTL v2.0「质变迭代模型」（docs/workflows/game-team-loop.md §10）---
python3 tools/game_team_loop.py --set-baseline-experience 5.5 \
  --baseline-dims "fun=6,clarity=5,novelty=6,depth=5,polish=6,replay=5"   # 版本开始前冻结 baseline（v2）
python3 tools/game_team_loop.py --promote-major W1 --brief "W1 折痕即路"   # 版本未开始/已暂停在 S1 → 当前版本变 major（v1.0.0）
python3 tools/game_team_loop.py --promote-major W1 --start-now --target-version v1.0.0  # 立即重置当前版本为 major（S1 起跑）
python3 tools/game_team_loop.py --major W2                    # 别名；进行中版本 → 标记「下一版 major」（pending_major）
python3 tools/game_team_loop.py --decide rebuild --direction "W1 折痕即路" --idea-id W1   # 保留项目换方向（major，streak 不变）
python3 tools/game_team_loop.py --user-verdict v1.0.0 positive   # v2 唯一 positive 出口（否则 finalize 记 pending_user）
```

### GTL v2.0 要点（`config.tracks.enabled=true` 才启用；旧 state 缺省 v1 兼容）

- **双轨**：`minor`（打磨）| `major`（质变，主版本 +1）。轨道字段 `track` / `version_kind` / `next_version_kind` / `major_due` / `minors_since_major`。
  连续 2 个 minor → `major_due=true`，下一版强制 major；major 预算 2 工作日 / ≤24 stage 任务（`state.major_budget`），**不占日 ≤1 版额度**。
- **major stage 11 步**：`S1 → S2 → S2.5_red_team_challenge → S3a → S3b → S4 → S5 → S6 → S7 → S7.5_red_team_audit → S8`；
  S2.5 红队攻击 idea（fail → 回 S2），S7.5 红队做 G10 独立裁判（fail → 回 S2）。minor 每 3 个带 1 次 S7.5 审计。
- **G10_major_gate（fail-closed，全满足才过）**：`blindtest{n≥5,real_people≥2,different≥3}` + 体验分 Δ≥+2.0 或跨档（≥8.0）+
  `gap_closed` ≥1 维收窄 ≥1.0 + `loop_delta` 非空 + 同机位 before/after + 10s 并排 GIF（`side_by_side`/`compare`/`vs`）+ `boldness≥4`。
  不过 → `kind=major_failed`（不能标 positive）。
- **去模拟自评**：baseline 冻结（`--set-baseline-experience`，同轮不得补算，缺 → `unverified`）；`candidate_verdict` 改名；
  `effective_verdict=positive` 只来自 `user_verdict`（无 → `pending_user` + `awaiting_user`，48h 无回复不开下一版）；
  模拟玩家只作证据；S2 需 `bold_bet` + `loop_delta` + `boldness`；S1 出 top3×6 维对标差距表；S7 不再产出 verdict。
- **分支**：`--decide rebuild --direction "..."`、`--promote-major/--major`、`--user-verdict ... negative` → 下一版强制 major。
- 旧条款（§3.1 版本号 / §4.3 单版判定 / §4.5-1 单一主假设 / §2.1 stage 表）对 v2 track 已 **superseded**，详见 `docs/workflows/game-team-loop.md` §10。
- 模板：`templates/S2.5_red_team_challenge.template.md`、`templates/S7.5_red_team_audit.template.md`；S1/S2/S3a/S5/S7/VERSION 模板已加 v2 字段。

### 跑一次最小演练（隔离，不烧 token）

```bash
python3 docs/game-team/tools/drill_game_team_loop.py        # 230/230 checks（原 114 + v2.0 116），临时目录自动清理
NODE_PATH=$(npm root -g) node docs/game-team/tools/verify_versions_html.js   # Playwright 自检
```

## 状态机（实现摘要）

`S1_market → S2_design → S3a_art_brief → S3b_art → S4_engineer → S5_qa → S6_art_review → S7_player_review → S8_release(exec finalize)`

- 每个 stage 的 worker 写 `<project>/docs/team/<ver>/<stage>.md` + `<stage>.json`（`gate.pass`、`status` 齐全才认）。
- gate 缺失/字段不全按 fail：重试（`max_attempts_per_stage=2`），耗尽 → `blocked` + 自动暂停 + 通知。
- S5 QA / S6 美术复评 `gate.pass=false` → 回 S4 / S3b 修复（`fix_round ≤ 2`），耗尽 → 本版 `abandoned` + 暂停。
- S2 `visual_delta=false` → S3a/S3b/S6 标 `skipped`（waiver），直接走 S4。
- S8 exec 调 `finalize --version <ver>`：聚合 gate → 判 `gates_pass` / G9 / verdict（positive|flat|negative）→ 写 VERSION/metrics/versions.json/versions.html/VERSIONS.md/backlog → 推进下一版；`streak ≥ 2` → `stop_loss_review` → 自动入队 `S0_red_team` → `awaiting_user`（等 `--decide`）。
- 只在 done + `git.json` 已发布（`local_committed/published/no_changes/skipped`）后推进；`state.inflight` 丢失会扫描 pending/running 自动 adopt；pending 文件丢失会用同一 task id 补发。
- 预算 guard：日 ≤12 stage 任务、日 ≤1 发布版本（minor）、周 ≤5 版、活跃 08:00–23:00、磁盘 ≥3 GiB、单阶段 45min（exec 10min）告警不杀、连续 3 个任务失败自动暂停。

## 调度（cc-connect cron）

- 已新增 cron **`a98047d2`**：`7 * * * *`，`--exec "cd /Users/ks_128/Documents/modelfw_demo && python3 /Users/ks_128/Documents/modelfw_demo/tools/game_team_loop.py tick"`，`--timeout-mins 2 --silent`。
- 已有 `911eeb15`（`*/15` 巡检）、`07e5d0de`（每日 09:17 autosync）**未动**；`cc-connect cron list` 共 3 条。
- cron turn 约 2 分钟被 SIGKILL 不影响：tick 只读 state + 至多一次 enqueue（调 `task_dispatcher.py enqueue`）后 0.1s 内退出；长活由 dispatcher detached worker/exec 跑。
- **装而先停**：当前 state 为 `paused: true`，cron 每小时执行也会直接 skip，不消耗 token；人工 `--resume` 才启动。
- 可选每日摘要（未安装，按需手查 `digest`）：`cc-connect cron add --cron "43 9 * * *" --exec "cd /Users/ks_128/Documents/modelfw_demo && python3 tools/game_team_loop.py digest" --desc "Game Team Loop 每日摘要" --timeout-mins 2 --silent`

## 演练结果（T-20261219-004，2026-12-19）

| 项 | 结果 |
| --- | --- |
| `python3 -m py_compile tools/game_team_loop.py` | 通过 |
| `drill_game_team_loop.py`（隔离临时目录，`GTL_ENQUEUE=file` 不启 dispatcher/不调 LLM） | **106/106 checks PASS**：init(paused) → tick/dry-run no-op；resume → dry-run 打印 S1 task JSON（不写盘）；tick 入队 1 个（幂等/重复 tick 不二次入队/adopt orphan）；running/done 无 git 等待；gate 缺失→attempt 2→failed→blocked+paused；pause/resume/abandon；日任务/日版本预算 guard + `--reset-budget`；v0.2 全链 S1→S2→S3a→S3b→S4→S5(REJECT→fix_round 1→S4→S5 PASS)→S6→S7→S8 exec finalize（positive, Δ+0.9, baseline 回填 5.9, 媒体/看板/幂等）；日版本预算拦下一版 + 跨天 rollover；`--user-verdict` 覆盖与 streak 重算；v0.3 flat（Δ0.1）→ streak=1；再判 negative → streak=2 → `stop_loss_review` → S0_red_team → awaiting_user；`--decide iterate`（需 --hypothesis、仅 1 次）/ `pivot`（streak 归零 + reset index）/ `stop`（永久 no-op）；`--status/--json/digest` |
| `verify_versions_html.js`（Playwright，file://） | **pass**：空数据占位可见、0 console error/warning、0 page error、0 外部请求、1440/390 无横向溢出；mock：2 张版本卡、趋势 SVG、Δ 徽标、裁定按钮显示命令、图片加载、主题切换、底部 backlog/命令 |
| 真实仓库 `--init` + `tick --dry-run` + `tick` | state `paused: true`，tick 0.1s 返回 skip，无 pending 入队，`docs/task-plans/game-team.md` 已建 |
| `cc-connect cron list` / `cron exec a98047d2` | 3 条（原 2 条未动）；手动触发 `a98047d2` 完成（last_run 已更新），state 仍 paused、pending 队列未增 |

## 与设计的实现差异（详见设计文档 §8.1）

1. **G9 未过时版本号**：仍按当前版本号记 `kind=internal`（灰卡、计 streak），下一版仍递增 minor（`v0.(x+1).0`），不另起 `v0.x.y` patch 号——避免与已产出的 `docs/team/<ver>/` 目录冲突。
2. **user-verdict 的 negative**：直接记 `effective_verdict="negative"`（≠positive，计 streak），不折叠成 `flat` 标签。
3. **iterate 不重置 streak**：靠 versions 重算（trailing 非 positive）；`pivot` 用 `versions.json.stop_loss.streak_reset_index` 把旧历史排除出 streak 计数。
4. **commit_paths 过滤**：只保留「已存在路径」+ 版本产物目录（实测 `git add` 遇不存在 pathspec 会整条失败 rc=128，导致 `no_changes` 假发布）。
5. **finalize 的 input 约定**：S5_qa.json 需带 `qa{verdict,p0,p1,smoke_checks}` + `perf{fps_avg,p95_ms,dc_max,loadavg}` + `regression`；S6 带 `art_review{score,verdict,p0}`；S7 带 `experience/delta_vs_prev/baseline_experience/perceivable_delta/one_line_change/next_backlog/next_hypothesis`；模板已写明。
6. **差异检测字段**：gate json 的 `visual_delta` 兼容顶层或 `gate.visual_delta`，缺省按 `true`（保守跑美术链）。
7. **每日版本预算 guard 落在「开新版本」时**：已发布 1 个 minor 后，当天 tick 不再开下一版（次日 rollover 自动恢复）；flat/internal 版本不计入当日版本数。
8. **任务 id 扫描**：`T-YYYYMMDD-NNN` 取当天 task-plans/*.md + 队列目录 + `state.allocated_ids` 最大 +1。
9. **`versions/.gitkeep` 未建**：`versions/` 目录首次 finalize 才创建（空目录不入库）。
10. **演练通过环境变量隔离**：`GTL_ROOT` / `GTL_TASKS_DIR` / `GTL_ENQUEUE=file` / `GTL_NO_NOTIFY=1`；生产默认值为仓库根 + `~/.cc-connect/tasks` + 走 dispatcher。

## 已知风险

- 调度器与主 Agent 并发分配同一 `T-YYYYMMDD-NNN` 序号：极小概率撞 id（dispatcher enqueue 会覆盖 pending 文件）；已有 `allocated_ids` + 队列扫描缓解。
- cron 的 `tick` 在 `paused=true` 时不写 `last_tick`，看板更新时间停留在手工命令时间（符合「paused 不改 state」的选择）。
- 真实运行首个 stage 会真实消耗 worker token；未 `--resume` 前无消耗。首版 `v0.0.0` 体验分基线需 S7 同 rubric 补算后回填。
