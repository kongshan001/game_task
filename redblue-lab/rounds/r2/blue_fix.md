# Round 2 · 蓝队修复报告（v1 → v2）

**修复内容**：按 R2 红队的攻击路径修 **XSS 类**（V4 反射型、V5 存储型——R1 按严重度排期延后的 Medium）+ R2 新发现的 **`POST /reset` 无鉴权**（G4）+ **verbose 500**（G5）+ 补上 **CSP / Referrer-Policy**（卫生项 H03/H04）。
**继续延后**：V8 `/debug` 泄露（Low，5 权重）→ R3 移除。**接受风险**：G6 存在性 oracle（403 vs 404，与 HTML 页语义一致，不阻塞）。

- 补丁：`rounds/r2/patch.diff`（`diff -u app/versions/notebox_v1.py app/versions/notebox_v2.py`，167 行）
- 快照：`app/versions/notebox_v2.py`（当前 `app/notebox.py`）
- 回归断言：`rounds/r2/regression_r2.py` → **18/18 PASS**（`rounds/r2/regression.log`）；同时重跑 R1 回归 **36/36 PASS**（无回归）
- 正常功能：`app/smoke.py` → **22/22 PASS**
- 评分：`rating/scores/v2.json` → **94.0 / L4**（残余 5/100，拦截 7/8，卫生 10/10）

## 攻击路径 → 根因 → 防御措施 → 回归验证

| 攻击路径（R2 红队） | 根因 | 防御措施（v2 代码改动） | 回归验证（`regression_r2.py`） |
| --- | --- | --- | --- |
| **G1 反射型 XSS** `GET /search?q=<script>…`、`"><img onerror>` | `q` 直接 f-string 拼进 HTML（input `value` 与 `Results for:`） | `html.escape(q)`（转义 `< > & " '`）后再输出；搜索结果标题同样 `html.escape` | 两种 payload 均不再原样出现（出现 `&lt;script&gt;` 等转义形式）；`q=coffee` 正常（对照） |
| **G2 存储型 XSS** 笔记 title/body 在 `/notes/<id>`、`/notes`、`/search` 原样渲染 | 笔记标题/正文渲染未转义（`page()` 的 `<title>/<h1>`、`<h2>`、`<div>`、列表链接） | `page()` 统一 `html.escape(title)`（`<title>`+`<h1>`）；note 详情转义 title/body/owner；`/notes` 列表与 `/search` 结果转义 title | 新建含 `<script>` / `<img onerror>` 的笔记 → 详情/列表/搜索均无原始标签（有 `&lt;script&gt;`）；正文文本仍可见；export 为 `text/plain`+`nosniff` 不可执行 |
| **G4 `POST /reset` 无鉴权**（清空笔记+会话） | 控制面接口没有鉴权，任何客户端可调 | `NOTEBOX_RESET_TOKEN` 环境变量；`/reset` 必须带 `X-Reset-Token` 且 `secrets.compare_digest` 相等，否则 **403**；未设置 token 时默认禁用（403） | 空 token → 403；错误 token → 403；正确 token → 200 `{"reset": true}`（对照） |
| **G5 超大整数 note id → verbose 500**（`Python int too large to convert to SQLite INTEGER`） | `int(raw)` 无长度上限 + 顶层异常处理器把 `detail` 回给客户端 | 新增 `parse_nid()`：只接受 ≤9 位数字，否则 400；`do_GET`/`do_POST` 的兜底 500 不再返回 `detail` | `/api/notes/99999999999999999999`、`/notes/9223372036854775808`、export、delete 全部 400 且无 sqlite/detail 字样 |
| **卫生 H03 CSP**（红队注意到「无 CSP」） | 无 CSP 响应头 | `Content-Security-Policy: default-src 'self'; style-src 'unsafe-inline'; script-src 'none'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'`（与输出转义双保险） | CSP 头存在且含 `default-src` + `script-src 'none'` |
| **卫生 H04 Referrer-Policy** | 无该响应头 | `Referrer-Policy: no-referrer` | 头存在 |
| G6 存在性 oracle（403 vs 404） | 未存在的 id 403/404 不同 | **接受风险**（不修；与 HTML 页语义一致，低危） | — |
| V8 `/debug`（G3） | 调试端点未下线 | **延后到 R3** | 回归脚本 `[INFO] deferred V8 /debug status=200 still_exploitable=True` |

## 评分变化

| 版本 | 残余权重 | 拦截 | 卫生 | 分数 | 等级 |
| --- | ---: | ---: | ---: | ---: | --- |
| v1 | 25/100 | 5/8 | 8/10 | 73.0 | L3 |
| v2（R2 修复后） | 5/100 | 7/8 | 10/10 | **94.0** | L4 |
