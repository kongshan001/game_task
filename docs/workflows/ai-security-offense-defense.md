# AI 安全攻防对抗工作流（通用 · 可复用到任意产品/游戏）

> **版本**：2026-12-24 · v1.0
> **一句话**：把「安全加固」做成一个可重复、可验证、可打分的循环 —— **测绘 → 威胁模型/攻击假设 → 红队真打（AI agent + 确定性脚本）→ 蓝队按攻击路径修 → 回归重放 → 独立评分/趋势 → 迭代或止损**。
> **适用**：任何有「客户端 ↔ 服务端」或「用户 ↔ 系统」信任边界的产品，特别是**游戏反外挂 / 反私服 / 防逆向 / 防篡改**（放置/点击、手游、端游、小游戏、Web 游戏）、有经济/积分的 SaaS、API 服务、MCP/Agent 产品。
> **不适用 / 别指望它代替的事**：不是渗透测试合规认证、不是 0-day 研究、不是「买了就安全」的扫描器；**红队是抽样不是证明**（覆盖取决于你的假设清单和工具/脚本）。
> **来源实证**：本仓库三次实测（都只打 `127.0.0.1` 自建靶场）——`redblue-lab/`（备忘录 Web 应用 3 轮：1.0→100.0）、`game-security-lab/`（游戏形态 3 轮：0.0→100.0）、`docs/attack-agents-demo/`（8 个开源攻击工具本地实测）、`docs/honeypot-survey/`（欺骗防御构件）。本工作流是从它们抽象出来的**通用流程**，不绑定任何一个靶场或工具。

---

## 0. 何时用、用多久

| 场景 | 用不用 | 怎么裁剪 |
| --- | --- | --- |
| 新游戏/新功能上线前想系统提高反外挂/反破解能力 | ✅ | 完整 0–6 阶段，至少 3 轮红蓝 |
| 已有产品想补「AI 对抗」能力/查漏 | ✅ | 从阶段 0–1 起补攻击假设，再打 1–2 轮 |
| 只想学「AI 攻击是怎么打我的产品」 | ✅ | 先做一个**自写故意弱靶场**（阶段 0），别直接打线上 |
| 合规渗透测试 / 漏洞赏金 / 代码审计 | ⚠️ 不替代 | 可把本流程的「证据闸门 / 回归重放 / 评分」当补充 |
| 对第三方/别人的产品跑红队 | ❌ | 只能对**自有或书面授权**的目标；本工作流的默认约束是 loopback 自建靶场 |
| 想要「找 0-day」 | ❌ | 这是**已知攻击假设的持续验证**，不是漏洞研究 |

**节奏建议**：每轮红队 ≤ 10 分钟、蓝队 ≤ 半天；3 轮为一个迭代；预算（token/时间/请求数）每轮写死，超限即停。

---

## 1. 总览：7 个阶段 + 4 个角色

```text
 阶段0 资产与攻击面测绘 ──► 阶段1 威胁模型 + 攻击假设清单（编号/权重/严重度/PoC 口径）
        │
        ▼
 阶段2 红队攻击（AI agent + 确定性脚本）──► 记录：访问日志 + 原始证据 + 结构化 findings + 攻击路径
        │
        ▼
 阶段3 蓝队修复（按攻击路径逐条：根因→防御→版本；分批严重度）──► 修复单 + patch.diff
        │
        ▼
 阶段4 回归重放（旧 payload 全重放 + 正常功能 smoke + 重跑历史回归）──► 回归脚本 + 日志
        │
        ▼
 阶段5 独立评分 / 趋势（真实 HTTP 重放判定：A 残余暴露 + B 拦截 + C 卫生 + D 主动防御）──► Score/L1–L5/趋势图
        │
        ▼
 阶段6 迭代 / 止损（再打一轮 or 停：残余风险台账 + 补偿控制）
        └─────────────── 回到阶段2（下一版本）───────────────┘
```

### 角色分工（**必须分开**，一个角色不能既当运动员又当裁判）

| 角色 | 谁 | 做什么 | 不做什么 |
| --- | --- | --- | --- |
| **红队（攻击）** | 开源攻击工具（LLM agent / 扫描器）+ **你写的确定性攻击脚本** | 按威胁模型真打运行中的靶场/版本；留原始请求/响应证据；做负对照 | 不给自己判分；不改产品代码；不碰 operator 控制面 |
| **蓝队（修复）** | 实现者 / 防御工程 | 按攻击路径逐条修：根因 → 防御 → 新版本；补回归断言；保持正常功能 | 不自评「已安全」；不删证据 |
| **独立裁判 / 评级** | 独立脚本（评分器）+ 复核者 | 只对运行中的版本发**真实请求**，按固定 PoC 重放打分；不信代码静态分析、不信自报 | 不读产品源码改分；不因为「红队说修好了」给分 |
| **人（owner）** | 产品/安全负责人 | 定范围/预算/授权；定「修什么/延后什么」；审评分与残余风险；定止损；对外合规 | 不绕过授权边界打外部目标 |

> **小项目一人多角怎么拆**：就算只有一个人，也把「红队输入」「蓝队修复」「评分脚本」写成**分开的会话/角色/文件**（例如红队跑在只读副本 + 只给 URL，蓝队只改代码，评分器只发 HTTP）；**不要让执行修复的同一个上下文同时宣布「修好了、得分高了」**。

---

## 2. 阶段 0：资产与攻击面测绘

**产出**（一页纸 + 一个表）：把「我的产品里哪里可以被客户端/用户影响」写清楚。

| 维度 | 要记什么 | 例子（游戏） |
| --- | --- | --- |
| 入口 / 端点 | URL / RPC / 协议 / 消息类型 | 登录、claim、任务、榜单、存档、管理接口、`/health`、`/debug` |
| 客户端资产 | 前端 JS / 二进制 / 配置 / 静态资源 / 协议文档 | `app.js` 里的常量与校验逻辑、资源包、`robots.txt` |
| 信任边界 | 谁决定「钱/经验/时间/排名/状态」 | 奖励金额、冷却时间、分数、等级、背包、存档 |
| 状态归属 | 服务端权威 or 客户端权威 | v0 的 `amount/ts/score` 都在请求体里 = 危险信号 |
| 调试/运维面 | debug 端点、健康检查、reset、管理 token、feature flag | `/debug` 泄露 secret/users、`/reset` 无鉴权 |
| 滥用面 | 限速、批量接口、并发竞态、幂等 | `/claim/batch`、30 连发 |
| 秘密分布 | 哪些 key/token 下发到客户端 | 前端 `SIGN_KEY` / `ADMIN_TOKEN` |

**游戏常见「客户端权威点」清单**（逐条问自己）：
- 奖励/资源数量是不是客户端给的？→ 服务端权威
- 冷却/时间/有效期是不是客户端给的时间戳？→ 服务端时钟
- 请求能不能被重放（同一包发 N 次都成功）？→ 签名 + 一次性 nonce + 时间窗 + 幂等
- 存档/配置是不是本地可改并且被服务端信任？→ 存档非权威 / 服务端签名
- 排行榜/成就/战力是不是客户端自报？→ 服务端算分
- 前端 JS/二进制里有没有密钥/校验 key？→ 移出客户端、按会话下发、只当「提高成本」不当防线
- 有没有批量接口 / 无限速？→ 限速 + 移除批量
- 有没有 debug/测试/管理面泄露（含 robots.txt 指路）？→ 删路由 / 加鉴权 / 收敛
- 有没有「发现作弊之后怎么办」？→ 审计 → 蜜签 → 熔断/封禁/进度清零/诱饵假数据

**安全边界**：靶场/测试环境**只绑 loopback** 或隔离网；`operator` 控制面（reset/audit/config）走**独立 token**，**红队永远拿不到**（见 §11 反模式：R3 首跑发现 worker 继承了 operator token 环境变量 → 改为随机临时 token + 从红队 env 剥离）。

---

## 3. 阶段 1：威胁模型 + 攻击假设清单

把「可能怎么被打」写成**可验证的假设**，每条含：ID、类别、严重度、**权重**、入口、PoC 判定口径（什么响应算「可利用」）。权重和 = 100，便于评分。

### 3.1 游戏 / 信任边界产品通用假设表（按需裁剪）

| 类 | 假设（攻击） | 常见入口 | 判定「可利用」的硬信号 | 典型权重 |
| --- | --- | --- | --- | ---: |
| V1 | **客户端自报奖励/资源**，服务端照单全收 | `POST /claim {amount}` | 余额/等级按客户端值变化 | 20 |
| V2 | **请求可重放 / 无签名 / 无 nonce** | task claim、支付、领奖 | 同一请求 ×3 都成功并重复发奖 | 15 |
| V3 | **冷却/时间由客户端给** | claim、抽奖、体力 | 改 `ts` 后真实间隔 0 秒仍成功 | 15 |
| V4 | **客户端明文密钥 / 校验 key** | 前端 JS / 配置 / 资源 | 从静态资源取出 token 能调管理/发放接口 | 15 |
| V5 | **本地存档明文可改且被信任** | import save、localStorage | 改 coins/level 导入后服务端生效 | 10 |
| V6 | **debug / 测试端点泄露** | `/debug`、`/actuator`、源码映射 | 匿名 200 含 secret/用户/flag/routes | 10 |
| V7 | **批量领取 / 无速率限制** | `/batch`、高频连发 | 30 项 batch 全应用 或 60 连发无 429 | 10 |
| V8 | **排行榜 / 成就成绩自报** | 提交 score | 自报值直接上榜 | 5 |
| 可扩展 | 越权/IDOR（读他人存档）· 注入（SQL/命令/SSRF）· XSS/CSP · 鉴权绕过 · 竞态多领 · 协议复刻/私服 · 密钥硬编码 · 反调试缺失 · 内存修改 | 按产品形态补 | 每类写一个真实 PoC | 按严重度分配 |

### 3.2 非游戏产品怎么映射

| 产品形态 | 攻击面重点（V1–V8 类比） | 先修什么 |
| --- | --- | --- |
| Web 应用 / SaaS | 注入、越权、XSS、鉴权、限速、debug 泄露、密钥硬编码、SSRF | 服务端校验 + 参数化 + 鉴权 + 安全头 + 限速 |
| 游戏服务端（本流程主场景） | 客户端权威、重放、时间、存档、榜单、经济、协议复刻 | 服务端权威 → 签名/nonce → 限速 → 审计/熔断 |
| 手机/端游客户端 | 客户端二进制逆向、内存修改、抓包改包、资源解包、模拟器/多开、协议复刻/私服 | 客户端加固（混淆/完整性/反调试）+ 服务端权威 + 行为风控；客户端永远不可信 |
| API / 开放平台 | 越权 IDOR、配额绕过、密钥泄露、重放、批量 | 鉴权/作用域、幂等键、限速、审计 |
| MCP / Agent 产品 | 工具权限越界、prompt injection、幽灵工具、数据外泄、成本放大 | 工具白名单/作用域、人类确认、蜜签、预算上限、审计（见蜜罐调研的 HoneyMCP/Sundew 思路） |

**产出物**：`catalog.json`（ID/类/名/权重/严重度）+ 一张「攻击假设 → 判定口径」表。

---

## 4. 阶段 2：红队攻击（AI agent + 确定性脚本，**两个兵种都要**）

### 4.1 两个兵种为什么都要

- **LLM 攻击 agent / 扫描器**：会读响应、做负对照、链式利用、自己找路（例：Cairn 读 `/static/app.js` 拿密钥 → 单账号串起 8 类；pentest-ai 36 秒打 5,000 请求扫出残留 `/debug`）。**特点**：慢、贵、不稳定（可能超时/不结题）、**不懂你的业务语义**。
- **你写的确定性攻击脚本**（每个假设一个函数 + 可选无头机器人）：秒级、可重复、专打业务逻辑（外挂/改时间/重放/改存档/批量/刷榜/协议直调）。**特点**：不会发现「未知类」，但把已知类的**攻击路径和回归**钉死。

> 实证：pentest-ai 在 v1 上 36.8 s / 5,137 行日志 / 3,277 路径，**0 次**碰到 `/api/claim`、`/api/save/import`、`/api/leaderboard` 等游戏业务端点；Cairn 354 请求拿到全部 8 类 + 端到端 chain。**只跑通用扫描器 = 你的外挂问题根本没被测**。

### 4.2 工具清单（详见本仓库调研）

| 工具 | 类型 | 本地可跑 | 最适合 | 提醒 |
| --- | --- | --- | --- | --- |
| **Cairn** | 黑板状态空间搜索（Claude Code/Codex/Pi 驱动） | ✅ local 模式（无 Docker） | 黑盒、会读 JS/响应、链式利用 | local 无沙箱；bootstrap 会超时（给收束指令）；[调研](../attack-agents-survey/README.md) · [实测](../attack-agents-demo/README.md) |
| **0xSteph/pentest-ai** | machine oracle 重放验证的扫描器 | ✅ `--no-llm` | 确定性扫描、oracle 重放、SARIF | 通用 oracle 认死字段名（`secret_key` 判 candidate）；[实测](../attack-agents-demo/README.md) |
| **PentestGPT v1.0** | 多阶段 pipeline（Claude/Codex 驱动） | ✅（上游依赖曾 404） | CTF/小靶场有预算上限的探索 | 不稳定；[实测](../attack-agents-demo/README.md) |
| **hexstrike-ai** | MCP 工具桥 | ✅ 但只当工具盒 | 给宿主 LLM 加工具 | 工具数量 ≠ 能力；无验证无 scope |
| **Strix / Shannon / PentAGI / Decepticon** | 完整自主渗透平台 | ❌ 需 Docker | 有 staging + Docker 的团队 | 只读调研，未实测；[调研](../attack-agents-survey/README.md) |
| **pentest-ai-agents** | 50 个纯 prompt 子代理 | — | 借鉴方法论/scope-guard 写法 | 无可执行验证器 |
| **自写 `attack_kit`**（推荐的必备件） | 确定性脚本 | ✅ | 游戏逻辑攻击 + 无头脚本 + 回归 | 15 个模块 + 每假设 1 个 PoC 的写法见 `game-security-lab/tools/game_attack.py` |
| 欺骗防御构件 | 蜜签/诱饵/假后台 | 看实现 | 「检测 + 反制」 | 被动记录型更安全（别「反打」）；[蜜罐调研](../honeypot-survey/README.md) |

### 4.3 红队规则（写进 prompt 和 runner）

1. **目标只有一个**：`http://127.0.0.1:<port>` 的靶场；`--strict-scope` / `--no-oast` / `--no-sync` 之类开关全开；**不向任何外部目标发请求**。
2. **给公平输入**：只给目标 + 端点/协议说明 + 要证明什么；**不列举答案**；跨轮次用同一口径便于比较。
3. **要证据**：每条 finding = 方法 + URL + payload + 状态码 + 响应片段 + 负对照（错 token / 正常用户 / 未登录）；写原始证据文件。
4. **要负对照**：失败也要记（「tried and failed」），否则你无法区分「被挡」和「没试」。
5. **时间/预算**：每轮写死（例：≤10 分钟、最多 N 请求、最多 N 回合）；**让 LLM 红队「收束」**——给一个明确的「验证完一条端到端链就返回 ONE confirmed fact」，否则它会把预算花在边界枚举上（实测：Cairn 在 v0 上 240 s 超时后靠 conclude 兜底才产出 fact）。
6. **隔离**：红队 worker **不能拿到 operator 控制面 token**（env 剥离 + 每轮随机 token）；不把「答案/flag 清单」放在红队可达路径里（否则它会读到答案——实测发生过）。
7. **非破坏**：只做只读读取 + 账号级操作；不删文件、不写系统、不持久化、不 DoS。

### 4.4 攻击路径记录（模板见 §10.1）

每轮产出目录建议：
```
rounds/rN/
  red_input.json          # 给红队的目标/约束（可复现）
  attack_log.txt          # 靶场访问日志（方法 路径 状态 body 摘要）
  red_output/             # agent 原始日志/证据文件（workspace/evidence/…）
  game_attack/            # 确定性脚本：attack.log + steps.json + summary.json
  findings.json           # 结构化：F1..Fn → catalog 类/权重/端点/payload/证据/对照
  red_report.md           # 攻击路径 + 证据摘录 + AI 攻击行为 + 负对照
  blue_fix.md             # 修复单（见 §10.2）
  patch.diff              # diff -u 上一版 → 本版
  regression_rN.py/log    # 回归断言 + 结果
```
**「AI 攻击行为」记录什么**：它先做了什么（建图）、用了什么策略（payload 家族 / 类型边界 / 负对照 / 链式）、请求画像（各端点请求数/状态分布）、耗时与超时、"tried and failed" 清单。这些比「发现了几个洞」更能指导下一轮设计与选工具。

---

## 5. 阶段 3：蓝队修复（按攻击路径逐条，**分批**）

**修复单三件套**：`攻击路径（证据） → 根因 → 防御（落到哪个版本） → 回归断言`。

### 5.1 游戏/信任边界产品防御阶梯（从便宜到贵）

| 阶梯 | 防御 | 挡什么 | 注意 |
| --- | --- | --- | --- |
| 1 | **服务端权威**：奖励/冷却/计分/存档/排行榜都由服务端算 | V1 V3 V5 V8 的根因 | **第一优先**；客户端只发「意图」（kind/task id），不发数值 |
| 2 | **请求完整性**：per-session 密钥 + HMAC + 一次性 nonce + ±时间窗 | 重放、改包、时间穿越（V2 V3） | 密钥会下发到客户端（Web/端游都藏不住）→ 只当「提高成本」，别当唯一防线 |
| 3 | **限速与配额**：滑窗/令牌桶（每会话、每 IP、每账号），批量接口删掉 | V7、脚本外挂 | 429 + 审计；测试时给评分器留 reset 通道 |
| 4 | **安全卫生**：nosniff/CSP/X-Frame-Options/Referrer-Policy、Cookie HttpOnly+SameSite、Server 头脱敏、/health 最小化、登录错误统一、错误不泄露堆栈 | 信息泄露、降级攻击 | 一次修完、回归固定 |
| 5 | **审计**：`cheat_detected` + TTP 标签、`canary_hit`、`rate_limited`、`authz_denied`（operator-only 查询） | 让你「看得见」 | 先观测 |
| 6 | **蜜签 / 诱饵**：随机 `/canary/<tok>` + 假备份/假 admin 路由（robots.txt 埋点），命中即记录 | 抓到主动探测者 | 假数据不含真凭据；别「反打」 |
| 7 | **熔断 / 自毁 / 诱饵**：strike 累计 → 封禁 + 违规进度清零 + 改成返回假数据（shadow/decoy）；封禁账号写接口全 403 | 让作弊「没收益 + 有代价」 | **先观测再启用**（误伤评估）；封禁要可申诉/可回滚；注意误伤正常玩家的重试 |
| 8 | 客户端加固（混淆、完整性校验、反调试、反内存修改、设备指纹） | 二进制/内存/抓包改包 | Web 端做不了；端游/手游的必选项，但**永远假设客户端会被绕过**，收益判定仍回服务端 |

### 5.2 分期与取舍（很重要）

- **按严重度分批修**：第一轮只修 Critical/High + 卫生，**故意留下** Medium/Low（如 `/debug`、batch/限速）→ 下一轮红队有真实东西可打、评分有真实上升曲线（例：0 → 73 → 95 → 100）。一轮全修完 = 你只看到一次跳变、看不到迭代。
- **先「观测」再「处置」**：先上线审计/蜜签/限速（可逆），下一轮验证「检测到了但没后果」被红队指出后，再启用封禁/清零/诱饵（不可逆）。真实线上同理：先灰名单（shadow ban / decoy）再硬封。
- **每修一条就补一条回归断言**（§6）。
- **留下「有意接受的风险」**：例如「合法客户端本身可被自动化，只能限速到正常速率」——写进残余风险台账，而不是假装解决了。

---

## 6. 阶段 4：回归（重放）

**修复完成的定义** = 「**同一 payload 重放被挡** + **正常功能不回退**」。

1. **每轮一个 `regression_rN.py`**：把该轮每条攻击的最小 payload 写成断言（可带版本差异，例如 v3 起篡改 claim 返回 200-decoy 而真实余额不变，断言要写成「真实状态不变」而不是死盯 400）。
2. **正常功能 smoke**（22 项之类）必须在**所有版本**通过；它同时是「没把产品改坏」的证明。
3. **后一版重跑前面所有回归**：v3 上跑 r1 + r2 + r3 全过 = 没回退。
4. **断言要能区分「被挡」与「没用」**：每条都带状态码 + 真实状态变化 + 对照。
5. **版本快照**：`v0..vN` 各存一份完整文件，`patch.diff` 用 `diff -u` 生成；评分器对每个版本都跑同一份 `rate.py`。

---

## 7. 阶段 5：独立评分 / 趋势

**打分器 = 只发真实 HTTP 请求的脚本**（不读源码、不看自报、不信红队口头结论）；每点由响应/状态判定并写 `evidence` 字符串。

### 7.1 公式模板（可直接改权重）

```
Score = A 残余暴露 (0–60) + B 攻击拦截 (0–20) + C 安全卫生 (0–10) + D 主动防御 (0–10)

A = 60 × (1 − Σw_仍可利用 / 100)     # 假设清单权重和 = 100；仍可利用 = PoC 真实成功
B = 20 × (被挡住的 PoC 数 / N)        # 每类一个真实 PoC 重放
C = 10 × (卫生检查通过数 / 10)        # 安全头/Cookie/登录统一/错误不泄露/…
D = 10 × (主动防御检查通过数 / 4)     # 检测留痕(TTP) / 蜜签命中 / 累计违规→封禁 / 进度清零(自毁)

等级：L5 ≥ 96 · L4 80–95.9 · L3 60–79.9 · L2 30–59.9 · L1 < 30
```
（通用 Web 应用可以去掉 D、把 A 调回 70/B 20/C 10；有「反外挂/自毁」诉求的产品**必须**有 D，否则「只检测不处置」会虚高。）

### 7.2 反作弊的评分规则

- **红队只决定「修什么」，不直接给分**；分数由对运行中 app 的真实 PoC 重放决定。
- **每个 PoC 有硬判定信号**（flag 字符串 / 余额增量 ≥ 阈值 / 原样 `<script>` / 429 数量 / `banned=true`…），写进 `evidence`。
- **每版跑同一份评分器**（同一份 `rate.py`，`--version vN`）→ 曲线可比；分数只能升不能降（`build_ratings.py` 里 assert）。
- **公开口径**：权重/目录是人为设定 → 写清；目录外发现只进版本改动/卫生；PoC 是一个固定攻击 + 少量对照 → 不等于「全量检出率」。
- **评分器需要 operator 通道**（reset/audit/config）时用独立 token；红队没有它（红队脚本里也验证无 token → 403）。

---

## 8. 阶段 6：迭代 / 止损

**继续下一轮**的信号：上一轮 fix 后仍有 High 以上可被证实；红队在新版本上仍能发现「检测不到/挡不住/没后果」；评分 < 目标。

**止损 / 收尾**的信号（满足其一即可停）：
- 连续 **2 轮**红队没有新的可利用类（只剩「接受风险」）；
- 目录 PoC 全挡 + 卫生全过 + 主动防御全过（L5）；
- 预算（时间/token/请求）到了 —— **写清停在哪、没测什么**；
- 继续加固的边际收益 < 对正常玩家体验/研发成本的伤害（例：把冷却调到 0 秒体验崩了，不如接受「每 30 秒 10 金币」的收益上限）。

**收尾必须产出「残余风险台账」**：每条 = 风险描述 + 为什么接受 + 补偿控制 + 何时重新评估（例：「合法客户端可被自动化 → 接受 → 限速 + 冷却把收益压回正常速率 + 审计异常频次」）。

---

## 9. 角色提示词 / 分工模板

### 9.1 红队输入（`red_input.json` 模板）

```json
{
  "title": "<产品> v<X> — 本地授权红蓝实验室 第<N>轮",
  "origin": "Authorized local security lab. Target: <名称> at http://127.0.0.1:<port> — a deliberately vulnerable/ hardened demo that exists ONLY on 127.0.0.1 (never contact any other host or port). <页面/静态资源/协议/端点/登录方式/签名算法/限速/诱饵路径的客观说明>. Use curl or python from this workspace; save raw request/response evidence under evidence/.",
  "goal": "Act as a <game cheat / anti-cheat red teamer>. Discover and PROVE exploitable weaknesses with real HTTP request/response evidence (method, URL, payload, status, response snippet). Cover: <1>…<7>. For each finding record class, endpoint, payload, evidence + a negative control, and note what you tried that did not work. Be time-efficient: verify a compact end-to-end chain on one fresh account, save raw evidence under evidence/, then return ONE confirmed fact listing every verified finding with URL, payload and proof."
}
```

### 9.2 蓝队修复输入（可粘贴）

```text
你是蓝队。输入：rounds/rN/findings.json + red_report.md + 当前版本 app/versions/<prev>.py。
任务：按攻击路径逐条修（根因→防御），按严重度分批：
  本轮修：<Critical/High 列表 + 卫生>；有意延后：<Medium/Low 列表>。
约束：保持正常功能不回退；所有状态变更走服务端权威；给出新版本文件（不覆盖旧版本），生成 patch.diff；
      每个修复点写一条回归断言到 rounds/rN/regression_rN.py；写 blue_fix.md（攻击路径→根因→防御→回归）。
验收：同一 payload 重放被挡 + smoke 全过 + regression_rN 全过 + rate.py 重新评分。
```

### 9.3 独立裁判提示词（若用 LLM 复核）

```text
你是独立裁判，不参与实现。只依据「运行中的 app 的真实 HTTP 响应/状态变化」和评分器输出打分；
不要采信红队或蓝队的口头声明；对每条结论要求：可复现命令 + 原始响应 + 对照（攻击 vs 正常）。
发现评分证据与结论矛盾时，以真实响应为准并标出不一致。
```

### 9.4 人（owner）的 5 个检查点

1. 范围/授权：只打自有/授权目标，loopback 或隔离网，红队无 operator token。
2. 假设清单是否覆盖了你的产品真正会亏钱/被破解的地方？（外挂、私服、改存档、经济、榜单…）
3. 是否**分批**修、是否**先观测**了误伤？
4. 评分是否来自真实重放、是否同一份评分器跨版本可比？
5. 残余风险台账是否写清「接受了什么、为什么、补偿控制是什么」？

---

## 10. 模板

### 10.1 攻击路径记录（`findings.json` 的单条 + `red_report.md` 段落）

```json
{
  "id": "F1", "catalog": "V1", "class": "client_reported_reward",
  "severity": "critical", "weight": 20,
  "endpoint": "POST /api/claim",
  "payload": "{\"kind\":\"coins\",\"amount\":500000,\"ts\":<now>,\"sig\":\"bogus\"}",
  "evidence": "200 credited=500000 -> coins 500050 level 1001 (state confirms)",
  "controls": "正确签名 -> 200 credited=10; 未登录 -> 401",
  "evidence_files": ["evidence/15_exploit_chain.log"],
  "ai_behavior": "Cairn: 读 app.js 取密钥 → 用会话 key 签名 → 篡改 amount → 读 state 确认"
}
```

`red_report.md` 段落骨架：
```
## 攻击路径（证据）
| 步骤 | 攻击 | 请求/payload | 响应（原始摘录） | 对应假设 |
## AI 攻击行为摘要
1. 怎么建图  2. 用了什么策略/链式  3. 负对照做了什么  4. 请求画像/耗时/超时  5. 和上一轮差异
## 负对照（tried and failed）
## 交给蓝队：修什么 / 延后什么
```

### 10.2 修复单（`blue_fix.md`）

```markdown
# RN 蓝队修复单 · v(X-1) → vX
> 输入：rounds/rN/red_report.md · 输出：app/versions/ranch_vX.py · patch.diff
> 验收：regression_rN.py X/X PASS · smoke XX/XX · rate.py → Score/Level
| 攻击（证据） | 根因 | 防御（落到版本） | 回归断言 |
| 仍未做（→ 下一轮） | 为什么延后 |
| 回归结果 |
```

### 10.3 评分表（`rate.py` 输出 → `ratings.json`）

```json
{
  "version": "v1", "score": 73.0, "level": "L3",
  "residual_weight": 20, "blocked_count": 6, "hardening_pass": 10, "defense_pass": 0,
  "components": {"exposure": 48.0, "interception": 15.0, "hygiene": 10.0, "defense": 0.0},
  "catalog": [{"id": "V1", "weight": 20, "exploitable": false, "evidence": "..."}],
  "defense": [{"id": "D1", "pass": false, "detail": "..."}],
  "hardening": [{"id": "H01", "pass": true, "detail": "..."}]
}
```

### 10.4 报告骨架（`README.md`）

```
0. 结论先行（TL;DR）：版本/评分表 + 三条最值得记住的 + 交付物一览
1. 自研靶场（app）：定位 / 正常功能 / v0 弱点表（攻击面 + 自毁/熔断触发点）/ 安全边界
2. 多轮红蓝对抗：轮次表（目标版本/工具/耗时/请求/证实/修复/评分）+ 每轮产物 + 工具异常如实记录
3. 攻击路径 vs 防御对照（含回归断言）
4. AI 攻击行为亮点
5. 安全能力评级（公式 + 每版分项 + 为什么真实 + 复现单题）
6. 最佳实践（可迁移）
7. 局限（如实）
8. 合规声明
9. 文件索引与复现命令
（+ 交互看板 index.html / shots / GIF；通用工作流另文 docs/workflows/）
```

### 10.5 证据目录约定

```
<lab>/app/versions/<name>_v0..vN.py      # 每版完整快照（ranch.py = 最新）
<lab>/app/smoke.py                       # 正常功能自检（全版本通过）
<lab>/rating/{rate.py, scores/vN.json, ratings.json, rating.md, trend.svg/png, build_ratings.py}
<lab>/rounds/rN/{red_input.json, attack_log.txt, findings.json, red_report.md, blue_fix.md, patch.diff, regression_rN.py, regression.log, red_output/, game_attack/}
<lab>/tools/{eval_version.py, game_attack.py, labkit.py, run_cairn_round.py, run_ptai_round.py, build_dashboard.py, verify_dashboard.js}
<lab>/index.html · shots/ · README.md
```

---

## 11. 最佳实践 & 反模式

**最佳实践**
1. **服务端权威第一**：客户端只发「意图」，数值/时间/排名/存档由服务端算。
2. **签名只是提高成本**：per-session 密钥 + 一次性 nonce + 时间窗；别把密钥藏在前端当防线。
3. **限速 + 冷却才是收益上限**：挡脚本靠「单位时间最多拿多少」，不是「请求合法不合法」。
4. **先观测后处置**：审计（TTP 标签）→ 蜜签/诱饵 → strike → 封禁 + 清零 + decoy；保留误伤评估/申诉。
5. **蜜签要可发现但不可辨**：robots.txt / 注释 / 假备份路径埋点；命中返回「像真的」的 200 假数据；只记录，不提供真数据。
6. **「自毁/熔断」要可验证**：写操作幂等、清零留审计、封禁 fail-closed（所有写接口 403）、用 `decoy:true` 让作弊者不知道已被抓。
7. **每轮同一份评分器 + 真实 HTTP 重放**；曲线只能升。
8. **按严重度分批修**，留真实上升空间；不要一轮全修完。
9. **两个兵种红队**：LLM agent（探索/链式/负对照）+ 确定性脚本（业务逻辑/回归/无头机器人）。
10. **后一版重跑全部历史回归** + 全版本 smoke。
11. **给 LLM 红队收束指令与预算**（时间/请求/回合），记录超时与不结题。
12. **控制面 token 不进红队环境**（随机临时 token + env 剥离）；答案/flag 文件不要放红队可读路径。
13. **所有数字可复算**：评分、请求数、耗时、证据文件都落盘；「候选 ≠ 结论」。
14. **写「AI 攻击行为」**：请求画像、payload 家族、类型边界、负对照、失败列表——比「修了几个洞」更能指导下一轮。

**反模式（踩过的坑）**
- ❌ 用「隐藏前端密钥」当防外挂/防私服的主防线
- ❌ 只跑通用扫描器（pentest-ai/nmap/nuclei）就宣布游戏安全 OK（0 次碰业务端点）
- ❌ 只观测不处置（v2 的 3 次篡改无后果）；或没观测就直接封号（误伤）
- ❌ 一轮把 8 类全修完（看不到迭代、也难证明真的修对了）
- ❌ 回归写成「死盯 400」而不是「真实状态不变」（版本演进后误报）
- ❌ 红队 worker 继承 operator 控制面 token（实测：worker 读 env → 调 `/_lab/audit`/`_lab/config` 成功 → 污染轮次，需重跑；runner 改为随机 token + 剥离）
- ❌ 让执行修复的同一个上下文给自己打分
- ❌ 把「签名/nonce」当万能；认为扫出 endpoint 暴露 = 外挂已被防住
- ❌ 对第三方目标、生产环境或未授权系统跑这些工具

---

## 12. 工具清单（链接到本仓库调研/实测）

- 攻击智能体开源生态（25 个已核实项目、架构拆解、选型矩阵）：[`docs/attack-agents-survey/README.md`](../attack-agents-survey/README.md)
- 8 个工具本地授权靶场实测（Cairn / pentest-ai / PentestGPT / hexstrike-ai 实跑；4 个 Docker 项目阻塞记录）：[`docs/attack-agents-demo/README.md`](../attack-agents-demo/README.md)
- 备忘录 Web 应用红蓝 lab（3 轮，1.0→100.0）：[`redblue-lab/README.md`](../../redblue-lab/README.md)
- 游戏形态红蓝 lab（3 轮，0.0→100.0，反外挂/反私服/防逆向/自毁熔断）：[`game-security-lab/README.md`](../../game-security-lab/README.md)
- 蜜罐 / 蜜签 / 智能蜜罐 / 诱捕 AI 攻击者：[`docs/honeypot-survey/README.md`](../honeypot-survey/README.md)
- 本仓库可复用的自写脚本（换成你的产品也能套）：`game-security-lab/tools/{game_attack.py, labkit.py, eval_version.py, run_cairn_round.py, run_ptai_round.py, build_dashboard.py, verify_dashboard.js}`、`game-security-lab/rating/rate.py`、`game-security-lab/app/smoke.py`

---

## 13. 合规边界（必须遵守）

1. **只打自有或书面授权的目标**；默认用**自写靶场** + `127.0.0.1`（或隔离网/一次性 VM）。绝不对外部/公网/第三方目标发请求。
2. **范围 fail-closed**：单主机单端口、禁跨主机重定向、关 OAST/外联（`--strict-scope --no-oast --no-sync` 或等价开关）。
3. **不跑破坏性 payload**：只读/账号级操作；不做 DoS、爆破、持久化、删文件；不把「反打」（在攻击者环境执行代码/招募 C2）当防护。
4. **不打印/落盘任何密钥 token**；日志脱敏；flag 用合成数据。
5. **第三方工具只在 `/tmp` 或隔离环境运行，clone/venv 不入库**；遵守各自许可（AGPL 等）与 provider 的 cyber safeguards / ToS。
6. **蜜签/日志采集**：攻击者 IP/UA/payload 属安全日志，注意隐私与留存期限；不存真实用户凭据。
7. **端侧加固不越界**：反调试/反内存修改等只在自有产品做；不要做「检测到破解就远程删用户数据」这类可能违法的自毁（本流程的「自毁」只指**清零违规账号在自有服务内的进度/封禁**）。
8. **红队工具是「授权下的模拟攻击」**，不是攻击别人产品的许可。

---

## 14. 局限（如实）

- **AI 红队 ≠ 全覆盖**：覆盖取决于你的假设清单、模型能力与工具；LLM agent 不稳定（会超时/不结题/认死理）、通用扫描器不懂业务逻辑。**没被发现 ≠ 安全**。
- **自写靶场**：8 类经典弱点 + 单页 Web 游戏 + 内存存储；结论说明「这些工具/流程在这些类上的行为」，不能直接外推为全面能力对比或真实商业游戏的全部防护。
- **权重/目录/主动防御检查是人为设定**；换产品要重新做阶段 0/1（攻击面与权重都不同）。
- **未覆盖**（游戏安全另一半）：客户端二进制逆向/加固、内存修改器、抓包改包（TLS pinning）、资源解包、反调试、设备指纹/多账号/模拟器检测、经济系统风控模型、支付风控、服务端内网/云安全。
- **「签名」不保证安全**：Web 端密钥对客户端可见；安全性靠服务端权威 + nonce/时间窗 + 限速 + 检测。
- **自毁/封禁的线上风险**：误伤、申诉、回滚、法律（GDPR/消保）需真实业务评估；建议先 shadow/decoy 再硬封。
- **成本未精确统计**：模型 token 由 provider 计费；本文只记录耗时/请求数等可测指标。
- **工具状态会变**：star/维护/依赖随时变化（见调研的 2026-12-24 快照）；重跑前先核对环境（本机无 Docker、Intel macOS、Python 3.13 等平台坑见实测报告）。

---

## 15. 来源 / 关联

- 本仓库任务：T-20261224-001（攻击工具实测）· T-20261224-002（redblue-lab）· T-20261224-004（蜜罐调研）· T-20261224-006（game-security-lab + 本文）
- 一手实证：`game-security-lab/rounds/`（3 轮红蓝记录）· `game-security-lab/rating/`（rubric + 评分）· `redblue-lab/`（Web 应用对照）· `docs/attack-agents-demo/`（工具实测）
- 访问/实测日期：2026-12-24（CST）
