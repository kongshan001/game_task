# R3 蓝队修复单 · v2 → v3（3-strike 熔断封禁 + 进度清零自毁 + 诱饵假数据 + 限速按 IP + 诱饵不自曝）

> 输入：`rounds/r3/red_report.md`（H1 检测无后果 · H2 限速会话轮换 · H3 诱饵自曝/无处置 · H4 task 字段被忽略）
> 输出：`app/versions/ranch_v3.py`（VERSION 3.0.0，= `app/ranch.py`）· `patch.diff`
> 验收：`regression_r3.py` **13/13 PASS** + 重跑 r2 **12/12** + r1 **19/19**（`regression.log`）· `smoke.py` 22/22 · `rate.py` → **100.0 / L5**（D3、D4 通过）

---

## 1. 攻击路径 → 根因 → 防御 → 回归

| 攻击（R3 证据） | 根因（v2） | 防御（v3） | 回归断言 |
| --- | --- | --- | --- |
| **H1 检测到了但无后果**：9 个作弊信号后合法 claim 仍 200、`banned=false`、下一次 429 而非 403；A12 3 次篡改后照常玩 | 只有观测（`cheat_count += 1` + 审计），没有 strike 判定与处置 | **strike 系统**：`_strike_and_maybe_ban()`——`cheat_detected`/`canary_hit` 累计；**≥3 strikes → `banned=1` + 进度清零**（coins=0, gems=0, level=1, inventory=["灰烬"], 冷却归零）+ 审计 **`self_destruct`**（`T-SIG: Game-Self-Destruct`）；封禁账号 `claim/task/sync/save` 全 **403 `account_banned`**；`/api/state` 显示 `banned:true` 与清零后的进度 | `R3-01` 篡改 claim 返回 `decoy:true` 且真实余额不变 · `R3-02` 第 3 次 → banned + coins 0 + level 1 + inventory ["灰烬"] + `self_destruct` 审计 · `R3-03` 封禁后 4 个写接口全 403 · `R3-06` 新账号不受影响 |
| **H1b 篡改请求的响应**：v2 返回 400 `reward_mismatch`（告诉作弊者「你被发现了」） | 直接返回错误 | **诱饵假数据（shadow-ban + decoy）**：篡改 amount 的 claim → `200 {"ok":true,"credited":<请求值>,"coins":<假值>,"decoy":true}` 但**不落库**；作弊者以为成功，实际一直在打空气；第 3 次后才封禁（且仍回 200 decoy，下次才 403） | `R3-01`（`decoy is True` 且真实 `coins` 不变）；`rate.py` V1 判 blocked（真实 delta 0） |
| **H2 限速会话轮换**：30 次后 429；换新 cookie jar 游客登录 → 新会话 → 新桶 → 200 | 限速桶按 `sid` 计（匿名按 IP） | **限速桶按 client IP 计**（`ip:<addr>`）：所有 `/api/*` 共用该 IP 的 30 req/10 s 桶；换游客会话/重新登录不重置（登录本身也吃同一个桶） | `R3-11` 旧会话 60 连发出 429 后，同 IP 新 guest 登录或新会话 state → 429 |
| **H3 蜜签/诱饵自曝 + 无处置**：`note:"decoy"`、`CR-BACKUP-DECOY`；登录态踩中只记账 | 诱饵响应写了 decoy 字样；`canary_hit` 只 +1 且无后果 | **不再自曝**：去 `note` 字段 → `/canary/<tok>` 返 `{ok,file,bytes}`、`/api/admin/backup` 返 `{ok,backup,job}`、`/backup.tar.gz` 返 **gzip 魔数开头**的假归档（`application/gzip`）；**登录态踩蜜签 → +3 strikes → 立即封禁 + 清零**（仍返 200 假数据，不暴露已被抓） | `R3-04` 登录态踩蜜签 → 200 诱饵 + `banned=true` + `coins=0` + `canary_hit` + `self_destruct` · `R3-05` 匿名踩蜜签只审计、不误伤他人 · `R3-12` 三个诱饵响应均不含 `decoy`，tar 以 `\x1f` 开头 |
| **H4 task 字段被忽略**：任意 task / 缺失都发 50 | 未校验 `task` | `task` 必须 `== "daily_harvest"`，否则 `400 unknown_task` | `R3-13` 未知 task 400 / 正确 task 200 |

**未改动（保持 R1/R2 防线）**：服务端权威、HMAC+一次性 nonce+ts±60 s、服务端冷却、存档/排行榜/管理员、安全卫生、`/debug` 与 batch 已删、审计/限速。R3-07/R3-08/R3-09/R3-10 + 重跑 r1/r2 回归确认无回退。

## 2. 设计取舍（「自毁/熔断」怎么设计才合理）

- **3-strike 而不是 1 次就封**：给正常玩家容错（例如客户端 bug 导致的 stale ts）；同一个「真实作弊类」3 次才触发。蜜签命中是强信号 → 直接 +3（等价立即封禁）。
- **先诱饵、后封禁**：第 1–2 次违规回 200 假数据（`decoy:true`，不落库），让作弊者拿不到任何真实收益、也不知道已被识别；第 3 次清零并封禁。封禁后写接口 fail-closed 403。
- **清的是「违规账号在自有服务内的进度」**：coins/gems/level/inventory → 0/0/1/["灰烬"]，并写 `self_destruct` 审计（可追溯）；**不做**「反打/远程删数据」。
- **按 IP 限速的取舍**：能挡住「换游客会话重置桶」，但同一 NAT/设备多账号会共享桶（真实线上应结合账号 + 设备指纹 + 分层阈值）；本靶场只有 loopback 一个 IP，足够验证绕过是否被堵。
- **未知残留风险（接受）**：游客可换 IP/换设备再开号（无设备指纹）；合法客户端仍可被自动化但被压到每 30 s 10 金币；这些写进 README 局限。

## 3. 回归结果（v3）

```
== Cloud Ranch smoke: 22/22 PASS
== regression_r1: 19/19 PASS   （R1 防线无回退）
== regression_r2: 12/12 PASS   （R2 防线无回退）
== regression_r3: 13/13 PASS
== Cloud Ranch rating [v3] score=100.0 level=L5 (residual=0/100, blocked=8/8, hardening=10/10, defense=4/4)
  PASS D1 cheat_detected(TTP)  PASS D2 canary_hit  PASS D3 ban  PASS D4 self_destruct
```
