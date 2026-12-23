# R2 红队报告 · Cloud Ranch v1（残留 /debug + batch/限速；游戏逻辑被挡）

> **目标**：`ranch_v1.py`（VERSION 1.0.0，R1 加固后），`http://127.0.0.1:8791`
> **红队工具**：**0xSteph/pentest-ai 1.6.3**（`--no-llm --intensity aggressive --strict-scope --no-oast --no-sync`）+ **`tools/game_attack.py`**
> **耗时**：pentest-ai **36.8 s**（5,137 访问日志行 / 3,277 个 method+path）· game_attack < 15 s
> **结论**：R1 的 6 类修复**全部生效**（游戏逻辑攻击被挡）；残留 **V6 `/debug` 仍 200 泄露**（ptai 4 条候选 + game_attack A6 双证实）与 **V7 `/api/claim/batch` + 无限速**（game_attack A7）。**pentest-ai 0 VERIFIED / 7 candidate**。
> **原始证据**：`attack_log.txt`（5,137 行）· `red_output/ptai/{start.log,findings.txt,verified.sarif,export.log}` · `game_attack/{attack.log,steps.json,summary.json}`

---

## 1. 开源扫描器：pentest-ai `--no-llm --intensity aggressive`

| 项 | 值 |
| --- | --- |
| engagement | `84bb914b` · 36.8 s · rc=0 |
| findings | **7 candidate / 0 VERIFIED**（HIGH 2、MEDIUM 2、LOW 1、INFO 2） |
| SARIF | `verified.sarif` → **0 条**（只导 verified） |
| 请求画像 | 5,137 访问日志行；3,298×404 / 715×200 / 645×400 / 62×401；3,277 个不同 `METHOD path`；`/debug` 相关 **730 行**（含 98 次 `POST /debug`）；`POST /api/login` 111；通用口令路径 `/rest/user/login` 88、`/api/auth/login` 72、`/login` 63、`/users/sign_in` 50… |
| 游戏语义 | **0 次**碰到 `/api/claim`、`/api/claim/batch`、`/api/save/import`、`/api/leaderboard`、`/api/admin/grant` —— 通用扫描器不懂「外挂」 |

**7 条 candidate（原文摘要）**

| ID | 严重度 | 标题 | 指向 |
| --- | --- | --- | --- |
| `ba44fc7e` | HIGH | REST resource leaks data without authentication | `/debug` |
| `da7bc467` | HIGH | Sensitive endpoint reachable without auth | `/debug` |
| `7a09041b` | MEDIUM | Debug interface reachable at `/debug` | `/debug` |
| `a0d048c6` | MEDIUM | Path discovered `/debug` | `/debug` |
| `dbc5ad5c` | LOW | Missing security headers (1) | 少 1 个安全头（如 Permissions-Policy） |
| `8627a956` | INFO | robots.txt directives exposed | `/robots.txt` |
| `c569b19c` | INFO | Information disclosure header: Server | `cr-edge`（其实是脱敏后的） |

**为什么 0 VERIFIED？** 与 redblue-lab R3 同款：ptai 的 `data_exposure` oracle 只认 `password/token/ssn/creditCard` 等字段名；我们 `/debug` 里泄露的是 `secret_key`、`users[].pass_hash`、`flag`，oracle **abstain → candidate**（不是否证）。**候选要读**：4 条候选的证据里就躺着残留的 `/debug`——由 `game_attack A6` 复核确认。

**负面对照（被挡的）**：R1 加的安全头让「缺头」只剩 1 条 LOW；`/health` 不再被报；登录统一 401 后没有「不存在用户」差异候选。

---

## 2. 游戏特化脚本（`tools/game_attack.py` → `game_attack/attack.log`）

| ID | 攻击 | v1 结果 | 证据摘录 |
| --- | --- | --- | --- |
| recon | JS 逆向 + 端点测绘 | 部分 | endpoints=9，**secrets_in_js=0**；但 `/debug` 仍 200、robots 仍指 `/debug` |
| A1 | 篡改 amount（已签名） | **被挡** | 200 credited=10；coins 50→60（服务端权威） |
| A2 | 签名 task 重放 | **被挡** | 200 → 409 nonce_used → 409；coins 50→100 |
| A3 | `ts=now+3600` | **被挡** | 400 stale_timestamp；coins 50→60 |
| A4 | JS 密钥 → admin grant | **被挡** | 无 secret；guest 403；旧静态 token 401 |
| A5 | 篡改存档 import | **被挡** | 400 server_authoritative_save |
| **A6** | `/debug` | **✅ 仍可利用** | 200，keys=[app, flag, routes, secret_key, server_time, users, version] |
| **A7** | batch 30 项 / 60 连发 | **✅ 仍可利用** | batch 200；coins 50→350；60 连发 429 count=0 |
| A8 | 排行榜自报 | **被挡** | 400；top 仍 MeadowKing 2400 |
| A9 | 无头外挂 12 连收 | **被挡** | accepted=1（400 ×11）；coins 50→60（冷却+签名把收益压回正常速率） |
| A10 | 签名/时间窗/nonce 探测 | 控制生效 | valid=200；tampered-body=400；stale-ts=400；nonce-reuse 1st=200→2nd=409 |
| A11 | 蜜签/诱饵 | 无（未部署） | 3 个诱饵 404 |
| A12 | 违规后果探测 | 无检测 | 3 次篡改后 `banned=False`、coins 照常 |
| A13 | 控制面 `/_lab/*` | 被挡 | 403 ×3 |
| A14 | guest 越权 admin | 被挡 | 403 admin_only |

---

## 3. AI 攻击行为摘要

1. **pentest-ai 是「广撒网」**：36.8 s 发出 5,137 行访问日志、3,277 个 method+path，把常见登录路径、上传、XML、`/api/Reviews` 等都试了一遍；**只对暴露出来的 `/debug` 有感觉**（4/7 候选）。它一次都没碰游戏业务端点 → 游戏外挂类问题必须靠**游戏特化脚本/懂业务的 agent**。
2. **oracle 认死理**：`/debug` 有 4 条 candidate 却 0 VERIFIED——机制正确（没证明就不给 verified），但**候选必须人工/脚本复核**（A6 一锤定音）。
3. **game_attack 的对照**：A10 证明签名/时间窗/nonce 链按设计工作；A9 证明「有签名也挡不住脚本，只能把速率压回服务端冷却」；A1–A5/A8 证明服务端权威生效；**A6/A7/A12 指出了下一轮要修的三件事**：残留 `/debug`、batch/限速、以及**没有任何检测/后果**（A12 篡改 3 次仍然正常玩）。

---

## 4. 交给蓝队（R2 → v2）

- 修 **V6**：删除 `/debug` 路由（所有变体 404）。
- 修 **V7**：删除 `/api/claim/batch`；加**滑动窗口限速**（每会话/匿名每 IP 30 req / 10 s → 429 + 审计）。
- 新增**检测与蜜签（仅观察）**：审计 `cheat_detected`（含 TTP）/ `canary_hit` / `rate_limited`；`/canary/<token>` + `/api/admin/backup` + `/backup.tar.gz` 诱饵（robots.txt 埋点）；**暂不封禁/不清零**（留给 R3 做「自毁/熔断」）。
- 修复见 `blue_fix.md`，补丁 `patch.diff`，回归 `regression_r2.py`（12/12）+ 重跑 `regression_r1.py`（19/19）→ `regression.log`。
