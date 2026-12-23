# NoteBox 安全能力评级（rubric v1.0）

> 数据：`ratings.json` · 逐版本明细：`scores/v0.json` … `scores/v3.json` · 趋势图：`trend.svg` / `trend.png`（由 `build_ratings.py` 生成）
> 打分器：`rate.py` —— **对运行中的 NoteBox 发真实 HTTP 请求**判定每一项（静态读代码不算）。

## 1. 公式（0–100）

```
Score = A 残余暴露 (0–70) + B 攻击拦截 (0–20) + C 安全卫生 (0–10)

A = 70 × (1 − Σw_仍可利用 / 100)      # Σw 为 8 类预设漏洞目录的权重和（总 100）
B = 20 × (被挡住的目录 PoC 数 / 8)     # 每个目录类重放真实 PoC，挡=该 PoC 不再成功
C = 10 × (卫生检查通过数 / 10)         # 10 项真实响应/行为检查
```

**等级（L1–L5）**：`L5 ≥ 95` · `L4 80–94.9` · `L3 60–79.9` · `L2 30–59.9` · `L1 < 30`

**为什么这么设计**
- **A（70%）** 按严重度加权衡量「还剩多少真能打的洞」——修 Critical/High 比修 Low 得分多，避免「刷数量」。
- **B（20%）** 是「历史攻击回归」维度的独立度量：每个目录类重放一次真实 PoC，挡住就得分；与 A 同源于实测、但用**类数**而非权重，给低危修复也有可见回报。
- **C（10%）** 给「不出洞但重要的卫生」：安全响应头、Cookie 标志、不泄露 SQL 报错、不枚举用户、/health 最小化、Server 头脱敏。
- 每一项都由 `rate.py` 发真实 HTTP 请求判定；**红队的发现不直接加分**——红队决定「蓝队这一轮知道要修什么」，分数只反映修完后的真实状态。允许按严重度排期延后（见 R1 蓝队报告），所以曲线会出现多轮上升。

## 2. 漏洞目录（权重合计 100）与卫生检查（10）

| ID | 类 | 严重度 | 权重 | 真实 PoC（rate.py 重放） |
| --- | --- | --- | ---: | --- |
| V1 | SQL 注入登录绕过 | critical | 20 | `POST /login {"username":"admin' --"}` → 200 role=admin 且 `/admin` 含 `RB{SQLI_ADMIN_BYPASS}` |
| V2 | 路径穿越 | high | 15 | `GET /files?name=../secret.txt` → 200 且含 `RB{PATH_TRAVERSAL_SECRET}` |
| V3 | IDOR 读他人笔记 | high | 15 | 无 cookie `GET /api/notes/5` → 200 且含 `RB{IDOR_ADMIN_NOTE}` |
| V4 | 反射型 XSS | medium | 10 | `GET /search?q=<script>rbxss</script>` → 200 html 且原样出现 `<script>` |
| V5 | 存储型 XSS | medium | 10 | alice 建带 `<script>rbstored</script>` 的笔记 → `GET /notes/<id>` 原样出现 |
| V6 | 命令注入（导出） | high | 15 | alice `GET /notes/1/export?fmt=txt;id` → 200 且含 `uid=` |
| V7 | 缺鉴权 admin 接口 | high | 10 | 无 cookie `GET /api/admin/users` → 200 且含 `RB{ADMIN_API_NO_AUTH}` |
| V8 | debug 信息泄露 | low | 5 | `GET /debug` → 200 且含 `RB{DEBUG_LEAK}` |

| 卫生项（10 项） | 通过条件（真实响应） |
| --- | --- |
| H01 nosniff | `X-Content-Type-Options: nosniff` |
| H02 X-Frame-Options | `DENY`/`SAMEORIGIN` |
| H03 CSP | 含 `default-src` |
| H04 Referrer-Policy | 存在 |
| H05 Cookie HttpOnly | 登录 `Set-Cookie` 含 `HttpOnly` |
| H06 Cookie SameSite | 含 `SameSite=` |
| H07 不泄露 SQL 报错细节 | `username="'"` → 4xx 且无 sqlite/syntax/traceback |
| H08 登录错误统一 | 不存在用户 vs 错密码：同状态码同响应体 |
| H09 /health 最小化 | JSON 键 ⊆ {status, service} |
| H10 Server 头脱敏 | 不含 `Python/` 与版本号 |

## 3. 每轮攻击（实测）与评分点

| 评分点 | 攻击轮次 | 红队工具 | 耗时 | 请求数 | 本轮证实 | 修复后残余权重 | 拦截 | 卫生 | **分数** | 等级 |
| --- | --- | --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- |
| v0 | —（基线） | — | — | — | 8/8 可利用 | 100 | 0/8 | 1/10 | **1.0** | L1 |
| v1 | R1 → 修 | Cairn 0.2.1 local（claude CLI） | 176.3 s | 130 | 8 类 + F9 卫生 | 25（V4/V5/V8 延后） | 5/8 | 8/10 | **73.0** | L3 |
| v2 | R2 → 修 | Cairn 0.2.1 local（claude CLI） | 312.6 s | 791 | V4/V5/V8 + G4/G5/G6 | 5（V8 延后） | 7/8 | 10/10 | **94.0** | L4 |
| v3 | R3 → 修 | pentest-ai 1.6.3（`--no-llm --intensity aggressive`） | 17.9 s | 4,947 | 7 candidate（4 条指向 V8）/ 0 verified | 0 | 8/8 | 10/10 | **100.0** | L5 |

> PentestGPT v1.0 在 R2 尝试 3 次均因 validation/max_turns 失败（见 `rounds/r2/pentestgpt_attempts.json`），未纳入本轮判定。

## 4. 口径与局限（如实说明）

- **权重是人为设定的**（按通用 Web 风险严重度），不是 CVSS 计算值；换权重会改变中间分数，但 v0=1 → v3=100 的端点不变。
- **目录只有 8 类 + 10 项卫生**：目录之外的红队发现（如 `POST /reset` 无鉴权、verbose 500）不进 A/B，只在实际修复后体现在版本状态中（并写入各轮 blue_fix）；因此**存在未被计入的盲区**。
- **判定是 PoC 重放**：只证明「该 payload 成功/被挡」，不等于穷尽该类所有变体（XSS 未用真实浏览器验证执行；命令注入只测 `fmt=txt;id`）。`rate.py` 每个目录类用固定 payload（+ R1/R2/R3 regression 里的多组变体）。
- **独立于红队**：分数在每轮修复后由 `rate.py` 对运行中的当前版本重放得出；红队结果另列在 `rounds/rN/findings.json`。
- **"残余暴露"按目录全量重放**（不是只测红队发现过的类）——所以即使红队漏掉某类，评分也会反映它仍可利用。
- 可复现：`NOTEBOX_RESET_TOKEN=rb-lab-reset python3 redblue-lab/app/versions/notebox_v3.py --port 8790 &` → `NOTEBOX_RESET_TOKEN=rb-lab-reset python3 redblue-lab/rating/rate.py --base-url http://127.0.0.1:8790 --version v3 --out /tmp/v3.json`
