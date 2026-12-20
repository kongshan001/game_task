# 2026-12-19 · 持续迭代游戏团队工作流 Game Team Loop（T-20261219-003）

> 来源：用户构想（飞书 2026-12-19）——建一个含策划/全栈程序/QA/市场调研/游戏美术的游戏开发团队，围绕某个游戏品类持续挖创新点，每小时驱动、按版本号发布，用户能从每个版本判断团队是否持续产生正反馈（多版没差异 = 团队本身有问题）。
> 产出：`docs/workflows/game-team-loop.md`（设计全文）、交互版 `docs/workflows/game-team-loop.html` + `docs/game-team/shots/`（截图 + `verification.json`）；本轮只设计，落地见 follow-up T-20261219-004。

## 6 条可复用结论

1. **团队 = 7 角色 agent + 1 个确定性调度脚本 + 用户（最终裁判）。** 复用现有 6 个 agent，只新增 `game-market-researcher`（市场/深度玩家侧：品类扫描 + 差评痛点 + 机会清单 + 每版玩家视角体验分）；它 ≠ `game-designer`（设计侧），不做规格/评分裁决、不给 QA/美术放行。RACI 每行唯一 A、一任务一角色。
2. **9 个 stage 的状态机**：`S1 调研 → S2 策划 → S3a 美术 brief → S3b 美术 → S4 程序 → S5 QA → S6 独立美术复评 → S7 玩家复盘 → S8 版本发布（exec finalize）`。纯逻辑版可走美术跳过 waiver；QA/美术 REJECT 只回退实现/美术（fix ≤2、attempt ≤2）；红队只在止损或大版本插入。每 stage 用 `<stage>.json` gate 契约让 tick 可机读。
3. **版本号 `v0.x.y` +「无用户可感知 delta 不算版本」。** 每版必须有玩家语言一句话变更 + 同机位 before/after 图或 10s GIF + ≥1 指标 before→after + 体验分 delta + QA/美术签字 + 下一版假设；纯工程改动静默记 `v0.x.y` 内部构建并计 streak。看板 `versions.html` 内联 JSON（不用 fetch、file:// 可开、0 外链），一眼看趋势/一句话变更/前后对比/分维 delta/用户裁定。
4. **正反馈可判定、止损会开火。** 体验分 0–10（乐趣 20% / 清晰 15% / 新鲜 20% / 深度 15% / 完成度 15% / 再玩 15%），每维挂证据、模拟必标【模拟】；`Δ ≥ +0.5` 且过门禁（QA PASS、P0=0、P95 ≤33.33ms、avg ≥30、退化 ≤10%、视觉 ≥7.0 无 P0）→ positive；`|Δ| < 0.5` 为 flat；用户「认可/不认可」覆盖自动判定。**连续 2 版非 positive → 自动红队审计 + 用户 `pivot / iterate / stop`**，`iterate` 只许 1 次且必须换主假设。反刷分：rubric 冻结、append-only、永远对比上一版、单主假设、红队 7 项抽查。
5. **节拍 = cron 快速 tick + dispatcher detached worker。** 复用 `game_task_autosync.py` 范式：cron `7 * * * *` 只跑 `game_team_loop.py tick`（读 `state.json` → 检查 in-flight/done/failed/git 发布 → 至多 enqueue 1 个阶段任务 → 秒退），实际干活由 dispatcher 的 `claude -p --agent <role>` 或 `exec` 任务完成（cron turn 约 2 分钟被 SIGKILL 不影响）。**单 in-flight × 每小时 1 步 × 9 stage ≈ 每天 1 个版本**；`task_dispatcher MAX_WORKERS=3` 不改，team 只占 1 槽；`--init` 默认 `paused: true`（装而先停），`flock` + 先写 state 后 enqueue 幂等，日 ≤12 任务/≤1 版、周 ≤5 版、活跃 08:00–23:00、磁盘 <3GiB 停。
6. **首个试点 = `godot-extraction-raid`（2D 俯视角搜打撤）。** 已有 2 轮迭代、smoke 286、P95 28.46ms/avg 51.04、21 张截图 + GIF/MP4、纯 GDScript 零外部资产，且 `gameplay-innovation-research` 已有搜打撤 seed（B2 背包即护甲 19 分 / B9 假声源 19 分 / B1 18 / B7 18）与 B2 一页 brief → 三版预注册：`v0.1 B2 L1 → v0.2 B2 可读化+可构筑（否则 pivot B9）→ v0.3 第二条创新线 + 真人与用户试玩`。

## 关键设计参数（速查）

| 项 | 值 |
| --- | --- |
| 新 agent | `.claude/agents/game-market-researcher.md`（T-004 落地） |
| 状态/看板 | `docs/game-team/state.json`、`versions.json`、`versions.html`、`VERSIONS.md`、`backlog.md` |
| 新计划文件 | `docs/task-plans/game-team.md`（专放 GTL 任务） |
| tick | `cc-connect cron add --cron "7 * * * *" --exec "... game_team_loop.py tick" --timeout-mins 2 --silent`（不动 911eeb15/07e5d0de） |
| 止损 | `no_improve_streak ≥ 2` → 红队 + `pivot/iterate/stop`；`iterate ≤ 1` |
| 门禁 | QA PASS + P0=0 + P95 ≤33.33ms + avg ≥30 + 退化 ≤10% +（视觉）≥7.0 无 P0 |
| 人工命令 | `--pause/--resume/--decide/--user-verdict/--abandon-version/--reset-budget` |

## 一句话

**复刻项目的下一步不是「再做更多 demo」，而是把角色链变成状态机、把每个版本变成一个有玩家语言 delta 的可验证实验、把「连续 N 版没改进」写进止损规则——用户看板一眼就能判团队有没有在产生正反馈。**

## 关联

- 设计全文：`docs/workflows/game-team-loop.md` · 交互版：`docs/workflows/game-team-loop.html` · 截图与自检：`docs/game-team/shots/`
- 上游：`docs/workflows/game-replication-playbook.md`（门禁/三层证据）、`docs/design/gameplay-innovation-research.md`、`docs/design/gameplay-innovation-portfolio.md`、`docs/cost-analysis/2026-12-deepseek-usage.md`
- 调度：`tools/task_dispatcher.py`、`tools/git_publisher.py`、`tools/game_task_autosync.py`、`tools/task_monitor.py`
- 落地：`docs/task-plans/infra.md` T-20261219-004（新 agent + `tools/game_team_loop.py` + `docs/game-team/` + cron + 最小演练）
