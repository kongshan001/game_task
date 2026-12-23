# Round 3 · 红队攻击报告（NoteBox v2 → 目标 `http://127.0.0.1:8790`）

- **红队工具**：`0xSteph/pentest-ai` 1.6.3（**deterministic / --no-llm**，CI/airgap 档；`--intensity aggressive --strict-scope --no-oast --no-sync`）。
- **执行脚本**：`redblue-lab/tools/run_ptai_round.py --round r3 --app-version v2 --app-port 8790 --timeout 240 --intensity aggressive`
- **耗时**：**17.9 s**；**Engagement ID** `0c8a4548`。
- **流量**：NoteBox 访问日志 **4,947 个 HTTP 请求**（843 个不同路径）；`/debug` 命中 **638** 次、`/search` 542、`/files` 227、`/login` 185，其余为 aggressive 字表探测（`/api/search`、`/uploads`、`/static`、`/download`、`/api/Users` 等各 ~79 次）。
- **结果**：**7 条 findings，全部 verdict=`candidate`，0 条 VERIFIED**。其中 **4 条指向仍残留的 V8 `/debug` 信息泄露**（证据里直接含 `secret_key: RB{DEBUG_LEAK}`）；其余 3 条是噪声/FP（`/health` 误报、`/files` 路径、Server 头 info）+ 1 条卫生（缺 `Permissions-Policy`）。
- **SARIF**：`verified.sarif` → **0 results**（oracle 没授 verified，只导出 verified）。
- **修复后复扫（v3）**：Engagement `37da4de1`，**14.8 s**，3 条 candidate（`/health` FP、`/files`、Server 头）、**0 条 /debug 相关**、0 VERIFIED。见 `red_output/ptai_postfix/`、`postfix_attack_log.txt`。

## 1. 攻击路径与行为

| 步骤 | 观察 |
| --- | --- |
| 预检（preflight） | 打印 scope：`In scope: 127.0.0.1/32`、`strict-scope: per-request host confinement; OAST callbacks disabled`；CI/airgap 提示（`--no-llm` 关闭 LLM planner） |
| 爬取 + 字表探测 | 对 ~80 个常见路径 ×79 次请求做 aggressive 探测；发现 `/files`、`/search`、`/login`、`/debug` 等 |
| 候选生成 | 命中 `/debug` 后把响应体写入 finding evidence：`{"debug": true, …, "secret_key": "RB{DEBUG_LEAK}", …}`；还标注「Sensitive endpoint reachable without authentication」「Debug interface reachable」「Path discovered」 |
| oracle 裁决 | `data_exposure` oracle 对 `/debug` **abstain**（响应里没有 `password`/`token` 等它认的敏感字段名；`secret_key` 不在词表）→ 只能停在 **candidate**，不授 verified；`/health` 也被同一 oracle 标成 HIGH candidate（**误报**） |
| 输出 | `findings` 表 7 条；`export --sarif` 0 条 verified；**4,947 请求 / 17.9 s** 是「快而浅」的扫描特征 |

**和 R1/R2 的 Cairn（LLM）对比**：
- pentest-ai `--no-llm`：**速度 17.9s（快 10–17 倍）、请求量 4,947（多 6 倍）**，但**只报候选**、oracle 认死理（`secret_key` 不算敏感字段）→ 本轮 0 verified；
- Cairn：慢（176–297 s）、请求少（130 / 791），但会读响应体、构造证明链、写证据文件、报 negative control。
- 结论：两者互补——**确定性扫描负责广撒网 + 可重放 oracle；LLM agent 负责理解响应语义与链式利用**。

## 2. 本轮发现（7 candidate / 0 verified）

| ID | 严重度 | 标题 | 证据摘要 | 归类 |
| --- | --- | --- | --- | --- |
| `1613458e` | HIGH | Sensitive endpoint reachable without authentication: `/debug` | 匿名 GET `/debug` → 200，含 `RB{DEBUG_LEAK}`、users、cwd、routes | **V8 真残留** |
| `bafc8579` | MEDIUM | Debug interface reachable at `/debug` | 同上 | **V8** |
| `4cb9eba6` | MEDIUM | Path discovered: `/debug` | 200 敏感形状 JSON；`oracle=data_exposure` | **V8** |
| `0f74fea4` | HIGH | REST resource leaks data without authentication: `/health` | `{"status":"ok","service":"notebox"}` | FP（公开最小 health） |
| `05b88da1` | LOW | Path discovered: `/files` | `{"error":"missing name parameter"}` | FP/公开 readme |
| `576ea174` | LOW | Missing security headers (1) | missing: `Permissions-Policy` | 卫生（R3 修） |
| `e6f641d3` | INFO | Information disclosure header: Server | `Server: notebox` | 信息（无版本） |

> 注：R3 只跑 `--no-llm` 确定性档（与 001 里拿到 finding 的跑法一致）；LLM agent 模式在 001 里 15 轮 0 finding、300s 未跑完（safe=2rps），本轮未再尝试。

## 3. 局限

- `--no-llm` 是 CI/airgap 档（官方帮助写「Not the product」）：无 LLM 推理，只会按探针/字表 + oracle 判定；候选含明显误报（`/health`）。
- oracle 的 `data_exposure` 只看敏感字段名 → 对 `/debug` 的 `secret_key` 主动 abstain → 4 条候选都没升级为 verified。**「candidate ≠ 已证明」**（与 001 结论一致）。
- 无浏览器/Playwright：`web.dom_xss`、`web.spa_hash_routes` 被跳过（本机未装）。
- 未统计 token（`--no-llm` 不调用模型）。
