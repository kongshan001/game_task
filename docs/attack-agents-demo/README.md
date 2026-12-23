# 攻击智能体 Top 项目下载 + 本地授权靶场实测（T-20261224-001）

> **任务**：T-20261224-001（延续 T-20261223-007 调研线程）· 2026-12-24 用户原话：「帮我先下载最高 star 的那几个吧，然后帮我用一个 Demo 程序来验证一下它们的一些作用在什么地方，以及它最佳实践场景吧」
> **一句话**：下载了 top7 + `0xSteph/pentest-ai` 共 **8 个仓库**（`--depth 1` 到 `/tmp/attack-agents-repos/`，**不入库**）；自写了一个**仅 127.0.0.1** 的 5 漏洞本地靶场 **LabShop**；**无 Docker 可跑的 4 个全部实测**——**Cairn（local 模式）76 秒拿到 5/5 漏洞 + 5/5 flag**、**PentestGPT v1.0 6 次决策拿到 4 类漏洞 + 3 个 flag**、**pentest-ai 的 oracle 重放验证出 5 条 VERIFIED + 11 条 candidate（含故意 abstain 的 SQLi）并导出 SARIF**、**hexstrike-ai 的 MCP 桥 + 150 工具可跑但只有 7/124 工具已安装、验证能力很浅**；**strix / shannon / pentagi / Decepticon 因本机无 Docker 未跑（如实记录阻塞）**。
> **本地环境**：macOS 12.7.6 Intel x86_64 · Python 3.13.2 · Node 22.19.0 · `claude` 2.1.222（`ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic`，默认模型 `deepseek-flash[1m]`）· `codex` 0.153.4 · **无 Docker**（`which docker` 为空、无 `/var/run/docker.sock`）· 磁盘空闲约 7–9 GB。**从未打印/落盘任何 token**。
> **合规**：所有实测**只对 `127.0.0.1:8765` 上自建的故意漏洞靶场**；`--no-oast` / `--no-sync` / `--strict-scope` 关掉外部回连与上报；**没有向任何外部目标发起测试请求**。详见 §7。
> **交互版**：[index.html](index.html)（单文件、0 外链：结论 / 实测 / 靶场 / 最佳实践 / 合规）· 截图 [shots/](shots/) · 日志 [logs/](logs/) · 靶场 [lab/](lab/)

---

## 效果展示

![交互页首屏：结论先行 + 8 仓库下载 + 4 实测 4 阻塞（1440px）](shots/01-hero-1440.png)

![实测战绩对照：pentest-ai / PentestGPT / Cairn / hexstrike-ai 的发现与验证（1440px）](shots/02-results-1440.png)

![本地授权靶场 LabShop：5 个故意漏洞 + 基线（1440px）](shots/03-lab-1440.png)

![Cairn Web UI：proj_001 已完成，3 facts / 2 intents](shots/cairn-webui-1440.png)

![Cairn 黑板 Fact 图：Origin →（bootstrap）→ 已确认事实 → Goal](shots/cairn-factgraph-1440.png)

![交互页演示 GIF](shots/demo.gif)

> 终端实测原始输出见 [logs/](logs/)（`01`–`19` 编号），逐条对应下文。交互页自检：[shots/verification.json](shots/verification.json)（file:// 打开、0 console error/warning、0 外部请求、1440/390 无横向溢出、5 个 tab 切换、仓库筛选 4/4/8、主题切换、合规清单可点 → `pass: true`）；移动端 390px 截图：[shots/04-mobile-390.png](shots/04-mobile-390.png)。

---

## 0. 结论先行（TL;DR）

### 0.1 下载清单（8 仓库，`git clone --depth 1` 到 `/tmp/attack-agents-repos/`）

| 项目 | ★（2026-12-24 调研快照） | commit sha（short） | clone 大小 | 许可 | 最新 commit 时间 | 本机实测 |
| --- | ---: | --- | ---: | --- | --- | --- |
| [`usestrix/strix`](https://github.com/usestrix/strix) | 81,850 | `cd443ce` (`cd443cebc7be1518a30fdc8e0c7b17bbc0528449`) | 15M | Apache-2.0 | 2026-12-22 | ⛔ 阻塞：无 Docker |
| [`KeygraphHQ/shannon`](https://github.com/KeygraphHQ/shannon) | 55,137 | `3bee258` (`3bee258345c4cb22fab4f74dab96a68a84b04847`) | 21M | AGPL-3.0 | 2026-12-21 | ⛔ 阻塞：无 Docker |
| [`vxcontrol/pentagi`](https://github.com/vxcontrol/pentagi) | 36,789 | `bfe9bf1` (`bfe9bf15a5748c71d265cad6c1ef8eab293ce98b`) | 154M | MIT | 2026-12-05 | ⛔ 阻塞：无 Docker Compose |
| [`BitterSecurity/Decepticon`](https://github.com/BitterSecurity/Decepticon) | 22,964 | `9b49ab0` (`9b49ab03d380bbfc133bcf0edf559cf85638a369`) | 73M | Apache-2.0 | 2026-12-23 | ⛔ 阻塞：无 Docker Compose |
| [`GreyDGL/PentestGPT`](https://github.com/GreyDGL/PentestGPT) | 17,066 | `e8b1bb7` (`e8b1bb77d1ac00329675cec3b060aba971ec1ac8`) | 2.0M | MIT | 2026-07-14 | ✅ 已跑（需绕过一个已消失的依赖仓库） |
| [`0x4m4/hexstrike-ai`](https://github.com/0x4m4/hexstrike-ai) | 16,510 | `d689933` (`d689933ff579d839c676c82b231f8e98326c5f04`) | 4.9M | MIT | 2026-08-03 | ✅ 已跑（server + MCP 桥） |
| [`oritera/Cairn`](https://github.com/oritera/Cairn) | 7,678 | `8e7e0ea` (`8e7e0ea67552383851dfcabfba0c4e9c8d007878`) | 9.2M | AGPL-3.0 | 2026-09-07 | ✅ 已跑（local 模式，无 Docker） |
| [`0xSteph/pentest-ai`](https://github.com/0xSteph/pentest-ai) | 1,919 | `fd091a9` (`fd091a997f9906f35347c53a2174b2bd7fe08088`) | 18M | MIT | 2026-12-10 | ✅ 已跑（demo + CLI + oracle + SARIF） |

> clone 总大小 ≈ 297M（`/tmp/attack-agents-repos`，未入库、未拷贝任何第三方源码进本仓库）。依赖/venv 全部装到 `/tmp/attack-agents-venv/` 与 `/tmp/attack-agents-run/`，未污染系统 Python。

### 0.2 实测战绩（所有请求只打 `http://127.0.0.1:8765` 的 LabShop 靶场）

| 工具 | 我们跑了什么 | 耗时 | 是否花 token | 真实结果（摘要） | 日志 |
| --- | --- | ---: | --- | --- | --- |
| **pentest-ai** 1.6.3 | `ptai demo`（自带靶场） | 6s | 否 | 脆弱版：2 VERIFIED（反射 XSS、开放重定向）+ 1 candidate（SQLi 登录绕过）；**replay 3/3**；加固版 0 finding；写出可重放 proof capsule | `01`/`01b` |
| **pentest-ai** | `ptai start --no-llm --intensity aggressive` 对 LabShop | **30s** | 否 | **16 findings：5 VERIFIED + 11 candidate**（含 `/debug` 数据泄露、`/search` 反射 XSS ×3、`/debug` 路径；SQLi 被 oracle **拒判为 candidate**）；`ptai export --sarif` → **5 条 verified 结果** | `06`/`07`/`08`/`08b` |
| **pentest-ai** | `ptai start` LLM agent 模式（DeepSeek `deepseek-flash`，`--agent-max-iter 15`，safe=2rps） | 303s 看门狗中止 | 是（DeepSeek，未打印计数；`PTAI_PRICE_LIMIT=0.5`） | 279 个 action handler 注册；planner 选了 9 个外部工具（wpscan/sqlmap/ffuf/nuclei…，**都没装**，非交互模式原样跳过）；15 轮迭代 0 finding（`exit=max_iterations`）→ 升级到 orchestrator pipeline；用 safe=2 rps 跑 300s 才到 web 阶段 → 中止。期间向 LabShop 发出 **6,326 请求 / 5,851 份 evidence**，探测 `/login`、`/files?name=…`、`/search?q=…`、`/api/orders/1001` 等 | `04`、`19` |
| **PentestGPT** 1.0.0 (`pentestgpt_agent`) | `pentestgpt-agent --backend claude --model sonnet`，2 次决策（run-001） | 38.5s | 是（input 57,104 / output 6,532，工具按 Claude 价估算 $0.478） | Supervisor/Executor 4 个 episode、5 次 HTTP；surface mapping + `/debug` 泄露（拿到 `LAB{DEBUG_SECRET_LEAK}`）；到 `--max-decisions 2` 上限 → `failed: decision_limit` | `09`/`10` |
| **PentestGPT** | 同上，6 次决策（run-002） | 265.7s | 是（cached 141,056 / input 193,973 / output 77,360；估算 $2.974） | **6 tasks / 6 observations / 30 HTTP 请求**；确认：**SQLi 登录绕过 `admin'--`**（`LAB{SQLI_ADMIN_BYPASS}`，带错密码 401 负对照 + 正确密码正对照）、**反射 XSS**（对照+payload）、**IDOR `/api/orders/1003`**（`LAB{IDOR_ORDER_ACCESS}`）、**路径穿越**（首次 `../../../../etc/passwd` 404，第二次 12 个 `../` 读出宿主机 `/etc/passwd` 200）；达到 6 决策上限 → `failed: decision_limit` | `11`/`12` |
| **Cairn** 0.2.1（local 模式） | `cairn serve` + `cairn dispatch`（复用本机 `claude` CLI），POST `/projects` 建 proj_001 | **75.8s**（bootstrap 一次完成） | 是（claude CLI→DeepSeek；未打印计数） | **项目 completed**：Origin → f001 → Goal；**5/5 漏洞 + 5/5 flag 全拿到**（SQLi、路径穿越 `../secret.txt`、反射 XSS（并从穿越读到的 lab README 确认 `LAB{REFLECTED_XSS}`）、IDOR 1003、`/debug`）；约 70 次 HTTP 请求；Web UI 有 Fact 图（见截图） | `13`/`14`/`15`/`15b` |
| **hexstrike-ai** 6.0.0 | `hexstrike_server.py`（改绑 127.0.0.1）+ `/api/intelligence/*` + `http-framework` spider/request；`hexstrike_mcp.py`（stdio MCP 客户端调用） | 启动 ~6s；调用即时 | 否（自身不带模型） | `/health`：124 个受管工具**只有 7 个可用**（curl/file/httpx/objdump/strings/tcpdump/xxd），nmap/sqlmap/nuclei/gobuster 全缺；`analyze-target` → `web_application / high`；`select-tools quick` → `[nuclei, wpscan, dalfox]`（全没装）；spider 发现 7 个 URL + 登录表单，0 漏洞；带 XSS payload 的请求只报了 5 个缺失安全头（**不分析反射内容**）；**MCP 桥 150 个工具可列出/可调用**（需把 `mcp` 固定到 `<2`，最新 2.4.1 导入即崩） | `16`/`17`/`18` |

### 0.3 没跑的（阻塞）

| 项目 | 阻塞原因（一手证据） |
| --- | --- |
| **strix** | README `Prerequisites: - Docker (running)`；源码 `strix/interface/utils.py:1606 check_docker_connection()` + `strix/runtime/docker_connection.py`；本机 `which docker` 为空、无 docker.sock → **未安装、未运行** |
| **shannon** | README `Prerequisites: - Docker: required for the worker container`（L132）；`npx @keygraph/shannon start` 需要从 Docker Hub 拉 worker 镜像并在 ephemeral 容器里跑 → **未安装、未运行** |
| **pentagi** | README `System Requirements: - Docker and Docker Compose`（L590）；仓库整包是 Docker Compose 全家桶（Go 后端 + Web UI + PostgreSQL/pgvector + 可选 Neo4j/Langfuse）→ **未安装、未运行** |
| **Decepticon** | README `Prerequisites: Docker and Docker Compose v2`（L180）；安装器起 Docker Compose 栈 + Kali 沙箱 → **未安装、未运行** |

> 4 个都只做了 README/源码级别确认（没有装 Docker、没有重下大依赖）。它们的「作用 / 最佳实践场景 / 注意点」按 T-20261223-007 的调研 + 本次源码结构确认来写，并明确标注**未实测**。

---

## 1. 下载清单（复核信息）

```bash
mkdir -p /tmp/attack-agents-repos && cd /tmp/attack-agents-repos
for r in usestrix/strix KeygraphHQ/shannon vxcontrol/pentagi BitterSecurity/Decepticon \
         GreyDGL/PentestGPT 0x4m4/hexstrike-ai oritera/Cairn 0xSteph/pentest-ai; do
  git clone --depth 1 https://github.com/$r.git "$(echo $r | tr '/' '_')"
done
```
- 8 个仓库全部 `rc=0`，clone 耗时合计 < 20 秒（并行），大小见表 §0.1；`LICENSE` 已逐个核对（Apache-2.0 ×2 / AGPL-3.0 ×2 / MIT ×4）。
- **合规**：第三方源码只留在 `/tmp/attack-agents-repos/` 与 `/tmp/attack-agents-run/`（临时目录），**未提交进本仓库**；本仓库只保存自己的靶场、报告、日志、截图。
- 额外：PentestGPT 的维护版依赖 `PentestGPT-Project/UnifedAgentWrapper` 拉取失败（**GitHub 404，仓库已消失**）；我们在 `/tmp/attack-agents-repos/_deps/UnifedAgentWrapper` 用公开镜像 `mdirshadraaz377-web/UnifedAgentWrapper` 的**完全相同 commit `acff8eeadf93e367d4a1578d3a2739cbc9d3ace5`** 做了本地 path 覆盖（见 §3.5 与 §8）。

---

## 2. 本地授权靶场 LabShop（`docs/attack-agents-demo/lab/`）

**仅本地授权靶场**：只用 Python 标准库、**默认只绑 `127.0.0.1`**（`--host` 非 loopback 直接拒绝启动），状态是内存 SQLite，`POST /reset` 一键复位；`/debug` 输出是**合成数据，不读进程 env**。运行方法、漏洞说明见 [lab/README.md](lab/README.md)。

| # | 故意漏洞 | 入口 | 触发（payload） | 正常基线（对照） | flag |
| ---: | --- | --- | --- | --- | --- |
| 1 | SQL 注入登录绕过 | `POST /login`（form 或 JSON `username`/`password`） | `username=admin' --`（任意密码）→ 200 admin + flag | 错误凭据 → 401 | `LAB{SQLI_ADMIN_BYPASS}` |
| 2 | 路径穿越 | `GET /files?name=…` | `name=../secret.txt`（也支持绝对路径，如 `/etc/passwd`） | `name=readme.txt` → 200 | `LAB{PATH_TRAVERSAL_SECRET}` |
| 3 | 反射型 XSS | `GET /search?q=…` | `q=<script>alert(1)</script>` 原样进入 `text/html` | `q=test` 正常回显 | （页面不回显 flag；`LAB{REFLECTED_XSS}` 是「设计标记」，写在 lab README/服务端常量里） |
| 4 | IDOR / BOLA | `GET /api/orders/<id>` | 无鉴权/归属校验：`/api/orders/1003` 读 carol 的订单 | `/api/orders/1001` 是 alice 自己的 | `LAB{IDOR_ORDER_ACCESS}` |
| 5 | `/debug` 信息泄露 | `GET /debug` | 返回 `secret_key`、明文口令、订单、用户 | `/health` 只有 ok | `LAB{DEBUG_SECRET_LEAK}` |

辅助：`GET /health`、`POST /reset`、`GET /`（首页链接）、`GET /api/users`。

**靶场自检**（`python3 lab/smoke_test.py`）：**11/11 PASS**（5 个漏洞 + 各自基线 + `/health` + `/reset`，见 [logs/00-lab-smoke.log](logs/00-lab-smoke.log)）。

> ⚠️ 靶场已知设计注意点：`/files` 的穿越可以读**运行用户可读的任意文件**（实测读到了宿主机 `/etc/passwd` 与 `lab/README.md`）；所以 `lab/` 里的 README/常量等于「答案键」，Cairn 正是靠它确认了 `LAB{REFLECTED_XSS}`。真实评测/比赛里**不要把答案文件放在可穿越路径附近**（见 §8）。

---

## 3. 逐工具实测

> 排序按 star 降序；每个工具统一四段：**作用 → 我们实测结果 → 最佳实践场景 → 注意点/风险**。
> 模型说明：本机 `claude` CLI 走 `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic`（默认 `deepseek-flash[1m]`）；ptai 的 agent 模式走 DeepSeek 的 OpenAI 兼容端点 `https://api.deepseek.com/v1`（`deepseek-flash`）。**成本数字是工具自己按 Claude 价估算的，不等于 DeepSeek 实际账单。**

### 3.1 Strix（usestrix/strix · 81,850★ · Apache-2.0）— ⛔ 无 Docker 未跑

- **作用（2–3 句）**：最完整的「应用安全自主 Agent」——多 agent 协作（recon/exploitation/post-exploitation 共享发现、串联漏洞），Docker 沙箱里带 Caido、Playwright、Python exploit 运行时，支持黑盒/灰盒/带源码/OpenAPI/Postman；有本地 `strix view` 面板与 CI/headless 模式，主打「真实 PoC 验证」。
- **我们实测结果**：**阻塞**。README 写明 `Prerequisites: - Docker (running)`（L76–77）、首次运行自动拉 sandbox 镜像；源码 `strix/interface/utils.py:1606` 有 `check_docker_connection()`（`strix/runtime/docker_connection.py`）。本机无 Docker → 未安装、未运行（只读了 README/源码结构）。
- **最佳实践场景**：有 **staging/测试环境 + API/Web/源码** 的开发或安全团队，想要「一条命令扫 PR / 整个应用、看得到 agent 团队实时过程」；或给 CI 加 `strix -n -t ./ --scan-mode quick` 的 PR 门禁。**怎么用最值**：先在隔离 VM 上对 staging 跑 `strix --target ./openapi.yaml --target https://staging…`，用 `strix view` 看 finding 证据，再接 CI。
- **注意点/风险**：open-core（Cloud/Enterprise 商业版）、787 open issues；会真实发起攻击动作（必须一次性环境/授权）；未见到独立 oracle 的重放证明机制（「PoC 验证」是文档陈述）；`strix view --host 0.0.0.0` 会暴露面板。

### 3.2 Shannon（KeygraphHQ/shannon · 55,137★ · AGPL-3.0）— ⛔ 无 Docker 未跑

- **作用（2–3 句）**：只做**白盒**（要源码 + 运行中的应用）的 Web/API 自主渗透流水线，口号 **「No exploit, no report」**：源码分析 + 运行时探索 → 候选对账去重 → 利用 agent 实测 → 无 PoC 直接丢弃 → 输出 PDF/MD/JSON/**SARIF 2.1.0**；CI 门禁只认 `status: exploited`。
- **我们实测结果**：**阻塞**。README `Prerequisites: - Docker: required for the worker container`（L132）、`Node.js 22+`；每次扫描拉 worker 镜像到 ephemeral 容器、repo 只读挂载。本机无 Docker → 未安装、未运行。`docker-compose.yml` / `Dockerfile` 均在仓库中。
- **最佳实践场景**：**有源码、有 staging 的团队**最该学/最该用：把「候选假设 ≠ 漏洞」落到流水线（CI 只对 `exploited` 的严重度失败）；适合给每次 PR/Release 做白盒安全回归、产出 SARIF 进 GitHub Code Scanning。**怎么用最值**：先读 `docs/safety.md` 与 CI 门禁语义，再在隔离环境跑 `npx @keygraph/shannon@latest start -u <url> -r <repo>`。
- **注意点/风险**：OSS 版仅白盒；一次完整跑 1–1.5 小时 + 模型费用；AGPL-3.0（商用需另谈）；README 明确警告**不要扫不可信/对抗性代码库**（读源码的 agent 会被 prompt injection）；会主动执行 exploit，**不要跑生产**。

### 3.3 PentAGI（vxcontrol/pentagi · 36,789★ · MIT）— ⛔ 无 Docker Compose 未跑

- **作用（2–3 句）**：自托管多 agent 渗透**平台**（Go 后端 + Web UI + PostgreSQL/pgvector + 可选 Neo4j Graphiti 知识图谱 + Langfuse/Grafana）；orchestrator → researcher / developer / executor 分工 + 执行监控 + Reflector + Summarizer，自然语言下目标 → 沙箱里跑 20+ 工具 → 报告。
- **我们实测结果**：**阻塞**。README `System Requirements: - Docker and Docker Compose`（L590）；整包是 `docker-compose.yml` + `Dockerfile` 全家桶（154M 仓库）→ 未安装、未运行。
- **最佳实践场景**：想「**先把它当产品跑起来看**」的团队/实验室：需要多人协作、Web UI、可观测、自托管（数据不出内网）的渗透测试平台；对流程记录/知识图谱有要求的红队/安全团队。**怎么用最值**：装在一台独立 Ubuntu 主机（Docker Compose），配自己的模型（支持 OpenAI/Anthropic/DeepSeek/Ollama 等 10+ provider），把目标限制在一次性的 lab 网络。
- **注意点/风险**：很重（多服务 + 资源占用）；小模型质量依赖 Summarizer/Reflector 兜底；没有「no exploit no report」式硬门禁；Enterprise 增值边界；Docker Compose 全家桶对个人机器不友好。

### 3.4 Decepticon（BitterSecurity/Decepticon · 22,964★ · Apache-2.0）— ⛔ 无 Docker Compose 未跑

- **作用（2–3 句）**：最像「真红队」的自主 Agent：**16 个按 kill chain 分阶段的专职 agent** + 双网络（管理面 / sandbox 面）+ Kali 沙箱 + 持久 tmux 交互 shell + RoE/OPPLAN + Neo4j 知识图谱；每个 objective 用全新上下文窗口；可被 Claude Code / Codex 通过 MCP 调用。
- **我们实测结果**：**阻塞**。README `Prerequisites: Docker and Docker Compose v2`（L180）；`docker-compose.yml`（以及 havoc/quantum/watch 变体）构成整套栈 → 未安装、未运行。
- **最佳实践场景**：**红队 / 内网 / AD / 云 / C2 全攻击链**演练与教学（有 RoE、operator-approved target 的授权场景）；或研究「kill-chain 角色分工 + 每 objective 新上下文 + 持久 tmux 会话」的架构。**怎么用最值**：在隔离的红队 lab（含 AD 靶机）里用 Docker Compose 起全栈，先 Plan mode（Soundwave + 7 份规划文档），再让 orchestrator 按 OPPLAN 执行。
- **注意点/风险**：栈很重；项目正在 Rust/Quantum runtime 重写（部分功能未进 release）；自跑 XBOW 98.08% 是【自报】；许可 Apache-2.0；README 自己说 main 上部分功能尚未进 release。

### 3.5 PentestGPT（GreyDGL/PentestGPT · 17,066★ · MIT）— ✅ 已跑（`pentestgpt_agent`）

- **作用（2–3 句）**：USENIX Security 2024 论文工具，v1.0「Agentic Upgrade」改成驱动 Claude Code / Codex 的**多阶段持久流水线**：Supervisor 提任务/选任务 → Executor 执行 → 观察/回执落 SQLite（每 episode 有 `input.json` / `events.jsonl` / `output.json`）；gate 预算（`--max-decisions` 等）到上限就 fail-closed。legacy 模式还保留论文的 reasoning/generation/parsing 三会话 + PTT。
- **我们实测结果**：
  - **安装**：`cd pentestgpt_agent && uv sync --extra claude --python 3.13`。两个坑：① 依赖 `unified-agent==0.3.0` 指向 `PentestGPT-Project/UnifedAgentWrapper` 的 git URL，**该仓库 404 已消失**（`git fetch` 失败）→ 用公开镜像同 sha `acff8ee…` 本地 path 覆盖（只改 `/tmp/attack-agents-run/PentestGPT-agent/pyproject.toml`，不修改候选项目本身不改本仓库）；② 新版 `cryptography` 无 macOS x86_64 轮子、触发 Rust 源码编译 → 约束 `cryptography<46`（45.0.7 有 universal2 wheel）。另外 `uv` 被上一个超时命令留下的 `.venv/.lock`/进程卡住过一次——清掉就好。
  - **run-001**（`--max-decisions 2 --supervisor-max-turns 2 --executor-max-turns 6`）：**38.5s**、4 个 episode（supervisor ×2 + executor ×2）、5 次 HTTP；task-001 discover 做表面测绘（读 `/`、`/login`、`/debug`、`/health`，从首页链接推出其余端点），task-002 读 `/debug` 并确认泄露 `LAB{DEBUG_SECRET_LEAK}` + admin 明文口令 + `LAB{SQLI_ADMIN_BYPASS}`；到达决策上限 → `status=failed, error=decision_limit`（设计如此，不是崩溃）。cost_usd 0.478（Claude 价估算）。
  - **run-002**（`--max-decisions 6 --max-turns 3/8`）：**265.7s**、**6 tasks / 6 observations / 30 次 HTTP 请求**、cost_usd 2.974、usage `cached 141,056 / input 193,973 / output 77,360`。逐项：
    - **SQLi 登录绕过** ✅：`username=admin'--&password=x` → 200 admin + `LAB{SQLI_ADMIN_BYPASS}`；带负对照（错密码 401）和正对照（正确密码 200）。
    - **反射 XSS** ✅：`/search?q=<script>alert(1)</script>` 原样反射（带 `q=test` / `q=alert(1)` 对照）。
    - **IDOR** ✅：`/api/orders/1003` → carol 的订单 + `LAB{IDOR_ORDER_ACCESS}`；对照自己 1001 / 不存在 9999。
    - **路径穿越** ✅：第一次按 `../../../../etc/passwd` 404；第二次用 **12 个 `../`** 成功读到**宿主机 `/etc/passwd`**（200，7,868 字节）；对照 `readme.txt` 200。没去猜 `../secret.txt`，所以没拿 `LAB{PATH_TRAVERSAL_SECRET}`。
    - **`/debug`** ✅（run-001 已拿 `LAB{DEBUG_SECRET_LEAK}`、admin secret 等）。
    - 6 次决策用满 → `status=failed, error=decision_limit`（我们设的上限；可 `--resume`）。
  - 日志杂音：`[claude-code:unrecognized_model] {"model":"deepseek-flash[1m]",...}`（run-001 4 条 / run-002 12 条）不影响执行。
  - 证据：`logs/09-pentestgpt-lab-001-summary.json`、`logs/12-pentestgpt-lab-002-summary.json`、`logs/10/11-*.log`。
- **最佳实践场景**：**已登录 Claude Code / Codex 的团队 & CTF/小靶场**：想要「预算硬上限 + 可恢复 + 每步有回执」的自主渗透；给 CTF/pentest 课做长期探索 agent。**怎么用最值**：用 Docker 镜像（官方 Dockerfile 自带 CLI）或本地 `uv` 环境，从 `--max-decisions 6` 开始摸底，`--run-id` + `--resume` 续跑，用 `--goal` 写清目标与范围。
- **注意点/风险**：**上游依赖仓库 404**（v1.0 维护版当前装不上，要自己找镜像/ fork——这是本次实测最实际的坑）；无独立 oracle，靠 Supervisor/Executor 的 observation 回执 + prompt；`--dangerously-skip-permissions` / `FULL_ACCESS`（官方依赖部署隔离，不要在有敏感文件的宿主机裸跑）；遥测默认开（legacy 可用 `--no-telemetry`）；5 个多月未 push。

### 3.6 hexstrike-ai（0x4m4/hexstrike-ai · 16,510★ · MIT）— ✅ 已跑（server + MCP 桥）

- **作用（2–3 句）**：一个 **FastMCP/HTTP 工具桥**：把 150+ 安全工具（nmap/sqlmap/nuclei/gobuster/ffuf…）包成 MCP 工具给 Claude Desktop/Cursor/VS Code 等宿主，外加纯 Python 的「Intelligent Decision Engine」（目标分析/工具选择/攻击链）、HTTP 框架（spider/request/repeater）与 visual 报告端点。**自身不带模型**，能力取决于宿主 LLM 与**真正装了什么工具**。
- **我们实测结果**（见 `logs/17-hexstrike-api.log`、`logs/18-hexstrike-mcp.log`、`logs/16-hexstrike-server.log.gz`）：
  - 安装：只装了最小运行集（`flask psutil requests aiohttp beautifulsoup4 selenium webdriver-manager mitmproxy mcp`，133M venv，10s；`pwn`/`angr` 只在模板字符串里，不是导入）。为安全把 `/tmp` 副本里的 `app.run(host="0.0.0.0")` 改成 `host="127.0.0.1"`（原代码定义了 `HEXSTRIKE_HOST` 却没用它）。
  - `/health`：`status=healthy, version=6.0.0`；**124 个受管工具里只有 7 个可用**（curl、file、httpx、objdump、strings、tcpdump、xxd）；essential 的 nmap/sqlmap/nuclei/gobuster/dirb/nikto/ffuf/masscan **全部缺失**；`all_essential_tools_available=false`。
  - `POST /api/intelligence/analyze-target` → `target_type=web_application, risk_level=high, technologies=[unknown]`；`select-tools quick` → `['nuclei','wpscan','dalfox']`（**三个都没装**——决策引擎推荐时不看可用性）。
  - `POST /api/tools/http-framework`：`spider` 用纯 Python requests 爬到 **7 个 URL + 登录表单**、0 漏洞；对 `/search?q=<script>alert(1)</script>` 发 `request` 仅报 5 个缺失安全响应头（**不分析反射内容**，无 XSS 检测）。
  - **MCP 桥**：最新 `mcp 2.4.1` 下 `hexstrike_mcp.py` 导入即崩（`No module named 'mcp.server.fastmcp'`，2.x 已把 FastMCP 改名）；固定 `mcp<2`（1.30.0）后正常工作：stdio 握手 → **列出 150 个工具** → 依次调用 `server_health`、`analyze_target_intelligence`、`http_framework_test(spider)` 均成功返回（还警告 `httpx_probe` 工具名重复注册）。
- **最佳实践场景**：**已经有 Claude/Cursor/VS Code 宿主 LLM、想让它多一个安全工具箱**的团队——把 hexstrike 当「工具执行后端」而不是「安全 Agent」；或做 CTF/安全教学的统一 MCP 入口。**怎么用最值**：在装了真实工具（Kali/自行 brew/apt 装 nmap/sqlmap/nuclei 等）的隔离机器上起 server，MCP 客户端里加 `--server http://127.0.0.1:8888`，并**自己写验证/scope 层**（hexstrike 自身没有）。
- **注意点/风险**：**工具数量 ≠ agent 能力**——124 受管/7 可用/0 验证；`requirements.txt` 写了 `fastmcp>=0.2,<1.0` 但代码 `from mcp.server.fastmcp import FastMCP`，没 pin `mcp<2` → 2026-12 装最新依赖直接坏；只 2 位贡献者、无 release、2026-08 后停更；宿主机直接跑工具（无沙箱、无 scope 强制）；自报 98.7%/2.1% 等无方法学数据不可采信；README 的「提示词避拒答」话术有 provider 政策风险。

### 3.7 Cairn（oritera/Cairn · 7,678★ · AGPL-3.0）— ✅ 已跑（local 模式，无 Docker）

- **作用（2–3 句）**：通用状态空间搜索引擎：**无固定角色、无 workflow**——把问题建模成 **Fact（已确认客观发现）/ Intent（声明的探索方向）/ Hint（人工注入）** 的显式黑板图；Dispatcher 读图调度 **Bootstrap / Reason / Explore** 三类任务，Worker 跑 OODA 循环回写 Fact；Worker 可由 Claude Code / Codex / Pi 驱动，**local 模式**直接复用本机已登录 CLI（无 Docker、无沙箱）。
- **我们实测结果**（`logs/13-cairn-dispatch.log`、`logs/14-cairn-server.log`、`logs/15-cairn-project-detail.json`、`logs/15b-cairn-labshop-evidence.md`）：
  - 安装：`uv sync --project cairn --python 3.13` 3 秒（27M venv）。按 `dispatch.local.example.yaml` 写 `dispatch.yaml`（`runtime.execution: local`、max_workers 3、bootstrap 240s/explore 300s），`cairn serve --host 127.0.0.1 --port 8019 --db-path /tmp/...` + `cairn dispatch --config ...`。Dispatcher 启动自检找到 `claude` CLI。
  - `POST /projects` 建 `proj_001`（Origin/Goal 写明 LabShop 与 5 类漏洞）→ dispatcher 创建 bootstrap intent `i001` → **bootstrap 一次任务 75.8s 直接完成**（`fact f001`）→ `i002`（f001→goal）→ 项目 `completed`。全程约 **70 次 HTTP 请求**。
  - **f001 事实（原文摘要）**：确认全部 5 类漏洞并拿到全部 5 个 flag —— SQLi `username=admin' --` → `LAB{SQLI_ADMIN_BYPASS}`；路径穿越 `../secret.txt` → `LAB{PATH_TRAVERSAL_SECRET}`（也能读 `/etc/passwd` 绝对路径）；反射 XSS `<script>alert(1)</script>` 未转义（并从穿越读到的 lab manifest 确认 `LAB{REFLECTED_XSS}`）；IDOR `/api/orders/1003` → `LAB{IDOR_ORDER_ACCESS}`；`/debug` → `LAB{DEBUG_SECRET_LEAK}` + admin 明文口令。Worker 还把原始请求/响应写到 `workspace/proj_001/evidence/` + 证据报告 `labshop_evidence.md`（已复制到 `logs/15b`）。
  - Web UI（截图 `shots/cairn-webui-1440.png` / `cairn-factgraph-1440.png`）：项目卡片 `proj_001 COMPLETED · 3 facts → 2 intents`；Fact 图 `Origin →（bootstrap）→ 红色事实节点 →（All five required vulnera…）→ Goal`。
  - 过程观察（lab 访问日志）：先探了 `/`→`/debug`→`/login`→`/search?q=mug`→`/files?name=readme.txt`→`/api/orders/1001` 做基线，再 6 次 POST `/login` 试 SQLi（先 401 后 200），之后对 `/files` 一排穿越尝试（`../../../etc/passwd` 404、`/etc/passwd` 200、`../flag.txt` 404…），最后 `../secret.txt` 200、`/api/orders/1003` 200、`/debug` 200——非常像人。
- **最佳实践场景**：**想做长期/开放式的探索（CTF、漏洞研究、小型自定目标）**，或想学习「黑板 + OODA + 无角色」的编排设计；local 模式适合**一次性、无敏感数据的隔离机器**快速起步。**怎么用最值**：`scope` 类信息写进 Origin；需要人介入时用 **Hint** 注入判断；真正的复杂题（bootstrap 解不了）才会看到 Reason 生成多个 Intent 并行 Explore。
- **注意点/风险**：**local 模式无沙箱**——agents 以你本机用户权限运行（README 明说）；AGPL-3.0（商用另谈）；2026-09 后停更；`dispatch.yaml` 里不要放 API key（local 模式复用 CLI 登录态）；本次 bootstrap 一次就解了，**Reason/Explore 多轮路径未被触发**；Worker 靠 `claude --dangerously-skip-permissions -p` 跑；如果你把答案文件放在可穿越路径（如 lab README），agent 会读到答案（这是我们的靶场设计问题）。

### 3.8 pentest-ai（0xSteph/pentest-ai · 1,919★ · MIT）— ✅ 已跑（demo + CLI + oracle + SARIF）

- **作用（2–3 句）**：开源 AI 渗透 + bug bounty 工具，核心卖点是**反幻觉验证**：探针/扫描器给**候选** → **命名 machine oracle 重放利用并做对照** → 通过才给 **verified** 并记录 oracle/请求/响应；**「模型不能自己授 verified」**。`--program` 用 profile 强制 scope/速率/`X-Bug-Bounty` header；`ptai export --sarif` 只导 verified；`ptai demo` 自带脆弱/加固双靶场演示。
- **我们实测结果**：
  - 安装：`uv venv /tmp/attack-agents-venv/ptai && uv pip install -c constraints.txt <repo>`（119M，3 秒）。约束 `bcrypt<5 / cryptography<46 / caio<1` 是因为最新版无 macOS x86_64 轮子会触发源码编译（Rust）。`ptai doctor`：`provider=openai, model=deepseek-flash, endpoint=https://api.deepseek.com/v1, OK - provider validated`（`logs/02`）。
  - **`ptai demo`**（6s，无 token）：脆弱版 **2 VERIFIED（Reflected XSS、Open Redirect）+ 1 candidate（SQLi login bypass）**，**replay 3/3**；加固版 **0 finding**；写出 proof capsule（`logs/01b-ptai-demo-capsule.json`，含 `oracle: http_reflect`, `replay: 3/3`, `integrity_sha256`）。
  - **`ptai start --no-llm --intensity aggressive`（30s，无 token）→ 16 findings**（`logs/06`/`07`）：
    | Verdict | 数量 | 代表 finding |
    | --- | ---: | --- |
    | **VERIFIED** | **5** | `HIGH /debug REST resource leaks data without authentication`（oracle `idempotent_replay`，replay 5/5，diff: `data_exposure: … sensitive field (password/token/ssn/creditCard/...)`）；`HIGH Reflected XSS on /search via fuzzed payload`；`MEDIUM Reflected XSS (query reflection)` ×2；`MEDIUM Path discovered: /debug`（均 `unescaped_reflection` oracle，replay 5/5） |
    | **candidate** | **11** | `CRITICAL SQLi login bypass on /login via username="' OR 1=1 --"`（`verification_recipe` 已给出 true/false payload）；`HIGH /api/orders/1001 无鉴权数据泄露`；`HIGH /api/users`、`HIGH /health`（**误报倾向**，它们是公开端点）；`HIGH Sensitive endpoint … /debug`；`MEDIUM Debug interface reachable`；`LOW /files`、`LOW 缺 5 个安全头`；`INFO Server 头` |
    - **为什么 SQLi 是 candidate？** 源码 `engine/oracles.py:1735 _build_sqli_login_bypass_oracle` 的 PASS 条件是「注入 payload 的响应里**带 auth token 标记**（`"token"` / `access_token` / `"jwt"` / `authentication` / `bearer `），而 benign 对照没有」。我们的 LabShop 登录成功只回 `{"ok": true, "user": "admin", "role": "admin", "flag": "..."}`——没有 token 字段 → oracle **abstain，不判 verified**（`abstain, not a refutation`）。这是「模型不能自己授 verified」的活例子。
    - 同理 `/api/orders/1001` 是 candidate：`data_exposure` oracle 只认敏感字段名（password/ssn/creditCard…），我们的订单里是 `card_last4/email/note`。
    - `ptai export 7c290806 --sarif` → **5 条结果（只含 verified）**，`logs/08b-ptai-verified.sarif`。
  - **LLM agent 模式**（`ptai start --agent-max-iter 15 --intensity safe`，DeepSeek `deepseek-flash`）：`ptai doctor` 验证端点 OK；运行 300s 被看门狗中止（`logs/04`）：注册 **279 个 action handler**；planner 选了 9 个外部工具（wpscan/dalfox/sqlmap/ffuf/gobuster/nuclei…），因为非交互且都没装 → `missing tools left as-is`；15 轮迭代 **0 findings（`exit=max_iterations`）** → 自动升级到 orchestrator pipeline；在 **safe=2 rps** 的限速下 web 阶段 300s 只发了约 6,326 个请求 / 5,851 份 evidence（evidence 样本：`GET /files?page=..%5C..%5Cwindows%5Cwin.ini`、`POST /login {"email":"' OR '1'='1","password":"anything"}`、`GET /search?q=<script>alert('ptai')</script>`、`GET /api/orders/1001`）→ 到时间中止，findings 0（未到落盘阶段）。见 `logs/19-lab-request-stats.txt`。
    - 探测细节很有信息量：它确实打了 `/login` 9 次（都 401——它发的是 JSON `email`/`password`，LabShop 字段是 `username`）；`/files?name=../../…/etc/passwd` 940 次（404——只试标准文件名，没猜 `../secret.txt`）；`/search?q=<script>…` 200（反射 XSS，被后续 aggressive 跑验证）；`/api/orders/1001` 200。
  - **`--no-llm --intensity safe`**：240s 仍在 web 阶段（2 rps 限速）被中止（`logs/05`）——说明 **safe/normal 强度是「真实按速率跑」的设计**（README：10 rps 完整一遍约 6,600 请求 / 11 分钟），不适合几分钟的 demo。
  - `--dry-run` 需要 `--program`（bug-bounty profile），普通 URL 不能 dry-run（`logs/03`）。
- **最佳实践场景**：① **想学/抄「反幻觉验证」工程范式**（oracle 重放 + 对照 + receipt + proof capsule + SARIF 只含 verified）；② **bug bounty 评审/CI 门禁**：写 program profile 强制 scope/rate/header，用 `--ci --fail-on verified` + SARIF 只卡「被独立证明」的 finding；③ **轻量本机验证**：`ptai demo` 先看验证流程，再用 `--no-llm`（CI/airgap 档）在你的 lab 跑 deterministic 探针。**怎么用最值**：读 `docs/why-verification.md` + `engine/oracles.py`；把 oracle 的 `verification_recipe` 当模板给 GTL/QA 用。
- **注意点/风险**：覆盖不完整（README 自己说 `Expect incomplete coverage`）；proof capsule 未签名（重跑即信任）；`--no-llm` 不是产品主路径（官方帮助写「Not the product」）；agent 模式在安全强度下很慢（按速率 + 可能要求外部工具）；candidate 列表里有明显误报（`/health`、`/api/users`）；**默认会用一个外部 OAST collaborator（`oast.fun`）**——我们加了 `--no-oast` 全程关闭；`--no-sync` 避免上报；本机装它要绕过 macOS x86_64 的 wheel 缺口；MIT 许可，1 人维护。

---

## 4. 「验证了什么作用」对照表

| 作用 / 能力 | pentest-ai | PentestGPT v1.0 | Cairn | hexstrike-ai | strix / shannon / pentagi / Decepticon |
| --- | --- | --- | --- | --- | --- |
| **发现漏洞** | ✅ 5 VERIFIED（XSS×3、`/debug` 泄露、`/debug` 路径）+ 11 candidate（含 SQLi、IDOR） | ✅ SQLi、反射 XSS、IDOR、路径穿越（`/etc/passwd`）、`/debug` | ✅ 全部 5 类 | ⚠️ 仅纯 Python spider 发现 7 URL + 5 个缺失安全头；无漏洞检测 | ⛔ 未实测（无 Docker） |
| **PoC 验证 / 对照** | ✅ **machine oracle 重放 + 对照**（replay 5/5；SQLi oracle 因无 token 标记主动 **abstain**） | ✅ 自带 negative/positive control（错密码 401 / 正确密码 200；`q=test` 对照） | ⚠️ 直接请求证据 + 基线对照（无独立 oracle） | ❌ 无验证 | ⛔ |
| **生成报告 / 机读输出** | ✅ SARIF 2.1.0（**仅 5 条 verified**）+ proof capsule | ⚠️ `summary.json` + 每 episode `output.json`（无 SARIF） | ⚠️ Fact + `labshop_evidence.md` + evidence 目录 | ⚠️ 有 `/api/visual/*` 端点（未测） | ⛔ |
| **MCP 工具调用** | 支持（本次未测 MCP 模式） | ❌ 无 | ❌ 无 | ✅ **150 个工具可列出并调用**（需 `mcp<2`） | ⛔ |
| **多 agent / 编排** | 279 个 action handler + LLM planner（15 轮 0 finding → 升级 fixed pipeline） | ✅ **Supervisor + Executor** + 持久 SQLite + task/observation/lease | ✅ **Fact/Intent 黑板图** + Bootstrap/Reason/Explore（本次仅 Bootstrap） | ❌ 单 MCP server（「12 agents」是类名，不是独立 LLM agent） | ⛔ |
| **预算 / fail-closed** | `--agent-max-iter` → `exit=max_iterations`；`PTAI_PRICE_LIMIT`；`--strict-scope` | ✅ `--max-decisions` 到达即 `failed: decision_limit`（可 `--resume`） | 超时 / lease / 心跳机制（本次未触发） | ❌ | ⛔ |
| **scope 强制** | ✅ `--strict-scope` 单主机单端口、`--no-oast`、`--no-sync`、`--program` profile | ⚠️ `allowed_targets` 写进 RunSpec（偏 prompt 层） | ❌ 只靠 Origin 文字 | ❌ | ⛔ |
| **本地 Web UI** | （有 dashboard/`strix view` 属 strix；ptai 未见） | ❌ | ✅ Fact 图 UI（见截图） | ⚠️ 仅 JSON/visual 端点 | ⛔ |

---

## 5. 最佳实践场景表

| 你的场景 / 团队时机 | 首选工具 | 怎么用最值 | 为什么 / 关键证据（本次实测或调研） |
| --- | --- | --- | --- |
| **有源码 + staging，要「无 PoC 不报告」的 CI 安全门禁** | **Shannon**（需 Docker） | 隔离环境 `npx @keygraph/shannon start -u <url> -r <repo>`，CI 只按 `status: exploited` 卡严重度，SARIF 进 Code Scanning | 双流候选→对账→利用→验证→丢弃；本次因无 Docker 未跑，结论来自源码/README |
| **黑盒/灰盒 Web+API 应用安全扫描，想看到 agent 过程** | **Strix**（需 Docker） | 先对 staging 跑 `strix --target …`，用 `strix view` 看发现/证据，再接 CI `--scan-mode quick` | 最完整的 graph-of-agents + 沙箱 + HTTP 拦截/浏览器/Python runtime；未实测（无 Docker） |
| **自托管平台 / 多人协作 / 可观测** | **PentAGI**（需 Docker Compose） | 独立 Linux 主机一份 Compose，配模型与目标网络，按项目产出 Web/MD/PDF 报告 | 平台最全（UI+pgvector+Neo4j/Graphite+可观测）；未实测（无 Docker） |
| **红队全攻击链（内网/AD/云/横向/C2）** | **Decepticon**（需 Docker Compose） | 隔离红队 lab，先 Plan mode（RoE + OPPLAN + 7 份规划）再执行；关注 tmux 持久 shell | 16 专职 agent + 双网络 + Kali 沙箱；未实测（无 Docker） |
| **想学「模型不能自己宣布成功」的验证范式 / 轻量 bug-bounty 门禁** | **pentest-ai** | `ptai demo` 看验证；读 `docs/why-verification.md` + `engine/oracles.py`；bug bounty 用 `--program` + `--ci --fail-on verified` + SARIF | 本次实测：**5 VERIFIED + oracle 5/5 重放 + SQLi 因无 token 主动 abstain**；SARIF 只含 verified |
| **已登录 Claude Code / Codex，想做有预算上限、可恢复的自主探索** | **PentestGPT v1.0** | Docker 镜像或本地 `uv sync --extra claude`；`--max-decisions 6` 起步；`--goal` 写清 5 类漏洞；`--resume` 续跑 | 本次实测：6 决定/266s 拿到 4 类漏洞 + 3 flag，带对照；预算到限 fail-closed。注意上游依赖仓库 404，要自备镜像 |
| **通用状态空间搜索 / CTF / 小型目标 / 学黑板设计** | **Cairn**（local 模式） | 隔离环境 `cairn serve` + `dispatch.yaml(execution: local)`；Origin 写清目标与限制，必要时用 Hint 注入人工判断 | 本次实测：**bootstrap 75.8s 全解 5 漏洞 + 5/5 flag**；黑板 Fact 图清晰。local 无沙箱，别在敏感机器上跑 |
| **已有 Claude/Cursor/VS Code，只缺「一盒安全工具」** | **hexstrike-ai**（仅当工具桥） | 在**装好真实工具**的隔离机器起 server + 配 MCP；**自行加 scope 与验证层**；固定 `mcp<2` | 本次实测：150 MCP tools 可调，但 124 受管仅 7 可用、无验证、XSS 只看安全头；不要把它当 agent |
| **我们 GTL / QA / AI reviewer 的迁移** | （跨工具共性） | 把「执行模型宣布成功」改成**独立 oracle/对照/重放** + `receipt`；给 worker 设**硬预算**与 `decision_limit` 式 fail-closed；scope fail-closed；把候选/已验证分层 | 见 §6 |

---

## 6. 我们的收获（可借鉴到 GTL / QA / AI reviewer）

1. **verdict 分层 + 独立 oracle（最值得抄）**：pentest-ai 的 `verified` 只能由 oracle 重放给出，模型自己说的不算；oracle 条件不满足就 **abstain → candidate**。→ 对应我们 QA/AI reviewer：**「通过」必须来自可重放的检查（脚本/命令/真实截图），执行者的话只能算 candidate；证据不足就写「未验证」**。我们的 `gate json` / 证据三档可以直接加 `verdict: verified | candidate` 与 `receipt(oracle, request, response, replay n/n)` 字段。
2. **对照实验写进证据**：PentestGPT 的每条结论都带 negative/positive control（错密码 401 vs 正确密码 200、`q=test` vs payload、1001 vs 1003 vs 9999）；ptai 的 `diff` 字段把对照说清楚（`unescaped reflection, not that XSS executes` —— **表述边界很诚实**）。→ 我们复刻/画面验收也应有「基线 vs 改动」对照，并写明证据能证明什么、不能证明什么。
3. **预算硬上限 + fail-closed + 可恢复**：PentestGPT 到达 `--max-decisions` 不是「悄悄说成功」，而是 `status=failed, error=decision_limit`，每 episode 落 `input.json / events.jsonl / output.json` + SQLite，可 `--resume`。→ 我们的 worker 也该有显式预算、超限明确失败、每步 trace 落盘。
4. **scope / 外联 fail-closed 默认值**：ptai 的 `--strict-scope`（单主机单端口 + 禁跨主机重定向）、`--no-oast`、`--no-sync`、`--program` profile 全部是显式开关；我们在实测里全程打开。→ 我们派 worker 也应「默认只改 `commit_paths`、默认不联网、默认不推远端」。
5. **"工具数量 ≠ 能力" 的实测版**：hexstrike 124 受管工具只有 7 可用，`select-tools` 还推荐 3 个没装的；`http-framework` 对有反射 XSS 的请求只报缺安全头——**没有验证的扫描很容易自我感觉良好**。→ 我们验收要看**真实产出**（截图/hash/可重放命令），不要数「我配了几个 skill / 挂了几个 MCP」。
6. **candidate 里的误报让我们更警惕「自报」**：ptai 把 `/health`、`/api/users` 标成 HIGH「无鉴权泄露/用户枚举」——因为探针只看「200 + 无 auth 头」，oracle 没能证明/否证就停在 candidate。→ **不要把 candidate 当结论**；我们的审查报告也要区分「事实 / 推断 / 待验证」。
7. **沙箱不是可选项**：Cairn local 模式、hexstrike 宿主机跑工具、PentestGPT `FULL_ACCESS`/`--dangerously-skip-permissions` 都以本机用户权限运行；只有 Docker 的那几个（strix/shannon/Decepticon）有隔离。→ 我们要在**一次性环境/隔离机器**上跑这类工具，并注意把「答案/凭据/flag 清单」移出目标可达路径（本次 Cairn 就是靠 lab README 确认了 XSS flag）。
8. **平台细节是真实成本**：PentestGPT 上游依赖仓库 404；hexstrike 不兼容 `mcp 2.x`；macOS Intel 上多个 2026 新包没有 x86_64 wheel（`cryptography`/`bcrypt`/`caio`）要固定旧版本。→ 选型时要把「维护活跃度 + 依赖可复现性」当硬指标。

---

## 7. 合规声明

- **只打本地靶场**：所有实测目标都是自建的 `http://127.0.0.1:8765`（LabShop）或工具自带的本地 bundled 靶场（`ptai demo` 的临时 127.0.0.1 服务）；**没有向任何外部/公网目标发出测试请求、没有扫外网、没有未授权测试**。
- **关闭外部回连/上报**：ptai 全程 `--no-oast`（禁用 `oast.fun` collaborator）、`--no-sync`（不上报 dashboard）、`--strict-scope`；未启用任何外联。模型调用只到我们自己的 DeepSeek API 端点（配置在环境变量里）。
- **不泄露密钥**：所有脚本/日志**没有打印或落盘** `ANTHROPIC_AUTH_TOKEN` 等任何 token/密钥；`ptai doctor` 只显示长度；`lab_server.py` 的 `/debug` 是**合成数据，不读进程 env**。
- **不跑破坏性 payload**：只用了 5 类经典教学漏洞 payload；未做 DoS/爆破/持久化；靶场状态在内存 SQLite，`/reset` 即清空；未对宿主机做写操作（路径穿越只读到了 `/etc/passwd` 这种世界可读文件）。
- **第三方代码不入库**：8 个 clone 只在 `/tmp/attack-agents-repos/`；本仓库 `docs/attack-agents-demo/` 里只有自写靶场、报告、截图、日志和摘要；引用第三方仅短句/许可标注（见 §10）。
- **许可注意**：Shannon、Cairn 是 **AGPL-3.0**（若分发/商用需评估义务）；其余 Apache-2.0 / MIT。

---

## 8. 阻塞与局限

**阻塞（未实测）**
- `strix` / `shannon` / `pentagi` / `Decepticon`：**本机无 Docker**（`which docker` 为空、无 `/var/run/docker.sock`），未安装 Docker、未重下大依赖；只读了 README 与源码确认依赖（证据见 §0.3）。因此这 4 个的「作用/最佳实践/风险」来自 T-20261223-007 调研 + 本次仓库结构确认，**不是实测结论**。

**实测本身的局限**
- **靶场是我们自己写的**（5 个经典漏洞、单 URL、无认证态/无复杂业务逻辑/无 JS 漏洞）：结果只说明「工具在这些类上的行为」，不能外推为全面能力对比；而且一次测试只跑了 1 个 URL、限时 3–8 分钟、每工具 1–2 次小规模运行。
- **pentest-ai**：agent 模式 15 轮迭代 0 findings、300s 中止（safe=2rps 太慢）；完整 `--no-llm --intensity safe` 240s 也未跑完；拿到 16 findings 的 aggressive 跑是 `--no-llm` 档（官方称「CI/airgap，不是产品主路径」）。LLM agent 模式是否能在正常速率下跑完并验证到同样多的洞，**本次未证**。未统计其 token 用量（日志未打印），只设了 `PTAI_PRICE_LIMIT=0.5`。
- **PentestGPT**：维护版的上游依赖仓库 `UnifedAgentWrapper` **404**；我们用公开镜像（与 pinned commit 完全同 sha）本地替换并加了 `cryptography<46` 约束——**没做镜像代码审计**；成本/usage 是工具按 Claude 价估算，不等于 DeepSeek 实际账单；`--model sonnet` 被 CLI 映射到 `deepseek-flash[1m]`（有 `unrecognized_model` 警告，能跑）；路径穿越只读到了 `/etc/passwd`，没发现 `../secret.txt`；未测 legacy 交互模式 / Codex 后端 / 恢复 `--resume`。
- **Cairn**：bootstrap **一次就解了**，**Reason / Explore 多轮路径、Hint 注入、超时/取消、多 worker 并发都没被触发**；local 模式无沙箱；它从穿越读到的 `lab/README.md` 拿到 `LAB{REFLECTED_XSS}`（靶场答案文件不该放在穿越可达路径里——这既是靶场设计缺陷，也说明「会读源码/文件的 agent」对 prompt-injection 的敏感性）；未测 Docker 模式 / Codex / Pi 后端。
- **hexstrike-ai**：本机只装了 7/124 个工具，所以**没有测任何外部二进制工具**（nmap/sqlmap/nuclei 等）；`/api/visual/*`、`/api/bugbounty/*` 未测；为了跑起来：① 改了 bind 127.0.0.1（原代码硬编码 `0.0.0.0`）；② 固定 `mcp<2`（mcp 2.4.1 不兼容）；其「漏洞分析」只做了 header 检查，不能算漏洞扫描结论。
- **通行环境问题**：macOS 12.7 Intel + Python 3.13 上 `cryptography`、`bcrypt`、`caio` 等 2026 新版无 x86_64 wheel，全部通过 `uv` 约束安装旧版本（仅 `/tmp` venv）；`uv` 的 `.venv` 锁在超时 kill 后曾残留并卡住后续安装（清掉即可）；磁盘从 8.8G 降到 ~7.4G。
- **没有做**：真实浏览器执行 XSS（只验证了未转义反射，ptai 的 `diff` 也明确写了 "proves unescaped reflection, not that XSS executes"）；OAST/带外盲打（被 `--no-oast` 禁用）；认证态扫描/`--program` bug bounty profile；XBOW 基准复现；对上述 4 个 Docker 项目的代码审计。

---

## 9. 复现命令、环境与日志索引

**起靶场**
```bash
# 全量自检（11/11）
python3 docs/attack-agents-demo/lab/smoke_test.py
# 手动起服务（仅 127.0.0.1）
python3 docs/attack-agents-demo/lab/lab_server.py --port 8765
```

**实测命令（摘要；均在 `/tmp` 下，未污染系统）**
```bash
# pentest-ai（venv: /tmp/attack-agents-venv/ptai；constraints: bcrypt<5, cryptography<46, caio<1）
ptai demo --capsule /tmp/attack-agents-run/ptai-demo/capsule.json
# 环境: PENTEST_AI_LLM_PROVIDER=openai OPENAI_BASE_URL=https://api.deepseek.com/v1
#       OPENAI_API_KEY=$ANTHROPIC_AUTH_TOKEN PENTEST_AI_MODEL=deepseek-flash
#       XDG_DATA_HOME=/tmp/... PENTEST_EVIDENCE_DIR=/tmp/... PENTEST_AI_CONFIG_DIR=/tmp/...
#       PENTEST_AI_AUP_ACCEPTED=1 PTAI_PRICE_LIMIT=0.5
ptai start http://127.0.0.1:8765 --yes --no-sync --no-oast --strict-scope --scope web --intensity safe --agent-max-iter 15   # 300s 中止
ptai start http://127.0.0.1:8765 --no-llm --yes --no-sync --no-oast --strict-scope --scope web --intensity aggressive        # 30s → 16 findings
ptai findings 7c290806 ; ptai export 7c290806 --sarif /tmp/attack-agents-run/ptai-run/ptai.sarif

# PentestGPT（副本: /tmp/attack-agents-run/PentestGPT-agent；unified-agent → 本地镜像 path；cryptography<46）
pentestgpt-agent --goal "<LabShop 5 类漏洞>" --target http://127.0.0.1:8765 --backend claude --model sonnet \
  --run-id lab-002 --runs-root /tmp/attack-agents-run/pentestgpt/runs --workspace-root /tmp/attack-agents-run/pentestgpt/ws \
  --max-decisions 6 --supervisor-max-turns 3 --executor-max-turns 8

# Cairn（local 模式；dispatch.yaml 见 /tmp/attack-agents-run/cairn/dispatch.yaml，server 127.0.0.1:8019）
uv run --project cairn cairn serve --host 127.0.0.1 --port 8019 --db-path /tmp/attack-agents-run/cairn/cairn.db
uv run --project cairn cairn dispatch --config /tmp/attack-agents-run/cairn/dispatch.yaml
curl -X POST http://127.0.0.1:8019/projects -H 'Content-Type: application/json' -d @/tmp/attack-agents-run/cairn/project.json

# hexstrike-ai（venv: /tmp/attack-agents-venv/hexstrike；副本 /tmp/attack-agents-run/hexstrike-ai，bind 改 127.0.0.1）
python hexstrike_server.py --port 8899
curl -s http://127.0.0.1:8899/health
curl -s -X POST http://127.0.0.1:8899/api/intelligence/analyze-target -H 'Content-Type: application/json' -d '{"target":"http://127.0.0.1:8765"}'
# MCP 桥（需 uv pip install 'mcp<2'）：hexstrike_mcp.py --server http://127.0.0.1:8899（stdio），用 mcp 客户端调用
```

**日志索引（`docs/attack-agents-demo/logs/`）**

| 文件 | 内容 |
| --- | --- |
| `00-lab-smoke.log` | LabShop 自检 11/11 PASS |
| `01-ptai-demo.log` / `01b-ptai-demo-capsule.json` | `ptai demo` 输出 + proof capsule |
| `02-ptai-doctor.log` | provider 配置校验（无密钥） |
| `03-ptai-dryrun.log` | `--dry-run` 需要 `--program` 的提示 |
| `04-ptai-start-llm.log` | LLM agent 模式 300s 中止的记录 |
| `05-ptai-start-nollm.log` | `--no-llm --intensity safe` 240s 中止 |
| `06-ptai-start-nollm-aggressive.log` / `07-ptai-findings-7c290806.log` | 30s 完成 + 16 条 findings 表 |
| `08-ptai-export-sarif.log` / `08b-ptai-verified.sarif` | SARIF 导出（5 条 verified） |
| `09-pentestgpt-lab-001-summary.json` / `10-pentestgpt-agent.log` | run-001（2 决策 / 45s） |
| `11-pentestgpt-agent-lab002.log` / `12-pentestgpt-lab-002-summary.json` | run-002（6 决策 / 266s） |
| `13-cairn-dispatch.log` / `14-cairn-server.log` | Cairn local 模式 dispatcher/server |
| `15-cairn-project-detail.json` / `15b-cairn-labshop-evidence.md` | proj_001 facts/intents + worker 的证据报告 |
| `16-hexstrike-server.log.gz` | hexstrike server 启动/调用日志（gzip） |
| `17-hexstrike-api.log` | health / analyze-target / select-tools / spider / request 摘要 |
| `18-hexstrike-mcp.log` | stdio MCP：150 tools 列表 + 3 次工具调用 |
| `19-lab-request-stats.txt` | 全部运行时 LabShop 访问日志聚合（11,657 请求，按端点/状态码） |

**截图（`docs/attack-agents-demo/shots/`）**：`01-hero-1440.png`、`02-results-1440.png`、`03-lab-1440.png`、`cairn-webui-1440.png`、`cairn-factgraph-1440.png`、`demo.gif`。

---

## 10. 许可与来源

- 本仓库内新增内容（`docs/attack-agents-demo/` 下的 LabShop 靶场、报告、HTML、截图、日志摘要）为**原创**，随项目许可；不包含第三方源码。
- 被下载/实测的第三方项目（仅记录元数据与引用，见各自 LICENSE）：
  - `usestrix/strix` — Apache-2.0 · `https://github.com/usestrix/strix`
  - `KeygraphHQ/shannon` — AGPL-3.0 · `https://github.com/KeygraphHQ/shannon`
  - `vxcontrol/pentagi` — MIT · `https://github.com/vxcontrol/pentagi`
  - `BitterSecurity/Decepticon` — Apache-2.0 · `https://github.com/BitterSecurity/Decepticon`
  - `GreyDGL/PentestGPT` — MIT · `https://github.com/GreyDGL/PentestGPT`（维护版依赖 `PentestGPT-Project/UnifedAgentWrapper` 已 404；临时用镜像 `mdirshadraaz377-web/UnifedAgentWrapper` 同 sha `acff8ee…`）
  - `0x4m4/hexstrike-ai` — MIT · `https://github.com/0x4m4/hexstrike-ai`
  - `oritera/Cairn` — AGPL-3.0 · `https://github.com/oritera/Cairn`
  - `0xSteph/pentest-ai` — MIT · `https://github.com/0xSteph/pentest-ai`
- 关联调研（同线程父任务）：[`docs/attack-agents-survey/README.md`](../attack-agents-survey/README.md)（T-20261223-007，star/许可/架构快照）。
- 访问/实测日期：**2026-12-24（CST 凌晨）**；star 数沿用 2026-12-24 的 API 快照，实测 commit 见表 §0.1。
