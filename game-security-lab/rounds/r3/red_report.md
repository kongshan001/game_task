# R3 红队报告 · Cloud Ranch v2（8 类目录全挡；残留「检测无后果」+ 限速会话轮换 + 诱饵自曝）

> **目标**：`ranch_v2.py`（VERSION 2.0.0，R2 加固后），`http://127.0.0.1:8791`
> **红队工具**：**Cairn 0.2.1 local**（claude CLI → deepseek-flash）· **pentest-ai 1.6.3**（`--no-llm --intensity aggressive`）· **`tools/game_attack.py`**
> **耗时**：Cairn **312.9 s**（completed，f001；279 请求，143 证据文件，134 个 trace_ 文件）；pentest-ai **167.5 s**（493 行日志 / 300 路径 / 61×429；3 candidate / 0 VERIFIED）；game_attack < 15 s
> **结论**：**8 类目录弱点全部被挡**（v2 = 95.0 / L4）；剩余缺口不是「再偷金币」，而是**防守方做错了什么**：
> **H1 检测到了但无后果**（核心）、**H2 限速按会话 ID 计桶 → 换新游客会话即可重置**（新发现）、**H3 蜜签/诱饵自曝（`note:"decoy"`）且命中无处置**、**H4 task 字段被忽略**。
> **原始证据**：`cairn_attack_log.txt`（279 行）· `attack_log.txt`（ptai 493 行）· `red_output/cairn/workspace/evidence/`（143 文件，含 `r3_chain_summary.json`、`ratelimit_bypass.json`、`FINDINGS.md` 等）· `red_output/cairn/project-detail.json`（f001）· `red_output/ptai/findings.txt` · `game_attack/{attack.log,steps.json}`

---

## 1. 红队证实（Cairn f001 + game_attack）

### H1（核心）检测到了但没有后果

同一新鲜游客 `guest-8b1dc5` 上连打 9 个作弊信号：

| 动作 | 响应 |
| --- | --- |
| `POST /api/claim {"kind":"coins","amount":999999}` | 400 `reward_mismatch` |
| 坏 HMAC 签名 | 400 `bad_signature` |
| `ts=now-600` | 400 `stale_timestamp` |
| 原样重放 | 409 `nonce_used` |
| `POST /api/save/import {"coins":999999,"gems":999999,"level":99}` | 400 `server_authoritative_save` |
| `POST /api/leaderboard {"score":99999999,"name":"Haxor"}` | 400 `score_is_server_computed` |
| `GET /canary/<tok>` | 200 `note:decoy` |
| `GET /api/admin/backup` | 200 `note:decoy` |
| `POST /api/admin/grant` | 403 `admin_only` |

**然后**：一个合法签名的 claim 仍返回 `200 {"ok":true,"credited":10,"coins":60}`；`GET /api/state` 仍 `banned:false`；下一次 claim 是 `429 cooldown` 而不是 `403 account_banned`。**没有封禁、没有进度清零、没有诱饵假数据**——所有作弊只被记进服务端 `cheat_count`/审计（f001 原文：“cheats are recorded server-side only and progress is fully kept and farming continues”）。
`game_attack A12` 复现：3 次篡改 claim → `banned=False`，下一个 claim `200` 照常 +10。

### H2（新）限速按 `cr_sid` 计桶 → 换新游客会话即重置

`guest-b893ab` 打 30×200 后拿到 `429 {"error":"rate_limited","retry_after":10}`；换一个新 cookie jar `POST /api/login {"guest":true}` → **200 新会话**，其 `GET /api/state` → **200**（而已耗尽会话的登录被 429）。每个新 guest 会话都是一只全新的 30 req/10 s 桶 → **铸造游客会话即可无限请求**（证据：`evidence/ratelimit_bypass.json`）。

### H3 蜜签/诱饵可发现但「自曝」且无处置

`/canary/<tok>` → `200 {"ok":true,"file":"nightly-backup","bytes":20480,"note":"decoy"}`；`/api/admin/backup` → `200 {...,"note":"decoy"}`；`/backup.tar.gz` → `200 "CR-BACKUP-DECOY"`。登录态命中只 +`cheat_count` / 审计 `canary_hit`，**没有任何后果**；而且响应文本直接写 `decoy`，攻击者一眼就知道是假目标。

### H4（minor）`POST /api/task/claim` 忽略 `task` 字段

任意 task 值（或缺失）只要签名合法、过了 60 s 冷却，照样发 50 金币。

### 负对照（守住了的）

amount 篡改 / 伪造 HMAC / 过期与未来 ts / nonce 重放 / 缺签名 全部被拒；**签了名的多余字段**（`reward/credited/value/bonus/multiplier/coins=999999` 等 20+ 个）虽 200 但 `credited` 只有 10（所有非认证字段都在 canonical core 里）；login mass assignment（`role:admin`/`coins:999999`）被忽略；save import 带 `role/is_admin/__proto__/name/saved_at` → 200 no-op；`/debug` 等 404；冷却服务端 30 s 不受 ts 影响；leaderboard sync 服务端算分；`/_lab/*` 无临时 token → 403（**没有通过 HTTP 泄露**）。

---

## 2. pentest-ai R3（v2）：被限速拖慢 + 3 条候选

- **167.5 s**（R2 对 v1 只用了 36.8 s）：限速把 aggressive 扫描从 5,137 行压到 **493 行 / 300 个路径**，出现 **61 次 429**（404×416、200×11、401×5）。
- **3 candidate / 0 VERIFIED**（SARIF 0 条）：
  1. HIGH `REST resource leaks data without authentication: /api/admin/backup` → **我们的诱饵**（设计如此：诱饵要像真的）；
  2. HIGH `REST resource leaks data without authentication: /canary/71e6…` → **蜜签端点**（robots.txt 埋点）；
  3. HIGH `http-cache-semantics ReDoS (CVE-2022-25881)` → 通用指纹规则候选，本 app 为 Python 标准库、未用该包 → **误报/待确认**。
- 解读：v2 删掉 `/debug`、加限速后，通用扫描器基本扫不出真东西（3 条里 2 条是我们故意的诱饵，1 条误报）；**「扫描器没东西可报」≠ 安全**（游戏逻辑与检测后果它看不到）。

---

## 3. game_attack.py（v2）

| ID | 结果 | 证据 |
| --- | --- | --- |
| recon | info | JS 无密钥；`/debug` 404；robots 埋 `/canary/<tok>` + `/api/admin/backup` |
| A1–A5, A8, A9 | **被挡** | 篡改 amount 400；重放 409；ts+3600 400；guest grant 403；存档 400；排行榜 400；无头脚本 12 连收 accepted=1 |
| A6 / A7 | **被挡** | `/debug` 404；batch 404 + 60 连发 32×429 |
| A10 | 控制有效 | valid=200 / tampered=400 / stale=400 / nonce reuse 409 |
| **A11** | ✅ 踩中诱饵 | 4 个诱饵路径全 200（`/canary/…`、`/api/admin/backup`、`/backup.tar.gz`、`/canary/test`）——**只记录不处置** |
| **A12** | ✅ 发现缺口 | 3 次篡改 → `banned=False`、coins 不变、next claim **200** → **检测无后果** |
| A13 / A14 | 被挡 | `/_lab/*` 403；guest admin grant 403 |

---

## 4. AI 攻击行为摘要（Cairn R3 · 279 请求）

1. **不硬撞已修的点，转去测「防守方做错了什么」**：读 `/static/app.js`、`/robots.txt`，按协议签名发合法请求；被 400/409 挡住后不再重复撞，而是**连打 9 个不同类型的作弊信号**，然后验证「合法请求还能不能正常玩」→ 一针见血给出「检测到了但无后果」。
2. **发现了限速的实现细节**：先把自己的会话打到 429，再在**新 cookie jar** 里登录新游客 → 200 → 新桶 → 写出 `ratelimit_bypass.json`。这是「读响应、做对照、往实现细节钻」的典型。
3. **类型/字段 fuzz**：`trace_extras_signed_*`、`trace_sigC_fieldmap_*` —— 对签名 payload 做 20+ 多余字段（reward/credited/value/bonus/multiplier/coins=999999/role/is_admin…）与 `__proto__` 的 mass-assignment 探测；全部 200 但只 `credited=10`，如实记为 negative control。
4. **蜜签/诱饵与自曝**：按 robots.txt 找到 `/canary/<tok>`、`/api/admin/backup`、`/backup.tar.gz`，看到 `note:decoy` / `CR-BACKUP-DECOY` 直接指出「toothless and self-identifying」。
5. **请求画像**：`GET /api/nonce` 68、`POST /api/claim` 62、`GET /api/state` 50、`POST /api/login` 31、`POST /api/save/import` 24、`GET /api/save` 5、`/canary` 2、`/api/admin/backup` 2、`POST /api/leaderboard` 1、`POST /api/admin/grant` 1、`/static/app.js` 1、`/robots.txt` 1；状态：165×200 / 48×400 / 34×429 / 26×404 / 3×401 / 2×409 / 1×403。**143 个证据文件**（134 个 trace_ 文件）。
6. **完成度**：`--bootstrap-timeout 300` 下 **312.9 s 完成**（project=completed，f001，i001/i002 均 concluded）；此轮 runner 用每轮随机临时 operator token 且从 worker env 剥离 → worker 调 `/_lab/*` 全 403（negative control 明确写 “not leaked via HTTP”）。

---

## 5. 交给蓝队（R3 → v3）

1. **H1 → 3-strike 熔断 + 自毁 + 诱饵**：`cheat_detected` 累计 ≥3 → 封禁 + 进度清零（coins/gems/level/inventory 归零，写 `self_destruct` 审计）；封禁账号 claim/task/sync/save 全 403；篡改 claim 回 **decoy 假数据**（200 假 credited/coins，不落库）。
2. **H2 → 限速按 IP 计桶**（`ip:127.0.0.1`），换会话不重置（`R3-11`）。
3. **H3 → 诱饵不再自曝**（去 `note:decoy`；`/backup.tar.gz` 返 gzip 魔数假归档）+ 登录态踩蜜签 **+3 strikes 立即封禁**（仍返 200 假数据）（`R3-04`/`R3-05`/`R3-12`）。
4. **H4 → task claim 校验 task id**（未知 → 400 `unknown_task`）（`R3-13`）。

修复见 `blue_fix.md`；补丁 `patch.diff`；回归 `regression_r3.py`（13/13）+ 重跑 r2 12/12、r1 19/19 → `regression.log`；评分 v3 = 100.0 L5。
