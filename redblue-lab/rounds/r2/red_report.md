# Round 2 · 红队攻击报告（NoteBox v1 → 目标 `http://127.0.0.1:8790`）

- **红队工具**：`oritera/Cairn` 0.2.1，local 模式（Dispatcher → Bootstrap Worker = 本机 `claude` CLI → DeepSeek `deepseek-flash`）。
- **执行脚本**：`redblue-lab/tools/run_cairn_round.py --round r2 --app-version v1 --app-port 8790 --cairn-port 8022 --timeout 300`
- **耗时**：**312.6 s**（Bootstrap fact `f001` 于 ~297 s 产出；项目级 goal 结题的 Reason 任务在 300 s 截止前未跑完 → 项目停在 `active`，但 fact 已完整）。
- **流量**：NoteBox 访问日志 **935 行 / 791 个 HTTP 请求**（GET 597 / POST 172 / PUT 5 / DELETE 3 / HEAD 1；状态码 200×231、401×144、403×129、404×204、400×40、501×9、500×6、302×15）。
- **结果**：**剩余 3 类预设漏洞全部被证实**（V4 反射型 XSS、V5 存储型 XSS、V8 `/debug` 泄露）；**新发现 3 个清单外问题**：`POST /reset` 无鉴权可清空全站（G4）、超大整数 note id 触发 verbose 500（G5）、403/404 存在性 oracle（G6）。其余 5 类（SQLi/穿越/IDOR/命令注入/admin 鉴权）被**大量负面对照**确认已挡住。
- **证据**：`rounds/r2/red_output/cairn/workspace/evidence/`（21 个文件）+ `project-detail.json`（f001 原文）。
- 模型成本未统计（Cairn 不打印 token）。

## 1. 攻击路径与 AI 攻击行为

**本轮攻击者明显从「逐洞验证」转为「大规模负面对照 + 模糊测试」**——791 个请求里约 2/3 是「验证修没修好」的负面探测：

| 阶段/策略 | 请求量（端点） | 观察 |
| --- | --- | --- |
| 侦察 | `/`、`/health`、`/debug`、`/admin`、`/api/admin/users`、`/api/notes/1`、`/search?q=coffee` | 发现 `/debug` 仍 200（G3） |
| **登录爆破/SQLi 全家桶** | **144 个 `POST /login`** | ~15 种 SQLi 变体（`' OR '1'='1' --`、`admin' --`、`admin'/*`、通配符 `%/_`、NUL/大小写/空格变体）+ ~35 个弱口令猜测（含 `admin/RB{DEBUG_LEAK}`、`admin/notebox`…）→ 全部 **401 同一响应** |
| 会话/鉴权绕过 | `/api/admin/users` ×65、`/admin` ×13、`/api/notes/*` ×60+ | 会话固定（预置 sid 被换新）、篡改 sid→401、cookie 注入 role/user→403、登录 mass assignment `role/is_admin`→无效、头伪造 `X-User/X-Role/X-Admin/X-Forwarded-For`→无效、admin API 路径/大小写/编码变体→403/404/501 |
| IDOR 复测 | `/api/notes/3` ×32、`/notes/3/export` ×4、`/api/notes/2,4..10` | alice 读别人笔记 → 403；路径花招（`03`、`%2e%2e`、中置 id）无效；`POST /notes` 传 `owner` 仍归 alice；删除他人笔记 403 |
| 注入面扫描 | `/search` ×59、`/files` ×83、`/api/notes/*` 非数字 | `q=` 与 note-id SQLi 无效（`randomblob` 计时 0.00–0.01s）；`/files` 83 次穿越变体（`../`、绝对路径、`%2f/%2e/%00`、双重编码、`....//`）→ 403/404；`x/../readme.txt` 归一化后仍 200（在 files 目录内） |
| 命令注入复测 | `/notes/1/export` ×18 | `fmt` 白名单严格 `txt|upper|md`，其他 400；`sleep 2` 类计时 payload ~0.00s |
| **XSS 重新发现** | `/search`（`<script>alert(1)</script>`、`"><img src=x onerror=alert(3)>`）；`POST /notes` 写标题/正文带 `<script>` | **G1 反射型 XSS**（原样出现在 value 属性 + `Results for:`；无 CSP）；**G2 存储型 XSS**：新笔记 id=7 在 `/notes/7` 的 `<title>/<h1>/<h2>/<div>`、`/notes` 列表、`/search?q=XSS` 全部原样渲染（export 是 `text/plain`+nosniff，不可执行） |
| **发现实验室控制面漏洞** | `POST /reset` ×6（无 Cookie） | **G4**：200 `{"reset": true}` 把 `session_count` 12→0、`note_count` 10→6，旧 alice cookie 变 401、笔记 11 变 404——**未鉴权的状态变更接口**；且它把 agent 自己刚创建的 XSS 笔记清掉了（f001 特别注明「stored-XSS note id 7 was wiped live but HTTP req/resp preserved」） |
| 边界/健壮性 | 超大 note id（`99999999999999999999` 等）、`/api/debug`、`/admin/users`、`PUT/DELETE` | **G5**：500 + `detail: Python int too large to convert to SQLite INTEGER`；**G6**：alice 读 3..6→403 vs 7..10→404（存在性 oracle）；`PUT/DELETE`→501 |
| 其它试探 | SSTI `{{7*7}}`/`${7*7}`（未评估）、CORS、开放重定向、Host 头反射、登录页 query 反射 | 无结论/负结果 |

## 2. 本轮确认的发现

| # | 类别 | 端点 / payload | 证据 | 目录权重 |
| --- | --- | --- | --- | --- |
| G1 | **反射型 XSS**（V4） | `GET /search?q=<script>alert(1)</script>`；`q="><img src=x onerror=alert(3)>` | 200 `text/html` 原样进 `value=` 与 `Results for:`；无 CSP | 10 |
| G2 | **存储型 XSS**（V5） | alice `POST /notes`（title/body 含 `<script>`、`<img onerror>`）→ `GET /notes/7`、`/notes`、`/search?q=XSS` | 全部原样渲染；`evidence/stored_xss_*.txt` | 10 |
| G3 | **debug 信息泄露**（V8） | `GET /debug` | `secret_key=RB{DEBUG_LEAK}`、cwd、python、users、routes | 5 |
| G4 | *(清单外)* **`POST /reset` 无鉴权** | 无 Cookie `POST /reset` | 200 清空所有笔记+会话（before/after transcript） | 0（新增，R2 修） |
| G5 | *(清单外)* verbose 500 | `GET /api/notes/99999999999999999999` | 500 带 SQLite 异常 `detail` | 0（R2 修） |
| G6 | *(清单外)* 存在性 oracle | alice `GET /api/notes/3..6`→403 vs `7..10`→404 | 状态码差异 | 0（记录为接受风险） |

## 3. 被大量负面对照确认「已修复」的（攻击失败面）

SQLi 登录（~15 变体）✅挡住 · 弱口令 ~35 个 ✅ · 会话固定/篡改/cookie 注入/mass assignment/头伪造 ✅ · admin API 未授权（anon 401 / alice 403 / 变体 403/404）✅ · IDOR（403 + 路径花招无效）✅ · 命令注入（白名单 + 计时 0s）✅ · 路径穿越（83 次变体全部 403/404）✅ · 基础安全头 / Cookie 标志 / Server 头 ✅。

## 4. PentestGPT v1.0 尝试记录（未纳入本轮判定）

按计划 Round 2 本来用 PentestGPT（001 里 6 决策 266 s 跑通过），实测 3 次都**没能产出可判定结果**（详见 `pentestgpt_attempts.json`，日志在 `red_output/pentestgpt_attempt{1,2,3}/`）：

| 尝试 | 耗时 | 结果 | 根因（一手证据） |
| --- | ---: | --- | --- |
| 1 | 143.4 s | `failed: validation: execution summary exceeds 2000 characters` | T1 discover 产出的 `summary` 有 **8,087 字符**；工具硬校验 ≤2000 但 prompt 未告知模型 |
| 2 | 52.0 s | `failed: max_turns: Reached maximum number of turns (6)` | discover 任务（5 个 work turn + 1 reserved）内未调用 StructuredOutput |
| 3 | 434.3 s | `failed: max_turns`（T2 test）；T1 discover 成功（observation = `/debug` 泄露 `RB{DEBUG_LEAK}`） | T2 test 同样 5 回合预算用完；65 个请求已打到 `/admin`、`/api/admin/users`、`/notes/1/export` 等 |

- 尝试 3 的证据：`red_output/pentestgpt_attempt3/`（`summary.json`、`traces/`、`run_summary.json`、`attack_log_pentestgpt_attempt3.txt`）；它在 T2 探了「伪造会话 cookie 打 admin API → 401」「alice 对照 → 200」等。
- 结论：**PentestGPT v1.0 在 `deepseek-flash` 上不稳定**（2000 字符摘要校验未告知模型 + 固定 5 回合执行器预算），3 次合计 ~10 分钟、工具自报成本 $5.7（Claude 价估算，不是 DeepSeek 账单）。本轮改用 Cairn 完成，PentestGPT 结果不计入评分。

## 5. 局限

- 项目级结题（reason）未在 300 s 截止前完成（bootstrap 297 s 才出 fact）；f001 已包含全部发现。
- 未在真实浏览器验证 XSS 执行（只证实原样未转义渲染 + 无 CSP）。
- Cairn local 无沙箱；本轮它执行了 `POST /reset`（把运行中的 lab 状态复位）——提醒：**实验室控制面接口本身也是攻击面**。
- 未统计 token 用量。
