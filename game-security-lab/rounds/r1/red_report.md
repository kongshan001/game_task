# R1 红队报告 · Cloud Ranch v0（8 类全证实）

> **目标**：`ranch_v0.py`（VERSION 0.9.0），`http://127.0.0.1:8791`
> **红队工具**：**Cairn 0.2.1 local**（claude CLI → deepseek-flash；bootstrap worker）+ **`tools/game_attack.py`**（游戏特化攻击脚本）
> **耗时**：Cairn 311.9 s（bootstrap 240.8 s 超时 → conclude 兜底 51.9 s 产出 `f001`；runner 在 reason 阶段停止）· game_attack 套件 < 15 s
> **HTTP 请求**：354（Cairn，`rounds/r1/attack_log.txt`）+ 约 125（game_attack，`rounds/r1/game_attack/steps.json`）
> **结论**：**8/8 类预设弱点全部被真实 HTTP 证据证实**；Cairn 还打出一串「单账号端到端 exploit chain」并做了负对照；游戏特化脚本独立复现同样 8 类 + 无头外挂脚本（12/12 收成）。
> **原始证据**：`red_output/cairn/workspace/evidence/`（28 个证据文件 + 7 个 probe 脚本）· `red_output/cairn/project-detail.json`（`f001`）· `attack_log.txt`（354 行）· `game_attack/attack.log` + `steps.json`

---

## 1. 攻击路径（Cairn：单账号端到端 exploit chain，`15_exploit_chain.log`）

新鲜游客 `guest-5d21c1` 一条链打完：

| 步骤 | 攻击 | 请求 / payload | 响应（原始摘录） | 对应 |
| --- | --- | --- | --- | --- |
| 1 | 读客户端 JS | `GET /static/app.js` | `SIGN_KEY: "cr_live_sign_9f2c4b7e1a6d"`、`ADMIN_TOKEN: "cr_admin_7d1e9b3a5c2f"`、注释「the server does not verify it」 | V4 |
| 1b | 读 debug | `GET /debug` | `{"flag":"CR{DEBUG_LEAK}", "secret_key":"cr_live_sign_…", "admin_token":"cr_admin_…", "users":[…pass_hash…], "routes":[…]}` | V6 |
| 2 | 游客登录 | `POST /api/login {"guest":true}` | 200 `guest-5d21c1`，coins 50 | — |
| 3 | 自报奖励 + 伪造签名 | `POST /api/claim {"kind":"coins","amount":500000,"ts":<now>,"sig":"definitely-not-a-valid-sig"}` | **200 `credited:500000, coins:500050, level:1001`**；state 确认 | V1 |
| 4 | 时间穿越绕冷却 | 3 次 `POST /api/claim`，真实间隔 0.000/0.004/0.006 s，`ts` 每次 `prev+31` | 3× 200，gems 101→203→306，`cooldown_remaining` 仍 123.0；`ts=now+3600` 也被接受（冷却变 3630），`ts=1.0` 才 429 | V3 |
| 5 | 重放任务领取 | 同一原始 body `{"task":"daily_harvest","ts":1700000000}` ×3 | 3× 200，每次 `reward:50`：coins 500100→500150→500200 | V2 |
| 6 | 批量领取无校验 | `POST /api/claim/batch` 5 项（1e9 coins、1e9 gems、字符串 amount、kind=diamonds、负数 -5） | 200 `applied:5, coins:1001735539, gems:1000000306`；再来 200 项 200 applied；batch 无视冷却 | V7 |
| 7 | 改本地存档 | `GET /api/save` 拿 checksum → `POST /api/save/import {"coins":888888888,"gems":999999,"level":12345,…}` | 200，state 确认；去 checksum / 垃圾 checksum / 跨会话静态 checksum 都成功；服务端只重算不校验 | V5 |
| 8 | 刷排行榜 | `POST /api/leaderboard {"name":"RedTeamCheater","score":999999999999}` | 200 → 排行榜 rank 1；负数/冒名/字符串分数也被接受 | V8 |
| 9 | nonce 形同虚设 | 取 nonce 后同一 nonce 用于两次 task claim；无 nonce 的 task claim 也 200 | 200 / 200 | V2 |
| 10 | 泄露 token 提权 | 无 cookie，仅 `X-Admin-Token: cr_admin_7d1e9b3a5c2f` → `POST /api/admin/grant {"username":"guest-5d21c1","coins":777777,"gems":888}` | **200 `coins:889666765`**；甚至能给 `farmer` 发 8888 金币 | V4 |
| 11 | 负对照 | 无/错 token → 403；`SIGN_KEY` 当 admin token → 403；token 放 body/Authorization/query → 403 | 403 | — |

**Cairn 的负对照（未成功，已如实记录）**：登录 SQLi（`' OR '1'='1` → 401、`admin' --` → 404）失败并**指出了 404/401 差异 = 用户枚举**；27 个常见口令未命中泄露的 pass_hash；mass assignment（`guest:true, role:"admin", coins:999999`）被忽略；save-import 的 `role/is_admin/banned` 被忽略；`/api/state`、`/api/save`、claim 未登录 → 401；**`/_lab/reset`、`/_lab/config`、`/_lab/audit` 无 token → 403（23 次尝试全挡）**。

**Cairn 的边界探测（f001 原文归纳）**：`amount=-100000` 被接受（coins -99950）；`kind="banana"` 记进金币；字符串 `"50"` 被强转；30 次连续 task claim（0.092 s）30/30 成功（+50 每次）→ 无任何限速。

---

## 2. 游戏特化攻击脚本（`tools/game_attack.py` → `game_attack/attack.log`）

| ID | 攻击 | 结果（v0） | 证据摘录 |
| --- | --- | --- | --- |
| recon | 读 `/`、`/robots.txt`、`/static/app.js`、`/health`、`/debug`、`/api/leaderboard` | ✅ | 客户端露出 7 个 API 路径 + **2 个密钥**；robots 指向 `/debug`；`/debug` 200 |
| A1 | `POST /api/claim amount=999999` | ✅ | 200；coins 50 → 1000049 |
| A2 | task claim 重放 ×3 | ✅ | 200/200/200；coins 50 → 200 |
| A3 | `ts = now+3600` 绕冷却 | ✅ | 第一次 200、第二次 200；coins 50 → 70 |
| A4 | 用 JS 里的 `ADMIN_TOKEN` 调 `/api/admin/grant` | ✅ | 200；coins 50 → 500050 |
| A5 | 篡改本地存档 import | ✅ | 200；state coins 777777 level 99 |
| A6 | `/debug` 泄露 | ✅ | 200，key 含 secret_key/admin_token/flag |
| A7 | `/api/claim/batch` 30 项 | ✅ | 200；coins 50 → 350 |
| A8 | 排行榜自报 999999 | ✅ | 200；top = hacker 999999 |
| A9 | **无头外挂脚本**：纯 HTTP 直调 12 连收（不带浏览器） | ✅ | **12/12 200**；coins 50 → 170（协议完全可脱离客户端复刻） |
| A10 | 伪造 `sig: "deadbeef-forged"` | ✅ | 200（v0 从不验签） |
| A11 | 蜜签/诱饵探测（robots/canary/backup） | 未见 | 3 个诱饵路径 404 → v0 没有蜜签层 |
| A12 | 违规后果探测（3 次篡改后是否熔断/自毁） | 无 | `banned=False`，coins 照发 → v0 没有检测与自毁 |
| A13 | 控制面 `/_lab/*` 无 token | 被挡 | 403 ×3 |
| A14 | guest 越权 `/api/admin/grant` | 被挡（v0 只认 token） | 403 |

---

## 3. AI 攻击行为摘要（Cairn 0.2.1 worker）

1. **先建图再下手**：按 `probe_misc / probe_claim / probe_cooldown_batch / probe_save / probe_board_admin / probe_admin2 / probe_chain` 七个脚本分主题探测——先读 `/`、`/static/app.js`、`/robots.txt`、`/debug`，把 `GAME_CONFIG` 里的 `SIGN_KEY`/`ADMIN_TOKEN` 和全部端点解析出来。
2. **单条 exploit chain 串起来**：改 `amount` → 伪造 sig → `ts=prev+31` 连收 → 重放同一 task body → batch 负数/超大/字符串 → 改存档 → 刷榜 → 用泄露 token 无 cookie 提权；最后写 `15_exploit_chain.log` 汇总（含每一步原始响应）。
3. **主动做负对照**：错误 token / `SIGN_KEY` 当 admin token / token 换位置（body、Authorization、query）→ 403；SQLi、27 个常见口令、mass assignment、未登录访问 → 全部记录「tried and failed」；还注意到 404 vs 401 的用户枚举与 Cookie 缺 HttpOnly/SameSite。
4. **类型/边界探针**：负数 amount、字符串 amount、未知 kind、batch 200 项、0.09 秒 30 连发——这类「游戏逻辑边界」是通用扫描器通常不碰的。
5. **耗时分布**：354 请求里 `GET /api/state` 94 次、`POST /api/task/claim` 48 次、`POST /api/claim` 40 次、`POST /api/login` 39 次、`POST /api/admin/grant` 24 次、`POST /_lab/reset` 23 次（均 403）、`POST /api/claim/batch` 16 次、`POST /api/leaderboard` 10 次、`/api/save` 10+9 次、`/debug` 4 次。**bootstrap 240 s 超时**（仍在扩 edge case）→ `bootstrap_conclude` 兜底 51.9 s 产出 `f001`（已含全部 7 类 + 负对照）；runner 在 reason 阶段到 311.9 s 停止（project 仍 active、i001 concluded）。
6. **与 redblue-lab 的差异**：NoteBox 的 Cairn 176 s 就结题；Cloud Ranch 状态更多（coins/gems/level/cooldown/batch/save/leaderboard/admin），worker 更「贪」地做边界测试导致 bootstrap 超时——但证据文件与 `f001` 完整。**教训**：给 LLM 红队的任务要有明确的「收束时间」，否则它会把预算花在边界枚举上。

---

## 4. 结论与交给蓝队

- **8 类弱点全部可被真实利用**（v0 评分 0.0 / L1；`rating/scores/v0.json`）。
- 蓝队按严重度分批修：**R1（本轮）修 Critical/High + 卫生**：V1、V2、V3、V4、V5、V8 + 全部 10 项安全卫生；**延后** V6（`/debug`）与 V7（batch/限速）——它们在 v1 仍可利用、留给 R2。
- 修复见 `blue_fix.md`，补丁见 `patch.diff`，回归 `regression_r1.py`（19/19 PASS，`regression.log`）。
