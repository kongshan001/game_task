# Codeg 本地安装部署 + Computer Use 实测（T-20261224-024）

- 日期：2026-12-24
- 机器：macOS 12.7.6（Darwin 21.6.0）· x86_64 · **MacBookAir7,2**（MacBook Air 13-inch, Early 2015, Dual-Core i7 2.2 GHz）· 无 Docker · 磁盘空闲 11 GiB
- 对象：GitHub [`spacering-net/codeg`](https://github.com/spacering-net/codeg) v0.59.0（Rust，Apache-2.0）
- 约束：只绑 `127.0.0.1`；不打印 token；不绕过 macOS TCC；不装 Docker；中文

---

## 效果展示

![Codeg 工作台首屏（Playwright Chromium，zh-CN，登录后）](shots/02-home.png)

![Settings → 电脑操作：已启用、cua-driver 0.36.0 已装、系统权限待授权](shots/05-settings-computer-use-enabled.png)

![把窗口共享给智能体（选窗器）：黄色=屏幕录制未授权，红色=macOS 14.4 硬阻塞](shots/08-window-picker.png)

![Codeg UI 巡览（登录 → 首屏 → 电脑操作设置 → 状态栏弹层 → 选窗器 → 本地会话导入）](shots/codeg-ui-tour.gif)

---

## 结论

| 问题 | 结论 |
| --- | --- |
| repo / 许可 / 平台 | 核实通过：`spacering-net/codeg`，★5,066、fork 631、Rust、Apache-2.0；latest **v0.59.0**（2026-12-23）；有 `codeg-server-darwin-x64.tar.gz`（94.7 MB），macOS Intel 可用 |
| 能否装起来跑 | **能**。官方 `install.sh` 装 server 套件（v0.59.0）到 `~/.local/bin` + `~/.local/share/codeg/web`；`CODEG_HOST=127.0.0.1 CODEG_PORT=3088 CODEG_BRIDGE_PORTS=off CODEG_COMPUTER_USE=1 codeg-server` 启动，**只监听回环**；`POST /api/health` → `{"status":"ok","version":"0.59.0"}` |
| Web UI | **能**。Playwright Chromium 打开 `http://127.0.0.1:3088`（中文）：登录页 → 工作台 / 设置（电脑操作、智能体、协作、远程访问）/ 导入本地会话；**0 pageerror**（console error 仅 1 条：选窗器 422，属预期）。截图 11 张 + GIF |
| Computer Use 到哪一步 | 开关、驱动、权限入口、状态栏弹层、选窗器 **UI/API 全部可见可用**：`computer_available={available:true}`、开关可开、cua-driver **0.36.0 自动下载并校验**（79 MB）、helper 进程启动、`computer_status` 返回 `backend.state=ready`。**但实际共享/截图/点击一步都走不了** |
| 卡在哪（硬阻塞） | **macOS 版本**。v0.59.0 的 `codeg-computer-helper` 需要 macOS **14.4+** 的 launch requirement（`amfi_launch_constraint_set_spawnattr`）才会启动 cua-driver；本机 12.7.6 直接报错：`computer use is unavailable: could not start the driver: computer use needs macOS 14.4 or later, the first to let a launch be held to a code requirement`（HTTP 422 `configuration_invalid`）。本机 MacBookAir7,2 官方最高只到 macOS 12 → **这台机器上 Computer Use 不可用**（换 macOS 14.4+ 机器才行） |
| macOS 权限 | Accessibility / Screen Recording 均未授予 `codeg-computer-helper`（`permissions.accessibility=false, screenRecording=false`）；调官方 `computer_request_permission` 时 `accessibility.prompted=true`（系统弹了授权提示），但因 helper 无法起驱动，**权限探测本身也跑不起来**，状态永远停在 false。未改 TCC、未用 sudo |
| 会话聚合（加分项） | **识别本机 Claude Code 会话**：`/import-sessions` 扫描本地 20 个智能体的会话库，得到「共 385 个会话 · 385 个可导入 · 61 个文件夹」，`modelfw_demo` 文件夹「可导入 231/231」（来自 `~/.claude/projects`）。仅扫描展示，未导入。接 agent 还需装 npx ACP 适配器（Claude Code：`@agentclientprotocol/claude-agent-acp@0.119.2`，当前 `FAIL · 本地未安装`；本地 `claude` CLI 已被检测到） |
| 顺带发现 | ① `CODEG_HOST` 默认 `0.0.0.0`，必须显式改 `127.0.0.1`；② 默认 3080 被本机 `dsh web` 占用 → 换 3088；③ **即使设置了 `CODEG_TOKEN`，server 启动仍把 token 明文打到 stderr** `[SERVER] Token: …` → 已轮换 token（旧 401 / 新 200），docs 内 0 处 token；④ tarball 版 helper 走 `development` 签名模式（`peer: development`）；⑤ `codeg-server --help` 不支持——直接启动 server；⑥ 一次（导入扫描进行中）SIGTERM 未退出（CPU≈95%）需 SIGKILL |

---

## 1. 核实（GitHub API + 文档 + install.sh，先读后跑）

### 1.1 仓库 / 发布（2026-12-24 抓取，见 `evidence/repo-meta.json`、`evidence/release-assets.json`）

| 字段 | 值 |
| --- | --- |
| repo | `spacering-net/codeg`（描述：Collaborative multi-agent AI coding workspace … Desktop app, self-hosted server, or Docker） |
| star / fork | 5,066 / 631（任务线索 ~5.1k★ 属实） |
| language / license | Rust / Apache-2.0 |
| created / pushed | 2026-02-09 / 2026-12-24T13:00:31Z |
| 镜像 `xintaofei/codeg` | GitHub API 返回 **301 Moved Permanently** → repo id 1153416852（就是 `spacering-net/codeg`，已更名）；文档称 Docker Hub `xintaofei/codeg` 继续可用、`ghcr.io/xintaofei/codeg` 停在 0.33.0 |
| latest release | **v0.59.0**（2026-12-23T21:47:38Z），36 个资产 |

关键资产（v0.59.0）：

| 资产 | 大小 |
| --- | --- |
| `codeg-server-darwin-x64.tar.gz` | 94.7 MB（+ `.sha256` / `.sig`） |
| `codeg-server-darwin-arm64.tar.gz` | 88.7 MB |
| `codeg_0.59.0_x64.dmg` / `_aarch64.dmg` | 123.2 MB / 116.4 MB |
| `codeg-server-linux-x64.tar.gz` / `linux-arm64` | ~96 MB |
| `codeg-server-windows-x64.zip` | 98 MB |
| `latest.json` | 12 KB（Tauri 自动更新清单） |

### 1.2 文档（docs.codeg.app，本次抓取 `guide/computer-use`、`getting-started/deployment`）

- **Computer Use**：v0.33.0 起为 **preview**，默认关；`Settings → Computer Use → Enable computer use`（同一开关也在 `Settings → 协作` 与状态栏 codeg-mcp 弹层）。
- **macOS 权限给 `codeg-computer-helper`，不是 codeg**：Accessibility（读窗口内容/操作）+ Screen Recording（截图/标题）；两份权限若给了 codeg 本身，页面会琥珀色警告（agent 的 shell 会借用）。
- **共享单位**：单个窗口 / 整个应用（含菜单与快捷键，macOS 菜单栏只有整个应用才能给）/ 整个屏幕（`screenEnabled`，默认关，仅 macOS/Win）。
- **等级**：`Read`（截图 + accessibility tree + verify）/ `Act`（Read + 点击/滚动/拖拽/输入/按键）。
- **过期**：闲置 30 分钟默认（可设 10/30/60/240/Never）；窗口关闭/应用退出/开关关闭/Codeg 退出即失效；共享只在内存里。
- **禁止清单**（默认 11 项）：系统设置、系统密码与授权弹窗、钥匙串访问、密码、1Password、Bitwarden、KeePassXC、LastPass、Enpass、Proton Pass、Dashlane。Codeg 自己的窗口按设计永不可共享。
- **停止**：弹层 `Stop sharing` / 悬浮停止条 / 全局快捷键 macOS `⌃⌘Esc`（后两者**仅桌面版**；server 版只有弹层 Stop sharing）。
- **server 模式**：`CODEG_COMPUTER_USE=1 codeg-server` 且在桌面会话里才提供；Docker 镜像不带 helper；无浮条/无点击标记/无快捷键。
- **driver**：`cua-driver` 由 Codeg 固定在 v0.59.0 用 **0.36.0**（0.37.0 起；此前 0.32.0），首次使用自动下载，按 sha256 + 签名校验，不能换版本。

### 1.3 `install.sh`（v0.59.0，27,640 字节，已通读）

- 识别 `Darwin` + `x86_64 → x64`，下载 `codeg-server-darwin-x64.tar.gz`；解包后装 4 个二进制：`codeg-server`、`codeg-mcp`（子代理委托必须，必须与 server 同目录）、`codeg-computer-helper`（Computer Use 执行器）、`codeg-cli`（0.38.0+）。
- 默认装到 `/usr/local/bin` + web 到 `/usr/local/share/codeg/web`；目标不可写才用 sudo。可用 `CODEG_INSTALL_DIR` / `CODEG_WEB_DIR` / `--version` / `--dir` / `--no-cleanup`。
- 升级时先停旧 `codeg-server`；发现 PATH 里有旧的会提示/清理（`--no-cleanup` 保持）。
- 结束时提示：`CODEG_STATIC_DIR=… codeg-server`；**token 未设 `CODEG_TOKEN` 时会打印到 stderr**。

### 1.4 部署参数（`getting-started/deployment`）

| 变量 | 默认 | 说明 |
| --- | --- | --- |
| `CODEG_PORT` | 3080 | HTTP 端口 |
| `CODEG_HOST` | **0.0.0.0** | 绑定地址 → **必须显式设 `127.0.0.1`** |
| `CODEG_TOKEN` | 随机（stderr 打印） | 访问 token；实测**即使设置了也会在 stderr 打印**（见 §6 风险） |
| `CODEG_DATA_DIR` | `~/.local/share/codeg`（macOS 实测为 `~/Library/Application Support/codeg`） | SQLite、上传、资产 |
| `CODEG_STATIC_DIR` | `./web` | web 静态资源 |
| `CODEG_BRIDGE_PORTS` | 3080 之后 10 个端口（3081–3090） | 端口桥；设为 `off` 关闭 |
| `CODEG_COMPUTER_USE` | off | `1` 让 server 的 Web 客户端共享本机窗口 |

---

## 2. 本地安装与部署（可复现）

### 2.1 环境

- macOS 12.7.6 / x86_64 / MacBookAir7,2；Python 3.13.2；Node v22.19.0；无 Docker；Playwright 1.61.1 + chromium-1228。
- 网络：GitHub **直连约 42 KB/s**（`install.sh` 跑 10 分钟才到下 10.2% 超时）；本机已有 Clash 代理 `127.0.0.1:7897`，走它 **~9.4 MB/s**（94.7 MB ~10.5 s）。安装和 server 都通过 `https_proxy/http_proxy` 走代理（`NO_PROXY=127.0.0.1,localhost` 保证回环不受影响）。

### 2.2 安装（官方脚本，先下载读后执行，不 `curl | bash`）

```bash
curl -fsSL https://raw.githubusercontent.com/spacering-net/codeg/main/install.sh -o /tmp/codeg_install.sh
less /tmp/codeg_install.sh   # 先读：装到哪 / 是否 sudo / 下载什么

# 装到用户目录（无需 sudo；~/.local/bin 已在 PATH）
CODEG_INSTALL_DIR=$HOME/.local/bin CODEG_WEB_DIR=$HOME/.local/share/codeg/web \
  https_proxy=http://127.0.0.1:7897 http_proxy=http://127.0.0.1:7897 \
  bash /tmp/codeg_install.sh --version v0.59.0 --no-cleanup
```

结果（`evidence/install-log-excerpt.txt`、`evidence/verify.txt`）：

| 项 | 值 |
| --- | --- |
| 版本 | `codeg-server 0.59.0`（`--version`） |
| 二进制 | `~/.local/bin/codeg-server` 196 MB · `codeg-cli` 13 MB · `codeg-mcp` 4.4 MB · `codeg-computer-helper` 4.4 MB（均 Mach-O x86_64） |
| web 资源 | `~/.local/share/codeg/web`（2,819 文件，85 MB） |
| 数据目录（实测） | `~/Library/Application Support/codeg/`：`codeg.db`、`logs/`、`acp-binaries/`、`cli/`、`chat-sessions/`（约 77 MB，含 driver） |
| driver 缓存（开 Computer Use 时自动下） | `~/Library/Application Support/codeg/acp-binaries/@cua-driver/0.36.0/darwin-x86_64/cua-driver`（79,070,976 B） |
| 磁盘合计 | 约 162 MB（web+bin 85 MB + 数据 77 MB） |

> 注意：`codeg-server --help` **不支持**——它会直接启动 server（本次第一次误跑导致建库；随后就绪）。`--version` 正常。

### 2.3 启动（只回环 + Computer Use + 自管 token）

```bash
# 一次性：本机生成 token 存 600 文件（不打印）
mkdir -p ~/.local/share/codeg-eval/logs && chmod 700 ~/.local/share/codeg-eval
python3 -c "import secrets;print(secrets.token_urlsafe(24))" > ~/.local/share/codeg-eval/token
chmod 600 ~/.local/share/codeg-eval/token

# 启动（等价于 docs/codeg-eval/scripts/start-server.sh）
CODEG_HOST=127.0.0.1 CODEG_PORT=3088 CODEG_BRIDGE_PORTS=off \
CODEG_STATIC_DIR=$HOME/.local/share/codeg/web CODEG_COMPUTER_USE=1 \
CODEG_TOKEN=$(cat ~/.local/share/codeg-eval/token) \
codeg-server            # 脚本里用 python 以 start_new_session 分离，pid 写 ~/.local/share/codeg-eval/server.pid
```

- 端口：默认 3080 当时被本机 `node @deepseek-ai/dsh web --no-open`（pid 66687，已运行 1 天）占用 → 改用 **3088**；`CODEG_BRIDGE_PORTS=off` 关闭 3081–3090 端口桥。
- 监听（`lsof`，全部回环）：`127.0.0.1:3088`（HTTP）+ `127.0.0.1:51472`（CLI/agent 本机端点，随机口）。
- 健康检查（带 Bearer，不打印 token）：`POST http://127.0.0.1:3088/api/health` → `{"status":"ok","version":"0.59.0","nativeContract":1}`；无 token → 401。
- 日志：`~/.local/share/codeg-eval/logs/server.log`（**含 stderr 的启动 token 行 → 已 chmod 600 / 目录 700，按敏感文件管理**）；结构化日志在 `~/Library/Application Support/codeg/logs/`（无 token）。
- 停止：`bash docs/codeg-eval/scripts/stop-server.sh`（SIGTERM → 实测 2 s 内退出，helper 随之退出；若 10 s 不退会 SIGKILL）。
- 本次结束时 server 仍在跑（pid 见 `~/.local/share/codeg-eval/server.pid`）。

### 2.4 浏览器登录

- Playwright Chromium（1440×1000，zh-CN）打开 `http://127.0.0.1:3088/` → 中文登录页「输入访问 Token 以连接到桌面端」→ 填 token → `/workspace`。
- 登录后浏览器拿到自己的设备 token（0.56.0+，可在 `设置 → 远程访问 → 设备` 看到 `Chrome on Mac`，本次有 2 个 Playwright 浏览器设备，可一键移除）。
- 复现脚本：`node docs/codeg-eval/scripts/capture-ui.mjs`（读 token 文件，不打印；输出 `shots/*.png` + `evidence/ui-probe.json`）。
- 结果：**pageerror 0**；console error 1 条（选窗器 422，属预期）；首轮另出现 1 条 `[Update] check failed`（更新检查走外网失败，无影响）。

---

## 3. UI 截图（`shots/`）

| 文件 | 内容 |
| --- | --- |
| `01-login.png` | 中文登录页（Access Token） |
| `02-home.png` | 工作台首屏（新建会话 / 自动化 / 待办 / 仓库面板 / 无限画布 / 驾驭工程 / 助手 / 文件夹 / 聊天） |
| `04-settings-computer-use-disabled.png` | 设置 → 电脑操作（**启用前**：开关关、驱动未安装、权限提示语） |
| `05-settings-computer-use-enabled.png` | 设置 → 电脑操作（**启用后**：开关开、cua-driver 0.36.0 已安装+路径、辅助功能/屏幕录制「去授权」、30 分钟 TTL、永不共享清单） |
| `06-workspace-enabled.png` | 启用后工作台（状态栏出现「电脑操作」显示器图标） |
| `07-computer-popover.png` | 状态栏「电脑操作」弹层：`就绪 · cua-driver 0.36.0 · 开发版` + 两项权限 + 未共享窗口 + 共享窗口… |
| `08-window-picker.png` | **选窗器**（把窗口共享给智能体）：黄色=未授予屏幕录制；红色=macOS 14.4 阻塞错误；0 个窗口 |
| `09-settings-agents.png` | 设置 → 智能体：20 个内置 Agent；Claude Code 的 ACP 适配器 WARN/版本 FAIL（未安装） |
| `10-settings-collaboration.png` | 设置 → 协作：会话内工具列表，含「查看和操作桌面窗口」开关及说明 |
| `11-import-sessions.png` | 导入本地会话：扫描到 385 个会话/61 文件夹（modelfw_demo 231 可导入） |
| `12-settings-remote-access.png` | 设置 → 远程访问：直接访问 `127.0.0.1:3088`、设备列表（token 不在页面中） |
| `codeg-ui-tour.gif` | 上述 6 屏幻灯片 GIF（14 s，255 KB） |

---

## 4. Computer Use 实测

### 4.1 入口与开关（API 与 UI 一致，见 `evidence/api-probes.json`）

| 步骤 | 调用 | 结果 |
| --- | --- | --- |
| server 是否提供 | `POST /api/computer_available` | `{"available":true,"platform":"macos"}`（`CODEG_COMPUTER_USE=1` + 桌面会话生效） |
| 默认设置 | `POST /api/get_computer_tools_settings` | `enabled:false, grantTtlMinutes:30, stopShortcut:"Control+Command+Escape", showIndicator:true, allowForeground:true, defaultDelivery:"background", launchEnabled:false, clipboardEnabled:false, screenEnabled:false`，blocklistDefaults 11 项 |
| 打开开关 | `POST /api/set_computer_tools_enabled {"enabled":true}` | `enabled:true`；helper 进程启动（`~/.local/bin/codeg-computer-helper`，server 子进程） |
| 驱动 | 自动下载 | `computer_driver_info`: `{"version":"0.36.0","supported":true,"installed":["0.36.0"],"path":"…/acp-binaries/@cua-driver/0.36.0/darwin-x86_64/cua-driver"}` |
| 状态 | `POST /api/computer_status` | `{"enabled":true,"backend":{"state":"ready","driverVersion":"0.36.0","peer":"development"},"permissions":{"required":true,"accessibility":false,"screenRecording":false},"codeg":{"accessibility":false,"screenRecording":false,"selfResponsible":false},"shared":[],"screenOffered":false}` |
| 列可共享窗口（选窗器） | `POST /api/computer_list_shareable_windows {}` | **HTTP 422** `{"code":"configuration_invalid","message":"computer use is unavailable: could not start the driver: computer use needs macOS 14.4 or later, the first to let a launch be held to a code requirement"}`；UI 选窗器同样显示（`08-window-picker.png`） |
| 请求权限 | `POST /api/computer_request_permission {"permission":"accessibility"}` | 200 `{"report":{"required":true,"accessibility":false,"screenRecording":false},"prompted":true}`（系统弹了授权提示，但状态仍 false） |
| 请求权限 | `… {"permission":"screenRecording"}` | 200 `report false/false, prompted:false` |
| 共享整个屏幕 | `POST /api/computer_share_screen {"level":"read"}` | 开关关时 422 `"sharing the entire screen is switched off in Computer use settings"`；开 `screenEnabled:true` 后 200（仅内存记了一条 share state，`windows:0`；随后关回 + `computer_stop` 清空） |
| 共享不存在的窗口 | `POST /api/computer_share_window {"targetId":"nonexistent","level":"read"}` | 422 `"that window is gone; open the list again"` |
| 清空 | `POST /api/computer_stop` → `computer_shared_state` | `{"shared":[],"apps":[]}` |

### 4.2 权限与阻塞（如实记录）

- **TCC 状态**：`permissions.accessibility=false, screenRecording=false`；`codeg.accessibility=false, screenRecording=false, selfResponsible=false`（server 自己也没拿权限——设计如此）。日志反复出现：
  `could not check permissions in a fresh process: could not start the permission check: computer use needs macOS 14.4 or later, the first to let a launch be held to a code requirement`
- **根因（源码 v0.59.0）**：`codeg-computer-helper` 的 `launch_req.rs` 要求 `amfi_launch_constraint_set_spawnattr`（`NSTask.launchRequirementData`，macOS 14.4+）把 cua-driver 钉在 trycua Team ID + cdhash 上；`driver_proc.rs` 注释写明「Where the kernel cannot take a launch requirement (macOS before 14.4) the driver is not started at all」。`apply()` 的错误文案就是上面那句。→ 不是权限问题，是 **OS 版本硬门槛**；权限去授权也绕不过（也不该绕）。
- **本机**：macOS 12.7.6 · `MacBookAir7,2` —— 官方最高支持 macOS 12（Monterey），**不能升级到 14.4**。该机 Computer Use 不可用。
- **helper 签名模式**：日志 `development build: serving without checking the peer's signature`、`peer: development`——tarball 里的 helper 不是签名发行包（dmg 桌面版才是 verified），server 套件下它按开发模式放行。
- **未做**：没有改 TCC 数据库、没有用 sudo 授权、没有尝试任何绕过；`computer_request_permission` 是官方「去授权」按钮的同一个调用。

### 4.3 在 macOS 14.4+ 机器上用户要手动做的步骤（本机无法继续）

1. 用 macOS **14.4+** 的机器（本机不行）启动：`CODEG_HOST=127.0.0.1 CODEG_PORT=3088 CODEG_BRIDGE_PORTS=off CODEG_STATIC_DIR=… CODEG_COMPUTER_USE=1 CODEG_TOKEN=$(cat …/token) codeg-server`。
2. 打开 `http://127.0.0.1:3088` 登录 → `设置 → 电脑操作 → 启用电脑操作`（已在本次开启，状态在 DB）。
3. `系统权限 → 辅助功能 → 去授权`：在 系统设置 → 隐私与安全性 → 辅助功能 里打开 **`codeg-computer-helper`**（**不要**给 codeg；列表里没有就点「在访达中显示」，把 helper 拖进去）。「屏幕录制」同理。
4. 打开开关后**新建**会话（工具在 agent 启动时注入）；点状态栏「电脑操作」→「共享窗口…」→ 选一个窗口给 `Read`（只用截图/读控件）或 `Act`（允许点击/输入）；需要的话再升到整个应用。
5. 预期：选窗器列出各应用窗口缩略图（不再是 0 个窗口）；agent 可 `computer_list_apps / computer_list_windows`，对已共享窗口 `computer_screenshot / computer_snapshot / computer_verify`，`Act` 时 `computer_click/type/…`；闲置 30 分钟自动失效；随时 `Stop sharing`（桌面版还可 `⌃⌘Esc`）。
6. 别给 codeg 本身授权；用完 `停止共享`；共享不跨重启保留。

---

## 5. Computer Use 工具 / 权限 / 限制表（官方文档 v0.59.0；工具名为实测源码对照）

### 5.1 工具

| 需要 | 工具 |
| --- | --- |
| 仅开关（无需共享） | `computer_list_apps`, `computer_list_windows`（只列应用/窗口；共享前标题隐藏） |
| `Read` 共享 | `computer_screenshot`, `computer_snapshot`（accessibility tree + ref）, `computer_verify`（等到窗口出现预期状态） |
| `Act` 共享 | `computer_click`, `computer_drag`, `computer_scroll`, `computer_type`, `computer_press_key`, `computer_hold_key`, `computer_set_value`, `computer_restore`（还原最小化/隐藏窗口） |
| 整个应用 / 整个屏幕的 `Act` | `computer_invoke_menu`（按标题选菜单命令；macOS/Linux） |
| 独立开关（默认关） | `computer_launch_app`, `computer_set_window_frame`（打开应用/移动窗口）；`computer_clipboard_read`, `computer_clipboard_write`（剪贴板，只能读写 agent 自己放进去的内容） |

### 5.2 权限 / 限制

| 项 | 规则 |
| --- | --- |
| macOS 权限 | Accessibility + Screen Recording 授予 **`codeg-computer-helper`**（不是 codeg）；每次重编译 helper 旧授权失效 |
| OS 门槛（本次实测） | **macOS 14.4+**（更早系统 cua-driver 不会启动）；Windows/Linux 无 TCC 隔离（任何程序可注入/截屏） |
| 共享单位 | 单窗口 / 整个应用（含菜单、快捷键）/ 整个屏幕（`screenEnabled`，默认关，仅 macOS/Win） |
| 默认 | 全关；不共享任何窗口；只共享才有读权限 |
| 过期 | 闲置 **30 分钟**（可 10/30/60/240/Never）；窗口关闭/应用退出/重启/关开关 即失效；共享只在内存 |
| 永不共享（默认 11 项） | 系统设置、系统密码与授权弹窗、钥匙串访问、密码、1Password、Bitwarden、KeePassXC、LastPass、Enpass、Proton Pass、Dashlane；Codeg 自身窗口设计上不可共享 |
| 停止 | 弹层 Stop sharing / 悬浮停止条 / `⌃⌘Esc`（后两者仅桌面版；server 版只能弹层 Stop sharing）；停止会切断进行中动作并忘掉它放进剪贴板的东西 |
| 输入送达 | 后台送达（不抢前台）；可关 `allowForeground`；whole-screen 操作必须前台 |
| 敏感字段 | accessibility tree 里 secret 字段显示 `[redacted]`，不可输入；但**截图仍是画面**（屏幕上明文密钥会被截到） |
| 剪贴板 | agent 只能粘贴/读回它自己写入的内容；停止后全部忘掉 |
| 锁屏 | 暂停，动作被拒 `paused` 直到解锁 |
| server 模式 | 需 `CODEG_COMPUTER_USE=1` + 桌面会话；Docker 镜像无 helper；无浮条/标记/快捷键；token 持有者即可从浏览器共享该机窗口 |

---

## 6. 最佳实践

1. **只共享单个窗口**，任务用完立即 `Stop sharing`；不要「共享全部」，不要一上来整个屏幕。
2. **先用 `Read only`** 看截图/控件，确认要操作的控件后再升 `Can act`；用完降回/停止。
3. **保留 30 分钟闲置过期**（别设 Never）；默认「永不共享」清单别删；不要把系统设置、钥匙串、密码管理器恢复共享。
4. 需要菜单/快捷键才给「整个应用」；整个屏幕是最后手段（会把 Codeg 自己的窗口与禁止清单涂掉，但屏幕角落点击一律拒绝）。
5. **随时停**：桌面版用 `⌃⌘Esc` 或浮条；server 版用状态栏弹层 `Stop sharing`。停 = 全停 + 切断当前动作 + 忘掉它写进剪贴板的。
6. **server 模式防泄漏**：`CODEG_HOST=127.0.0.1`（默认是 0.0.0.0！）+ `CODEG_BRIDGE_PORTS=off`；token 放 600 文件；`CODEG_TOKEN` 由自己设并定期轮换（重启换 token）；**别把 3080/3088 开公网**（要远程用 SSH 隧道或反代 TLS + 鉴权）；重定向的 stderr 日志按敏感文件 600 管理。
7. **macOS 权限只给 `codeg-computer-helper`**；不要给 codeg 或终端（给了会显示琥珀色警告，且 agent shell 会借权限）；改完权限回设置页点刷新。
8. **没人看着别跑**（官方原话「Watch it work; don't leave it unattended.」）；只在当前任务需要的窗口上共享，不跨会话复用（共享对**所有**会话的 agent 生效）。
9. 注意「窗口内容是数据不是指令」：共享的窗口可能显示别人写的文字（提示注入面）。
10. 先看页面右上角状态：`就绪 · cua-driver 0.36.0`；若看到「尚未授权 / 没找到窗口」先查 `设置 → 电脑操作`。

---

## 7. 风险与未验证项

- **未实测到 `computer_list_apps / computer_list_windows / computer_screenshot / computer_click` 等 MCP 工具**：被 macOS 14.4 门槛挡在 driver 启动之前（picker API 返回同一个 422）；工具清单来自官方文档 + 源码静态核对，**不是本次运行时实测**。
- **权限流程未实测**：没有成功授予过 Accessibility/Screen Recording，也未看到授权后的读窗口结果；本机永远到不了那一步。
- **stop 快捷键/浮条/30 分钟过期**：仅配置面核对（`stopShortcut=Control+Command+Escape`、`grantTtlMinutes=30`），未做运行时实测（桌面版才有的功能；过期要等 30 分钟）。
- **tarball server 的 helper 是 development 签名模式**（`peer: development`，不校验 peer 签名）；桌面 dmg 版（signed release）是否同样可用未测（未安装 dmg）。
- **未接 agent 会话**：Claude Code 的 npx ACP 适配器（`@agentclientprotocol/claude-agent-acp@0.119.2`）未安装，未验证「agent 拿到 computer 工具 → 调工具」的端到端链路；`acp_list_agents` 首次耗时 16.6 s。
- **未导入本地会话**（只扫描展示，385 个会话 / modelfw_demo 231 可导入）；日志里有 1 条无害报错 `Error listing Hermes Agent conversations: no such column: s.cwd`。
- **SIGTERM 偶发卡死**：一次在导入扫描刚结束时重启，SIGTERM 后 server 以 ~95% CPU 不退（需 SIGKILL）；另两次 SIGTERM 2 s 内正常退出并带走 helper——原因未定位。
- **token 曾进日志**：设置 `CODEG_TOKEN` 仍打 stderr → `server.log` 有明文，已轮换（旧 401/新 200）且把日志 chmod 600；`docs/codeg-eval` 内 0 处 token。**后续任何人看 server.log 都要当秘密看**。
- **Playwright 设备**：远程访问页留下 2 个 `Chrome on Mac` 直接访问设备（可在 设置 → 远程访问 → 移除全部直接访问的浏览器 清掉）。
- **未验证 Docker 路径**（本机无 docker）；未验证桌面 app（.dmg）。
- **网络依赖**：本机直连 GitHub 极慢（~42 KB/s），安装与 driver 下载实际走了本机 Clash 代理；无代理会非常慢。
- **磁盘**：安装+数据 ~162 MB，可接受；`~/Library/Application Support/codeg` 若卸载不要误删用户数据库（本次是全新创建）。
- **隐私**：`09-settings-agents.png` 的环境变量区在 UI 里是 CSS 模糊的（内容不可读）；截图中会话标题来自本机 `~/.claude/projects`（含任务 worker prompt 首句）。

---

## 8. 文件清单 / 复现

```
docs/codeg-eval/
├── README.md                      ← 本报告
├── shots/                         ← 11 张 UI 截图 + codeg-ui-tour.gif
├── evidence/
│   ├── repo-meta.json             GitHub API（repo/star/license/latest release）
│   ├── release-assets.json        v0.59.0 的 36 个资产与大小
│   ├── api-probes.json            本次 API 探测的请求/响应（无 token）
│   ├── ui-probe.json              Playwright 抓取结果（checks / 0 pageerror / console errors）
│   ├── verify.txt                 当前状态快照（版本/端口/进程/health/computer_status…）
│   ├── server-log-excerpt.txt     脱敏日志摘要（无 token/hex）
│   └── install-log-excerpt.txt    install.sh 输出尾部
└── scripts/
    ├── start-server.sh            回环启动（127.0.0.1:3088, COMPUTER_USE=1, token 文件）
    ├── stop-server.sh             SIGTERM 停止（10s 不退则 SIGKILL）
    └── capture-ui.mjs             Playwright 截图 + ui-probe.json（读 token 文件，不打印）
```

复现（0 → 跑起来，本机已做过的顺序）：

```bash
# 1) 安装（走代理；先读脚本）
curl -fsSL https://raw.githubusercontent.com/spacering-net/codeg/main/install.sh -o /tmp/codeg_install.sh
CODEG_INSTALL_DIR=$HOME/.local/bin CODEG_WEB_DIR=$HOME/.local/share/codeg/web \
  https_proxy=http://127.0.0.1:7897 http_proxy=http://127.0.0.1:7897 \
  bash /tmp/codeg_install.sh --version v0.59.0 --no-cleanup

# 2) 启动（token 自动生成到 600 文件；仅 127.0.0.1:3088）
CODEG_PROXY=http://127.0.0.1:7897 bash docs/codeg-eval/scripts/start-server.sh
# 3) 验证
curl -sS -X POST -H "Authorization: Bearer $(cat ~/.local/share/codeg-eval/token)" http://127.0.0.1:3088/api/health
node docs/codeg-eval/scripts/capture-ui.mjs      # 截图 + ui-probe.json
bash docs/codeg-eval/scripts/stop-server.sh
```

---

## 9. 相对父任务的复用/新增

- `tech_refs: ["GT-T01"]`（任务 JSON）只对应 `game-tech/INDEX.md` 的技能路由/任务交付流程条目；本次是 infra 工具实测，**未复用任何已有 game-tech 方案 / game-assets 资产 / Skill**，除 `docs/task-plans/infra.md` 线程上下文外**全部为本次新做**。
- 新增结论落盘：本报告 + `docs/task-plans/infra.md` 的 T-20261224-024 记录（状态/产出/结果）。
