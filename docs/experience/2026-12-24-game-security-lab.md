# 2026-12-24 · 游戏安全红蓝实验室：自研游戏 Cloud Ranch × 开源攻击工具 3 轮「外挂→加固→自毁熔断→评级」（T-20261224-006）

> 来源：用户飞书「我当前就是一个游戏开发者，希望有一些安全措施，让攻击者比较难逆向/破解我的游戏（例如做外挂或私服）……过程中能发现他们这些问题，然后让程序可以自毁……看开源项目能否做安全攻防对抗，怎么从防护弱变成防护强，把相关工作流整理放到 GitHub 方便其他项目参考」。
> 产出：`game-security-lab/`（自研游戏靶场 app v0–v3 + 3 轮红蓝记录 + rating 评分器/趋势图 + `index.html` 看板 + `shots/`）· 通用工作流 `docs/workflows/ai-security-offense-defense.md`。
> 约束：只打 127.0.0.1 自建靶场；不对外；不打印 token；不装 Docker；第三方 clone 只在 `/tmp` 不入库。

## 数字（全部真实、可复核）

- **自研游戏 Cloud Ranch 云端牧场**（Python 标准库 `http.server` + 单页 HTML/JS，只绑 127.0.0.1）：放置点击类（游客/账号登录、金币/钻石/等级/背包、收获、每日任务、排行榜、存档、`/health`）。v0 故意植入 **8 类游戏作弊弱点**（客户端自报奖励 20 / 重放无签名 15 / 客户端时间 15 / JS 明文密钥 15 / 本地存档可改 10 / debug 泄露 10 / batch 无限速 10 / 排行榜自报 5 = 100）+ 10 项卫生 + **4 项主动防御**（检测留痕/蜜签/熔断封禁/进度清零自毁）。`smoke.py` 22/22（v0–v3 全过）。
- **3 轮红蓝**：
  - **R1**（Cairn 0.2.1 local + 自写 `game_attack.py`，311.9 s / 354 请求 / 28 证据文件 / 7 probe 脚本）→ **8/8 类全证实** + 端到端 exploit chain + 边界（负数/字符串 amount、未知 kind）+ 用户枚举等卫生问题 → 蓝队 v1（服务端权威 + per-session HMAC + 一次性 nonce + ts±60s + task 冷却 + 去静态密钥 + 存档/排行榜/管理员加固 + 全套卫生；**延后** `/debug` 与 batch/限速）。
  - **R2**（pentest-ai 1.6.3 `--no-llm --intensity aggressive`，36.8 s / 5,137 访问日志行 / 3,277 路径 → 7 candidate / **0 VERIFIED**，4 条指向残留 `/debug`、0 次碰游戏业务端点；+ game_attack：A6 `/debug`、A7 batch/无限速 成功）→ 蓝队 v2（删 `/debug`、删 batch、30 req/10 s 滑窗限速、审计 `cheat_detected`(TTP)/`canary_hit`/`rate_limited`、蜜签 `/canary/<tok>` + 备份诱饵——**只观测不处置**）。
  - **R3**（Cairn 0.2.1 local **completed** 312.9 s / 279 请求 / 143 证据文件 + pentest-ai 167.5 s / 493 行 / 61×429 / 3 candidate / 0 verified + game_attack 对 v2）→ 8 类目录 PoC 全挡；缺口转向「防守方做错了什么」：**H1 检测无后果**（9 个作弊信号后合法 claim 仍 200、banned=false；A12 3 次篡改照常玩）· **H2 限速按 `cr_sid` 计桶 → 换新游客会话即重置** · **H3 诱饵自曝（`note:"decoy"`）且无处置** · **H4 `task` 字段被忽略** → 蓝队 v3（**3-strike 熔断封禁 + 违规进度清零（自毁）+ 篡改 claim 回 decoy 假数据 + 蜜签命中 +3 strikes 立即封禁 + 限速按 client IP + 诱饵去自曝 + task id 校验 + 封禁账号写接口 403**）。
- **评级（0–100 = 60 残余暴露 + 20 攻击拦截 + 10 卫生 + 10 主动防御）**：**v0 0.0 (L1) → v1 73.0 (L3) → v2 95.0 (L4) → v3 100.0 (L5)**；每个点由 `rating/rate.py` 对运行中的 app 发真实 HTTP 重放判定（8 PoC + 10 卫生 + 4 主动防御）。
- **回归**：r1 19 条 / r2 12 条 / r3 10 条；v3 上 19+12+10 全过，v2 上 19+12 全过。

## 8 条可复用结论

1. **服务端权威是游戏安全第一根因修复**：v0 的 8 类里 5 类（自报 amount、客户端时间、存档、排行榜、批量）都是「服务端相信客户端」。v1 让客户端只发「意图」（kind/task id），奖励/冷却/计分/存档全部服务端算 → 分数 0 → 73。
2. **签名/nonce 挡不住脚本，只能提高成本**：v1 有 per-session HMAC + 一次性 nonce + 时间窗，但登录就下发 `session_key`（Web 端藏不住）。无头外挂脚本 A9 在 v0 12/12 收成 → v1 只能收 1 次（其余冷却/400）→ v2 加 30 req/10 s 限速。**收益上限靠「服务端冷却 + 限速 + 检测」，不是靠「请求合法」**。
3. **检测 ≠ 处置，要有熔断/自毁**：v2 已能审计 `cheat_detected` + 蜜签，但 R3 实测「3 次篡改后 banned=false、下一个合法 claim 照样 200」。v3 才上 strike → 封禁 + 进度清零（自毁）+ **decoy 假数据**（200 假 credited、不落库）+ 蜜签 +3 strikes 立即封禁。用户要的「发现作弊 → 程序自毁」落地为：清零违规账号在自有服务内的进度 + 封禁 + 影子诱饵；**不做**「反打/远程删数据」。
4. **通用扫描器不懂游戏逻辑**：pentest-ai 36.8 s / 5,137 行日志只扫出残留 `/debug`（`data_exposure` oracle 不认 `secret_key` → 0 VERIFIED / 7 candidate，与 T-002 R3 同款 abstain）；**0 次**碰 claim/task/batch/save/leaderboard。游戏外挂必须靠游戏特化脚本 / 懂业务的 agent。
5. **两个兵种的红队 + 分批修复**：Cairn（会读 JS/响应、链式利用、主动负对照）发现「修什么」；确定性 `game_attack.py`（15 模块 + 无头机器人）钉死每条攻击路径与回归。按严重度分批（R1 只修 Critical/High+卫生、留 `/debug` 与 batch 给 R2；R2 只观测、把「无后果」留给 R3）让曲线三次真实上升：0 → 73 → 95 → 100。
6. **先观测再熔断**：v2 只审计/蜜签/限速不封号（评估误伤）；R3 红队确认「检测无后果」后才在 v3 启用不可逆的封禁/清零。线上同理：先 shadow/decoy，再硬封，并保留误伤评估/申诉。
7. **红队环境本身要隔离（踩坑）**：R3 首跑时 Cairn worker 继承了 shell 里的 `GAMELAB_LAB_TOKEN` → 读到 operator token → 调通 `/_lab/config`、`/_lab/audit`，且当时 v2 进程里还带着一个刚发现的 WebCrypto 签名 key 编码 bug（JS 用 hex 解码、服务端用 hex 字符串的 UTF-8 字节）→ 该轮被污染。修复：runner 改为**每轮随机临时 token + 从红队 env 剥离**（只给 app 进程），并统一 HMAC key 约定；重跑 R3 得到干净结果。**教训：控制面 token 不能出现在红队可读环境里；「答案」也别放红队可达路径（T-002 已踩过）。**
8. **WebCrypto 细节**：`crypto.subtle` 在 `http://127.0.0.1`（安全上下文）可用，但 HMAC key 编码要与服务端/评分脚本对齐（这次是 hex 字符串按 UTF-8 字节当 key，不是 hex 解码）；用真浏览器（Playwright 截图）跑一遍正常流程才能发现。

## 验证

- 评分 `rating/scores/v0..v3.json` + `ratings.json`（`build_ratings.py` 校验四项分量之和 = score、单调不降）；趋势 `rating/trend.svg` / `trend.png`。
- `index.html` Playwright 自检 `shots/verification.json` → **pass: true**（file://、0 console error/warning、0 外部请求、1440/390 无溢出、6 tab、主题切换、表格行数 4/3/10/14/4/8/4）；截图 01–07 + `game-v3-1440.png`（真浏览器正常玩法：50 → 60 金币，无错误）+ `demo.gif`。
- 只打 `127.0.0.1:8791`（及测试端口 8795–8798）；Cairn/ptai 请求全部回环；未打印 token。

## 关联

- 主文档：`game-security-lab/README.md` · 评分：`game-security-lab/rating/rating.md` · 逐轮：`game-security-lab/rounds/r1..r3/`
- **通用工作流**：`docs/workflows/ai-security-offense-defense.md`（可复用到任何产品/游戏）
- 同族：`2026-12-24-redblue-lab.md`（Notebook Web 应用 3 轮）· `2026-12-24-honeypot-survey.md`（蜜罐/蜜签/诱捕 AI 攻击者）· `docs/attack-agents-demo/README.md`（工具实测）
- 任务台账：`docs/task-plans/research-docs.md`（T-20261224-006）
