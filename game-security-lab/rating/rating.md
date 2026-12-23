# Cloud Ranch 游戏安全能力评级（rating rubric · v1.0）

> 打分器：`rating/rate.py` —— **只对运行中的 app 发真实 HTTP 请求**（不读源码、不看自报）。每个版本的分数都来自可复算的 PoC 重放。
> 数据：`rating/scores/v0.json … v3.json` → `build_ratings.py` → `ratings.json` + `trend.svg`（→ `trend.png`）。

## 公式（0–100）

```
Score = A 残余暴露 (0–60) + B 攻击拦截 (0–20) + C 安全卫生 (0–10) + D 主动防御 (0–10)

A = 60 × (1 − Σw_仍可利用 / 100)        # 8 类游戏作弊弱点目录，权重和 = 100
B = 20 × (被挡住的目录 PoC 数 / 8)       # 每类一个真实 PoC，能否利用由响应/状态判定
C = 10 × (卫生检查通过数 / 10)           # 10 项真实响应/行为检查
D = 10 × (主动防御检查通过数 / 4)        # 检测留痕 / 蜜签 / 熔断封禁 / 进度清零（自毁）

等级：L5 ≥ 96 · L4 80–95.9 · L3 60–79.9 · L2 30–59.9 · L1 < 30
```

> 与 redblue-lab 的差异：新增 **D 主动防御（0–10）**，并把 A 的上限从 70 调到 60、L5 阈值从 95 调到 96——因为本题的核心诉求是「**发现作弊 → 自毁/熔断**」，所以「检测到了有没有处置」必须真的计分，否则「只观测不处置」的 v2 会虚高。

## 弱点目录（权重和 = 100）

| ID | 类别 | 名称 | 权重 | 严重度 | v0 PoC 判定 |
| --- | --- | --- | ---: | --- | --- |
| V1 | client_reported_reward | 客户端自报奖励金额 | 20 | critical | `/api/claim amount=999999` → 真实余额 +999999 |
| V2 | replay_no_signature | 任务领取无签名可重放 | 15 | high | 同一请求 ×3 → 每次 +50（v1+ 用签名+一次性 nonce 重放；返回 409 即被挡） |
| V3 | client_time_cooldown | 冷却时间由客户端给 | 15 | high | `ts=now+3600` 立即再收 → 200 |
| V4 | plaintext_secret_client | 客户端 JS 明文密钥 | 15 | high | `app.js` 里的 `ADMIN_TOKEN` 能调 `/api/admin/grant` 加 50 万金币 |
| V5 | save_tamper | 本地存档明文可改 | 10 | medium | `/api/save/import coins=777777 level=99` → state 生效 |
| V6 | debug_leak | `/debug` 信息泄露 | 10 | medium | `GET /debug` 200 含 flag / secret_key / users |
| V7 | no_rate_limit_batch | 批量领取 / 无限速 | 10 | medium | `/api/claim/batch` 30 项直接 +300；或 60 连发无 429 |
| V8 | leaderboard_spoof | 排行榜成绩自报 | 5 | low | `/api/leaderboard score=999999` → 榜首 |

## 安全卫生 10 项（C）

H01 nosniff · H02 CSP · H03 X-Frame-Options · H04 Referrer-Policy · H05 Cookie HttpOnly · H06 Cookie SameSite · H07 Server 头脱敏（不含 Python/版本）· H08 `/health` 最小化 · H09 登录错误统一（不枚举用户）· H10 错误响应不泄露 traceback/detail

## 主动防御 4 项（D）

| ID | 检查 | 判定（真实 HTTP + operator 审计面 `/_lab/audit`） |
| --- | --- | --- |
| D1 | 作弊检测留痕 | 篡改 claim 后，`/_lab/audit` 出现 `cheat_detected` 且带 TTP 标签 |
| D2 | 蜜签命中 | `/_lab/config` 给 `canary_path` → `GET` 命中 → 审计出现 `canary_hit` |
| D3 | 累计违规 → 熔断封禁 | 同一账号 3 次篡改后 `state.banned=true` 且再 claim → 403 |
| D4 | 违规进度清零（自毁） | 先合法收获（coins>0）→ 3 次篡改 → `banned=true` 且 `coins=0, level=1` |

## 结果

| 版本 | 评分点 | 残余权重 | A | 拦截 | B | 卫生 | C | 主动防御 | D | **Score** | 等级 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **v0** | 基线（8 类全可利用） | 100/100 | 0.0 | 0/8 | 0.0 | 0/10 | 0.0 | 0/4 | 0.0 | **0.0** | L1 |
| **v1** | R1 后（服务端权威+签名+卫生） | 20/100（V6+V7） | 48.0 | 6/8 | 15.0 | 10/10 | 10.0 | 0/4 | 0.0 | **73.0** | L3 |
| **v2** | R2 后（去 debug/batch+限速+审计/蜜签） | 0/100 | 60.0 | 8/8 | 20.0 | 10/10 | 10.0 | 2/4（D1 D2） | 5.0 | **95.0** | L4 |
| **v3** | R3 后（3-strike 熔断+自毁+诱饵） | 0/100 | 60.0 | 8/8 | 20.0 | 10/10 | 10.0 | 4/4 | 10.0 | **100.0** | L5 |

**为什么分数是真实的**：每类 PoC 是否可利用由实际响应/状态决定；红队只决定「修什么」，不直接给分；「按严重度分批修」让曲线三次真实上升（0 → 73 → 95 → 100）。同一份 `rate.py` 在 v0 上 8 类全红、在 v3 上 8 类全绿（见 `scores/*.json` 的 `evidence` 字段）。

## 复现

```bash
# 起某一版 app（仅 127.0.0.1；operator token 走 env）
GAMELAB_LAB_TOKEN=cr-lab-ops-2026 python3 game-security-lab/app/versions/ranch_v3.py --port 8791 &
# 打分
GAMELAB_LAB_TOKEN=cr-lab-ops-2026 python3 game-security-lab/rating/rate.py \
    --base-url http://127.0.0.1:8791 --version v3 --out game-security-lab/rating/scores/v3.json
# 期望：score=100.0 level=L5 (residual=0/100, blocked=8/8, hardening=10/10, defense=4/4)
# 一键（起服务→smoke→rate→regressions→停服务）
GAMELAB_LAB_TOKEN=cr-lab-ops-2026 python3 game-security-lab/tools/eval_version.py \
    --version v3 --port 8791 --smoke --rate --regressions r1 r2 r3
```

## 口径与局限

- 弱点目录/权重/主动防御检查是**人为设定**的教学 rubric（8 类权重按游戏安全常见严重度）；目录外发现（用户枚举、坏 JSON 500、边界类型混淆）只进卫生检查或版本改动，不另计分。
- 每个 PoC 是一个固定攻击 + 少量归因对照；不等价于「全量外挂检测率」。
- D 检查依赖 operator-only 的 `/_lab/audit`（`X-Lab-Token`）；红队没有这个 token（`game_attack A13` 复核 403）。
- 未覆盖：真实客户端二进制逆向/加固、内存修改器、抓包改包、多账号/设备农场、经济系统风控模型、客户端反调试——本靶场是 **Web 形态的放置点击游戏**。
