# game_task — AI 游戏资产最终归档

> 本仓库是**唯一活跃公开仓库**（最终归档：代码 / 资产 / 工作流 / 任务文档）。

- **game_task（本仓库）**：GitHub 唯一活跃仓库，最终归档，长期保存；
- **modelfw_demo**：本地工作区（GitHub remote 已 `archived`，只做本地 commit、不再 push）；
- **modelfw-tasks**：历史任务台账，已废弃并归档，不再更新。

同步为**周期/批量归档**：任务先本地 commit 到 modelfw_demo，再由 `tools/sync_game_task.py`（手动或每日 cron `tools/game_task_autosync.py`）同步到本仓库。

## 快照信息

| 项 | 值 |
| --- | --- |
| 来源仓库 | `kongshan001/modelfw_demo` |
| 来源分支 | `feat/ai-slice` |
| 来源 commit | `dc56b2971085fddae8bd5423bdefed1bc5a30603`（`dc56b29`） |
| 同步时间 | 2026-12-24T09:32:27+08:00 |
| 文件数 | 10972 个源文件 + 3 个生成文件（README / MANIFEST / .gitignore） |
| 归档体积 | 2.7 GiB（工作树） |
| 最大文件 | 20.5 MiB（`blender-anime-sister/xiaoling.blend`） |
| 导出方式 | `git archive HEAD -- <白名单路径>` |
| 同步脚本 | `tools/sync_game_task.py` |

## 效果展示

| Legionfall · 军团陨落 — 总览 | Legionfall — 战斗 | Legionfall — 英雄技能 |
| --- | --- | --- |
| ![Legionfall · 军团陨落 — 总览](godot-legion-td/docs/shots/01_overview.png) | ![Legionfall — 战斗](godot-legion-td/docs/shots/02_battle.png) | ![Legionfall — 英雄技能](godot-legion-td/docs/shots/03_hero_skill.png) |

![Legionfall 10 秒实机](godot-legion-td/docs/legionfall_10s.gif)

> Legionfall 10 秒实机（GIF，仓库内相对路径；更多项目效果图见各项目 README）。

## 归档内容

- **Godot demo**：79 个目录，打开 `project.godot` 即可运行；
- **Blender 资产**：7 个目录，含 `.blend`、GLB、绑定与渲染脚本；
- **Three.js / Web**：`threejs-*` 6 个、`craft-*` 2 个，以及 `web-html-tower-defense`；
- **工具 / 探针**：`agent-probes`、`animation-retarget-kit`、`portable-core`、`foliage-forge`、`action-forge-test`、`tools`；
- **AI 安全红蓝对抗实验室**：`redblue-lab`（Web 安全靶场 NoteBox）、`game-security-lab`（游戏安全靶场 Cloud Ranch）、`game-client-honeypot-lab`（游戏客户端蜜罐/蜜签实验）—— 自研靶场 × 开源攻击智能体多轮红蓝对抗与能力评级；
- **文档**：`docs/` 共 839 个文件（工作流、任务规划、评审、经验）；
- **Agent 与 Skill**：`.claude/agents` 7 个、`.claude/skills` 29 个；
- **项目总数**：106 个顶层项目目录（完整清单见 [MANIFEST.md](MANIFEST.md)）。

## 快速开始

### Godot demo

每个 `godot-*` 目录都是独立工程，用 Godot 4.6 打开或命令行运行：

```bash
godot --path godot-legion-td
```

### Blender 资产

`blender-*` 目录用 Blender 4.x 打开 `.blend`；GLB 导出、骨骼与动画说明见各目录 README。

### Three.js / Web

```bash
cd web-html-tower-defense && python3 -m http.server 8000
```

### 工具

`tools/` 下为 Python / JS 脚本；依赖与命令见脚本头部或所属项目 README。

## 工作流与角色

- 任务路由与派发：[`docs/workflows/agent-routing.md`](docs/workflows/agent-routing.md)
- 任务规划：[`docs/task-plans/`](docs/task-plans/)（索引见 MANIFEST）
- Agent 提示词：[`docs/task-routing.md`](docs/task-routing.md) 与 [`.claude/agents/`](.claude/agents/)
- 玩法创新、角色分工、验收与发布规则见 `CLAUDE.md` 与 `.claude/skills/`。

## 同步方式

在 modelfw_demo 仓库根目录执行（只同步已提交的 HEAD；同步前需 ≥8GB 空闲磁盘）：

```bash
# 落后检查（只读）：对比本仓库记录的来源 commit 与 modelfw_demo HEAD
python3 tools/sync_game_task.py --target ../game_task --check

# 预检：只校验，不修改 game_task
python3 tools/sync_game_task.py --target ../game_task --dry-run

# 同步 + 提交 + 推送（不 force）
python3 tools/sync_game_task.py --target ../game_task --commit --push
```

自动：cc-connect cron 每日运行 `python3 tools/game_task_autosync.py`——落后且磁盘 ≥8GB 时入队一个 detached sync 任务（磁盘不足只提醒、不动归档）。

> 首次大推送建议 `http.postBuffer` ≥ 1 GiB（脚本已设置）；若网络在 500 MiB 附近断开，可绕过代理重试：`git -c http.proxy= -c https.proxy= push origin main`。

## 排除项

脚本按白名单导出，并显式排除：

```text
bench_* / bench_results / benchmark* / bench_config.py / bench_thresholds.json / bench_dll_split
cmodel* / compare.py / demo_batch.py / cpp / pytest.ini / Makefile
ark-examples / product-scout / .github / .cc-connect / tripo-out / .tripo
.godot / .import / *.blend1 / __pycache__ / *.lock / .DS_Store
密钥与凭证文件（.env* / *.pem / *.key / id_rsa* 等）
```

未跟踪文件、工作区未提交修改、任务 JSON、worker 日志、会话数据和私有模型都不会进入归档。

## 版权与许可

仓库内素材应为原创或 CC0 / MIT 等可再分发许可；引用第三方资产时，许可见对应项目 README / LICENSE。请勿提交第三方 IP（角色、Logo、UI、素材）或私有凭证。
Tripo 等生成服务的 API key 只从环境变量或团队密钥读取，不得写入仓库、日志或截图。
