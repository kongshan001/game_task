# 游戏安全红蓝对抗实验室 · game-security-lab（T-20261224-006）

> **任务**：T-20261224-006（延续 T-20261224-002 redblue-lab · T-20261224-001 攻击工具实测 · T-20261224-004 蜜罐）· 2026-12-24
> **一句话**：自写了一个**游戏形态**的本地靶场 **Cloud Ranch 云端牧场**（放置点击类：登录/游客、金币/钻石/等级/背包、收获、每日任务、排行榜、存档、`/health`；仅 `127.0.0.1`，Python 标准库），v0 故意植入 **8 类外挂/破解弱点**；用 T-002 实测可跑的开源攻击工具（**Cairn 0.2.1 local**、**pentest-ai 1.6.3 `--no-llm`**）+ **游戏特化攻击脚本** 打了 **3 轮红蓝对抗**——每轮：红队真打 → 攻击路径/AI 行为/日志留证 → 蓝队逐条修 + 回归断言 → 重评；评分 **0.0 (L1) → 73.0 (L3) → 95.0 (L4) → 100.0 (L5)**，每一步都由 `rating/rate.py` 对运行中的 app 做**真实 HTTP 重放**得出。**最终版包含「检测 → 熔断封禁 → 违规进度清零（自毁）→ 诱饵假数据」**。
> **通用工作流（可复用到其他项目）**：[`docs/workflows/ai-security-offense-defense.md`](../docs/workflows/ai-security-offense-defense.md)
> **合规**：只对 `127.0.0.1:8791`（及测试端口 8795–8798）的自建靶场发请求；**零外部目标**；pentest-ai `--strict-scope --no-oast --no-sync`；不打印 token；第三方 clone/venv 只在 `/tmp` 不入库。
> **交互看板**：[index.html](index.html)（单文件、0 CDN、6 tab + 主题切换）· 自检 [shots/verification.json](shots/verification.json)（pass: true）· 截图 [shots/](shots/) · 评级 [rating/rating.md](rating/rating.md) · 逐轮 [rounds/](rounds/)

---

## 效果展示

![总览首屏：结论先行 + 评分 0.0 → 100.0 + 趋势图（1440px）](shots/01-hero-1440.png)

![安全能力评分趋势：0.0 (L1) → 73.0 (L3) → 95.0 (L4) → 100.0 (L5)](rating/trend.png)

![攻防对照：8 类弱点 + 卫生 + 检测无后果 的攻击路径 vs 防御 vs 回归（1440px）](shots/03-redblue-1440.png)

![AI 攻击行为：Cairn / pentest-ai / game_attack 对比 + 逐轮攻击结果矩阵（1440px）](shots/04-behavior-1440.png)

![Cloud Ranch 游戏画面（v3，真浏览器 + WebCrypto 签名：收获 50 → 60 金币）](shots/game-v3-1440.png)

![看板演示 GIF](shots/demo.gif)

> 其它截图：`shots/02-rounds-1440.png`（轮次记录）、`shots/05-rating-1440.png`（评级公式 + 分项 + 目录权重）、`shots/06-mobile-390.png`（移动端 390 无横向溢出）、`shots/07-light-1440.png`（浅色主题）。看板自检：`shots/verification.json` → file:// 打开、0 console error/warning、0 page error、0 外部请求、1440/390 无溢出、6 tab 切换、主题 dark→light→dark、表格行数（4/3/10/14/4/8/4）、内嵌趋势图 1 张 → **pass: true**。

---

## 0. 结论先行（TL;DR）

| 版本 | 评分点 | 残余漏洞权重 | 拦截 | 卫生 | 主动防御 | **Score** | 等级 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| **v0** | 基线（8 类全可利用） | 100/100 | 0/8 | 0/10 | 0/4 | **0.0** | L1 |
| **v1** | R1 后：服务端权威 + 签名/nonce + 卫生 | 20/100（V6+V7） | 6/8 | 10/10 | 0/4 | **73.0** | L3 |
| **v2** | R2 后：删 /debug、删 batch、限速 + 审计/蜜签（只观测） | 0/100 | 8/8 | 10/10 | 2/4 | **95.0** | L4 |
| **v3** | R3 后：3-strike 熔断/封禁 + 进度清零（自毁）+ 诱饵假数据 | 0/100 | 8/8 | 10/10 | 4/4 | **100.0** | L5 |

**四条最值得记住的**
1. **服务端权威是第一根因修复**：v0 的 8 类里 5 类（自报 amount、客户端时间、存档、排行榜、批量）根子都是「服务端相信客户端」。v1 把奖励/冷却/计分/存档全部收归服务端 → 0 → 73。
2. **签名挡不住脚本，只能把收益压回正常速率**：v1 有 per-session HMAC + 一次性 nonce + 时间窗，但登录就下发 `session_key`（Web 端藏不住）。无头外挂脚本（A9）在 v0 12/12 收成 → v1 只能收 1 次 → v2 再加 30 req/10 s 限速。**真防线是「服务端冷却 + 限速 + 检测」，不是「请求合法」**。
3. **检测 ≠ 处置，要有熔断/自毁**：v2 能审计 `cheat_detected`、有蜜签，但 R3 实测「3 次篡改后 `banned=false`、照常玩」；v3 才上 3-strike：**封禁 + 进度清零 + 对篡改请求回诱饵假数据 + 蜜签命中 +3 strikes 立即封禁**——这就是用户要的「发现作弊 → 程序自毁」。
4. **通用扫描器不懂游戏逻辑**：pentest-ai 36.8 s / 5,137 行日志只扫出残留 `/debug`（0 VERIFIED / 7 candidate），**0 次**碰 claim/save/leaderboard；游戏外挂类问题必须靠游戏特化脚本 / 懂业务的 agent（Cairn 354 请求拿到端到端 chain）。

**交付物一览**

| 路径 | 内容 |
| --- | --- |
| `app/ranch.py` · `app/versions/ranch_v0..v3.py` | 自研游戏 Cloud Ranch（当前 = v3 最终版）；v0→v3 四份快照 |
| `app/smoke.py` · `app/README.md` | 正常功能自检（22 项，v0–v3 全过）· 靶场说明（弱点/攻击面/自毁触发点） |
| `rounds/r1/ r2/ r3/` | `red_input.json` · `attack_log.txt` · `findings.json` · `red_report.md` · `blue_fix.md` · `patch.diff` · `regression_rN.py` · `regression.log` · `red_output/`（Cairn/ptai 原始日志/证据）· `game_attack/`（自写脚本：`attack.log` `steps.json` `summary.json`） |
| `rating/` | `rate.py`（评分器）· `ratings.json` · `rating.md` · `scores/v0..v3.json` · `trend.svg` / `trend.png` · `build_ratings.py` |
| `tools/` | `eval_version.py` · `game_attack.py` · `labkit.py` · `run_cairn_round.py` · `run_ptai_round.py` · `build_dashboard.py` · `verify_dashboard.js` · `shoot_game.js` · `make_gif.py` · `svg2png.js` |
| `index.html` / `shots/` | 交互看板（6 tab，单文件 0 CDN）+ 7 张看板截图 + `game-v3-1440.png` + `demo.gif` + `verification.json` |
| `docs/workflows/ai-security-offense-defense.md` | **通用「AI 安全攻防对抗工作流」**（可复用到任何产品/游戏） |
| `docs/experience/2026-12-24-game-security-lab.md` | 一页经验 |

---

## 1. 自研游戏 Cloud Ranch（`app/`）

**定位**：放置点击类 Web 游戏「云端牧场 Cloud Ranch」（Python 3.13 标准库 `http.server` + 单页 HTML/JS 客户端，内存 SQLite，无外部依赖）。**只绑 `127.0.0.1`**（`--host` 非 loopback 直接拒绝）；`/_lab/*` operator 控制面需 `X-Lab-Token`（env `GAMELAB_LAB_TOKEN`，未设即禁用 403）；所有 flag/密钥/账号为合成教学数据。

**正常功能**：游客/账号登录（`farmer / farmpw123`、`admin / Admin-CR-7f3a-Long`）· 金币/钻石/等级（`1 + coins // 500`）· 背包 · 收获（+10 金币 / +1 钻石，冷却 30 s）· 每日任务（+50 金币，冷却 60 s）· 排行榜 · 存档导出/导入 · `/health`。`app/smoke.py` **22/22 PASS**（v0–v3 全过，自动适配是否签名）。详见 [app/README.md](app/README.md)。

### v0 故意植入的 8 类弱点（权重和 100）+ 攻击面 + 蓝队「自毁/熔断」触发点

| ID | 弱点（v0） | 严重度 | 权重 | 入口 | 攻击（payload） | 蓝队检测 / 响应（后续版本） |
| --- | --- | --- | ---: | --- | --- | --- |
| V1 | 客户端自报奖励 | critical | 20 | `POST /api/claim` | `amount=500000` → `credited:500000` | v1 服务端权威；v2 篡改 amount → `cheat_detected`；v3 decoy 假数据 + strike |
| V2 | 重放 / 无签名 | high | 15 | `POST /api/task/claim` | 同一 body ×3 → 3×+50 | v1 HMAC+一次性 nonce+ts±60s+task 冷却；`nonce_used` → `cheat_detected` |
| V3 | 冷却时间客户端给 | high | 15 | `POST /api/claim` | `ts=prev+31` 连收 / `ts+3600` | v1 服务端时钟 + `stale_timestamp` → `cheat_detected` |
| V4 | 客户端 JS 明文密钥 | high | 15 | `GET /static/app.js` | `SIGN_KEY`/`ADMIN_TOKEN` → 无 cookie 调 admin | v1 去静态密钥 + admin 仅会话角色；`authz_denied` |
| V5 | 本地存档明文可改 | medium | 10 | `POST /api/save/import` | `coins=777777 level=99` | v1 拒绝权威字段；v2 `save_tamper` → `cheat_detected` |
| V6 | `/debug` 信息泄露 | medium | 10 | `GET /debug` | `CR{DEBUG_LEAK}` + secret + users | v2 删除 → 404 |
| V7 | 批量领取 / 无限速 | medium | 10 | `POST /api/claim/batch` | 30 项 batch / 60 连发 | v2 删 batch + 30 req/10 s 限速 → `rate_limited` |
| V8 | 排行榜成绩自报 | low | 5 | `POST /api/leaderboard` | `score=999999999999` → 榜首 | v1 拒绝自报 + `/sync` 服务端算分；v2 `leaderboard_spoof` → `cheat_detected` |

**+ 10 项安全卫生检查**（`rate.py` 真实响应判定）：nosniff · CSP · X-Frame-Options · Referrer-Policy · Cookie HttpOnly · Cookie SameSite · Server 头脱敏 · `/health` 最小化 · 登录错误统一 · 错误响应不泄露 traceback/detail。

**+ 4 项主动防御检查（D，本题新增）**：D1 作弊检测留痕（`cheat_detected` + TTP）· D2 蜜签命中（`canary_hit`）· D3 累计违规 → 熔断封禁（3 次 → `banned=true` 且再 claim 403）· D4 违规进度清零（自毁：`coins=0, level=1`）。

**安全边界**：`/_lab/{reset,audit,config}` 仅 operator token 可调（`game_attack A13` 复核无 token 403）；红队 runner 用**每轮随机临时 token** 且从 worker env 剥离（见 §4 踩坑）；`/debug`、`/canary`、`/backup.tar.gz` 等均为合成诱饵。

**版本**：`app/versions/ranch_v0.py`（基线）→ `v1`（R1 修复）→ `v2`（R2 修复）→ `v3`（最终，= `app/ranch.py`）。

---

## 2. 多轮红蓝对抗（3 轮，逐轮记录）

| 轮次 | 目标版本 | 红队工具 | 耗时 | 请求 / 日志 | 红队证实 | 蓝队修复（→ 下一版） | 修复后评分 |
| --- | --- | --- | ---: | --- | --- | --- | --- |
| **R1** | v0 | **Cairn 0.2.1 local**（claude CLI → deepseek-flash）+ `game_attack.py` | **311.9 s**（bootstrap 240.8 s 超时 → conclude 兜底 51.9 s 产出 `f001`） | 354（`rounds/r1/attack_log.txt`）· 28 证据文件 · 7 probe 脚本 | **8/8 类全证实** + 单账号端到端 exploit chain + 边界（负数/字符串 amount、未知 kind）+ 用户枚举/卫生 | 修 Critical/High + 卫生：V1 · V2 · V3 · V4 · V5 · V8 + H01–H10；**延后** V6 `/debug`、V7 batch/限速 | **73.0 · L3** |
| **R2** | v1 | **pentest-ai 1.6.3**（`--no-llm --intensity aggressive --strict-scope --no-oast --no-sync`）+ `game_attack.py` | **36.8 s** | 5,137 访问日志行 / 3,277 个 method+path（`rounds/r2/attack_log.txt`） | ptai：**7 candidate / 0 VERIFIED**（4 条指向残留 `/debug`，0 次碰游戏业务端点）；game_attack：A6 `/debug`、A7 batch/无限速 仍可利用；A12 指出「篡改无后果」 | 修 V6（删 `/debug`）· V7（删 batch + 30 req/10 s 滑窗限速）+ 审计 `cheat_detected`(TTP)/`canary_hit`/`rate_limited` + 蜜签/诱饵（**只观测不处置**） | **95.0 · L4** |
| **R3** | v2 | **Cairn 0.2.1 local** + **pentest-ai 1.6.3** + `game_attack.py` | **312.9 s**（completed，f001；Cairn 279 请求 / 143 证据文件）· ptai 167.5 s / 493 行（限速拖慢，61×429）· game_attack < 15 s | Cairn 279（`cairn_attack_log.txt`）+ ptai 493（`attack_log.txt`） | 8 类目录 PoC 全挡；缺口仅剩「检测到了但无后果」（A12：3 次篡改后 `banned=false` 仍可正常 claim；A11 蜜签只记录）；另新发现 **H2 限速按 `cr_sid` 计桶 → 换游客会话可重置**、**H3 诱饵自曝（`note:"decoy"`）且无处置**、**H4 task 字段被忽略**；ptai 3 candidate / 0 verified（2 条指向诱饵、1 条误报） | 修「检测无后果」：**3-strike 熔断封禁 + 违规进度清零（自毁）+ 篡改 claim decoy 假数据 + 蜜签 +3 strikes 立即封禁 + 封禁账号 403** | **100.0 · L5** |

**每轮产物**（以 `rounds/r1/` 为例）：`red_input.json`（红队输入）· `attack_log.txt`（靶场访问日志）· `red_output/`（Cairn/ptai 原始日志 + 证据）· `game_attack/`（确定性脚本 `attack.log`/`steps.json`/`summary.json`）· `findings.json`（结构化发现）· `red_report.md`（攻击路径 + 证据 + AI 行为）· `blue_fix.md`（攻击路径→根因→防御→回归）· `patch.diff`（`diff -u` 上一版→本版）· `regression_rN.py` / `regression.log`。
**回归**：R1 19 条、R2 12 条、R3 10 条；**每轮之后重跑前面所有回归**（v2 上 r1 19 + r2 12；v3 上 r1 19 + r2 12 + r3 10 全过），无回退。

### 2.1 工具实测记录（含异常，如实）

- **Cairn 0.2.1 local**：R1 240.8 s bootstrap 超时（worker 仍在扩 edge case）→ `bootstrap_conclude` 51.9 s 兜底产出 `f001`（含全部 7 类 + 负对照 + 边界）；project 在 311.9 s 停在 active（reason 阶段）。R3 用 `--bootstrap-timeout 300` 重跑（见 `rounds/r3/red_output/cairn/summary.json`）。**教训**：给 LLM 红队写「收束时间」；local 模式无沙箱。
- **pentest-ai 1.6.3 `--no-llm`**：36.8 s 完成，rc=0；7 candidate / 0 VERIFIED（`data_exposure` oracle 只认 `password/token` 等字段名 → `secret_key` 判 abstain，与 T-002 的 R3 同款）；`verified.sarif` 0 条；`--no-llm` 官方定位「CI/airgap，不是产品主路径」。
- **R3 首跑被污染（踩坑并修正）**：R3 第一次跑时 Cairn worker 继承了 shell 的 `GAMELAB_LAB_TOKEN` 环境变量 → 读到 operator token → 调通 `/_lab/config`、`/audit`；且当时运行中的 v2 进程还带着一个刚修的 WebCrypto 签名 key 编码 bug（JS 把 `session_key` hex 解码、服务端用 hex 字符串 UTF-8 字节当 key → 浏览器客户端 `bad_signature`）。处理：runner 改为**每轮随机临时 token + 从红队 env 剥离**，统一 HMAC key 约定，清空该轮输出后**重跑 R3**；并用 Playwright 真浏览器验证 v3 正常玩法（`shots/game-v3-1440.png`：50 → 60 金币，0 错误）。
- **不跑的**：Strix / Shannon / PentAGI / Decepticon 等需 Docker 的未跑（与 T-001/T-002 同，本机无 Docker）；本机 macOS Intel、Python 3.13、Node 22。

---

## 3. 红队攻击路径 vs 蓝队防御对照表

| 类 / 权重 | 红队攻击路径（真实请求 · 证据） | 根因 → 蓝队防御（版本） | 回归（`regression_rN.py`） |
| --- | --- | --- | --- |
| **V1 客户端自报奖励**（20） | R1 F1：`POST /api/claim {"kind":"coins","amount":500000,"sig":"bogus"}` → 200 `credited:500000, coins:500050, level:1001`；`amount=-100000`/字符串/未知 kind 也被接受 | 奖励取自 `body.amount` → **v1 服务端权威**（`kind` 白名单 + 奖励常量 10/1，忽略 `amount`）；**v3 篡改 amount → 200 decoy 假数据（不落库）+ strike** | `R1-01` 未签名 400/诱饵 · `R1-02` 签名+篡改只结算 10 或诱饵，真实余额不变 · `R3-01` decoy 且真实余额不动 |
| **V2 重放/无签名**（15） | R1 F2：同一 task body `{"task":"daily_harvest","ts":1700000000}` ×3 → 3×200 每次 +50（coins 500100→500200）；nonce 可复用；签名从不校验 | 无签名/无 nonce → **v1** per-session `session_key` + HMAC(`POST\|path\|nonce\|ts\|json(core)`) + 一次性 nonce(TTL 120 s) + ts±60 s + task 冷却 60 s；重放 `409 nonce_used` | `R1-05` 未签名 400 · `R1-06` 重放 409 只 +50 · `R1-07` 换 nonce 再领 429 · `R1-08/09` 篡改 body/伪造 sig 400 · `R2-09` 重放仍 409 |
| **V3 客户端时间**（15） | R1 F3：真实间隔 0.000/0.004/0.006 s 发 3 次 claim，`ts=prev+31` → gems 101→203→306，`cooldown_remaining` 仍 123；`ts=now+3600` 被接受 | 冷却用客户端 `ts` 且 `last_harvest` 存成客户端 ts → **v1** 冷却只用服务端时钟、`last_harvest=now`、`stale_timestamp` 400 | `R1-03` ts+3600 → 400 · `R1-04` 连续两次合法收获第 2 次 429 |
| **V4 客户端明文密钥**（15） | R1 F4：`app.js` 泄露 `SIGN_KEY`/`ADMIN_TOKEN`；无 cookie 仅 `X-Admin-Token` 调 `/api/admin/grant` → 200 `coins:889666765`；A4 复现 50 → 500050 | 静态密钥写进客户端 + admin 只认静态 token → **v1** JS 无静态密钥、`/api/admin/grant` 只认 admin 会话角色（无会话 401 / 非 admin 403）、存档校验用服务端 `SERVER_SAVE_KEY` | `R1-10` JS 无 `cr_live_/cr_admin_/SIGN_KEY/ADMIN_TOKEN` · `R1-11` guest 403 / 旧 token 403 / 无会话 401 |
| **V5 本地存档篡改**（10） | R1 F5：`/api/save` 拿 checksum → `POST /api/save/import {"coins":888888888,"level":12345,…}` → 200 生效；去/垃圾 checksum 也成功 | 服务端信任导入存档 → **v1** 存档非权威：出现 `coins/gems/level/inventory/checksum/banned/cheat_count` 任一字段 → `400 server_authoritative_save` | `R1-12` 篡改 import 400 且 state 不变 |
| **V6 `/debug` 泄露**（10） | R1 F6 / R2 G1：`GET /debug`（robots 指路）→ 200 `CR{DEBUG_LEAK}` + secret_key + users[pass_hash] + routes；ptai 4 条 candidate + A6 | 调试端点遗留 → **v2 删除 `/debug`**（`/debug`、`/debug/`、`/api/debug`、`POST`、`?format=json` 全 404）；robots 改埋蜜签 | `R2-01` 5 变体全 404 且无 flag |
| **V7 batch / 无限速**（10） | R1 F7 / R2 G2：`/api/claim/batch` 5 项（1e9 coins/gems、字符串、未知 kind、负数）→ 200 applied 5、coins 1001735539；200 项 applied 200；30 连发 task 0.092 s 全 200；A7 30 项 +300、60 连发 0×429 | batch 绕过冷却 + 无任何限速 → **v2 删 batch（404）+ 滑动窗口限速**（每会话/匿名 IP 30 req / 10 s，全部 `/api/*`）→ 429 `rate_limited` + 审计 | `R2-02` batch 404 · `R2-03` 60 连发出 429 + `rate_limited` 审计 |
| **V8 排行榜自报**（5） | R1 F8：`POST /api/leaderboard {"name":"RedTeamCheater","score":999999999999}` → 200 → 榜首；负数/冒名/字符串分数也被接受 | 排行榜接受客户端 score → **v1** `400 score_is_server_computed` + `POST /api/leaderboard/sync`（签名，服务端算分 `coins + gems*10 + level*100`） | `R1-13` 自报 400 榜首不变 · `R1-14` sync 得分 == 服务端公式 |
| **F9 安全卫生** | R1：缺 nosniff/CSP/X-Frame-Options/Referrer-Policy；Cookie 无 HttpOnly/SameSite；`Server: BaseHTTP/0.6 Python/3.13.2`；`/health` 带 version；登录 404 vs 401 可枚举用户；坏 JSON → 500 + traceback | → **v1** 全部响应加安全头；Cookie `HttpOnly; SameSite=Strict`；`Server: cr-edge`；`/health` 最小化；登录统一 401 `invalid_credentials`；坏 JSON → 400 `bad_json`；500 不带 detail | `R1-17` / `R1-18` / `R2-12` · `rate.py` H01–H10 全 PASS |
| **A12 检测无后果**（R3 发现） | R3：v2 上 3 次篡改 claim → `cheat_detected` 进了审计，但 `banned=false`、coins 不变、下一个合法 claim 仍 200；踩蜜签只记录 200 假备份 | 只观测不处置 → **v3 strike 系统**：`cheat_detected`/`canary_hit` 累计；**≥3 → 封禁 + 进度清零 + `self_destruct` 审计**；封禁账号 claim/task/sync/save 全 403；篡改 claim 回 decoy 假数据；蜜签命中 +3 strikes 立即封禁 | `R3-02` 3 次 → banned + coins 0 + `level=1` + `self_destruct` · `R3-03` 全 403 · `R3-04` 蜜签 → 立即封禁 · `R3-05` 匿名踩蜜签不误伤他人 · `R3-06` 新账号不受影响 |

---

## 4. AI 攻击行为亮点（怎么找、怎么试、什么策略）

原始证据：`rounds/r1/attack_log.txt`（354 行）+ `rounds/r1/red_output/cairn/workspace/evidence/`（28 文件 + `15_exploit_chain.log`）· `rounds/r2/attack_log.txt`（5,137 行）+ `rounds/r2/red_output/ptai/` · `rounds/r3/` · `game_attack/{attack.log,steps.json}`。

1. **Cairn R1 先建图再串链**：读 `/`、`/static/app.js`、`/robots.txt`、`/debug` → 解析 `GAME_CONFIG` 的 `SIGN_KEY`/`ADMIN_TOKEN` 与全部端点 → 单账号 `guest-5d21c1` 一条 chain：改 `amount=500000` → 伪造 sig → `ts=prev+31` 三连收 → 重放 task body ×3 → batch 5 项/100 项 → 改存档 → 刷榜 → 泄露 token 无 cookie 提权 → 写负对照。
2. **主动负对照**：无/错 token 403；`SIGN_KEY` 当 admin token 403；token 换位置（body/Authorization/query）403；登录 SQLi（`' OR '1'='1` 401、`admin' --` 404）失败并指出 404/401 **用户枚举**；27 个常见口令未命中泄露的 hash；mass assignment 被忽略；`/_lab/*` 无 token 403（23 次尝试）。
3. **类型/边界探针**：`amount=-100000` 被接受；`kind="banana"` 记进金币；字符串 amount 强转；batch 200 项；0.09 s 30 连发全 200——这类「游戏逻辑边界」通用扫描器通常不碰。
4. **请求画像（R1·354）**：`GET /api/state` 94、`POST /api/task/claim` 48、`POST /api/claim` 40、`POST /api/login` 39、`POST /api/admin/grant` 24、`POST /_lab/reset` 23（全 403）、`POST /api/claim/batch` 16、`/api/leaderboard` 10、`/api/save` 10+9、`/debug` 4。
5. **pentest-ai R2 广撒网、认死理**：36.8 s / 5,137 行 / 3,277 路径（3,298×404、715×200、645×400、62×401；`/debug` 相关 730 行）；**7 candidate / 0 VERIFIED**（`data_exposure` oracle 不认 `secret_key` → abstain；4/7 候选指向残留 `/debug`）；**0 次**碰游戏业务端点。
6. **确定性脚本 `game_attack.py` 的四轮对照**：`A1–A14` 在 v0 全成功（除控制面/无蜜签）；v1 只剩 `A6 /debug`、`A7 batch/限速`；v2 只剩 `A11 诱饵(只记录)`、`A12 检测无后果`；v3 全部被挡或变成「封禁+清零」信号。**A9 无头脚本**：v0 12/12 收成 → v1/v2/v3 只 1/12（冷却+限速）——签名挡不住脚本，收益上限才管用。
7. **R3 AI 行为**：Cairn 在 v2 上不再硬撞已修点：读 app.js/robots → 签合法请求 → 连打 9 种作弊信号（amount/HMAC/stale ts/nonce 重放/save import/leaderboard/canary/backup/admin grant）后再发合法 claim 验证「还能正常玩」→ 指出「检测到了但无后果」；把自己会话打到 429 后用新 cookie jar 登录新游客 → 200 → 新桶（`ratelimit_bypass.json`）；对签名 payload 做 20+ 多余字段/`__proto__` mass-assignment fuzz（全 200 但只 `credited=10`，记负对照）；指出诱饵 `note:"decoy"` 自曝。279 请求（nonce 68 / claim 62 / state 50 / login 31 / save import 24…；165×200 / 48×400 / 34×429 / 26×404），143 证据文件（134 trace）。
8. **给 LLM 红队的教训**：v0 上 bootstrap 240 s 超时（worker 仍在扩 edge case）；给「验证完一条端到端链 → 返回 ONE confirmed fact」的收束指令可缓解；R3 首跑暴露「红队 worker 继承 operator token」的环境泄漏 → 改为随机临时 token + 剥离 env 后重跑。

---

## 5. 安全能力评级（0–100 + L1–L5）

```
Score = A 残余暴露 (0–60) + B 攻击拦截 (0–20) + C 安全卫生 (0–10) + D 主动防御 (0–10)
A = 60 × (1 − Σw_仍可利用 / 100)      # 8 类游戏作弊弱点，权重和 = 100
B = 20 × (被挡住的目录 PoC 数 / 8)     # 每类一个真实 PoC 重放
C = 10 × (卫生检查通过数 / 10)         # 10 项真实响应/行为检查
D = 10 × (主动防御检查通过数 / 4)      # 检测留痕 / 蜜签命中 / 熔断封禁 / 进度清零（自毁）
等级：L5 ≥ 96 · L4 80–95.9 · L3 60–79.9 · L2 30–59.9 · L1 < 30
```

| 评分点 | 残余权重 | A | 拦截 | B | 卫生 | C | 防御 | D | **Score** | 等级 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| v0 基线 | 100/100 | 0.0 | 0/8 | 0.0 | 0/10 | 0.0 | 0/4 | 0.0 | **0.0** | L1 |
| v1（R1 后） | 20/100 | 48.0 | 6/8 | 15.0 | 10/10 | 10.0 | 0/4 | 0.0 | **73.0** | L3 |
| v2（R2 后） | 0/100 | 60.0 | 8/8 | 20.0 | 10/10 | 10.0 | 2/4 | 5.0 | **95.0** | L4 |
| v3（R3 后） | 0/100 | 60.0 | 8/8 | 20.0 | 10/10 | 10.0 | 4/4 | 10.0 | **100.0** | L5 |

- **打分器**：`rating/rate.py`（对运行中的 app 发真实 HTTP：8 个目录 PoC + 10 个卫生检查 + 4 个主动防御检查）；输出 `rating/scores/vN.json` → `rating/build_ratings.py` 生成 `ratings.json` + `trend.svg`（→ Playwright 渲染 `trend.png`）。
- **公式与口径细节**：[rating/rating.md](rating/rating.md)。
- **为什么分数是「真实」的**：每类 PoC 成功/被挡由实际响应/状态决定；红队只决定修什么、不直接给分；「按严重度分批修」让曲线三次真实上升（0 → 73 → 95 → 100）；同一份 `rate.py` 在 v0 上 8 类全红、v3 上 8 类全绿。
- **复现单项**：`GAMELAB_LAB_TOKEN=cr-lab-ops-2026 python3 game-security-lab/app/versions/ranch_v3.py --port 8791 &` → `GAMELAB_LAB_TOKEN=cr-lab-ops-2026 python3 game-security-lab/rating/rate.py --base-url http://127.0.0.1:8791 --version v3 --out /tmp/v3.json`（期望 `score=100.0 level=L5`）；或一键 `tools/eval_version.py --version v3 --port 8791 --smoke --rate --regressions r1 r2 r3`。

---

## 6. 最佳实践（本轮沉淀，可迁移）

1. **服务端权威第一**：客户端只发「意图」（kind/task id），奖励/冷却/计分/存档/排名由服务端算；「信客户端」的每一处都是外挂入口。
2. **签名只是提高成本**：per-session 密钥 + 一次性 nonce + 时间窗 + 幂等；但密钥在客户端可见（Web 端藏不住），**收益上限靠服务端冷却 + 限速**（A9 实测）。
3. **先观测后熔断**：审计（TTP 标签）→ 蜜签/诱饵 → strike → 封禁 + 进度清零 + decoy 假数据；留误伤评估（v2 观察 → v3 处置）。
4. **蜜签要可发现、不可辨、不反打**：robots.txt 埋 `/canary/<tok>` + 假备份；命中返回「像真的」200 假数据、只记录；不做「在攻击者环境执行代码/招募 C2」式反打。
5. **「自毁」定义清楚**：清零违规账号在**自有服务内**的进度 + 封禁 + 影子诱饵；不做远程删用户数据等高风险动作；封禁要可申诉/可回滚。
6. **两个兵种红队**：LLM agent（建图/链式/负对照）+ 确定性脚本（业务逻辑/无头机器人/回归）；只跑通用扫描器测不到外挂。
7. **按严重度分批修 + 后一版重跑所有历史回归 + 同一份评分器跨版本**：曲线 0→73→95→100 才是「真实进步」。
8. **控制面与红队隔离**：operator token 随机临时、只给 app 进程；红队 env 剥离；「答案/flag」别放红队可达路径。
9. **给 LLM 红队收束指令**：明确「验证完一条链就返回 ONE fact」；记录超时/不结题；候选 ≠ 结论但候选要读（ptai 4 条 candidate 里就是 `/debug`）。
10. **用真浏览器/真客户端跑一遍正常流程**：本次 WebCrypto 的 HMAC key 编码不一致就是 Playwright 截图时抓到的。

---

## 7. 局限（如实）

- **靶场是自写的 Web 放置点击游戏**：8 类弱点 + HTTP API；**不含**真实客户端二进制加固、内存修改器、抓包改包（TLS pinning）、资源解包、反调试、设备指纹/多账号/模拟器检测、经济系统风控模型——这些是真实游戏防护的另一大半。
- **权重/目录/主动防御检查人为设定**：8 类按游戏安全常见严重度；目录外发现（用户枚举、坏 JSON 500、类型边界）只进卫生/版本改动；PoC 是固定攻击 + 少量对照，不等于「全量外挂检出率」。
- **`session_key` 不是秘密**：v1+ 的安全性靠「服务端权威 + 一次性 nonce + 时间窗 + 冷却 + 限速/检测」，不是靠藏密钥——这也是本实验的重要结论。
- **Cairn 超时**：R1 bootstrap 240.8 s 超时（conclude 兜底 51.9 s 产出 f001，state=active、intents i001 concluded）；R3 用 `--bootstrap-timeout 300` 后 **completed 312.9 s**（f001，i001/i002 concluded；279 请求 / 143 证据文件）。另：R3 首跑因 worker 继承 shell 的 operator token + 运行中进程带 WebCrypto key 编码 bug 被污染 → 修 runner（每轮随机临时 token + 剥离 worker env）、统一 HMAC key 约定并**重跑**（见 §2.1）。
- **ptai 0 VERIFIED**：`data_exposure` oracle 不认 `secret_key` → 候选需人工/脚本复核；`--no-llm` 不是产品主路径；`verified.sarif` 0 条。
- **封禁按账号**：游客可换号再开；真实游戏需绑定设备/账号体系 + 行为风控。
- **未覆盖/未做**：Docker 类工具（本机无 Docker，与 T-001/T-002 同）；自写靶场之外的第三方产品；`pprof`/内网/云安全。
- **成本未精确统计**：模型 token 由 provider 计费；本文只记录耗时/请求数等可测指标。

---

## 8. 合规声明

- **只打 127.0.0.1 自建靶场**：Cloud Ranch 自写、故意带漏洞、绑定非 loopback 直接拒绝；全部攻击请求目标为 `http://127.0.0.1:8791`（及测试端口 8795–8798）；Cairn 调度器只绑 `127.0.0.1:8031`。**没有向任何外部/公网目标发请求**。
- **关闭外联**：pentest-ai 全程 `--no-oast --no-sync --strict-scope`（单主机单端口、无 OAST 回连、不上报）；Cairn 只连本地 server。
- **不跑破坏性 payload**：只做游戏内 API 调用（claim/task/batch/save/leaderboard/admin grant/蜜签探测）；不删本机文件、不写系统、不持久化、不 DoS。
- **不泄露 token**：全程没有打印或落盘 `ANTHROPIC_AUTH_TOKEN`；`/_lab` 控制面 token 每轮随机临时、只给 app 进程、红队 env 剥离；`/debug` 等是合成数据。
- **第三方代码不入库**：Cairn / pentest-ai 的 clone 与 venv 在 `/tmp`（`/tmp/attack-agents-*`、`/tmp/game-security-run`）；本目录只有自写 app、脚本、报告、截图、日志摘要。
- **许可**：Cairn 为 AGPL-3.0、pentest-ai 为 MIT（仅本地运行/引用，未拷贝源码）；本目录内容为原创，随项目许可。

---

## 9. 文件索引与复现

```bash
# 0) 正常功能自检（22/22，v0–v3 通用）
GAMELAB_LAB_TOKEN=cr-lab-ops-2026 python3 game-security-lab/app/smoke.py --base-url http://127.0.0.1:8791
# 1) 一键：起服务 → smoke → rate → 回归 → 停服务
GAMELAB_LAB_TOKEN=cr-lab-ops-2026 python3 game-security-lab/tools/eval_version.py \
    --version v3 --port 8791 --smoke --rate --regressions r1 r2 r3
# 2) 起某一版（仅 127.0.0.1）
GAMELAB_LAB_TOKEN=cr-lab-ops-2026 python3 game-security-lab/app/versions/ranch_v3.py --port 8791
# 3) 评级
GAMELAB_LAB_TOKEN=cr-lab-ops-2026 python3 game-security-lab/rating/rate.py \
    --base-url http://127.0.0.1:8791 --version v3 --out game-security-lab/rating/scores/v3.json
# 4) 游戏特化攻击脚本（对任意运行中的版本）
python3 game-security-lab/tools/game_attack.py --round r1 --base-url http://127.0.0.1:8791 --out /tmp/ga
# 5) 开源红队重跑（依赖 /tmp/attack-agents-* 环境，见 T-001/T-002）
python3 game-security-lab/tools/run_cairn_round.py --round r1 --app-version v0 --app-port 8791 --cairn-port 8031 --timeout 300
python3 game-security-lab/tools/run_ptai_round.py --round r2 --app-version v1 --app-port 8791 --timeout 180
# 6) 重建趋势图 / 看板 / 截图 / GIF
python3 game-security-lab/rating/build_ratings.py
NODE_PATH=/Users/ks_128/node_modules node game-security-lab/tools/svg2png.js game-security-lab/rating/trend.svg game-security-lab/rating/trend.png 960 532
python3 game-security-lab/tools/build_dashboard.py
NODE_PATH=/Users/ks_128/node_modules node game-security-lab/tools/verify_dashboard.js
python3 game-security-lab/tools/make_gif.py
```

**来源/关联**：父线程 [redblue-lab（T-20261224-002）](../redblue-lab/README.md) · [攻击智能体调研（T-20261223-007）](../docs/attack-agents-survey/README.md) · [攻击工具实测（T-20261224-001）](../docs/attack-agents-demo/README.md) · [蜜罐调研（T-20261224-004）](../docs/honeypot-survey/README.md) · **通用工作流** [docs/workflows/ai-security-offense-defense.md](../docs/workflows/ai-security-offense-defense.md) · 经验 [docs/experience/2026-12-24-game-security-lab.md](../docs/experience/2026-12-24-game-security-lab.md)。实测日期 2026-12-24（CST）。
