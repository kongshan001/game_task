# R1 蓝队修复单 · v0 → v1（服务端权威 + 签名/nonce + 卫生）

> 输入：`rounds/r1/red_report.md`（8 类全证实 + 卫生问题）
> 输出：`app/versions/ranch_v1.py`（VERSION 1.0.0）· `patch.diff`（`diff -u ranch_v0.py ranch_v1.py`）
> 验收：`regression_r1.py` **19/19 PASS**（`regression.log`）· `app/smoke.py` 22/22 PASS · `rate.py` → **73.0 / L3**
> 策略：本轮只修 **Critical/High + 全部卫生**（V1、V2、V3、V4、V5、V8），**有意延后 V6 `/debug` 与 V7 批量/限速** 到 R2（符合真实排期，也留下一条真实上升曲线）。

---

## 1. 攻击路径 → 根因 → 防御 → 回归

| 攻击（R1 证据） | 根因（v0） | 防御（v1） | 回归断言 |
| --- | --- | --- | --- |
| **V1 客户端自报奖励**：`/api/claim amount=500000` → 直接入账 | 奖励金额取自请求体 `amount` | **服务端权威**：`kind` 白名单，奖励常量 `HARVEST_COINS=10 / HARVEST_GEMS=1` 由服务端决定；`amount` 不再参与结算 | `R1-01` 未签名 claim 400；`R1-02` 带 `amount=999999` 的已签名请求最终只按 10 结算/诱饵，绝不入 999999 |
| **V2 重放/无签名**：同一 task body ×3 三次 200；nonce 可选且可复用 | 无签名、无 nonce、无任务冷却 | **单次 nonce + HMAC-SHA256**：登录签发 per-session `session_key`；`GET /api/nonce`（需登录）发一次性 nonce（TTL 120 s）；`POST` 必带 `nonce, ts, sig`，`sig = HMAC(session_key, "POST\|path\|nonce\|ts\|json(core)")`；nonce 核销后 `409 nonce_used`；**task 服务端冷却 60 s** | `R1-05` 未签名 400；`R1-06` 同 body 重放 409、只 +50；`R1-07` 换 nonce 再领 429；`R1-08/09` 篡改 body / 伪造 sig → 400 |
| **V3 客户端时间**：`ts=prev+31` 连收 / `ts=now+3600` 被接受 | 冷却差值用客户端 `ts`，并把 `last_harvest` 存成客户端 `ts` | 冷却只用 **服务器时钟**（`time.time()`）；签名请求 `ts` 必在 **±60 s** 窗口（`stale_timestamp`）；`last_harvest = 服务端 now` | `R1-03` ts+3600 → 400；`R1-04` 连续两次合法收获第 2 次 429 |
| **V4 客户端明文密钥**：`app.js` 里的 `SIGN_KEY`/`ADMIN_TOKEN` → 无 cookie 提权 | 静态密钥写进客户端；`/api/admin/grant` 只认 `X-Admin-Token` | 客户端 JS **移除全部静态密钥**；不存 `session_key` 进静态资源（登录时下发、仅本会话）；`/api/admin/grant` 只认 **admin 会话角色**（无会话 401 / 非 admin 403），忽略 `X-Admin-Token`；存档 checksum 用服务端 `SERVER_SAVE_KEY` | `R1-10` JS 无 `cr_live_`/`cr_admin_`/`SIGN_KEY`/`ADMIN_TOKEN`；`R1-11` guest 403 / 旧 token 403 / 无会话 401 |
| **V5 本地存档可改**：`/api/save/import` 直接替换 coins/level | 服务端信任导入存档 | 存档**非权威**：`import` 出现 `coins/gems/level/inventory/checksum/banned/cheat_count` 任一字段 → `400 server_authoritative_save`；只接受非权威字段 | `R1-12` 篡改 import 400 且 state 不变 |
| **V8 排行榜自报**：`score=999999999999` → 榜首 | 排行榜接受客户端 `score` | `POST /api/leaderboard` → `400 score_is_server_computed`；新增 `POST /api/leaderboard/sync`（签名）由服务端算分 `coins + gems*10 + level*100` | `R1-13` 自报 400、榜首不变；`R1-14` sync 得分 == 服务端公式 |
| **卫生 F9**：缺安全头 / Cookie 无 HttpOnly / Server 泄露 Python / `/health` 带 version / 登录错误可枚举 / 坏 JSON 500+traceback | 默认 `BaseHTTPRequestHandler`、无统一错误处理 | 全部响应加 `nosniff` / `CSP` / `X-Frame-Options: DENY` / `Referrer-Policy`；Cookie `HttpOnly; SameSite=Strict`；`Server: cr-edge`；`/health` 只留 `status/service`；登录统一 `401 invalid_credentials`；坏 JSON → `400 bad_json`；500 不带 detail | `R1-17`、`R1-18`；`rate.py` H01–H10 全 PASS |

**未修（有意延后 → R2）**
- **V6 `/debug`**：v1 仍返回 `flag/secret_key/users/routes`（`f001` 与 ptai 都还会看到它）。
- **V7 `/api/claim/batch` + 无限速**：batch 仍按客户端 amount/ts 结算；任何接口都没有限速。

## 2. 协议约定（v1+ 客户端与签名）

```
POST /api/login {"guest":true}  -> 200 {ok, user, role, ..., session_key}   Set-Cookie: cr_sid=…; HttpOnly; SameSite=Strict
GET  /api/nonce                 -> 200 {nonce, ttl:120}                    (需登录；一次性)
POST /api/claim                 body {kind, nonce, ts, sig}                (服务端奖励：coins=10 / gems=1；冷却 30s 服务端)
POST /api/task/claim            body {task, nonce, ts, sig}                (奖励 50；冷却 60s 服务端)
POST /api/leaderboard/sync      body {nonce, ts, sig}                      (服务端算分)
canonical = "POST|" + path + "|" + nonce + "|" + int(ts) + "|" + JSON.stringify(sorted_core, compact)
sig       = hex(HMAC_SHA256(session_key, canonical))
```
浏览器端用 WebCrypto `crypto.subtle`（`http://127.0.0.1` 属安全上下文）实现同一套签名；`rate.py` / `smoke.py` / `regression_*.py` 用 Python `hmac` 复现。

## 3. 为什么这样分（安全设计取舍）

- **服务端权威 > 客户端校验**：v1 的根因修复不是「校验客户端签名」而是「**不把金额/时间/分数交给客户端**」；签名/nonce 只是提高重放与篡改成本。
- **`session_key` 不是秘密**：它随登录下发给前端（Web 端无法藏密钥），所以防线放在「服务端权威 + 一次性 nonce + 时间窗 + 冷却 + 限速/检测」。这一点在 R3 会被机器人再次验证（签名挡不住自动化脚本，只能限速 + 检测）。
- **存档只读**：网页/联网游戏里本地存档不可信；服务端状态才是唯一真相，导出仅作展示/备份。
- **暂留 `/debug` 与 batch**：按严重度分批修复，方便下一轮红队验证「真实修补 → 真实再打」。

## 4. 回归结果（v1）

```
== Cloud Ranch smoke: 22/22 PASS
== regression_r1: 19/19 PASS
== Cloud Ranch rating [v1] score=73.0 level=L3 (residual=20/100, blocked=6/8, hardening=10/10, defense=0/4)
  EXPLOITABLE V6 debug_leak (10)   EXPLOITABLE V7 no_rate_limit_batch (10)
```
