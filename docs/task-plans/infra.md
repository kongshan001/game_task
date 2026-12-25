# 任务规划 · 环境 / 工具链

## 进行中

## T-20261224-024 · 本地安装部署 Codeg（spacering-net/codeg）并试用 Computer Use
- 来源: 飞书消息（2026-12-24，“帮我本地安装一下那个 Codeg，CODEG，然后部署一下，看一下它能否跑起来，而且用那个 Computer Use 那些功能”）
- 类型: infra（开源工具本地部署 / Computer Use 实测）
- 目标: 安装/启动 `spacering-net/codeg`（Rust，Apache-2.0，~5.1k★，多 Agent 编程工作台；v0.33+ Computer Use：共享窗口/应用/屏幕、截图/点击/输入；`CODEG_COMPUTER_USE=1 codeg-server` 服务端也支持）；验证本机 macOS 12 Intel / 无 Docker 能否装起来跑（server 127.0.0.1:3080 + UI 截图），试用 Computer Use 工具并记录权限边界
- 交付: `docs/codeg-eval/`（README 报告 + 安装/运行日志 + 截图 + verification）+ 可选 HTML；媒体
- 约束: localhost only；不暴露公网；不打印 token；不绕过 macOS TCC 权限；无 Docker；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261224-024/result.md
- 结果: ① **核实** `spacering-net/codeg`（★5,066 / fork 631 / Rust / Apache-2.0；latest v0.59.0，36 资产，含 `codeg-server-darwin-x64.tar.gz` 94.7 MB）；镜像 `xintaofei/codeg` 301→同一 repo；通读 README / `install.sh` / docs（computer-use、deployment）。② **安装**：官方 `install.sh --version v0.59.0`（先读后跑，装用户目录免 sudo）→ `~/.local/bin/{codeg-server(196MB), codeg-cli, codeg-mcp, codeg-computer-helper}` + `~/.local/share/codeg/web`（85MB）；直连 GitHub 42KB/s 太慢，走本机 Clash 代理 9.4MB/s。③ **部署**：默认 3080 被本机 dsh web 占用 → `CODEG_HOST=127.0.0.1 CODEG_PORT=3088 CODEG_BRIDGE_PORTS=off CODEG_COMPUTER_USE=1 CODEG_TOKEN=<600 文件> codeg-server`；只监听回环（3088 + CLI 端点），`/api/health` OK；Playwright Chromium 登录 → 工作台/电脑操作/智能体(20)/协作/导入会话/远程访问，**0 pageerror**，截图 11 张；**发现 `CODEG_TOKEN` 设了也打 stderr → 已轮换（旧 401/新 200）**。④ **Computer Use 实测**：`CODEG_COMPUTER_USE=1` 生效（`computer_available=true`），开关可开，cua-driver 0.36.0 自动下载（79MB），helper 启动（`peer=development`；tarball 版不验签），`computer_status` ready；**硬阻塞：macOS 12.7.6 < 14.4** —— `computer_list_shareable_windows` → 422 `configuration_invalid`「could not start the driver: computer use needs macOS 14.4 or later…」；选窗器 UI 显示同一红字（0 窗口）；权限 `accessibility=false / screenRecording=false`，官方 `computer_request_permission`（accessibility → prompted=true）后仍 false（探测也要起 driver）；源码 `launch_req.rs` 需 AMFI launch requirement（macOS 14.4+）。本机 MacBookAir7,2 最高 macOS 12 → 该机不可用；报告给出 macOS 14.4+ 上手动步骤（权限给 `codeg-computer-helper`）。⑤ **加项**：`/import-sessions` 扫到 385 个本地会话/61 文件夹（`modelfw_demo` 231 可导入，来自 `~/.claude/projects`）；Claude Code 需 npx ACP 适配器（未装）；`acp_list_agents` 20 个。⑥ 风险/未验证：未真调 `computer_*` 工具（工具表来自官方文档+源码）；未接 agent 会话；一次 SIGTERM 未退需 SIGKILL；未用 Docker/未装 dmg。
- 验证: `evidence/verify.txt`（`POST /api/health` → `{"status":"ok","version":"0.59.0","nativeContract":1}`；lsof 仅 `127.0.0.1:3088` 等）；`evidence/ui-probe.json`（pageerrors 0）；`evidence/api-probes.json`；`capture-ui.mjs` 复跑通过（38.6 s）；docs 内 token 出现 0 次

## T-20261224-015 · redblue-lab 打包依赖环境：vendor 工具源码 + 离线 wheels + setup 脚本（免二次下载）
- 来源: 飞书消息（2026-12-24，“redblue-lab，将相关的依赖环境也打包进去，避免用户需要二次下载其他开源项目”）
- 类型: infra（依赖打包 / 离线可复现 / 文档）
- 目标: 把 redblue-lab 用到的外部依赖打包进 `redblue-lab/deps/`：Cairn 0.2.1 / pentest-ai 1.6.3 / PentestGPT v1.0 源码快照（含各自 LICENSE + commit sha）+ 离线 wheels（pip download）+ `setup_deps.py` 创建 venv 离线安装；`run_cairn_round.py` / `run_ptai_round.py` / `run_pentestgpt_round.py` 改为优先仓库内 deps 路径（fallback 保留 /tmp）；README/CREDITS 更新
- 交付: `redblue-lab/deps/`（sources/wheels/setup/README/CREDITS）+ 更新 `redblue-lab/tools/*.py`、`redblue-lab/README.md`、plan；验证（离线安装 OK + 工具 `--help` 可跑）
- 约束: 只打包本地已克隆的（`/tmp/attack-agents-repos` 等）与 pip 下载；记录第三方许可（Cairn AGPL-3.0、pentest-ai MIT、PentestGPT MIT）；不碰 secret（检查 sync SECRET_PATTERNS 防 push protection）；控制新增体积并报告；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261224-015/result.md
- 结果: ① **源码 vendor**：Cairn `8e7e0ea`（0.2.1，AGPL-3.0，6.1 MB）· pentest-ai `fd091a9`（1.6.3，MIT，14.8 MB）· PentestGPT `e8b1bb7`（1.0.0，MIT，1.2 MB）+ `unified-agent` 0.3.0 `acff8ee`（0.4 MB，上游未声明 license）；去 `.git`/`.venv`/`__pycache__`/`build`/`egg-info`，各 LICENSE + README 保留，commit sha 记入 `deps/manifest.json`；`sources/pentestgpt/patched/` = 上游 `pentestgpt_agent/src`（逐字节一致）+ 打过补丁的 pyproject（`+cryptography<46`、`unified-agent` 指向 `../unified-agent`，与 R2 实测 `/tmp/attack-agents-run/PentestGPT-agent` 的改动一致）。② **离线 wheels**：138 个 42.0 MB（cairn 32 / 9.2 MB，ptai 104 / 33.0 MB，pentestgpt 33 / 12.6 MB；含从 sources 构建的 `cairn-0.2.1`、`ptai-1.6.3`、`pentestgpt_agent-0.1.0`、`unified_agent-0.3.0`、`claude_agent_sdk-0.2.204` 纯 Python wheel）；**`claude_agent_sdk` PyPI 平台 wheel 152.7 MB（内嵌 Claude Code CLI）超 GitHub 100 MB 单文件上限未打包**，改用 sdist 构建的 188 KB wheel（SDK 回退 `PATH` 上 `claude`，Cairn local 本就要求）。③ **`setup_deps.py`**：`python3 -m venv deps/venvs/<tool>` + `pip install --no-index --find-links deps/wheels -r requirements/<tool>.txt`（纯离线），幂等、`--check`/`--force`/`--tool`/`--skip-smoke`；实测 cairn 13.7 s · ptai 41.9 s · pentestgpt 9.5 s，venv 共 218 MB（41 / 129 / 47，`.gitignore` 不入库）。④ **run 脚本**：`resolve_*()` = `RBL_CAIRN_BIN`/`RBL_PTAI_BIN`/`RBL_PTG_BIN` 环境变量 → `deps/venvs/...` → 旧 `/tmp` 路径；bin 缺失报错指向 setup_deps.py。⑤ **secret 检查**：`tools/sync_game_task.py` 的 `SECRET_PATTERNS` 扫 `redblue-lab` 1765 文件 → 上游 `pentest-ai/tests/` 7 文件 11 处假 key / PEM 头命中 → 字面量拆分最小脱敏（运行时值不变，`py_compile` OK）→ 复扫 **0 命中**（deps 1509 文件 / 整树 1765 文件；CREDITS §4 记录）；另注：sync 默认排除 `*.lock`（4 个 uv.lock）与 `.env.*`（`pentestgpt/repo/.env.example`），不进归档但源码快照在。
- 验证: `python3 redblue-lab/deps/setup_deps.py --check` → `assets: OK`；3 个 bin `--help` 全 OK：`cairn --help`（`Usage: cairn [OPTIONS] COMMAND [ARGS]...`）、`ptai --help`（`Usage: ptai [OPTIONS] COMMAND [ARGS]...`）、`pentestgpt-agent --help`（`usage: pentestgpt-agent [-h] --goal GOAL --target TARGETS`）→ `result: PASS`（3.1 s，exit 0）；三个 venv `pip check` 均 `No broken requirements found`，安装包集合与 `requirements/*.txt` 逐项一致（仅差 pip 自身与 `-`/`_` 归一化）；`python3 -m py_compile` 三个 run 脚本 + setup_deps.py OK；resolver 三种模式实测（vendored / env 覆盖 `/custom/ptai` / 隐藏 deps 回退 `/tmp/...`）；`du -sh redblue-lab/deps` = **283 MB**（含 venv 218 MB）/ 不含 venv **65 MB**（sources 25 + wheels 40）。

## T-20261224-016 · redblue-lab 依赖打包后 上传 GitHub：game_task sync（T-20261224-015 依赖）
- 来源: 同上；依赖: T-20261224-015
- 类型: infra（归档同步 / 发布）
- 目标: 015 本地 commit 后 → `sync_game_task.py --check` → 磁盘预检 → `--target ../game_task --commit --push` → 核验远端 main 含 `redblue-lab/deps/`（sources/wheels/setup）
- 交付: game_task 新 sync commit + 树证据 + plan
- 约束: 不 force push；只读 HEAD 已跟踪文件；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261224-016/result.md
- 结果: ① 015 已本地 commit（`b57f21b`，`redblue-lab/deps` 1232 tracked 文件）；`--check` 复核 behind 5（source `b57f21b`，archived `dc56b29`）；`df -h /` 空闲 13.6 GiB ≥ 8 GiB ✓；② 一次跑通 `python3 tools/sync_game_task.py --target ../game_task --commit --push`（13:30:04→13:42:09，**12m05s**；load avg ~2–5 远低于 T-009 时的 85–219）：tar 2.8 GiB / 白名单 12,188 文件 → 校验通过（密钥扫描 0 命中，跳过 33 排除文件，最大 20.5 MiB `blender-anime-sister/xiaoling.blend`）→ **无 GitHub push protection 拦截**（015 的脱敏 + 新 Stripe 规则已生效）→ commit **`80fc1d5ea3f38117670e040766633cd0af18fd08`**（1,224 个变更，含 `redblue-lab/deps` 1,216 个新文件）→ push 第 1/3 次成功（不 force）。
- 验证: `git -C ../game_task ls-remote origin main` = 本地 HEAD = `80fc1d5ea3f38117670e040766633cd0af18fd08` ✅；`git -C ../game_task ls-files | grep -c '^redblue-lab/deps/'` = **1,216**（wheels 138 · sources 1,070 · requirements 3 · setup_deps.py / manifest.json / README.md / CREDITS.md / .gitignore），含 `redblue-lab/deps/setup_deps.py`、`redblue-lab/deps/manifest.json`、`redblue-lab/deps/requirements/{cairn,ptai,pentestgpt}.txt` ✅；`redblue-lab/` 合计 1,469 tracked 文件；`du -sh ../game_task/redblue-lab/deps` = 61M，最大单文件 `cryptography-45.0.7-cp311-abi3-macosx_10_9_universal2.whl` 7.0 MB；`git -C ../game_task status --short` 0 行 ✅；`--check` → `synced: true, behind_commits: 0` ✅；`pushed: true`。
- 备注: 源 1,232 → 归档 1,216 差 **16 个**均为既有排除规则（非本任务删改）：`*.lock` 4 个 `uv.lock` + `.env.*` 1 个 `pentestgpt/repo/.env.example` + `.github/` 11 个（cairn 1、pentest-ai 9、pentestgpt 1）；015 的 `deps/venvs/`（218 MB，gitignored）未入库；本行 plan 改动为 sync 后新本地修改，留待下次 sync；未 force push、未改 015 产物、未删数据。

## T-20261224-009 · 补同步最新 2 个 commit（game-client-honeypot-lab 等）到 GitHub game_task
- 来源: 飞书消息（2026-12-24，“上面那些调研…都提交到 GitHub 了吧…好几个任务推进结果也要提交到 GitHub，让我可以下载看得到”）
- 类型: infra（归档同步 / 发布）
- 目标: `sync_game_task.py --check` 显示落后 2 commits（`2eed96b` T-20261224-008 game-client-honeypot-lab + `73fad7c` T-20261224-007 plan 记录）→ 磁盘预检（13GiB ✓）→ `--target ../game_task --commit --push` → 核验远端 main 含 `game-client-honeypot-lab/README.md` 等
- 交付: game_task 新 sync commit（ls-remote 核对）+ 树清单证据 + plan
- 约束: 不 force push；只读 HEAD 已跟踪文件；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261224-009/result.md
- 结果: ① `--check` 复核落后 2（source `73fad7c`，archived `4645e1c`）；`df` 空闲 13 GiB ≥ 8GB ✓；② **发现 `game-client-honeypot-lab/`（`2eed96b`，165 tracked 文件）不在 sync 白名单**（T-007 备注已预警）→ `tools/sync_game_task.py` 的 `INCLUDE_TOP_EXACT` 加 `game-client-honeypot-lab` + `project_type` + README 归档内容行（本地 commit `c2c36e6`；156/165 允许，9 个 `.env.backup` 按密钥文件规则排除）；③ 首跑 sync：`89ff8bc`（源 `c2c36e6`，10,972 文件 / 2.7 GiB）被 **GitHub push protection（GH013）** 拦截「Stripe API Key」：`game-client-honeypot-lab/artifacts/build_manifest.json:19`、`runs/run_02/transcript.jsonl:13,75`（T-20261224-008 蜜罐实验合成诱饵 `sk_live_…`）→ 14 个 tracked 文件（3×b_honeypot + 6×run 快照 `.env.backup` + 3×transcript.jsonl + build_manifest.json + tools/build_artifacts.py）脱敏为 `sk_live-REDACTED-FAKE-KEY`，README 合规行注明，`SECRET_PATTERNS` 补 `[sr]k_(?:live|test)_[A-Za-z0-9]{16,}` 规则（本地 commit `dc56b29`）；`git -C ../game_task reset --hard bc8b8db` 丢弃未推送本地 commit（不 force）；④ 重跑 sync 成功：源 `dc56b29` → game_task **`e30fdb5bd0805f369a679318e2fb339972b5f517`**（10,972 文件 / 2,910,000,084 B，最大 20.5 MiB `blender-anime-sister/xiaoling.blend`，跳过 17 排除文件，commit 164 变更，push 第 1/3 次成功，不 force）。
- 验证: `git -C ../game_task ls-remote origin main` = 本地 HEAD = `e30fdb5bd0805f369a679318e2fb339972b5f517` ✅；`git -C ../game_task ls-files | grep -E '^game-client-honeypot-lab/' | wc -l` = **156**（含 `README.md`、`index.html`、`runs/metrics.json`、`tools/build_artifacts.py`）✅；`cat-file -e` 抽查 8 文件全在：`docs/attack-agents-survey/README.md`、`docs/attack-agents-demo/README.md`、`docs/honeypot-survey/README.md`、`docs/honeypot-demo/README.md`、`redblue-lab/README.md`、`game-security-lab/README.md`、`docs/workflows/ai-security-offense-defense.md`、`docs/experience/2026-12-24-game-client-honeypot.md` ✅；归档内旧 `sk_live_…` 全文 0 命中、`REDACTED-FAKE-KEY` 命中 14 文件（game-client-honeypot-lab 6：README / build_manifest.json / 3×transcript.jsonl / build_artifacts.py；其余为 T-20261224-003 的 honeypot-demo 7 + 本 plan 提及）、归档 `tools/sync_game_task.py` 含白名单与 Stripe 规则 ✅；`git -C ../game_task status --short` 0 行 ✅；sync 输出 `pushed: true`、`target_commit e30fdb5…`（synced）✅。
- 备注: 耗时 **2806s（08:46:30→09:33:16，46m46s）**（机器 load avg 85–219 引起校验慢 + 新增 1 条正则 ≈ +1/7 扫描量；首跑 08:05:33→08:41:20 亦 ~36min）；同步完成后 8s（09:33:24）又有新源 commit `6be8034`（T-20261224-011 GTL S2.5）落地 → 当前 `--check` behind 1，留待下次 sync（`d709b17` T-010 已是 `dc56b29` 祖先，已归档）；本行 plan 改动提交后留待下次 sync；未 force push、未删数据。

## T-20261224-007 · 游戏安全 lab + AI 安全攻防工作流 上传 GitHub：game_task sync（T-20261224-006 依赖）
- 来源: 飞书消息（2026-12-24，“把相关的工作流整理出来放到 GitHub 上面，方便其他项目参考”）；依赖: T-20261224-006
- 类型: infra（归档同步 / 发布）
- 目标: T-20261224-006 本地 commit 后 → `sync_game_task.py --check` → 磁盘预检/清理可再生缓存 → `--target ../game_task --commit --push` → 核验远端 main 含 `game-security-lab/README.md` 与 `docs/workflows/ai-security-offense-defense.md`
- 交付: game_task 新 sync commit + 树包含证据 + plan
- 约束: 不 force push；只读 HEAD 已跟踪文件；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261224-007/result.md
- 结果: T-20261224-006 已本地 commit `94d0445`（git.json `local_committed`）；`--check` 落后 1；磁盘空闲 13 GiB ≥ 8GB（无需清理）。并行任务 T-20261224-003 正在做同一 repo 的 sync（首跑被 GitHub push protection 拦在 honeypot 合成 AWS key → 脱敏 `7852d50` + sync 脚本补 AKIA 规则；其 `81a41be` 顺带把 `game-security-lab` 纳入 `INCLUDE_TOP_EXACT`/project_type/README）→ 本 worker 不并发重复 sync（避免 `git rm -r .` 互踩），等其完成：`81a41be` → game_task `73c798b`（10,815 文件 / 2.9 GB，02:30:27→02:40:50 ≈ 10m23s，push 一次成功）。复核 `73c798b` 已含 `game-security-lab/` 279 文件 + `docs/workflows/ai-security-offense-defense.md` + `docs/experience/2026-12-24-game-security-lab.md` + `redblue-lab/` 253 + `docs/honeypot-demo` 48；随后本 worker 提交本 plan 并补跑 freshness sync 把 plan 完成记录一并归档。
- 验证: `git -C ../game_task ls-remote origin main` = 本地 HEAD = `bc8b8db8d51bc53e680bed79da9bc8ac52cbf2af`；`ls-files | grep -E '^(game-security-lab/|docs/workflows/ai-security-offense-defense\.md|redblue-lab/|docs/honeypot)'` → `game-security-lab/README.md` + 279 文件（app 7 / index.html / rating 10 / rounds 240 / shots 10 / tools 10）、`docs/workflows/ai-security-offense-defense.md`、redblue-lab 253、docs/honeypot-demo 48 + docs/honeypot-survey 16；`git -C ../game_task status --short` 0 行；`sync_game_task.py --check` → synced true / behind 0。
- 最终同步: 本 worker 提交 plan（`4645e1c`）后补跑 `sync_game_task.py --target ../game_task --commit --push` → game_task `bc8b8db`（源 `4645e1c`，10,815 文件 / 2.9 GB，02:43:15→02:54:15 = 660s，push 第 1/3 次成功，不 force）；game_task 树内已含本 T-007 完成记录。
- 备注: `game-security-lab` 白名单由 T-20261224-003 的 `81a41be` 加入（T-20261224-006 未改 sync 脚本）；本任务未 force push、未删数据、未改 T-006 产物；本行（追加）提交后将留待下次 sync 进入。

## T-20261224-003 · redblue-lab 上传 GitHub：game_task 手动 sync（T-20261224-002 依赖）
- 来源: 飞书消息（2026-12-24，“把上面这些信息都完整的记录下来，然后上传到 GitHub 上面吧”）；依赖: T-20261224-002
- 类型: infra（归档同步 / 发布）
- 目标: `redblue-lab` 等本地 commit 后，`sync_game_task.py --check` → 磁盘预检（需 ≥8GB；不足则清理可再生缓存）→ `--target ../game_task --commit --push` 同步进唯一 GitHub 仓库 `game_task` → 核验远端 main 含 `redblue-lab/README.md` 等
- 交付: game_task 新 sync commit（ls-remote 核对）+ 树包含证据；更新 plan
- 约束: 不 force push；只读 HEAD 已跟踪文件；不改数据；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261224-003/result.md
- 结果: 最终 game_task `73c798b`（源 `81a41be`）已 push，远端 main = 本地 HEAD，含 redblue-lab 253 文件 + game-security-lab 279 + docs/attack-agents-demo 40 + docs/honeypot-demo 48（共 10,815 文件 / 2.9 GB）。过程：① 确认 T-20261224-002 已本地 commit `b61a291`（git.json local_committed / pending_sync），`--check` 落后 10 commits；② 磁盘 3.93 GiB < 8 → `uv cache clean`（8.6 GiB / 26.8 万文件）+ `npm cache clean --force`（_cacache 4.4 GiB）→ 空闲 13.0 GiB；③ 首跑 sync 成功推送 `232dcc0`（源 `b61a291`、10,232 文件、12m44s），但核验发现 **`redblue-lab/` 不在 sync 白名单**（被静默过滤，0 文件进归档）→ `tools/sync_game_task.py` 的 `INCLUDE_TOP_EXACT` 加 `redblue-lab` + `game-security-lab`（并行完成的 T-20261224-006，commit `94d0445`），补 `project_type` / README 归类；④ 二跑 sync 被 **GitHub push protection（GH013）** 拦截：`docs/honeypot-demo/logs/07b-honeymcp-cognitive.log:11` 的 HoneyMCP 合成假 AWS key（T-20261224-005 产出）→ 7 个 honeypot 文件的合成 AWS 凭据脱敏为 `AKIA-REDACTED-FAKE-KEY` / `REDACTED-FAKE-AWS-SECRET`（字节级替换保留行尾，README 合规行注明），`sync_game_task.py` SECRET_PATTERNS 补 `AKIA[0-9A-Z]{16}` 与 `AWS_SECRET_ACCESS_KEY[=:]<40>` 规则；丢弃未推送的本地 commit（`git -C ../game_task reset --hard 232dcc0`，不 force）；⑤ 三跑 sync 成功：`81a41be` → `73c798b`（10,815 文件 / 2.9 GB，push 一次成功，02:30:27→02:40:50 约 10m23s）。
- 验证: `git -C ../game_task ls-remote origin main` = `73c798b26217c452840fc125345ebeff41149921` = 本地 HEAD；`git -C ../game_task status --short` 0 行；树含 `redblue-lab/README.md`、`redblue-lab/index.html`、`redblue-lab/rating/rating.md`、`redblue-lab/shots/demo.gif`（+ verification.json + 6 图）、`game-security-lab/README.md`、`docs/attack-agents-demo/README.md`、`docs/honeypot-demo/README.md`、`docs/experience/2026-12-24-redblue-lab.md`；`git grep -E 'AKIA[0-9A-Z]{16}|gh[pousr]_|sk-'` 0 命中；`--check` → synced=true / behind 0。
- 备注: 本次 infra.md 改动未进 HEAD（工作区未提交），将在下次 sync（git_publisher 本地 commit 后）进入 game_task；`docs/honeypot-demo` 7 文件脱敏的是 T-20261224-005 的合成假凭据，无真实凭据。

## T-20261223-003 · 落地 GTL v2.0「质变模型」（按 2026-12-20 红队复盘 §6 草案）
- 来源: 飞书消息（2026-12-23，“来试验下游戏开发效果”）；依据: `docs/game-team/retro/2026-12-20-user-critique.md` §6（v2.0 条款草案）
- 类型: infra（GTL v2.0 实现 / 质变门 / 双轨版本）
- 目标: 把 retro §6 的 GTL v2.0 关键条款实现进 `tools/game_team_loop.py` + `docs/workflows/game-team-loop.md` + 模板：双轨 minor/major（连续 2 minor 强制 major 等）、G10_major_gate、去模拟自评（baseline 冻结 / user_verdict 唯一 positive / boldness 权重）、红队前置（S2.5/S7.5）、`--decide rebuild` / `--promote-major`、schema 增量；drill 回归全过
- 交付: 改 `tools/game_team_loop.py`、`docs/game-team/tools/drill_game_team_loop.py`、`docs/workflows/game-team-loop.md`、`docs/game-team/templates/`；验证记录
- 约束: 不动 paused 的 state 数据（代码兼容）；不改其他项目；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261223-003/result.md
- 结果: 落地 GTL v2.0（`tools/game_team_loop.py`，v2 语义由 `config.tracks.enabled=true` 激活，旧 state 缺省 v1 兼容）：① 双轨 minor/major（track/version_kind/next_version_kind/major_due/minors_since_major/minor_release_count/rebuild_count/pending_major/major_budget；`bump_major` 主版本+1；连续 2 minor 强制 major；major 11 stage 含 S2.5_red_team_challenge / S7.5_red_team_audit；major 预算 2 日/≤24 任务、不占日 ≤1 版额度）；② `G10_major_gate` fail-closed（blindtest n≥5/real≥2/diff≥3 + 体验分 Δ≥+2.0 或跨档≥8.0 + gap_closed≥1.0 + loop_delta 非空 + before/after+10s 并排 GIF + boldness≥4；不过 → `kind=major_failed` 不能 positive）；③ 去模拟自评（baseline 冻结 `--set-baseline-experience`、同轮不补算、缺→unverified；`candidate_verdict`；`effective_verdict=positive` 只来自 `user_verdict`，否则 `pending_user`+awaiting_user；streak v2：仅 major positive 归零、minor positive 不清零只记 polished）；④ 红队前置（S2.5 失败回 S2 / S7.5 G10 独立裁判失败回 S2；minor 每 3 个带 S7.5；反伪装）；⑤ `--decide rebuild --direction`、`--promote-major/--major [--brief] [--start-now] [--target-version]`、`--user-verdict negative → major_due`、`--init --v2`；⑥ 模板：新增 S2.5/S7.5，更新 S1（对标差距表）/S2（bold_bet/boldness/loop_delta/direction_delta）/S3a（direction_delta）/S5（blindtest）/S7（每维三数、不再产出 verdict）/VERSION/README；⑦ `docs/workflows/game-team-loop.md` §10（v2.0 条款 + §10.8 差异表 D-v2-1..11）+ §3.1/§4.3/§4.5-1/§2.1 superseded 标注；`docs/game-team/README.md` v2 用法；`versions.template.html` verdictInfo 支持 pending_user/unverified + major/major_failed 徽标。
- 验证: `python3 -m py_compile tools/game_team_loop.py docs/game-team/tools/drill_game_team_loop.py` OK；`python3 docs/game-team/tools/drill_game_team_loop.py` → **230/230 checks**（原 114 + 新 116：major 通过路径/G10 pass、G10 fail+major_failed、连续 2 minor 强制 major、user_verdict 唯一出口、小 positive 不清零 streak、--promote-major/--major、--decide rebuild、S2.5/S7.5 入队、major 预算 tasks/days guard、baseline 冻结 unverified、日版预算 bypass）；真实 `--status` 可读、`tick --dry-run` → skip paused；`state.json`/`versions.json`/`versions.html` md5 前后不变；模板内联 JS `node --check` OK。
- 经验: `docs/experience/2026-12-23-gtl-v2.md`

## T-20261223-004 · 启动 GTL v2.0 首次质变试验：纸折小镇 · W1「折痕即路」major（T-20261223-003 依赖）
- 来源: 同上；依赖: T-20261223-003（v2.0 落地）
- 类型: infra（GTL 试验启动 / 质变 trial）
- 目标: 按 003 落地的 v2.0 入口，把 `web-papercraft-town` loop 设为 **major 试验**：主假设 = W1「折痕即路」（纸镇折纸解谜，先 1 屏 L0）；版本切 v1.0.0（major）；resume；重新启用 cron `a98047d2` + tick 入队首 stage；之后按 v2.0 流程自动推进
- 交付: state 配置（major/W1/v1.0.0）、resume、cron enabled、首个 stage 任务入队确认 running、更新 plan
- 约束: 不绕过 v2.0 门禁；不改其它项目；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261223-004/result.md
- 结果: GTL v2.0 首次 major 质变试验已启动（GTL-20261220-151429 · web-papercraft-town）。① baseline 体验分冻结 4.6（fun5/clarity5/novelty6/depth2/polish7/replay2，v1 权重加权；现有证据近似，可在 v1.0.0 finalize 前 `--set-baseline-experience` 覆盖）；② `--decide rebuild --idea-id W1 --target-version v1.0.0` → v1.0.0（track=major，11 stage 含 S2.5_red_team_challenge / S7.5_red_team_audit；主假设 W1「折痕即路：把纸镇折成解谜游戏——折一个角，地上多出一条路（折/展改变可行走面与连通性）；先做 1 屏 L0」）；旧 v0.1.0 inflight T-20261220-011 记 incident `inflight_orphaned` 并清空、PAUSED 哨兵清除、paused=false、status=active、rebuild_count=1；③ 补 GTL v2 prompt（`tools/game_team_loop.py`）：S1 `benchmark_gaps`（top3×6 维对标差距表）/ S3a `direction_delta`+overhaul 提案 / S4 major 回归口径 / S5 `blindtest` 的 v2 必填块；drill 仍 **230/230**；④ cron `a98047d2` 重新 enabled；tick → 首 stage **T-20261223-006** `[GTL v1.0.0 · S1] 市场/品类调研`（game-market-researcher）已入队并 running（pid 55598）。
- 验证: `python3 tools/game_team_loop.py --status` → v1.0.0 major/S1_market/inflight T-20261223-006；`tick --dry-run` → T-20261223-006（prompt 含 v2 S1 必填块）；`tick` 0.47s enqueued；`~/.cc-connect/tasks/running/T-20261223-006/` status=running；`python3 docs/game-team/tools/drill_game_team_loop.py` → 230/230；`cc-connect cron list` → a98047d2 ✅ enabled。

## T-20261223-002 · 吸收 OhMyGame 优点到游戏研发团队（playtest 协议 / 画布 / skills 互通）（T-20261223-001 follow-up）
- 线程: T-20261223-001（OhMyGame 拆解评估）；关联: T-20261220-012（GTL 差评复盘）
- 来源: 飞书消息（2026-12-23，“吸收下优点”）
- 类型: infra（外部工具经验吸收 / GTL 升级 / 试玩协议）
- 目标: 按 `docs/ohmygame-eval/README.md` 的「可借鉴」清单落地（不替换 GTL、不登录/不发布、不付费）：① 升级 playtest 协议（step DSL + state 断言 + failedRequests + 多玩家隔离）写入 `docs/workflows/playtest-protocol.md` + 模板；② GTL S5 QA / S7 引用该协议 + 模板更新；③ 统一画布模板；④ Agent Skills 互通说明；⑤ 7 角色 `docs/agent-knowledge/<role>/SOURCES|EXPERIENCE` 记 OhMyGame 经验；⑥ 可选 catalog+risk+confirm 概念
- 交付: `docs/workflows/playtest-protocol.md`、`docs/game-team/templates/`（PLAYTEST_STEPS/PLAYTEST_REPORT/PROJECT_CANVAS 模板）、`docs/workflows/game-team-loop.md` 引用更新、`docs/agent-knowledge/` 经验条目、`docs/experience/2026-12-23-ohmygame-adopt.md`
- 约束: 不替换 GTL；不登录/不注册/不付费/不 public 发布；不改 paused 的 state；工具改动小；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261223-002/result.md
- 结果: ① `docs/workflows/playtest-protocol.md`（playtest-v1：step DSL `wait/press/hold/click/type/expect/snapshot/shot`、Web `window.__GAME_PLAYTEST__` / Godot `PLAYTEST_STATE` 状态钩子、`playtest_report.json` schema 含 steps/expects/stateSnapshots/screenshots/consoleErrors/pageErrors/failedRequests/players/durationMs/verdict、`--players ≤4`、`--record`；明确自动试玩只证明能跑/状态对不证明好玩/质变；与 S5 G6 关系=必要非充分）；② 模板 `docs/game-team/templates/{PLAYTEST_STEPS.template.md,PLAYTEST_REPORT.template.json,PROJECT_CANVAS.template.md}` + `templates/README.md` 3 行；③ `docs/workflows/game-team-loop.md` §2.1 S5/S7 + §4.2 + 新增 §8.3「借鉴 OhMyGame（采纳/不采纳）」；④ 7 角色 `docs/agent-knowledge/<role>/{SOURCES,EXPERIENCE,CHANGELOG}.md` 各 +1（E-20261223-001，共 21 文件）；⑤ `docs/experience/2026-12-23-ohmygame-adopt.md`。验证：`json.load` 模板 OK；相对链接 36 条 0 缺失；`agent_evolve.py --lint` 7 roles / 0 issues / 0 broken links；`state.json` md5 不变且 paused。

## T-20261220-010 · 让游戏团队 Agents 吸收 awesome-gamedev-agent-skills v3.0（82 skills + Game Loop）
- 来源: 飞书消息（2026-12-20，用户分享今日头条视频 https://m.toutiao.com/video/7721305933011255848/（64s，UP 航空原理科普社）：`gamedev-skills/awesome-gamedev-agent-skills` 82 项技能 + 1 智能路由、12 引擎、路由通过率 99.2%、v3.0 新增 Game Loop；“让我们的游戏开发团队 Agent 吃一下这一个经验”）
- 类型: infra（外部经验吸收 / skills vendor 更新 / 角色知识库）
- 目标: 我们 2026-11-29 已 vendor 该仓库旧版（79 skills，`third_party/awesome-gamedev-agent-skills`）并激活子集（`gamedev-router` 等）；现在上游 v3.0.1 为 82 skills + Game Loop。核对差异 → 更新 vendor → 激活新增相关 skills → 把 role→skill 路由与经验喂给 7 个 `game-*` agent 知识库（SOURCES/EXPERIENCE/CHANGELOG）与 `docs/workflows/game-dev-skill-router.md`
- 交付: vendor 更新（SOURCE sha）；`.claude/skills/` 激活更新；`.claude/agents/game-*.md` 技能路由引用；`docs/agent-knowledge/<role>/` 经验条目；`docs/workflows/game-dev-skill-router.md`；验证
- 约束: 不整库全激活（按之前“子集激活”策略）；Apache-2.0 署名；agent 名不变；不动正在跑的 GTL 任务；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261220-010/result.md
- 结果: ① 核实上游：`gamedev-skills/awesome-gamedev-agent-skills` 最新 `4a1a306d4edd3b7668012d3f5a2849246ed5be10`（2026-12-20，release v3.0.1 2026-12-14，Apache-2.0，~16.7k star）= **82 skills**（旧 79 → +3：`game-loop` workflows、`game-visuals` disciplines、`web-game-playtest` web-engines；无删除）；router 重写为「意图优先 + All skills 名单」；基线升 Godot 4.8 / Unity 6.7 LTS / Unreal 5.9；新增 `evals/GAME-LOOP.md`（410 请求，precision 96.85% / recall 99.21%，自述 batched 非 held-out）。② vendor 更新：rsync 上游到 `third_party/awesome-gamedev-agent-skills/`（82 SKILL.md + router + docs + 3 evals；保留 LICENSE/NOTICE；排除 docs/assets、scripts、tests、templates、.github、.claude-plugin、CHANGELOG、CONTRIBUTING、triggers.json）；`SOURCE.md` 更新 pin/差异/审计。③ 激活子集 24 → **27**：新增 `game-loop`、`game-visuals`、`web-game-playtest`（均写 Project note + Apache-2.0 署名）；23 个旧 active 整目录重同步并重贴署名/Project note（Godot 4.6 / three.js r180 门禁）；`gamedev-router/SKILL.md` 用 v3.0.1 router 正文重建 + 项目激活门禁/快速路由卡/GTL 说明，`references/` 同步；`ACTIVATION-NOTES.md` / `NOTICE` 更新。④ 喂 7 agent：每个 `.claude/agents/game-*.md` §4 加「技能路由」块（本角色常用 active skill + 版本门禁；frontmatter 不变，8,752–11,413 B）；`docs/agent-knowledge/<role>/` 共 +11 条 v3.0 经验（MR+1 / designer+1 / AD+1 / artist+1 / engineer+3 / QA+3 / red-team+2）、SOURCES +17 行、CHANGELOG 各 1 节；`docs/workflows/game-dev-skill-router.md` 更新到 v3.0.1（§0–§15：新增清单、版本门禁表、Game Loop vs GTL 对照、安全审阅、风险）；新增 `docs/experience/2026-12-20-gamedev-skills-v3.md`。⑤ 未动 GTL 运行文件（web-papercraft-town / game-team / game_team_loop.py 未改）。
- 验证: `find third_party/awesome-gamedev-agent-skills/skills -name SKILL.md | wc -l` = **82**（router 另 1）；`.claude/skills` 26 个上游副本 + gamedev-router name==目录，26 个带 `4a1a306d` 署名注释、14 个带 Project note；7 agent frontmatter PyYAML 解析 7/7、name==文件名、工具集未变、体积 ≤12,288 B；`python3 tools/agent_evolve.py --lint` → `7 roles / 0 issues / 0 broken links`（67 active 经验）；修改文档相对链接 0 断链；`python3 .claude/skills/godot-nodes-scenes/scripts/check_godot_project.py agent-probes/gamedev-skill-router/platformer-2d` → 0 errors / 0 warnings；上游离线校验（/tmp 浅克隆）：`scripts/validate-skills.py --strict` → 83 skill files All checks passed，`scripts/run-trigger-evals.py --check` → 410 evals OK for 82 skills（在线 LLM 选择器 eval / tests/web 未跑：上游 scripts/tests/triggers.json 未 vendor 且需判官/npm ci）；`git diff --stat`（工作区含其他任务未提交改动）255 files, +5328/−3565；本任务 commit_paths 范围 234 files, +4857/−3105（不含 untracked 新增：`.claude/skills/{game-loop,game-visuals,web-game-playtest,performance-optimization/assets}/`、`third_party/.../{game-loop,game-visuals,web-game-playtest,evals/GAME-LOOP.md,...}`、`docs/experience/2026-12-20-gamedev-skills-v3.md`）。
- 经验: `docs/experience/2026-12-20-gamedev-skills-v3.md`

## T-20261220-002 · 修 GTL `wall_min_today` 跨夜记账 bug（S4 跨夜导致 12-20 早间 tick 连续被 wall-time 预算卡住）
- 来源: 2026-12-20 排查“定时任务有什么作用”时发现：08:07/09:07/10:07 的 GTL tick 全部 skip `daily wall-time budget reached`（wall_min_today=600）——`accrue_wall` 用 `now - enqueued_at`，S4 于 22:07 enqueue、22:24 完成，但下一次 tick 已是 08:07，整夜 600 分钟被计入当天 wall-time（360 上限）→ 卡死；已手动 `--reset-budget` + tick（T-20261220-001 S5_qa 入队）临时恢复
- 类型: infra（GTL 调度器 bugfix / 预算记账）
- 目标: 修 `tools/game_team_loop.py` 的 `accrue_wall`：用任务实际完成时间（task status.json 的 `finished`）或按 active_hours 裁剪，跨夜间隔不再计入当日 wall-time；补 drill 回归用例（22:07→22:24 完成，次日 08:07 tick：wall_min≈17 而非 600，且能继续 enqueue 下一 stage）；跑通 drill
- 交付: 修 `tools/game_team_loop.py`；`docs/game-team/tools/drill_game_team_loop.py` 新用例；更新 plan/experience
- 约束: 不改 state 字段语义；不动正在跑的 S5（T-20261220-001）；现有 drill 全过；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261220-002/result.md
- 结果: 修 `tools/game_team_loop.py` 的 `accrue_wall`：① 新增 `task_finished_at()`（done/failed 目录 `status.json.finished`，兜底 `result.json`）与 `task_created_at()`（`task.json.created`，供 adopted 任务还原起点），优先 `finished - min(enqueued_at, created)`；② 新增 `active_window_minutes(start, end, active_hours)` 逐日切窗，只计 `active_hours` 内分钟（跨夜/非活跃时段不计）；③ 无 `finished` 时退化为 `now` 再按 active_hours 裁剪；④ 单任务封顶 `stage_timeout_min`（S8 exec 用 `exec_timeout_min`）；⑤ `reconcile_inflight` 的 done/failed 两个调用点传入 task `path`；`rollover_budget` / state 字段语义不变（同 active 窗口 22:07→22:24 仍计 17.0）。drill：`docs/game-team/tools/drill_game_team_loop.py` 新增 `_run_wall_time`（隔离 tmp root：S4 12-19T22:07 enqueue + finished 22:24 → 12-20T08:07 `tick_run` → `wall_min_today=17.0`、不 skip、S4 pass→入队 S5 任务、inflight 时间为 08:07）与 4 条 `accrue_wall` 单元断言（同窗 17 / 无 finished 裁剪+封顶 45 / 跨 23:00 只计 10 / exec 封顶 10）；`_seed_skeleton` 改为内置固定 v0.0.0 基线 perf.json（不再 copy 真实项目 perf.json——S4 已把真实 raid.fps_avg 改为 109.67，原 drill 在 check 1 预存失败）。
- 验证: `python3 -m py_compile tools/game_team_loop.py docs/game-team/tools/drill_game_team_loop.py` 通过；`python3 docs/game-team/tools/drill_game_team_loop.py` → **114/114 checks passed**（原 106 + 新 8）；真实仓库 `python3 tools/game_team_loop.py tick --dry-run` → `wait: task T-20261220-001 running`（非 `skip: daily wall-time budget reached`），且 `docs/game-team/state.json` md5 前后一致（`39d82ac80b910ea2f3971c9bf9818f26`），未跑真实 `tick`、未动 T-20261220-001。
- 经验: `docs/experience/2026-12-20-gtl-wall-time-bugfix.md`

## T-20261219-007 · 角色自迭代机制：每个团队 Agent 持续外部学习 + 经验沉淀 + 能力升级（T-20261219-004 follow-up）
- 线程: T-20261219-003/004（持续迭代游戏团队 Game Team Loop）；依赖: T-20261219-004、T-20261219-006
- 来源: 飞书消息（2026-12-19，用户澄清：“游戏开发团队里每个角色都应该是自己本身就可以做持续迭代、持续吸收外部经验的……开发过程中遇到问题→网上查资料→借鉴好方法→沉淀成自己的经验或提升能力，做成一个持续迭代的过程”）
- 类型: infra（agent 自迭代 / 经验知识库 / 外部学习循环）
- 目标: 为 7 个游戏团队 agent 建「自迭代」机制：每个角色有经验知识库（EXPERIENCE/SOURCES/CHANGELOG）；任务中遇到问题→检索外部→验证→沉淀经验条目；agent 定义加「自迭代/经验循环」段；周期性 evolve（角色复盘任务：回顾近期经验/失败 + 外部检索 → 更新经验库与自身能力）；与 Game Team Loop 衔接；种子经验来自我们既有沉淀
- 交付: `docs/agent-knowledge/<role>/`（7 角色：README/EXPERIENCE/SOURCES/CHANGELOG + 种子条目）；`.claude/agents/game-*.md` 增加自迭代段（name/frontmatter 不变）；`docs/workflows/agent-self-evolution.md` + game-team-loop.md 衔接说明；`tools/agent_evolve.py`（或扩展 loop：status/plan/enqueue/dry-run）；验证记录
- 约束: agent 名不变；不破坏 dispatcher；有来源+日期的真经验（不编造）；agent md 体积控制（防膨胀）；不自动长期烧 token；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261219-007/result.md
- 结果: 落地「角色自迭代（Self-Evolving Agents）」：① 7 角色知识库 `docs/agent-knowledge/<role>/`（README 能力档案 / EXPERIENCE 经验 log / SOURCES 外部来源 / CHANGELOG 升级史）+ 总索引 `README.md` + `TEMPLATE.md`，写入 **24 条真实种子经验**（market-researcher 3 / designer 3 / art-director 3 / artist 4 / engineer 4 / qa-lead 3 / red-team 4，全部追溯到 task id / docs/experience / game-tech / design，无编造）；② 7 个 `.claude/agents/game-*.md` 追加 §11「自迭代与经验循环」（开工读自己知识库 → 遇到问题外部检索 → 本任务验证 → ≤3 条经验；无 web 工具角色用 Bash 只读 curl 或 SOURCES 待检索；result 末尾 `经验回流：` 行），frontmatter/name/tools/文件名不变，体积 8,190–10,932 B（≤12 KB）；③ 机制文档 `docs/workflows/agent-self-evolution.md`（三层循环 / 触发 / 质量门槛 / GTL 衔接 / 共享边界 / 工具 / 风险）+ `docs/workflows/game-team-loop.md` §8.2 衔接（不改 `game_team_loop.py`/`state.json`/dispatcher 状态机）；④ 工具 `tools/agent_evolve.py`（`--status [--json]`、`--lint`、`--plan <role|due> [--out] [--enqueue]`，默认 dry-run 写 `/tmp`，显式 `--enqueue` 才走 dispatcher；到期规则 ≥7 天或 ≥2 个已发布版本；未装 cron、未自动入队）；⑤ `docs/experience/2026-12-19-agent-self-evolution.md`。
- 验证: `python3 tools/agent_evolve.py --lint` → 7 roles / 0 issues / 0 broken links；`--status` → 24 active / 0 superseded / 0 due；PyYAML 7/7 frontmatter 通过（name==文件名、description/tools 合法、无 model:/services:、0–11 节齐全、与 HEAD 完全一致）且体积 ≤12 KB；`--plan game-engineer` dry-run → 生成 `T-YYYYMMDD-NNN` evolve 任务 JSON（category=infra、agent=game-engineer、context_paths=6、evolve 字段、4.2 KB prompt 含近期失败/完成摘要，不写盘/不入队）；隔离入队演练（`AE_ROOT` + `AE_TASKS_DIR` + `AE_ENQUEUE=file`）：pending JSON 正确、plan 块插在 `## 队列` 之前、`AE_TODAY=2026-12-30 --plan due --limit 1` 只选到期 1 个（`age 11d >= 7d`）、真实今天无到期 exit 0 无任务；`python3 -m py_compile tools/agent_evolve.py` 通过。

## T-20261219-006 · 按选型方案升级游戏团队 Agent（外部 agent 参考 + 复刻经验整合）（T-20261219-004/005 依赖）
- 来源: 同上（用户反馈：外部成熟 agent 拿来用，别从零造；结合过往复刻经验整合到现有 Agent）；依赖: T-20261219-005（选型方案）、T-20261219-004（骨架落地）
- 类型: infra（agent 定义升级 / 经验整合）
- 目标: 按 `docs/agent-library-survey/README.md` 方案升级 `.claude/agents/`：参考/采用指定外部 agent（agency-agents 等，MIT 署名）改写 6 个 `game-*` agent + `game-market-researcher`，结构对齐外部好实践（身份/使命/规则/工作流/交付物/成功指标/沟通风格），并整合我们的复刻经验（playbook/experience/game-tech/QA 门禁/媒体/验收/许可）；agent 名不变，不破坏 dispatcher
- 交付: 更新 `.claude/agents/*.md`；`docs/agent-library-survey/CREDITS.md`；更新 playbook/plan；验证（frontmatter 合法/名称不变/无断链）
- 约束: 引用外部文本保留 MIT 许可/署名；保持中文语境与角色边界；不破坏 dispatcher；不改其他项目
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261219-006/result.md
- 结果: 按 `docs/agent-library-survey/README.md` §6–§7 升级 7 个 `.claude/agents/game-*.md`（`game-designer` / `game-engineer` / `game-qa-lead` / `game-art-director` / `game-artist` / `game-red-team` / `game-market-researcher`）：统一 10 节模板（0 一句话身份 → 1 身份与记忆 → 2 核心使命 → 3 边界/文件所有权 → 4 上下文输入 → 5 核心规则 → 6 工作流 → 7 交付物标准 → 8 成功指标 → 9 沟通风格 → 10 自检与交接）；全部中文；**文件名 / `frontmatter.name` / `description` / `tools` 不变**（dispatcher `--agent` 兼容）；删《废墟花园》/`godot-garden/` 硬编码。融入外部方法（agency-agents MIT：godot-gameplay-scripter / godot-shader-developer / technical-artist / testing-evidence-collector / testing-reality-checker / design-ui-finish-gate-reviewer / game-designer / security-ai-generated-code-auditor / product-trend-researcher / product-feedback-synthesizer / design-ux-researcher / research-synthesist；wshobson qa-tester/team-reviewer；VoltAgent ui-ux-tester；中文措辞参考 agency-agents-zh）+ 复刻经验（E0/E1/E2 三档证据、真实 GPU 截图、fail-closed、P95≤33.33ms/avg≥30/loadavg、tech_refs/asset_ids 复用门禁、`gamedev-router` skills、许可/IP、README 效果展示 + 媒体、GTL S1–S8 gate json、`关键 skills / 工具：` 末行、失败续跑五段式）。`docs/agent-library-survey/CREDITS.md` 追加 §7 落地记录（外部源/commit/许可/改写范围 + 7/7 文件尾 MIT HTML 署名）；`docs/workflows/game-replication-playbook.md` §3.1 加 `game-market-researcher` 行 + agent 升级说明 + §7 链接。
- 验证: PyYAML 解析 7/7 frontmatter 通过（`name`==文件名、description 非空、tools ∈ 8 个合法工具、无 `model:`/`services:`、0–10 节齐全、末行 MIT 注释、体积 6,817–9,684 B 均 ≤10 KB）；旧引用 grep（`godot-garden`/`废墟花园`/`garden_scene`/`probe_patrol`/`uizze`/`services:`/`Query context manager`/`model:`）= 0；agent 内引用仓库路径 0 缺失；CREDITS/playbook 相对链接 0 缺失；`git diff --stat` 10 文件 +506/-380。

## T-20261219-003 · 设计「持续迭代游戏团队」多角色工作流（品类挖掘→策划→美术→程序→QA→玩家复盘，版本化循环）
- 来源: 飞书消息（2026-12-19，用户构想：创建一个游戏开发团队（游戏策划/全栈程序/QA/市场调研/游戏美术…），围绕特定游戏品类持续挖掘创新点、让用户体验更好；每天执行的工作流、约每小时驱动，版本号发布，能从每个版本效果判断团队是否持续产生正反馈）
- 类型: infra（团队角色设计 / 持续迭代工作流 / 版本化发布）
- 目标: 设计可落地的「Game Team Loop」：角色职责（市场调研/深度玩家、策划、美术总监、美术、全栈程序、QA、红队）+ 阶段与产物契约 + 版本号规范与看板（每版 changelog/截图/指标/delta）+ 小时级调度/状态机/预算 + 「正反馈」度量与止损规则 + 首个品类/基线试点计划 + 与现有 dispatcher / cc-connect cron / agents 体系衔接
- 交付: `docs/workflows/game-team-loop.md`（结论先行 + 角色/RACI + 状态机流程 + 产物与模板 + 版本规范 + 调度/成本 + 指标/验收/止损 + 首试点计划）+ 可选交互 HTML + 截图；更新 playbook 链接 + experience
- 约束: 本轮只设计不实现（实现另派 follow-up T-20261219-004）；复用现有 6 个 agent 与 dispatcher；不编造；给可执行命令/阈值；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261219-003/result.md
- 结果: 交付 `docs/workflows/game-team-loop.md`（结论先行：7 角色 + 新增 `game-market-researcher` 规格 + RACI + 8 阶段/9 stage 状态机与 gate json 契约 + `v0.x.y` 版本化与 `versions.html` 看板规格 + 体验分 6 维与 `Δ≥+0.5` 正反馈判定 + 连续 2 版无改进止损/红队/pivot-iterate-stop + cron 每小时 tick/state schema/预算/幂等 + 首个试点 `godot-extraction-raid` v0.1→v0.3 + 16 类风险）；交互版 `docs/workflows/game-team-loop.html`；短经验 `docs/experience/2026-12-19-game-team-loop.md`；playbook §7 模板链接加一行。仅设计，未改代码/工具；实现交 T-20261219-004。
- 验证: Playwright 自检通过（`docs/game-team/tools/verify_game_team_loop.js` → `docs/game-team/shots/verification.json`：file:// 可开、0 console error/warning、0 page error、0 外部请求、1440 与 390 无横向溢出、图片全部加载、主题切换/9 stage 切换/版本 tab/判定器 4 态断言通过）；截图 9 张在 `docs/game-team/shots/`；`python3 -m json.tool docs/game-team/shots/verification.json` 通过。

## T-20261219-004 · 落地「持续迭代游戏团队」骨架（新 agent + orchestrator + 版本看板 + 调度）（T-20261219-003 依赖）
- 来源: 同上；依赖: T-20261219-003（设计文档 `docs/workflows/game-team-loop.md`）
- 类型: infra（工作流实现 / agent 定义 / 状态机调度 / 版本化看板）
- 目标: 按设计落地：新增 `game-market-researcher` agent；`tools/game_team_loop.py`（state + tick 快速入队/阶段判定/暂停/预测/预算 guard）；`docs/game-team/`（state/VERSIONS/versions.html 版本看板 + 模板）；按设计配 cc-connect cron（注意 2 分钟 SIGKILL → 只做快速 tick）；做一次最小演练验证链路
- 交付: `.claude/agents/game-market-researcher.md`；`tools/game_team_loop.py`；`docs/game-team/`；cron（如适用）；演练/验证记录；更新 plan + experience
- 约束: 不破坏现有 dispatcher / git_publisher / 已有 cron（911eeb15、07e5d0de 不动）；不自动长期烧 token（先演练、节奏按设计）；不改其他项目；真实核对；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261219-004/result.md
- 结果: ① agent：新增 `.claude/agents/game-market-researcher.md`（市场/深度玩家：S1 品类扫描+痛点+机会+画像；S7 6 维体验分+Δ+backlog；不做规格/实现/QA/美术裁决）。② orchestrator：`tools/game_team_loop.py`（9 stage 状态机 + 快速 tick：flock/单 in-flight/adopt orphan/先写 state 再 enqueue 幂等/补发；`--init/--status/--pause/--resume/--decide/--user-verdict/--abandon-version/--reset-budget/tick [--dry-run]/finalize/digest`；预算 guard：日 12 任务/日 1 版/周 5 版/活跃 08:00–23:00/磁盘 3GiB/attempt≤2/fix≤2/连续 3 失败暂停；无自动 resume/pivot/reset-budget）。③ 版本化骨架：`docs/game-team/`（`state.json` 初始 paused、`versions.json`+基线、`versions.html` 由 `versions.template.html` 内联 JSON 生成、`VERSIONS.md`、`backlog.md`、`taste-rejections.md`、`templates/` 12 份、`README.md` 含效果展示、`versions/` 首次 finalize 创建）；`docs/task-plans/game-team.md`。④ cron：新增 `a98047d2`（`7 * * * *`，`cd repo && python3 .../game_team_loop.py tick`，`--timeout-mins 2 --silent`，手动 `cron exec` 实测完成）；原 `911eeb15`/`07e5d0de` 未动；state 保持 paused。⑤ 文档：设计 §8.1 差异 D1–D11 + 顶部落地标注；experience `docs/experience/2026-12-19-game-team-loop-impl.md`；README 记录命令/演练/差异/风险。
- 演练: `python3 docs/game-team/tools/drill_game_team_loop.py` → **106/106 checks PASS**（隔离 tmp + `GTL_ENQUEUE=file`，不调 LLM/不碰真实 state 与 ~/.cc-connect/tasks）：init paused→tick no-op；resume→dry-run 打印 S1 task JSON（不写盘）→tick 入队 1 个；重复 tick 幂等 + orphan adopt；running/done 无 git 等待；gate 缺失→attempt2→failed→blocked+paused；pause/resume/abandon；预算 guard + reset-budget；v0.2 全链 S1→S2→S3a→S3b→S4→S5(REJECT→fix→PASS)→S6→S7→S8 exec finalize（positive Δ+0.9、基线回填、VERSION/metrics/看板、幂等）；日版本预算 + 跨天 rollover；`--user-verdict` 重算 streak；v0.3 flat→streak1→用户改判→streak2→止损→S0_red_team→awaiting_user；`--decide iterate`（需 --hypothesis/仅 1 次）/pivot（streak 归零）/stop（永久 no-op）。
- 验证: `python3 -m py_compile tools/game_team_loop.py docs/game-team/tools/drill_game_team_loop.py` 通过；`NODE_PATH=$(npm root -g) node docs/game-team/tools/verify_versions_html.js` → `pass: true`（`docs/game-team/shots/versions_verification.json`：file:// 可开、0 console error/warning、0 page error、0 外部请求、1440/390 无横向溢出、空占位可见、mock 2 卡/趋势 SVG/Δ 徽标/裁定命令按钮/图片加载/主题切换）；真实仓库 `--init` 后 `tick --dry-run` 与 `tick` 均为 paused skip（0.1s），无 pending 入队；`cc-connect cron list` = 3 条（911eeb15、07e5d0de、a98047d2）。
- 与设计差异: 见 `docs/workflows/game-team-loop.md` §8.1（D1 G9 未过仍按当前版本号记 internal 下一版递增 minor；D2 user negative 记 negative；D3 iterate 不重置 streak / pivot 用 streak_reset_index；D4 commit_paths 过滤不存在路径防 git add rc=128；D6 日版本预算在开新版本时检查；D8 finalize 自身推进+last_finalize；D9 看板模板+内联；D10 parent=last_done_task_id；D11 visual_delta 缺省 true）。
- 未做: 未 `--resume` 真实运行首个 stage（保持 paused，不烧 token）；未装每日 digest cron；未单独建 `versions/.gitkeep`。
- 后续: T-20261219-007（角色自迭代机制：每个 role 持续外部学习 + 经验沉淀 + 能力升级）

## T-20261218-001 · 只保留 game_task：归档 modelfw_demo / modelfw-tasks + 发布链切换
- 来源: 飞书消息（2026-12-18，“按你推荐处理吧，实际是我想只保留 GameTask”）
- 类型: infra（Git 仓库收敛 / 发布链路 / 归档）
- 目标: ① GitHub 上 `kongshan001/modelfw_demo` 与 `kongshan001/modelfw-tasks` 设 `archived=true`（可逆、不删除）→ 唯一活跃仓库 = `kongshan001/game_task`；② 改造发布链路：`git_publisher.py` 不再 push 已归档的 modelfw_demo（改为本地 commit + git.json 状态，`dep_ready` 兼容）；③ `game_task` 用周期/批量 sync（非每任务——实测约 47 分钟/1.77GB/6.5GB 临时盘）：落后检查/提醒 或 cron 入队 sync 任务；④ 更新 `CLAUDE.md` / `docs/task-routing.md` / playbook 规则表述
- 交付: 归档核验（gh api）；改后 `tools/`；`CLAUDE.md` / `docs/task-routing.md` / `docs/workflows/game-replication-playbook.md` / `docs/task-plans/infra.md`
- 约束: 只 archived 不删；不 force push；不碰工作区 33 项无关未提交改动（只 add 自己改的路径）；sync 前磁盘预检（峰值 ~6.5GB，free ~6.8GB）；不改其他项目；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261218-001/result.md
- 结果: ① GitHub：`modelfw_demo` 本次 PATCH archived=true；`modelfw-tasks` 原已 archived（PATCH 返回 403 read-only，核验 archived=true）；`game_task` 活跃 archived=false。② 发布链：`git_publisher.py` 默认只做本地 commit（`git.json`: status=`local_committed`, local=true, pending_sync=true，并写 `~/.cc-connect/tasks/sync_pending.json`），`git_push: true` 才 push；`git.lock` 改非阻塞（忙时返回 `deferred` 不写 git.json，daemon 20s 重试）；`task_dispatcher.dep_ready()` 白名单加 `local_committed`（保留旧 `published`）；`task_monitor.py` 识别该状态；git_publisher daemon 已重启。③ 周期同步：`sync_game_task.py --check` 只读落后检查（实测 behind=1）；真同步前磁盘预检 ≥8GiB（实测空闲 6.6GiB 安全中止）与 `git.lock` 非阻塞互斥（实测占用时安全退出，game_task 保持 clean）；新增 `tools/game_task_autosync.py` + cc-connect cron `07e5d0de`（每日 09:17，落后且磁盘≥8GB 时入队 detached exec sync 任务后立即退出；原 911eeb15 巡检 cron 未动）。④ 文档：CLAUDE.md / docs/task-routing.md / docs/workflows/game-replication-playbook.md / 本记录。
- 验证: `python3 -m py_compile tools/*.py` 通过；隔离临时仓库演练 7/7（锁忙→deferred 不写 git.json；publish→local_committed 无 push；只提交 commit_paths、无关脏文件/未跟踪未入库；dep_ready=true；重复 publish→no_changes；sync_pending 标记；旧 published 仍 dep_ready）；autosync mock 测试 4/4（低磁盘只提醒不入队、足磁盘 enqueue payload 正确、dedupe、已同步静默）；`--check` behind_commits=1；`gh api` 核验 archived；`cc-connect cron list` 含 `07e5d0de`；`git -C ../game_task status` 全程 clean。
- 未做: 未跑全量 sync（`df` 空闲 6.6GiB < 8GiB 预检门槛）→ 本次改动将在下次 sync 时进 game_task。

## T-20261217-002 · 补同步 game_task 最终归档（12 月任务）+ 自动同步机制排查
- 来源: 飞书消息（2026-12-17，用户问“为什么不是同一提交到 https://github.com/kongshan001/game_task”）
- 类型: infra（最终归档同步 / 工具链）
- 目标: 用 `tools/sync_game_task.py` 把 modelfw_demo 当前 HEAD（feat/ai-slice，含 12 月新增：godot-character-ui/ T-20261214-005、godot-extraction-raid/、godot-astra-vfx/、godot-creek-water-lab/、godot-mecha-infinite/、godot-giant-back-trial/、godot-astra-game-replica/、docs/workflows/ 等）同步到 `~/Documents/game_task` 并 commit+push；远端核对包含；排查 11-30 后未同步原因（git_publisher 未接 sync），给低风险自动化建议
- 交付: game_task 新 sync commit（远端 main 验证）+ 同步结果/文件数/大小/commit sha + 机制说明与建议（更新 infra 计划）
- 约束: 只同步 HEAD 已跟踪文件（不带未提交/未跟踪/私有资产）；不 force push；先 --dry-run 再 --commit --push；真实核对 ls-remote；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261217-002/result.md
- 验证: 12 月路径抽查 12/12 在树（godot-character-ui、godot-extraction-raid、godot-astra-vfx、godot-creek-water-lab、godot-mecha-infinite、godot-giant-back-trial、godot-astra-game-replica、docs/workflows/gpt63-astra-game-day.md、docs/workflows/token-abound-office.md、docs/ai-blender-2mb/README.md、docs/video-to-game-eval/README.md）；`docs/podcast-summaries` 9 文件、`docs/experience` 19 文件；vs 上次 `6caaa4a`：3506 files changed（+658802/−79）、新增 33 个顶层目录、0 删除
- 耗时: dry-run 7:29（449s）；正式 `--commit --push` 47:34（archive+validate ~7.5 min；其余为解压/提交 + 经本机代理 ~0.9 MB/s 上传 1.77GB pack 的 push）
- 阻塞与处理: 首次 dry-run 因磁盘满失败（`git archive` exit 128，APFS 可用仅 261–495 MB）。清理 11-30 遗留 `~/Documents/game_task_sync_p7zvqzci.tar`（1.6GB，同工具临时归档）+ `pip cache purge`（~2.9GB）+ `~/Library/Caches/vscode-cpptools`（~3.7GB，可再生 ipch 缓存）→ 空闲 8.7GB 后重跑成功
- 根因: `tools/git_publisher.py` 只按 `commit_paths` commit+push 到 modelfw_demo origin（feat/ai-slice），无 game_task hook；`tools/` 无其他脚本调用 `sync_game_task.py`；sync 是手动步骤（上次 2026-11-30 12:59 `6caaa4a` 由 T-20261130-007 worker 手动顺带执行）→ 2026-11-30→12-17 共 90 个提交（68 个 12 月）未同步
- 未归档: 3 个新顶层目录不在白名单（`harmonyos-revenue-share-app/`、`web-pixel-breath/`、`wechat-selfuse-app/`）；工作区 34 项未提交改动（含本任务 infra.md 更新、12-16/17 工作流文档修改）按设计未进 HEAD/归档
- 自动化建议（未擅自加 cron / 改 CLAUDE.md）: ① 轻量落后检查（只读 MANIFEST/README 的「来源 commit」vs modelfw_demo HEAD，落后则 cc-connect 提醒，成本≈0）；② 挂进 `task_monitor.py` 巡检项；③ 可选 `git_publisher daemon` 在距上次 sync >24h 或每 N 次 publish 后 detached 触发 sync（需加锁 + 磁盘 ≥8GB 预检；本次实测 47 分钟 / 峰值约 6.5GB / 上传 1.77GB，不建议默认开）；④ runner 收尾 prompt 提醒
- 已知风险: 磁盘仅余 ~5.9GB 空闲（sync 峰值需 ~6.5GB）；push 走代理 ~0.9MB/s 需 ~40 分钟；`git rm -r .` 全量快照使 game_task `.git` 增至 2.3GB（总 5.0GB）；sync 脚本磁盘满时仅抛 traceback、无友好提示

## T-20261212-002 · 私有备忘录/任务甘特总览与定期总结（MVP）
- 来源: 飞书消息（2026-12-12，用户要求备忘录转任务 + 甘特图/进度/里程碑总览 + 定期总结；隐私数据放独立私有仓库）
- 类型: infra（任务管理仪表盘 / 私有）
- 目标: 在 `~/Documents/private-memos/dashboard/` 建私有仪表盘：解析任务队列/状态 + 私有备忘 + `milestones.json`，生成自包含 HTML：甘特（任务/进度/里程碑）、任务表、里程碑板、备忘总览与未转待办；`--summary` 生成周报；不把私有内容写入公开仓库
- 交付: 私有 `dashboard/` + `tools/dashboard.py` + `milestones.json` + 截图；公开计划文件
- 约束: 私有数据只进 private-memos；公开 repo 不得出现；里程碑无日期标 TBD 不编造；不自动创建 cron（给建议命令）；HTML 无 CDN
- 指派: general-purpose worker（dispatcher）
- 状态: done

## T-20261212-001 · 自用微信小程序：个人台账 + 云开发 + openid 白名单
- 来源: 飞书消息（2026-12-12，用户确认用本地找到的 AppID `wxd918ed02c6c0cb2d` 搭自用小程序；要在手机/外面用，后端不上本地电脑）
- 类型: infra（微信小程序 / 云开发 / 自用工具）
- 目标: 建可导入微信开发者工具的 native 小程序：CloudBase 登录、openid 白名单、个人台账 CRUD（收入/支出/分成/其他）+ 汇总；手机随时用，不依赖本地电脑；提供 AppID 配置、云环境占位、部署/白名单/体验版手册
- 交付: `wechat-selfuse-app/`（miniprogram + cloudfunctions/api + project.config.json + preview HTML + README）；截图/媒体
- 约束: 用 AppID `wxd918ed02c6c0cb2d`；不写 AppSecret；白名单在云函数强制、默认拒绝；不登录/不使用用户账号；不发布；不含第三方素材；云环境 ID 由用户填
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261212-001/result.md
- 验证: `node cloudfunctions/api/logic.test.js` → `LOGIC_TEST_OK checks=28`；全部 JS `node --check` 通过；6 个 JSON parse 通过；WXML 标签平衡 2/2；Playwright 390×844 17 断言 / 0 console error / 0 外部请求；截图 3 张 + GIF 6.58s/2.3MB
- 边界: **NOT RUN IN WECHAT**——未登录开发者工具、未创建云环境、未部署云函数、未真机运行、未提交审核；云环境 ID 与 ALLOWED_OPENIDS 待用户配置

## T-20261211-001 · 鸿蒙分成信息 App：政策调研 + 可导入工程 + 环境/提交指南
- 来源: 飞书消息（2026-12-11，用户请求「部署鸿蒙 app 开发环境并提交一个简单的应用，并可以通过应用了解当前支付分成情况」）
- 类型: infra（鸿蒙环境 / App 脚手架 / 政策调研）
- 目标: ① 调研当前华为 AppGallery/鸿蒙应用支付分成政策（官方来源、日期、游戏/非游戏、优惠）；② 产出可导入 DevEco Studio 的最小 ArkTS/ArkUI 工程（展示分成摘要+官方链接，声明非法律意见）；③ 环境/构建/签名/上架指南，明确当前机器阻塞（磁盘 5.7GB vs 官方 100GB/社区 20–50GB、Intel 无模拟器、无真机、无开发者账号）；不安装/不提交
- 交付: `harmonyos-revenue-share-app/` + `docs/harmonyos/` 政策报告/指南 + 预览截图；媒体
- 约束: 只用官方/可查证来源；标注日期/地区；不登录/不使用账号；不安装大 SDK；不承诺上架；不复制他人 app/资产
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261211-001/result.md
- 验证: HTML 预览本机 Chromium 0 console/page error；11 条政策、筛选 11/2/2/2/2/3 全通过；GIF 960×540/3s/6 帧；10 个 JSON/JSON5 解析通过；ArkTS 括号平衡
- 阻塞: 磁盘 5.7GB vs 官方 100GB；Intel Mac 无模拟器；无真机/华为账号/发布签名 → 未安装 DevEco、未运行、未提交；工程标注 SOURCE ONLY / NOT BUILD-VERIFIED

## T-20261130-007 · 沉淀 game-tech 通用游戏技术栈/方案库
- 来源: 飞书消息（2026-11-30，“当前已经复刻的游戏应该沉淀相关优秀的游戏开发技术栈和方案到通用目录下，方便后续复刻复用经验、逐步提高品质”）
- 类型: infra（技术知识库 / 通用方案）
- 目标: 新建顶层 `game-tech/`，从已完成项目/TECH/迭代记录/experience/playbook 提取可复用解决方案：渲染/光照/水体/像素/3渲2/拖尾/体素/程序化、玩法/RTS/TD/自走棋、系统/性能/UI/测试/工具；每条含问题/方案/参数/代码链接/引擎/性能/坑/复用清单/许可；模板与索引
- 交付: `game-tech/README.md`、`INDEX.md`、`SOLUTIONS/`、`templates/`；更新工作流/playbook/sync include；提交并同步 game_task
- 约束: 只文档/索引/模板；链接现有代码不复制第三方/IP；真实指标；区分事实/推断；不外链 CDN
- 指派: game-engineer worker（dispatcher）
- 状态: done

## T-20261129-006 · 复刻“79 项游戏开发技能”路由效果（vendor + 子集激活）
- 来源: 飞书消息（B 站《给AI装上79项游戏开发技能》，https://b23.tv/RjKLO12，2026-11-29；“复刻效果”）
- 类型: infra（AI 技能路由 / 工作流）
- 目标: 把 `gamedev-skills/awesome-gamedev-agent-skills`（Apache-2.0）vendor 到 `third_party/`，在 `.claude/skills` 激活 router + Godot + three.js + 选定 disciplines/genres；做 3 个盲测路由（prompt → 2–3 skills → 代码/QA 证据）；更新我们的路由流程
- 交付: vendor 源码/NOTICE、激活子集、`docs/workflows/game-dev-skill-router.md`、agent-routing/playbook 更新、盲测报告、截图；提交并同步 game_task
- 约束: 不全量激活 79；不全局安装/npx 盲跑；审 skill 文本；Apache-2.0 署名；Godot 4.6 vs 源 4.7 版本核对；不覆盖角色/QA/IP 规则
- 指派: game-engineer worker（dispatcher）
- 依赖: T-20261129-005（共享资产库/工作流改动）
- 状态: done

## T-20261129-004 · 游戏复刻工作流 Playbook（案例/工具/最佳实践）
- 来源: 飞书消息（2026-11-29，“把当前游戏复刻工作流整理并提交，特别是最佳实践案例经验与关联工具也同步整理”）
- 类型: infra（工作流 / 知识沉淀）
- 目标: 汇总 `docs/experience`、task plans、项目 README/TECH/迭代记录、工具链，产出可执行 playbook：阶段/角色/gates、8–12 个最佳实践/失败/重试案例、工具矩阵/命令/许可/坑、checklists/模板；md + 交互 HTML
- 交付: `docs/workflows/game-replication-playbook.md` + `.html` + `agent-routing.md` 链接 + 截图；提交并同步 game_task
- 约束: 只写文档；引用真实 task ID/指标；区分事实/推断；不复制 IP；不编造；HTML 无外链 CDN
- 指派: general-purpose worker（dispatcher）
- 依赖: T-20261129-003（等 game_task sync 脚本就绪）
- 状态: done

## T-20261129-003 · 统一归档同步到 game_task（最终归档）
- 来源: 飞书消息（2026-11-29，“最终都提交到 game_task 就好，modelfw-tasks 可以废弃”）
- 类型: infra（Git 归档 / 工作流同步）
- 目标: 把 `modelfw_demo` 当前 tracked HEAD 的代码/资产/工作流/任务文档快照到 `game_task`；更新 README/MANIFEST；新增可复用 sync 脚本；`modelfw-tasks` 已废弃/归档
- 交付: `game_task` 同步 commit + README/MANIFEST + `tools/sync_game_task.py`；本任务计划/结果
- 约束: 只同步 tracked；排除 bench/harness/cpp/product-scout/ark-examples/缓存/私有；不 force；公开；无密钥；不复制第三方 IP；大文件检查
- 指派: general-purpose worker（dispatcher）
- 状态: done

## T-20261129-002 · 补齐所有任务 README 效果展示（图/GIF）
- 来源: 飞书消息（2026-11-29，“每个任务目录下的README.md中应该补充gif和图的展示效果”）
- 类型: infra（文档/展示规范）
- 目标: 扫描所有任务项目 README，补/规范「效果展示」区：1–3 张关键截图 + 1 个 GIF（无 GIF 从 MP4 转），相对路径；生成媒体索引；无媒体列出不伪造
- 交付: 各项目 README + `docs/readme-media-index.md` + 预览 GIF；提交推送
- 约束: 只改 README/索引/预览 GIF；不改代码/玩法；不外链 CDN；WIP/failed 项目标注
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261129-002/result.md

## T-20261127-006 · 实测腾讯 TencentDB Agent Memory（跨会话长期记忆）
- 来源: 飞书消息（B 站《给 AI 装上长期记忆，腾讯这个框架开源了》，https://b23.tv/mIvaqZU，2026-11-27，37s，UP 你也太不小心了_；简介：腾讯云数据库团队开源 Agent Memory 框架，让 AI 记住跨会话上下文）
- 类型: infra（AI 框架实测 / 长期记忆）
- 目标: 核实并本地试跑 `TencentCloud/TencentDB-Agent-Memory`：L0–L3 记忆层级、Chat Memory/Skill/LLM-Wiki/Code-Graph、Memory Hub、跨会话召回与 Token 节省；给出安装/许可/依赖/可用性结论
- 交付: `agent-memory-test/`（隔离安装/复现脚本、两会话演示、日志/截图、docs 报告）；如有 UI 发截图
- 约束: 不申请/不写死腾讯云付费资源或凭证；密钥只走 env/本地，不入库；官方 vs 社区本地 fork 明确标注；不改现有 memory/路由；真实可复现，失败给阻塞报告
- 指派: general-purpose worker（dispatcher）
- 状态: done

## T-20261126-003 · 新建 game_task 仓库归档游戏代码与资产
- 来源: 飞书消息（2026-11-26，“代码产物、游戏资产都要进 git repo，弄一个新 repo，例如叫 game_task”）
- 类型: infra（Git 归档 / 资产快照）
- 目标: 新建公开仓库 `kongshan001/game_task`，把 modelfw_demo 中已跟踪的游戏代码/资产/文档做一次快照归档，并生成 README/MANIFEST 与增量同步说明
- 交付: `https://github.com/kongshan001/game_task`；快照 commit；README、MANIFEST（任务→目录/commit）、.gitignore；文件数/大小/最大文件/密钥扫描报告
- 约束: 只导出 `git archive HEAD` 的已跟踪文件；不复制未跟踪/忽略内容（`tripo-out/`、`.tripo/`、`.godot/`、`*.blend1`、缓存）；排除 benchmark/harness/cpp/product-scout 等非游戏工程与 T-20261123-002 的第三方 IP；不改 modelfw_demo；公开（内容均已公开）
- 指派: general-purpose worker（dispatcher）
- 状态: done

## 队列

（空）

## 已完成

## T-20261121-044 · 商品截图比价 Web 应用（Product Scout）
- 来源: 飞书消息（2026-11-22，“上传商品截图，全网查同款/同型号最低价与好评差评，给购买渠道/链接/价格/评价摘要”）
- 类型: infra（Web 应用 / 信息聚合）
- 目标: 上传商品截图 → OCR/视觉提取品牌型号等 → 用户可编辑 → 多渠道公开价格/评分/评论摘要 → 购买决策表（渠道/链接/价格/口碑）
- 交付: `product-scout/` 可运行 Next.js 应用；Demo 模式 + 可插拔搜索/视觉 provider；单元/E2E 测试；截图/GIF/MP4；README/ARCHITECTURE；媒体
- 约束: 不绕过反爬/ToS；只用官方或公开搜索 API/链接；不伪造“全网最低”；不持久化用户截图；密钥只走 env；中文 UI；响应式；Demo 数据必须明确标注
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261121-044/result.md

## T-20261119-003 · cc-connect 异步并行任务调度
- 来源: 飞书消息（2026-11-19，要求“不等待上一个任务、并行处理消息”）
- 类型: infra
- 目标: 解决 cc-connect 单会话串行导致消息排队；主路由秒回 + detached worker 并行
- 交付: `tools/task_dispatcher.py`；`CLAUDE.md` / `docs/task-routing.md` / memory 更新
- 约束: 不修改 cc-connect 本体；结果经 `cc-connect send` 回传；worker 使用受信任用户的任务
- 指派: 主 Agent（路由机制维护例外）
- 状态: done
- 产出: 两个 mock 任务并行完成；真实 `claude -p` worker、`--agent game-engineer`、计划状态同步、`cc-connect send -p important-demo` 通知均验证通过
