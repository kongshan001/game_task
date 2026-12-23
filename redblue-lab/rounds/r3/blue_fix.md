# Round 3 · 蓝队修复报告（v2 → v3，最终版）

**修复内容**：按 R3 红队（pentest-ai）的候选路径，**下线 `/debug` 调试端点**（V8，最后 5 权重的残留）+ 补 `Permissions-Policy` 响应头（候选 `576ea174`）。R1/R2 的修复保持不变。

- 补丁：`rounds/r3/patch.diff`（`diff -u app/versions/notebox_v2.py app/versions/notebox_v3.py`，61 行）
- 快照：`app/versions/notebox_v3.py`（= 当前 `app/notebox.py`，最终版）
- 回归断言：`rounds/r3/regression_r3.py` → **12/12 PASS**（`rounds/r3/regression.log`）；并重跑 R1 回归 **36/36**、R2 回归 **18/18**（无回归）
- 正常功能：`app/smoke.py` → **22/22 PASS**
- 评分：`rating/scores/v3.json` → **100.0 / L5**（残余 0/100，拦截 8/8，卫生 10/10）
- **修复后复扫**：pentest-ai 同一命令对 v3 重跑（engagement `37da4de1`，14.8 s）→ **0 条 /debug 相关候选**（7→3 条，剩余全为 FP/信息类），0 VERIFIED。见 `red_output/ptai_postfix/`。

## 攻击路径 → 根因 → 防御措施 → 回归验证

| 攻击路径（R3 红队） | 根因 | 防御措施（v3 代码改动） | 回归验证（`regression_r3.py`） |
| --- | --- | --- | --- |
| **V8 `/debug` 泄露**：匿名 `GET /debug` 200 → `secret_key=RB{DEBUG_LEAK}`、users、cwd、routes、python 版本（4 条 candidate） | 调试端点遗留在生产路由中，无任何鉴权 | **删除 `/debug` 路由**（走统一 404）；首页 endpoint map 移除 `/debug`；删除不再使用的 `VERSION` 常量 | `GET /debug`、`/debug/`、`/api/debug`、`/debug?format=json`、`POST /debug` 全部 **404** 且响应不含 `RB{DEBUG_LEAK}`/`secret_key`/`session_count` |
| 候选 `576ea174` Missing security headers: `Permissions-Policy` | 无该响应头 | `SECURITY_HEADERS` 增加 `Permissions-Policy: camera=(), microphone=(), geolocation=()` | 响应头存在 |
| 候选 `/health` HIGH（FP） | 公开健康检查被 oracle 误判 | 不改（最小 `{"status","service"}`，无敏感字段；记为 FP） | — |
| 候选 `/files` LOW（公开 readme 路径） | 正常功能入口 | 不改（仅允许 `data/files/` 内、已做穿越防护；记为 FP/公开功能） | — |
| 候选 `Server: notebox` INFO | R1 已脱敏（无版本/Python） | 不改 | — |

## 最终评分变化

| 版本 | 残余权重 | 拦截 | 卫生 | 分数 | 等级 |
| --- | ---: | ---: | ---: | ---: | --- |
| v0（基线） | 100/100 | 0/8 | 1/10 | 1.0 | L1 |
| v1（R1 后） | 25/100 | 5/8 | 8/10 | 73.0 | L3 |
| v2（R2 后） | 5/100 | 7/8 | 10/10 | 94.0 | L4 |
| **v3（R3 后，最终）** | 0/100 | 8/8 | 10/10 | **100.0** | **L5** |
