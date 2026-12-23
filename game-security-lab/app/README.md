# Cloud Ranch 云端牧场（game-security-lab 靶场 app）

> 自研 **游戏形态** 本地靶场：放置点击类 Web 游戏「云端牧场 Cloud Ranch」。Python 3.13 标准库 `http.server` + 单页 HTML/JS 客户端（WebCrypto 签名）；**只绑 `127.0.0.1`**（`--host` 非 loopback 直接拒绝）。
> 当前 `app/ranch.py` = **v3（最终版）**；四份快照在 `app/versions/ranch_v0..v3.py`，每轮 diff 见 `rounds/rN/patch.diff`。

## 玩法与正常功能

游客登录 / 账号登录（`farmer / farmpw123`、`admin / Admin-CR-7f3a-Long`）· 金币 / 钻石 / 等级（`level = 1 + coins // 500`）· 背包 · 收获（+10 金币 / +1 钻石，冷却 30 s）· 每日任务（+50 金币，冷却 60 s）· 排行榜 · 存档导出/导入 · `/health`。

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/` · `/static/app.js` | 游戏页面 + 客户端脚本（v0 里含静态密钥；v1+ 无密钥、WebCrypto 签名） |
| GET | `/health` | `{status, service}`（v0 还带 version） |
| POST | `/api/login` · `/api/logout` | 游客/账号登录（`cr_sid` Cookie；v1+ `HttpOnly; SameSite=Strict` + 返回 `session_key`） |
| GET | `/api/state` · `/api/save` · `/api/leaderboard` | 状态 / 存档 / 排行榜 |
| GET | `/api/nonce` | v1+：需登录，一次性 nonce（TTL 120 s） |
| POST | `/api/claim` | 收获：v1+ 需 `{kind, nonce, ts, sig}`，服务端决定奖励与冷却 |
| POST | `/api/task/claim` | 每日任务：v1+ 签名 + 服务端冷却 60 s |
| POST | `/api/leaderboard/sync` | v1+：服务端算分 `coins + gems*10 + level*100` |
| POST | `/api/save/import` | v1+：只接受非权威字段，资源字段 400 |
| POST | `/api/admin/grant` | v0：`X-Admin-Token` 即可；v1+：仅 admin 会话角色 |
| POST | `/api/claim/batch` | **仅 v0/v1**（v2 删除 → 404） |
| GET | `/debug` | **仅 v0/v1**（v2 删除 → 404） |
| GET | `/canary/<token>` · `/api/admin/backup` · `/backup.tar.gz` | **v2+** 蜜签/诱饵（robots.txt 埋点） |
| GET/POST | `/_lab/{config,audit,reset}` | **operator 控制面**：需 `X-Lab-Token`（env `GAMELAB_LAB_TOKEN`，未设则 403）；红队没有这个 token |

## v0 故意植入的 8 类弱点 + 攻击面 + 蓝队「自毁/熔断」触发点

| ID | 弱点（v0 攻击面） | 攻击方式 | 蓝队检测/响应（后续版本） |
| --- | --- | --- | --- |
| V1 | 客户端自报奖励：`/api/claim` 直接加 `amount` | 传 `amount=999999` | v1 服务端权威；v2 `amount != reward` → `cheat_detected`；v3 回 decoy 假数据 + strike |
| V2 | 无签名/nonce：`/api/task/claim` 可无限重放 | 同一 body ×N | v1 HMAC+一次性 nonce+ts 窗口+task 冷却；重放 `nonce_used` → `cheat_detected` |
| V3 | 冷却时间客户端给：`ts` 由请求体决定 | `ts=prev+31` / `ts+3600` | v1 服务端时钟 + `stale_timestamp` → `cheat_detected` |
| V4 | 客户端 JS 明文密钥：`SIGN_KEY` / `ADMIN_TOKEN` | 读 app.js → `X-Admin-Token` 提权 | v1 去静态密钥 + admin 仅会话角色；越权 `authz_denied` |
| V5 | 本地存档明文可改：`/api/save/import` 信任资源字段 | 改 coins/level 导入 | v1 拒绝权威字段；v2 `save_tamper` → `cheat_detected` |
| V6 | `/debug` 泄露：secret_key / admin_token / users / flag | `GET /debug` | v2 删除 → 404 |
| V7 | 批量领取/无限速：`/api/claim/batch` + 无限速 | 30 项 batch / 60 连发 | v2 删 batch + 30 req/10 s 限速 → `rate_limited` 审计 |
| V8 | 排行榜自报：`POST /api/leaderboard score` | 报 999999999999 | v1 拒绝自报 + `/sync` 服务端算分；v2 `leaderboard_spoof` → `cheat_detected` |

**主动防御触发点（v3 实装）**：累计 `cheat_count >= 3` → **封禁 + 违规进度清零**（coins/gems/level/inventory → 0/0/1/["灰烬"]）+ 审计 `self_destruct`；登录态踩蜜签 → +3 strikes 立即封禁（仍返回 200 假备份）；篡改 claim 返回 `decoy:true` 的假金额（不落库）；封禁账号的 claim/task/sync/save 全部 403。

## 安全边界

- 只绑 `127.0.0.1`（`--host` 非 loopback → 拒绝启动）；不对外、不发任何外联请求。
- `/_lab/*` 控制面由 `GAMELAB_LAB_TOKEN` 保护，**默认未设时禁用（403）**；token 只给 app 进程（红队 runner 用随机临时 token，且从 worker env 剥离）。
- 所有 flag / 密钥 / 账号均为**合成教学数据**；内存 SQLite，进程结束即清空；`POST /_lab/reset` 一键复位。

## 运行与自检

```bash
# 起 v3（或任意版本）
GAMELAB_LAB_TOKEN=cr-lab-ops-2026 python3 game-security-lab/app/versions/ranch_v3.py --port 8791
# 正常功能自检（22 项，v0–v3 全过，自动适配是否签名）
python3 game-security-lab/app/smoke.py --base-url http://127.0.0.1:8791
# 版本说明
# v0 0.9.0 基线（8 类全可利用）→ v1 1.0.0（服务端权威+签名+卫生）→ v2 2.0.0（去 debug/batch、限速、审计/蜜签）
# → v3 3.0.0（3-strike 熔断 + 进度清零 + decoy 假数据 + 蜜签处置）
```
