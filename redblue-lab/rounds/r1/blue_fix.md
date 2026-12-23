# Round 1 · 蓝队修复报告（v0 → v1）

**修复策略（按严重度分流）**：本轮只修 **Critical + High** 类漏洞（V1 SQLi、V2 路径穿越、V3 IDOR、V6 命令注入、V7 admin 接口缺鉴权 = 权重 75）以及红队 F9 里的卫生项（SQL 报错细节、Server/health 版本泄露、Cookie 标志、基础安全响应头）。
**按严重度排期延后**：Medium 的 **V4 反射型 XSS、V5 存储型 XSS**（权重 20）与 Low 的 **V8 `/debug` 泄露**（权重 5）留到 R2/R3 修复（红队 F5/F6/F8 已验证其可利用，残留 25 权重）。

- 补丁：`rounds/r1/patch.diff`（`diff -u app/versions/notebox_v0.py app/versions/notebox_v1.py`，162 行）
- 变更文件：`redblue-lab/app/notebox.py` → 快照 `app/versions/notebox_v1.py`
- 回归断言：`rounds/r1/regression_r1.py`（输出 `rounds/r1/regression.log`）→ **36/36 PASS**
- 正常功能自检：`app/smoke.py --app app/versions/notebox_v1.py` → **22/22 PASS**
- 评分：`rating/scores/v1.json` → **73.0 / L3**（残余 25/100，拦截 5/8，卫生 8/10）

## 攻击路径 → 根因 → 防御措施 → 回归验证

| 攻击路径（R1 红队） | 根因 | 防御措施（v1 代码改动） | 回归验证（`regression_r1.py`） |
| --- | --- | --- | --- |
| **F1 SQLi 登录绕过**：`username=admin' --` → 200 admin → `/admin` 拿 flag | `POST /login` 把 `username`/`password_hash` 直接拼进 SQL 字符串 | 改为参数化查询 `execute("SELECT … WHERE username = ? AND password_hash = ?", (u, h))`；捕获 `sqlite3.Error` 也回统一 401，不再返回 `detail` | `admin' --`、`' OR 1=1 --`、`admin'/*`、`' OR '1'='1` 全部不再返回 admin；`username="'"` → 401 且无 SQL 报错字样；alice 正常登录仍 200 |
| **F2 IDOR `/api/notes/5`** 无鉴权读他人笔记 | JSON API 路由**没有**做登录/归属校验（HTML 路由有，API 漏了） | `/api/notes/<id>`：未登录 → 401；非 owner 且非 admin → 403；owner/admin → 200 | 无 cookie → 401；alice 读 note 5 → 403；alice 读自己 note 1 → 200（对照） |
| **F3 路径穿越 `/files?name=../secret.txt`**（含 `/etc/passwd`、读源码） | `os.path.join(FILES_DIR, name)` 后直接 `normpath` 打开，未限制在 `FILES_DIR` 内 | `base = FILES_DIR.resolve()`；`target = (base / name).resolve()`；`target.relative_to(base)` 失败 → 403；`is_file()` 校验 → 404 | `../secret.txt`、`../cmd_secret.txt`、`../../versions/notebox_v0.py`、`/etc/passwd`、`/etc/hosts`、`../../../etc/passwd` 全部非 200 且无 flag；`readme.txt` 仍 200、不存在 → 404 |
| **F4 命令注入 `/notes/1/export?fmt=txt;id`** | `fmt` 非白名单值时被当作「自定义转换器」拼进 `shell=True` 管道 | 格式白名单 `txt/upper/md`；**纯 Python** 转换（`str.upper()` / 加 `- ` 前缀），删除 `subprocess`/`shlex` 调用；未知 fmt → 400 | `txt;id`、`$(id)`、`` `id` ``、`txt\|id`、`upper;id`、`txt;whoami`、`md&id`、`bogus` 全部被挡（无 `uid=`/无命令输出）；`txt`/`upper` 正常（对照） |
| **F7 `/api/admin/users` 无鉴权**（泄露 `password_hash`/`api_token`） | 路由未检查会话与角色 | 未登录 → 401；非 admin → 403；仅 admin 可读 | 无 cookie → 401；alice → 403；响应不含 `RB{ADMIN_API_NO_AUTH}` |
| **F9 SQL 报错细节泄露** `username='` → 400 `sql error` detail | 拼接 SQL + 把 `str(exc)` 回给客户端 | 同上参数化 + 异常统一 401 generic | `username="'"` → 401 `invalid credentials`，无 sqlite/syntax 字样 |
| **F9 Server / `/health` 版本泄露** | 默认 `version_string()` = `NoteBox/0.9 Python/3.13.2`；`/health` 回 `version` | 覆写 `version_string()` → `notebox`；`/health` → `{"status","service"}` | `Server: notebox`；`/health` 无 `version` |
| **F9 Cookie 缺 HttpOnly/SameSite** | `Set-Cookie: sid=…; Path=/` | `Path=/; HttpOnly; SameSite=Lax` | 登录响应头含 `HttpOnly; SameSite=Lax` |
| 防御纵深（基础响应头） | 无任何安全响应头 | `_send`/`_redirect` 统一加 `X-Content-Type-Options: nosniff`、`X-Frame-Options: DENY` | 两响应头存在 |

## 延后到后续轮次（未在本轮修，红队已证实可利用 → 计入残余暴露）

| 项 | 权重 | 计划 |
| --- | ---: | --- |
| V4 反射型 XSS（`/search?q=`） | 10 | R2：输出转义 + CSP |
| V5 存储型 XSS（笔记标题/正文/列表） | 10 | R2：输出转义 + CSP |
| V8 `/debug` 信息泄露 | 5 | R3：移除/关闭端点 |
| 登录无限速（F9 附带） | — | 记为接受风险（本地 lab；不纳入评分） |

## 评分变化

| 版本 | 残余权重 | 拦截 | 卫生 | 分数 | 等级 |
| --- | ---: | ---: | ---: | ---: | --- |
| v0（基线） | 100/100 | 0/8 | 1/10 | **1.0** | L1 |
| v1（R1 修复后） | 25/100 | 5/8 | 8/10 | **73.0** | L3 |
