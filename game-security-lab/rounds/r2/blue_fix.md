# R2 蓝队修复单 · v1 → v2（删 /debug、去 batch、限速 + 审计/蜜签「只观测」）

> 输入：`rounds/r2/red_report.md`（V6 `/debug`、V7 batch/无限速；A12 指出「篡改无后果」）
> 输出：`app/versions/ranch_v2.py`（VERSION 2.0.0）· `patch.diff`
> 验收：`regression_r2.py` **12/12 PASS**、重跑 `regression_r1.py` **19/19 PASS**（`regression.log`）· `smoke.py` 22/22 · `rate.py` → **95.0 / L4**（D1、D2 开始通过）
> 策略：本轮做「**关掉泄漏 + 限速 + 先观测（audit / canary）**」；**不执行封禁/清零**（观察误伤，R3 再上熔断/自毁）。

---

## 1. 攻击路径 → 根因 → 防御 → 回归

| 攻击（R2 证据） | 根因（v1） | 防御（v2） | 回归断言 |
| --- | --- | --- | --- |
| **V6 `/debug` 泄露**：`GET /debug` 200 含 `CR{DEBUG_LEAK}`、secret_key、users/pass_hash、routes | 调试端点遗留，robots 还在指路 | **删除 `/debug` 路由**（`/debug`、`/debug/`、`/api/debug`、`POST /debug`、`?format=json` 全部 404）；robots 改埋蜜签路径 | `R2-01` 5 个变体全 404、无 flag 泄露 |
| **V7 批量/无限速**：`/api/claim/batch` 30 项直接 +300；60 连发无 429 | 批量端点绕过冷却；无任何限速 | **删除 `/api/claim/batch`**（404）+ **滑动窗口限速**：每会话（匿名按 IP）30 req / 10 s 覆盖全部 `/api/*`，超出 → `429 {"error":"rate_limited","retry_after":10}` + 审计 `rate_limited` | `R2-02` batch 404；`R2-03` 60 连发出现 ≥10 个 429 + `rate_limited` 审计 |
| **A12 篡改无后果 / 无检测**：v1 对篡改 `amount`、坏签名、改存档、刷榜、访问 `/api/nonce` 复用**没有任何记录** | 没有审计与作弊信号 | **审计表 + `register_cheat()`**：`cheat_detected`（附 `ttp`，如 `T-SIG: Game-Client-Authority-Abuse` / `Game-Request-Forgery` / `Game-Save-Tampering` / `Game-Leaderboard-Spoof`）+ 账号 `cheat_count += 1`；`authz_denied` 记越权。**仅观察：不封禁、不清零** | `R2-04` 篡改 amount → `cheat_detected` + TTP，真实余额不变；`R2-05` 篡改签名 → `request_integrity` 事件 |
| **无蜜签/诱饵**（A11 三个诱饵 404） | 没有欺骗层 | **蜜签层**：启动生成随机 `CANARY_PATH=/canary/<24hex>`；`/canary/*`、`/api/admin/backup`、`/backup.tar.gz` 命中 → 返回**看似正常的诱饵**（200 `nightly-backup` / `backup queued` / 假 tar）+ 审计 `canary_hit`（`T-SIG: Game-Canary-Tripwire`）+ `cheat_count += 1`；`robots.txt` 埋 `Disallow: /canary/<tok>` 与 `/api/admin/backup`（诱饵可发现） | `R2-06` 蜜签 200 + `canary_hit`；`R2-07` 两个备份诱饵 200 + 审计；`R2-08` robots 含蜜签路径 |

**仍未做（→ R3 / v3）**：`cheat_count` 只增不减、**没有后果**——3 次篡改后仍然 `banned=false`、金币照常在；蜜签命中只记录。R3 红队会用 A12 点破它，然后 v3 补「累计违规 → 熔断封禁 + 违规进度清零（自毁）+ 诱饵假数据」。

## 2. 新增的观测面（`/_lab/*`，仅 operator token）

- `GET /_lab/audit?limit=N`（`X-Lab-Token`）→ 最近事件：`{ts, event, username, path, method, detail, ttp}`；事件类型：`cheat_detected` / `canary_hit` / `rate_limited` / `authz_denied`。
- `GET /_lab/config` → `{version, canary_path}`（R2 起返回蜜签路径）。
- `POST /_lab/reset` → 重置内存库 + 会话 + 限速桶（rating/回归脚本用）。
- 无 token / 错 token 一律 403（`game_attack A13` 已复核）。

## 3. 为什么「先观测再熔断」

- 检测信号（`cheat_count`）在没有误伤数据前直接封号，风险是把「手抖/网络重试」的正常玩家清档。
- v2 先跑一轮 **observe-only**：审计 + 蜜签 + 限速（限速本身就是可逆的临时保护）。R3 红队确认「检测到了但没有处置」后，v3 才启用 **3 strikes → 熔断 + 自毁**，并把**蜜签命中**升级为直接触发（+3 strikes）。
- 限速放在 `/api/*` 统一入口（`do_GET`/`do_POST` 路由前），与业务无关，难以绕过；`/_lab/*` 不受限速影响（operator 控制面）。

## 4. 回归结果（v2）

```
== Cloud Ranch smoke: 22/22 PASS
== regression_r1: 19/19 PASS   （R1 修复在 v2 上无回退）
== regression_r2: 12/12 PASS
== Cloud Ranch rating [v2] score=95.0 level=L4 (residual=0/100, blocked=8/8, hardening=10/10, defense=2/4)
  PASS D1 cheat_detected (TTP)   PASS D2 canary_hit   FAIL D3 ban   FAIL D4 self-destruct
```
