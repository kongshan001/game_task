# 2026-12-24 · 蜜罐 / 智能蜜罐开源项目 · 本地实测（T-20261224-005）

> 来源：用户飞书说「结合一下刚刚调研的蜜罐的一些开源项目，然后本地去验证一下，看一下他们的一些作用以及最佳实践是怎样子的，看一下效果是否真的是符合预期」。是 T-20261224-004（调研）的 follow-up。
> 产出：`docs/honeypot-demo/` —— `README.md`（实测报告）+ `index.html`（单文件 0 外链交互页）+ `shots/`（8 图 + `demo.gif` + `verification.json`）+ `logs/`（23 个原始日志/摘录）+ `configs/` + `scripts/` + `honeypot_layer/honeypot_layer.py`（自写蜜罐/蜜签层）+ `tools/`（verify_demo.js、make_gif.py）。
> 约束：**只绑 127.0.0.1**（8 端口 lsof 记录，收尾全停）；只发本地合成触发流量；无外部扫描；不打印/落盘 token；不装 Docker；未改 `redblue-lab/`（T-20261224-002 并行产出中）。

## 结论：7 项实测（6 第三方 + 1 自写）——6 符合 / 1 部分 / Docker 阻塞

| 工具 | 关键一手证据 | 结论 |
| --- | --- | --- |
| Cowrie 3.1.13（127.0.0.1:2222） | 25 条 JSON 事件：`login.failed`(root/123456)、`login.success`(admin/admin)、9×`command.input`、HASSH、ttylog、`file_download.failed: address not allowed`；模拟 shell 像真 Debian | ✅ 符合 |
| OpenCanary 0.9.10（8081 HTTP / 2224 SSH） | 9 条攻击事件（logtype 3000/3001/4000/4001/4002，含 USERNAME/PASSWORD/UA）+ 本地 9099 webhook 12 条告警 | ✅ 符合 |
| HoneyMCP 0.1.8（进程内，不监听） | 5 tools（2 真 + 3 幽灵）；调 `list_cloud_secrets` → 假 AWS key + `ATTACK DETECTED` + AttackFingerprint + SCANNER 后续调用被 `Error: Service temporarily unavailable` 锁死 | ✅ 静态 SCANNER / 🟡 COGNITIVE 静态 / ⛔ 动态 LLM |
| Beelzebub v3.10.3（18081，Go 二进制直跑） | 3 次请求都是 `401` + `Server: Apache` + `WWW-Authenticate: Basic`；3 条 JSON event（RemoteAddr/HTTPMethod/HeadersMap/Body） | ✅ 符合（HTTP 静态诱饵） |
| tamamo 0.2.0（18082） | 手写 scenario `validate` 通过 → `/` 302 `/login`；前 2 个凭据 401、第 3 个 200；7 条 slog + 7 条 webhook；**`generate`（deepseek-flash）写 16 文件但 routes.json schema 不合法 → 失败** | 🟡 部分符合 |
| Galah 1.1.1（18080，DeepSeek 端点） | GET / 3.07s 生成假登录页（含 `/debug.php` 诱饵注释）；重复请求 0.002s 缓存；POST /admin/login 2.47s 假仪表盘；GET /.env 3.0s 假 .env；event_log 4 成功 + 2 error | ✅ 符合（很逼真） |
| 自写蜜罐/蜜签层（18090） | 4 条 events.jsonl（decoy_admin_login / canary_hit / decoy_file_read / exploit_attempt）+ ATT&CK + password 脱敏 + `decoy_only: true` | ✅ 符合（调研 §7.2 六构件 6/6） |

**阻塞**：T-Pot / Beelzebub compose / MIRAGE / AgentCapture / GenPot / honey-ai / rabbithole / HoneyGPT / Canarytokens docker（本机无 Docker）；本地 Ollama（8GB/CPU）llama3.2 >25s 无响应、deepseek-r1:1.5b ≈14s/次 → LLM 动态模式不可用。

## 8 条可复用经验

1. **「符合预期」的判据不是「看起来像」而是「日志里有没有」**：每个工具都去数了事件条数、字段、以及告警是否真的到达（OpenCanary 12 条 webhook、tamamo 7 条）——**验证告警链路本身**是实测里最值的一步。
2. **低交互 vs 中高交互 vs LLM 的边界实测成立**：OpenCanary/Beelzebub 只给「谁试了什么」；Cowrie 才有命令序列 + TTY 回放 + 文件 artifact；Galah 给「像」但 2.5–3.1s/次、要 LLM key、可被指纹、失败会 500。
3. **LLM 生成不是白给的**：tamamo 用 deepseek-flash 生成整站，16 个文件全写了却栽在 `routes.json` schema 校验（`auth` 写成字符串、缺 `meta.server_signature`）→ **要 schema 校验 + 重试预算 + 降级**；Galah 靠 prompt 维持 JSON 格式，同样要校验/限额。
4. **默认配置常违背安全直觉**：Cowrie 3.1.13 默认 `listen_endpoints=0.0.0.0`；Galah 不传 `--interface` 绑全接口且 `getInterfaceIP` 拒绝 loopback（我们打了 1 行补丁）；OpenCanary `device.listen_addr` 默认空 → 三个都必须显式改 127.0.0.1；Beelzebub `logsPath` 要写文件不是目录。
5. **很多工具默认记明文口令**：Cowrie `login.success.password`、OpenCanary `logdata.PASSWORD`、tamamo webhook body `password`、Galah 也存请求原文 → 生产必须脱敏/加密/最短留存；自写层只留 `password_masked`（首字符 + 星号）+ payload sha256。
6. **HoneyMCP 的两个实测发现**（文档没直说）：静态 COGNITIVE 模式「不锁死但真实工具没被 mock」（`real_tool_mocks` 只在 dynamic 生成）；在 `async` 里调 `honeypot()` 会 `This event loop is already running` 并静默回退静态工具。
7. **平台坑（macOS Intel + 2026 依赖）**：cowrie 3.1.13 钉死 `cryptography==50.0.2`/`bcrypt==5.1.0` 无 x86_64 wheel → `--no-deps` + Twisted 26.10 + pyOpenSSL 26.5；honeymcp 要 `fastmcp==3.4.9`（4.2.11 删了 `fastmcp.tools.tool`）；`proxy.golang.org` 直连超时 → `GOPROXY=https://goproxy.cn,direct`；Ollama 在 8GB/CPU 上实际不可用。
8. **与 redblue-lab 的落地形状是「app 内自写蜜签层」而不是塞开源蜜罐**：NoteBox 是标准库 `http.server` 且已有真实 `/admin` → 诱饵用 `/wp-admin`、`/console/login`、`/canary/<tok>`、`/decoy/*`、`/api/v2/upload`（避让真实路由）；`do_GET/do_POST` 入口调 `layer.handle()`；每轮 `rounds/rN` 独立 `honeypot_events.jsonl` + `canary.txt`；`decoy_only` 进评分。

## 验证（可复核）

- 交互页自检：`docs/honeypot-demo/shots/verification.json` → `pass: true`（file://、0 console error/warning、0 page error、0 外部请求、1440/390 无横向溢出、8 卡筛选 6/1/1、搜索 1/0、5 tab、主题 dark↔light）。
- 端口合规：`docs/honeypot-demo/logs/18-ports-listening.txt`（2222/8081/2224/9099/18090/18081/18082/18080 全部 127.0.0.1；收尾后全部空）。
- 事件计数：Cowrie 25、OpenCanary 12 行（3 启动 + 9 攻击）、Beelzebub 5 行（2 启动 + 3 event）、tamamo 7 + 7 webhook、Galah 6（4 成功 = 3 llm + 1 cache，2 error）、HoneyMCP 1 AttackFingerprint、自写层 4。
- **未做**：Docker 项、HoneyMCP 动态、Galah+Ollama、Beelzebub SSH-LLM/MCP 例子、Cowrie proxy/Telnet、真实外网暴露（合规禁止）。

## 关联

- 主报告：`docs/honeypot-demo/README.md` · 交互版：`docs/honeypot-demo/index.html` · 自写层：`docs/honeypot-demo/honeypot_layer/honeypot_layer.py`
- 父调研：`docs/honeypot-survey/README.md`（T-20261224-004）· 经验：`docs/experience/2026-12-24-honeypot-survey.md`
- 同族：`redblue-lab/`（T-20261224-002）、`docs/attack-agents-demo/README.md`（T-20261224-001）
- 任务台账：`docs/task-plans/research-docs.md` T-20261224-005
