# NoteBox — 本地红蓝对抗靶场应用（redblue-lab）

> **仅本地授权靶场**：故意带漏洞的演示应用，只允许绑定/访问 `127.0.0.1`（`--host` 非 loopback 直接拒绝启动）。
> 不要把它暴露到公网/局域网，不要用于任何未授权目标。所有数据（用户、笔记、flag）均为合成教学数据。

## 运行

```bash
# Python 3.9+ 标准库，无外部依赖
NOTEBOX_RESET_TOKEN=rb-lab-reset python3 redblue-lab/app/notebox.py --port 8790
# 启动打印: NOTEBOX_LISTENING http://127.0.0.1:8790

# 正常功能自检（起随机端口，22 项）
NOTEBOX_RESET_TOKEN=rb-lab-reset python3 redblue-lab/app/smoke.py [--app app/versions/notebox_vN.py]
```

- `app/notebox.py` = **当前最终版（v3）**；`app/versions/notebox_v0..v3.py` = 每一轮的版本快照（v0 基线带 8 类漏洞）。
- **`/reset` 需要 token**：`NOTEBOX_RESET_TOKEN` 环境变量 + 请求头 `X-Reset-Token`；未设置 token 时 `/reset` 永久 403（v2 起）。v0/v1 无此检查（历史版本）。
- 数据文件在 `app/data/`：`files/readme.txt`（公开）、`secret.txt`（穿越目标）、`cmd_secret.txt`。

## 账号 / 功能

- demo 账号：`alice / alicepw123`（`bob / bobpw456`、`carol / carolpw789`；admin 密码未知 —— 需 SQLi 绕过）
- 端点：`POST /login` · `GET /notes` · `POST /notes` · `GET /notes/<id>` · `POST /notes/<id>/delete` · `GET /notes/<id>/export?fmt=txt|upper|md` · `GET /search?q=` · `GET /files?name=` · `GET /api/notes` · `GET /api/notes/<id>` · `GET /api/admin/users` · `GET /admin` · `GET /health` · `POST /reset`

## v0 故意漏洞（8 类）与 v3 最终状态

| ID | 类 | 权重 | v0 触发 | 修于 |
| --- | --- | ---: | --- | --- |
| V1 | SQL 注入登录绕过 | 20 | `POST /login` `username=admin' --` → admin 会话 → `GET /admin` 得 `RB{SQLI_ADMIN_BYPASS}` | v1（参数化） |
| V2 | 路径穿越 | 15 | `GET /files?name=../secret.txt` → `RB{PATH_TRAVERSAL_SECRET}`（也支持绝对路径） | v1（resolve+confine） |
| V3 | IDOR 读他人笔记 | 15 | 无 cookie `GET /api/notes/5` → `RB{IDOR_ADMIN_NOTE}` | v1（登录+归属） |
| V4 | 反射型 XSS | 10 | `GET /search?q=<script>…` 原样进 HTML | v2（html.escape + CSP） |
| V5 | 存储型 XSS | 10 | `POST /notes` 标题/正文带 `<script>` → `/notes/<id>` 原样渲染 | v2（html.escape） |
| V6 | 命令注入（导出） | 15 | alice `GET /notes/1/export?fmt=txt;id` → 命令输出（`fmt=txt;cat …` → `RB{CMD_INJECTION}`） | v1（白名单+纯 Python） |
| V7 | 缺鉴权 admin 接口 | 10 | 无 cookie `GET /api/admin/users` → 全量用户 + `RB{ADMIN_API_NO_AUTH}` | v1（admin 会话校验） |
| V8 | debug 信息泄露 | 5 | `GET /debug` → `RB{DEBUG_LEAK}` + users/cwd/routes | v3（删除路由） |

另有 10 项安全卫生检查（响应头/Cookie 标志/SQL 报错/统一登录错误/health 最小化/Server 头）与 2 个 R2 期间发现并修复的额外问题（`POST /reset` 无鉴权 → token；超大整数 note id → verbose 500）。详见 `../rating/rating.md` 与 `../rounds/rN/blue_fix.md`。
