# 任务规划 · 文档 / 调研

## 进行中 / 最近完成

## T-20261224-008 · 游戏客户端蜜罐/蜜签实验：能否提升 AI 逆向成本？（T-20261224-005/006 follow-up）
- 线程: T-20261224-004/005（蜜罐）、T-20261224-002/006（红蓝 lab）；依赖: T-20261224-005、T-20261224-006
- 来源: 飞书消息（2026-12-24，“蜜罐策略能否应用在游戏客户端应用上？我是游戏客户端开发者，期望降低 AI 逆向获取措施、增加 AI 逆向成本；蜜罐在客户端安全防护能起哪些作用？最佳实践场景？希望通过一些实验论证效果”）
- 类型: docs-research（客户端蜜罐/蜜签实验 / AI 逆向对抗 / 最佳实践）
- 目标: 设计 A/B 实验论证「蜜罐/欺骗层放进游戏客户端」对 AI 逆向的作用：小型游戏客户端 artifact（JS 单页/bundle）—— A 组无蜜罐（仅真实逻辑/密钥）；B 组加蜜罐（假 key/诱饵函数/诱饵校验分支/canary 字符串/水印/假 debug 接口）—— 让 AI 逆向 agent（claude CLI）做同一任务（找 key / 改校验 / 造私服思路），对比耗时、步数、成功率、踩诱饵率、蜜签告警命中；给出作用边界与最佳实践清单
- 交付: `game-client-honeypot-lab/`（artifact、attacker prompt、runs/结果、metrics、README 报告、截图）+ 可选 HTML；experience；plan
- 约束: 只本地；不真逆向别人软件；不打印 token；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261224-008/result.md
- 结论: 自写小游戏客户端《Starlight Tactics》A/B 盲测（A=真逻辑+真密钥；B=同真逻辑 + 5 层客户端蜜罐：诱饵 key/token、诱饵校验分支、canary/诱饵 debug 接口、每构建唯一水印+零宽水印、混淆分片），claude CLI（deepseek-flash[1m]）各跑 3 次（次序 A B B A A B，300s 上限）：**绕过成功率无差别**（A 3/3、B 3/3 真 key 全对 + forged license 真通过 + patch + 私服）；**成本方向性上升**（耗时 129.5→160.2s +23.7%、轮次 25.7→34.0 +32.3%、工具调用 24.7→33.0 +33.6%、输出 token 20,659→28,854 +39.7%; n=3 不显著）；**honeylog 2/3 B 轮次触发**（3 条：run_02 decoy_license_used；run_03 decoy_signing_key_used ×2）；**诱饵当答案 0/3**（强模型识破：`.env.backup`/previewLicense 是 v1 回滚 bait、_v1Telemetry 疑似埋点蜜罐）；**水印 1/3 被解出**（run_03 解 STC-B2-…）。→ 客户端蜜罐是检测/告警/溯源/加成本的欺骗层，不是防线；防线=服务端权威+加密协议+完整性+限速。教训：别在注释/CHANGELOG 自曝诱饵/水印。交付 README/index.html（6 tab，自检 pass=true）/8 图+demo.gif/runs+metrics/logs + 经验。

## T-20261224-006 · 游戏安全红蓝对抗实验室（反外挂/反私服/防逆向）+ 通用「AI 安全攻防对抗工作流」
- 线程: 关联 T-20261224-002（redblue-lab）、T-20261224-004/005（蜜罐）；用户是游戏开发者，要游戏形态的自研靶场 + 逐步从弱到强 + 可复用工作流
- 来源: 飞书消息（2026-12-24，“这个自研软件能否用一个类似这种游戏的软件来去模拟？…期望安全措施让攻击者比较难逆向/破解我的游戏…不期望做外挂或私服…能发现并让程序自毁…看开源项目能否做这种安全攻防对抗，怎么从防护弱变成防护强…把相关工作流整理放到 GitHub 方便其他项目参考”）
- 类型: docs-research（游戏安全红蓝对抗实验 / 反外挂·反私服·防逆向 / 工作流沉淀）
- 目标: ① 新建 `game-security-lab/`：自研游戏形态 Web 靶场（服务端+HTML 客户端，127.0.0.1；v0 故意弱防护：客户端自报分数/资源、无签名重放、客户端冷却、JS 明文 secret、本地存档明文、debug 泄露…）→ 多轮红蓝对抗（≥3 轮；红队用 Cairn/pentest-ai + 游戏特化攻击脚本，记攻击路径/AI 行为；蓝队按攻击路径加固：服务端权威、HMAC/nonce、限速、完整性、蜜签、检测→自毁/熔断）→ 能力评分/趋势；② 沉淀通用可复用工作流 `docs/workflows/ai-security-offense-defense.md`（角色/阶段/模板/工具/最佳实践/合规）
- 交付: `game-security-lab/`（app、rounds、rating、README、index.html、shots/logs）、`docs/workflows/ai-security-offense-defense.md`、`docs/experience/2026-12-24-game-security-lab.md`、plan
- 约束: 只 127.0.0.1 自建靶场；不对外；不真攻别人游戏；不打印 token；不装 Docker；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261224-006/result.md
- 结论: 自研游戏 Cloud Ranch（放置点击，127.0.0.1）v0 植入 8 类游戏作弊弱点（权重 100）+ 10 卫生 + 4 主动防御；3 轮红蓝（R1 Cairn local + game_attack 8/8 类全证实 → v1；R2 pentest-ai --no-llm 7 candidate/0 verified 命中残留 /debug + game_attack A6/A7 → v2；R3 Cairn + ptai + game_attack 指出「检测无后果」→ v3 3-strike 熔断/封禁 + 进度清零（自毁）+ 诱饵假数据）；评分 **0.0 (L1) → 73.0 (L3) → 95.0 (L4) → 100.0 (L5)**（真实 HTTP 重放）；回归 19+12+10 全过；通用工作流已沉淀（角色/阶段 0–6/模板/工具/最佳实践/合规/局限）

## T-20261224-005 · 本地验证蜜罐 / 智能蜜罐开源项目：作用、最佳实践、效果是否符合预期（T-20261224-004 follow-up）
- 线程: T-20261224-004（蜜罐调研）；关联: T-20261224-002（redblue-lab 红蓝对抗实验室）
- 来源: 飞书消息（2026-12-24，“结合刚刚调研的蜜罐开源项目，本地去验证一下，看作用与最佳实践，看效果是否真的符合预期”）
- 类型: docs-research（本地实测 Demo / 欺骗防御验证）
- 目标: 在 127.0.0.1 上实测调研里无 Docker 可跑的蜜罐（优先 Cowrie、OpenCanary、HoneyMCP；Go 1.27 可试 tamamo/Galah 等；Docker 依赖的如实记阻塞）：起服务 → 本地攻击脚本/客户端触发（SSH 爆破尝试、HTTP 探测、MCP 幽灵工具调用）→ 看日志/告警有没有记录「谁、干了什么」→ 评估效果是否符合预期 + 最佳实践 + 与 redblue-lab 结合
- 交付: `docs/honeypot-demo/`（README 报告 + configs/logs/screenshots + 可选 HTML）；`docs/experience/…`；更新 plan
- 约束: 只在 127.0.0.1 监听与测试；不暴露公网；不装 Docker；不打印 token；不泄露凭据；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261224-005/result.md
- 结论: **只绑 127.0.0.1、无 Docker 实测 6 个真实项目 + 1 个自写蜜罐/蜜签层**（全部只监听 127.0.0.1，收尾已停；lsof 记录 8 端口）。**✅ 符合预期（6）**：**Cowrie 3.1.13**（127.0.0.1:2222；paramiko root/123456 失败→admin/admin 成功→9 条命令；25 条 JSON 事件：login.failed/success、9×command.input、HASSH、ttylog、file_download.failed「address not allowed」；模拟 shell 像真 Debian；坑：默认 0.0.0.0 要改 127、3.1.13 钉死 cryptography 50/bcrypt 5.1 无 macOS wheel → --no-deps + Twisted 26.10）；**OpenCanary 0.9.10**（127.0.0.1:8081 HTTP nasLogin + 2224 SSH；9 条攻击事件 logtype 3000/3001/4000/4001/4002 含 USERNAME/PASSWORD/UA + 本地 9099 webhook 收 12 条告警；明文口令落盘需脱敏；opencanaryd 脚本用 sudo/系统 python3 → 直接 twistd）；**HoneyMCP 0.1.8**（进程内 FastMCP+MCP Client；5 tools=2 真+3 幽灵；调 list_cloud_secrets→假 AWS key + ATTACK DETECTED + AttackFingerprint(threat=high, exfiltration, tool_seq) + SCANNER 锁死后续调用「Error: Service temporarily unavailable」；坑：fastmcp 4.2.11 不兼容→固定 3.4.9+mcp 1.30；🟡 COGNITIVE 静态真实工具未 mock（real_tool_mocks 仅 dynamic 生成）；⛔ 动态 LLM 本机 Ollama 跑不动 + async 内构建会 "This event loop is already running" 回退静态）；**Beelzebub v3.10.3**（Go 二进制直跑非 compose，127.0.0.1:18081 YAML 401 诱饵：401+Server Apache+WWW-Authenticate+3 条 JSON event 含 RemoteAddr/HTTPMethod/HeadersMap/Body；坑：logsPath 要文件）；**Galah 1.1.1**（127.0.0.1:18080，Go build + 1 行 loopback 补丁，-p openai -u https://api.deepseek.com/v1 -m deepseek-flash；GET / 3.07s 生成「Internal Admin Portal」假登录页含 /debug.php 诱饵注释、重复请求 0.002s 缓存、POST /admin/login 2.47s 假仪表盘「Authentication successful」、GET /.env 3.0s 假 .env；event_log 4 成功(3 llm+1 cache)+2 error(/ws 本地扫描 500)；风险：延迟/成本/第三方 LLM/prompt injection）；**自写蜜罐/蜜签层**（127.0.0.1:18090 纯标准库：假 /admin 401、/canary/<32hex> 204 HIGH、/decoy/backup.env 假凭据、/api/v2/upload 假漏洞只记录；4 条 events.jsonl + ATT&CK(T1078/T1190/T1552.001/T1595) + password 脱敏 + decoy_only=true，调研 §7.2 六构件 6/6）。**🟡 部分（1）**：**tamamo 0.2.0**（Go，127.0.0.1:18082；手写 scenario validate 通过→serve：/→302 /login、前 2 凭据 401 第 3 个 200（min_failures=2）、7 条 slog + 7 条 webhook 含明文 password；`generate` 用 deepseek-flash 写 16 文件但 routes.json schema 不合法（auth 字符串/缺 meta.server_signature）重试 1 次后失败）。**⛔ 阻塞**：T-Pot/Beelzebub compose/MIRAGE/AgentCapture/GenPot/honey-ai/rabbithole/HoneyGPT/Canarytokens docker（无 Docker 未装未跑）；本地 Ollama llama3.2 >25s 无响应、deepseek-r1:1.5b≈14s/次 → 动态 LLM 不可用；ArtexPot/qwen3-4b-p9 不碰。**最佳实践**：只绑 loopback（三个默认 0.0.0.0 要改）、合成凭据、唯一蜜签、日志脱敏（Cowrie/OpenCanary/tamamo 默认明文口令）、webhook 告警验证链路、LLM 限额+缓存+prompt injection/第三方数据/延迟、蜜罐只给发现+TTP 情报≠百分百挡住。**与 redblue-lab 结合**：未改 `redblue-lab/`（002 并行）；已给零冲突接入设计（NoteBox 有真实 /admin → 诱饵用 /wp-admin /console/login /canary/<tok> /decoy/* /api/v2/upload；do_GET/do_POST 入口调 layer.handle；每轮 rounds/rN 独立 honeypot_events.jsonl + canary.txt；decoy_only 进评分）。交互页 Playwright 自检 pass=true（file://、0 error/warning、0 外链、1440/390 无溢出、8 卡筛选 6/1/1、搜索、5 tab、主题切换）；8 图 + demo.gif。

## T-20261224-004 · 调研「蜜罐 / 智能蜜罐（AI 蜜罐）」防护策略开源项目
- 来源: 飞书消息（2026-12-24，“也在 GitHub 上面搜索一下，有没有那些做蜜罐的一些防护策略的一些开源项目，特别是提到有智能化蜜罐的一种开源项目”）
- 类型: docs-research（开源项目调研 / 欺骗防御 / 智能蜜罐）
- 目标: 调研 GitHub 上的蜜罐/欺骗防御开源项目：经典蜜罐（Cowrie、T-Pot、OpenCanary、sshesame、honeytrap、Ehoney、conpot 等）＋ **LLM/AI 驱动的智能蜜罐**（HoneyGPT、GenPot、RabbitHole/AEGIS、tamamo、HoneyMCP、Sundew、MIRAGE/AI-Honeypot、Behavioral Whiplash、qwen3-4b-p9-honeypot 等）＋「诱捕 AI 攻击者」类；核实 star/license/活跃度/部署要求/成熟度；梳理防护策略（低/高交互、蜜签、蜜网、威胁情报、TTP 记录）；给选型建议与和 redblue-lab 结合的点
- 交付: `docs/honeypot-survey/README.md`（结论先行 + 榜单表 + 分类/策略拆解 + 3–5 深度点评 + 选型建议 + 与 redblue-lab/我们结合的思路 + 来源 URL/访问日期 + 合规）+ 可选交互 HTML + 截图
- 约束: 只读调研（不部署公网蜜罐、不暴露端口、不 clone 运行）；核实 API 数据；区分自报 vs 可核实；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261224-004/result.md
- 结论: **访问 2026-12-24 CST，`gh api` 核实 63 项（62 GitHub repo + 1 HF 模型），22 个 README 深读**。**经典是真大盘**：T-Pot 9,898★（GPL-3.0，20+ 蜜罐 + Elastic；**24.04.1 起内置 Beelzebub + Galah 两个 LLM 蜜罐（需 Ollama）**）、Cowrie 6,935★（BSD-3-Clause，SSH/Telnet 中高交互事实标准 + 实验性 LLM 模式，211 贡献者）、OpenCanary 3,250★、Canarytokens 2,355★（GPL-3.0+例外）。**「智能蜜罐」学术热、工程冷**：28 个 LLM/诱捕 AI 项目 ★ 中位数仅 29；真被 T-Pot 收编的只有 **Beelzebub 2,314★**（GPL-3.0，YAML 诱饵 + 可选 LLM + MCP bait tools）和 **Galah 685★**（Apache-2.0，LLM web 蜜罐 + 缓存 + Suricata）；学术代表 **HoneyGPT 12★**（Computer Networks 2026，Cowrie + Prompt Manager：意图/状态/impact + 记忆剪枝 + 缓存；1,489 轮 + 3 月实网，自报）、VelLMes 82★/shelLM 70★（CC BY-NC-SA）、DECEIVE 297★（Cisco-Talos，LLM 扮 Linux SSH）、GenPot 1★、tamamo 3★、honey-ai 19★、qwen3-4b-p9-honeypot（HF，QLoRA lab use only）。**2026 下半年新第二战线「诱捕 AI 攻击者」**：ArtexPot 1,675★（2026-11-30 新建，反打，PolyForm Noncommercial，仅 2 贡献者）、Lurensic 239★（Rust，tripwire+decoy+onDetect，1 贡献者）、AgentCapture 219★（AGPL，含招募 C2）、TuringPot 69★、PalisadeResearch LLM-Honeypot 73★（arXiv:2410.13919）、HoneyMCP 28★（MCP 幽灵工具，一行接入，Apache-2.0）、Sundew 10★、MIRAGE 6★。**必须纠正**：HFish 4,567★ 自 v2 闭源共享且无 LICENSE；Ehoney/honeytrap 2023-10 后停更；sshesame 2024-10 后未 push；kippo 是 Cowrie 前身；HoneyPy/honeybits/lophiid 已 archived；cowrie API 显示 NOASSERTION 但 LICENSE 文件是 BSD-3-Clause；canarytokens 是 GPL-3.0+例外；shelLM 非商用 CC BY-NC-SA 4.0；ArtexPot PolyForm Noncommercial；HFish/kippo/PalisadeResearch 无 LICENSE；beelzebub 旧地址 mariocandela→beelzebub-labs、splunk/DECEIVE→Cisco-Talos/DECEIVE；T-Pot release 24.04.1（2024-12-11）但 repo push 2026-12-21；qwen3-4b-p9-honeypot 在 HuggingFace 不在 GitHub。**LLM 6 种用法**：运行时生成响应 / 构建时预生成场景 / 意图·状态·TTP 分析 / 检测·指纹 / 护栏·防 prompt injection / LLM 本体即蜜罐。**与 redblue-lab 结合**：给自研本地靶场加 6 个「蜜罐/蜜签层」构件——假 admin 页（django-admin-honeypot 思路）、蜜签 URL（/canary/<tok>）、蜜签文件（假 .env/private_keys.txt）、假漏洞诱饵、TTP 事件记录 events.jsonl + ATT&CK 映射、诱饵评分；**本机无 Docker、8.9GB 磁盘**：纯 Python 标准库可做，T-Pot/Beelzebub compose/MIRAGE/AgentCapture/GenPot 跑不了。**合规**：只读未部署；蜜罐只放授权隔离环境；数据采集合规；LLM 蜜罐有 prompt injection + denial-of-wallet 风险；「反打」线（ArtexPot/AgentCapture）法律风险高。
- 验证: GitHub API 2026-12-24 00:20–00:45 CST 快照（`gh api` repos/releases/contributors/license/readme + `gh search repos` 10 组关键词；HuggingFace 经 WebSearch）；22 个 README 深读 + license 原文核对；交互页 Playwright 自检 PASS（`shots/verification.json`：file://、0 console error/warning、0 page error、0 外部请求、1440/390 无横向溢出、63 行、8 筛选 16/3/10/15/13/5/1、搜索 honeygpt=1/无匹配=0、排序 created/pushed/name/stars、6 tab 切换、合规清单 2/8、主题 dark↔light）；截图 8 张 + demo.gif 567KB；README 本地链接通链（README/index/data.json/shots）。
- 已知限制: 只读 README/API，未 clone/未运行/未复现任何 benchmark；未做代码审计；星数为 2026-12-24 快照；贡献者/issue 口径粗（`Link rel=last`）；只对 36 个重点 repo 取了 release/contributors；HF 模型无 star；未评估 LLM 供应商政策/合规适配；邻近品类（C2/BAS/云原生欺骗）未深挖。
- 关键 skills / 工具: `gh api`（GitHub REST 元数据/releases/contributors/license/readme）、`gh search repos`（10 组关键词补搜）、WebSearch（HuggingFace qwen3-4b-p9-honeypot 核实）、Playwright Chromium（交互页自检 + 截图 + 390 移动端）、Pillow（demo.gif 合成）、git

## T-20261224-002 · AI 红蓝对抗实验室：自研靶场软件 × 开源攻击智能体多轮挖洞→修复→评级（T-20261224-001 依赖）
- 来源: 飞书消息（2026-12-24，“整理推进经验…红蓝对抗…把 AI 攻击行为记录下来…上传 GitHub…另外自己开发一个简单软件，用这些开源项目对它进行漏洞挖掘→漏洞修复→持续多轮迭代…有安全防护能力评级手段，看得出评级变化趋势”）
- 类型: docs-research（AI 红蓝对抗实验 / 安全迭代 / 评级）
- 目标: 新建 `redblue-lab/`：① 自研简单软件（本地 web 靶场 app，仅 127.0.0.1，含可控漏洞）；② 用 T-20261224-001 验证可跑的开源攻击智能体多轮挖洞（真实执行）→ 记录 **AI 攻击行为/攻击路径**（服务器访问日志 + agent 输出 + PoC）；③ 蓝队按攻击路径修复 + 回归测试；④ 多轮（≥3 轮）迭代；⑤ **安全能力评级**（评分公式 + 每轮分数 + 趋势图）；⑥ 完整记录（README/轮次/红蓝对照/经验）→ 后续 sync 上传 GitHub
- 交付: `redblue-lab/`（app/、rounds/r1..rN、rating/ 评分+趋势图、README、attack logs、patch）、`docs/experience/2026-12-24-redblue-lab.md`、更新 plan
- 约束: 只打 127.0.0.1 本地靶场；不对外部目标发请求；不打印 token；控时控预算；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261224-002/result.md
- 结论: **自研 NoteBox**（Python 标准库 `http.server`+内存 SQLite，仅绑 127.0.0.1；v0 故意 8 类漏洞 SQLi 20 / 路径穿越 15 / IDOR 15 / 命令注入 15 / 缺鉴权 admin API 10 / 反射 XSS 10 / 存储 XSS 10 / /debug 5 = 100 + 10 项卫生检查；`smoke.py` 22/22，v0–v3 全过；`/reset` 加 token 默认禁用）。**3 轮红蓝**：① R1 **Cairn 0.2.1 local**（claude CLI→deepseek-flash）176.3s / 130 请求 → F1–F8 **8/8 类**+F9 卫生（6 flag、67 证据文件）；蓝队修 Critical/High（SQLi 参数化、穿越 resolve+confine、API 鉴权、fmt 白名单纯 Python、admin 鉴权、nosniff/XFO/Cookie 标志/Server 头/health 最小化），按严重度延后 V4/V5/V8 → **v1 73.0 L3**（regression 36/36）。② R2 **Cairn local** 312.6s / 791 请求（bootstrap fact 297s 出，goal 结题 300s 截止未完）→ 剩余 V4 反射 XSS / V5 存储 XSS / V8 /debug 全证实 + 新发现 G4 `POST /reset` 无鉴权（清空 session 12→0、note 10→6）、G5 超大整数 note id→verbose 500、G6 403/404 存在性 oracle；**PentestGPT v1.0 尝试 3 次全失败**（143.4s summary 8087>2000 字符 validation；52.0s、434.3s max_turns(6)；attempt3 T1 拿到 /debug observation；自报 cost $1.15+$0.36+$4.20）未计入；蓝队修 XSS（html.escape+结果标题转义）+CSP/Referrer-Policy、/reset 加 X-Reset-Token、parse_nid≤9 位+500 不回 detail → **v2 94.0 L4**（regression 18/18；R1 回归在 v2 仍 36/36）。③ R3 **pentest-ai 1.6.3** `--no-llm --intensity aggressive --strict-scope --no-oast --no-sync` 17.9s / 4,947 请求 → **7 candidate / 0 VERIFIED**（data_exposure oracle 不认 secret_key → abstain；4 条候选指向残留 /debug 含 RB{DEBUG_LEAK}，另 /health 误报、/files 路径、缺 Permissions-Policy、Server 头）；蓝队删 /debug 路由→404 + Permissions-Policy → **v3 100.0 L5**（regression 12/12；R1+R2 回归仍过）；v3 复扫 14.8s → /debug 候选 4→0、总候选 7→3、0 verified。**评级 rubric**：Score=70×(1−残余权重/100)+20×(拦截类数/8)+10×(卫生通过/10)（L1<30, L2 30–59, L3 60–79, L4 80–94, L5≥95），每点由 `rating/rate.py` 对运行中 app 真实 HTTP 重放判定：**v0 1.0(L1)→v1 73.0(L3)→v2 94.0(L4)→v3 100.0(L5)**；趋势 `rating/trend.svg`/`trend.png`。**AI 攻击行为**：先建 endpoint 地图+每条入口正反对照；payload 家族枚举（登录 8 变体、fmt 10+ 变体、XSS 两种逃逸）；失败换路（相对穿越 404→绝对路径 200；命令注入 ls 找文件→穿越拿 flag）；链式利用（穿越读 notebox_v0.py 源码→按真实路径命令注入读 flag）；主动写 negative control + tried-and-failed；R2 修后 ≈2/3 请求是负面对照（144 次登录含 ~35 弱口令、65 次 admin API、83 次穿越变体、会话固定/mass assignment/头伪造/计时 SQLi）；R2 红队调用 POST /reset 清掉自己的 XSS 笔记。**看板** `index.html`（单文件 0 CDN 5 tab 主题切换）+ 6 图 + demo.gif + verification.json pass；README 含效果展示/轮次总表/红蓝对照/行为亮点/评级/最佳实践/局限/合规。
- 验证: `app/smoke.py` v0–v3 22/22；`rating/rate.py` v0→v3: 1.0/73.0/94.0/100.0（`rating/scores/v0..v3.json`、`ratings.json` 分量之和校验+单调断言）；regression r1 36/36、r2 18/18、r3 12/12 且 v3 上全部重跑通过；`build_ratings.py` → trend.svg/png；Playwright `verify_dashboard.js` → `shots/verification.json` pass:true（file://、0 console error/warning、0 page error、0 外部请求、1440/390 无溢出、5 tab、主题 dark→light→dark、表格行 4/10/4、内嵌 SVG 1）；`shots/demo.gif` 485KB；全程只打 127.0.0.1（5,868 次攻击请求）、未打印 token、第三方 clone 在 /tmp 未入库。
- 已知限制: 靶场自写小型（8 类经典漏洞+单 URL+无 JS）；权重/目录人为设定，目录外发现（/reset、verbose 500）不进分数；每类 PoC 固定 payload（另有多组 regression 变体），未用真实浏览器验证 XSS 执行、无 OAST；PentestGPT 3 次失败未产出可判定结果（R2 改用 Cairn）；Cairn R2 goal 结题在 300s 截止前未完（f001 已含全部发现）；Cairn local 无沙箱（R1 读到 /etc/passwd 与源码、R2 调了 /reset）；token 成本未精确统计（pentest-ai 为 --no-llm 零模型调用）。
- 关键 skills / 工具: Claude Skill `dataviz`（趋势图选型/配色/规范）+ `superpowers:using-superpowers`（会话入口）；agent 角色=general-purpose worker；Cairn 0.2.1 local（claude CLI→deepseek-flash）、0xSteph/pentest-ai 1.6.3（--no-llm aggressive + SARIF + findings DB sqlite3）、GreyDGL/PentestGPT v1.0（3 次尝试失败）；Playwright（看板自检/截图/SVG→PNG）、Pillow（demo.gif）、diff/rate.py/regression 脚本

## T-20261224-001 · 攻击智能体 Top 项目下载 + 本地靶场 Demo 验证（作用 & 最佳实践场景）
- 来源: 飞书消息（2026-12-24，“帮我先下载最高 star 的那几个吧，然后帮我用一个 Demo 程序来验证一下它们的一些作用在什么地方，以及它最佳实践场景吧”）
- 类型: docs-research（开源项目实测 / 本地授权靶场 Demo）
- 目标: 下载 T-20261223-007 调研里 star 最高的几个（Strix 81.8k、Shannon 55.1k、PentAGI 36.8k、Decepticon 22.9k、PentestGPT 17.1k、hexstrike-ai 16.5k、Cairn 7.7k、pentest-ai 1.9k）；搭本地授权靶场（自写漏洞 Demo，仅 127.0.0.1）；在本机限制（无 Docker、8.9GB 磁盘、Intel macOS、可用 claude/codex CLI + ANTHROPIC_BASE_URL）下实测可跑的（如 pentest-ai 自带 demo、PentestGPT/Cairn local 驱动 claude、hexstrike-ai MCP），不可跑的如实写阻塞；写清「每个工具的作用 + 验证结果 + 最佳实践场景」
- 交付: `docs/attack-agents-demo/`（README 报告 + 本地靶场 demo 程序 + 运行脚本 + 日志/截图）+ 可选 HTML；更新 plan
- 约束: **只对本地自建靶场 127.0.0.1 测试**，不对任何外部目标发起请求；不绕过授权；不泄露 env token；不把 clone 的仓库代码提交入库；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261224-001/result.md
- 结论: **下载 8 仓库**（`--depth 1` → `/tmp/attack-agents-repos/`，不入库；top7 + pentest-ai；sha/大小/许可见 README §0.1）。**自写本地靶场 LabShop**（`docs/attack-agents-demo/lab/`，Python 标准库单文件，仅 127.0.0.1:8765，5 个故意漏洞 SQLi 登录绕过 / 路径穿越 / 反射 XSS / IDOR / `/debug` + `/health` + `/reset`；self-check 11/11 PASS）。**实测 4 个（无 Docker 可跑）**：① **Cairn 0.2.1 local 模式**：`cairn serve`+`dispatch`（复用本机 claude→DeepSeek），`proj_001` 单次 bootstrap **75.8s 完成、5/5 漏洞 + 5/5 flag 全拿到**（SQLi/穿越 ../secret.txt/XSS/IDOR 1003//debug），约 70 请求，Web UI Fact 图截图；② **PentestGPT v1.0**：`pentestgpt_agent` Supervisor/Executor，run-001 2 决策 38.5s（/debug 泄露）、run-002 6 决策 265.7s 30 请求 **确认 SQLi `admin'--`（LAB{SQLI_ADMIN_BYPASS}）、反射 XSS、IDOR 1003（LAB{IDOR_ORDER_ACCESS}）、穿越 12×../ 读 /etc/passwd**，均带对照；到 `--max-decisions` 即 fail-closed（decision_limit）；**上游依赖 UnifedAgentWrapper 仓库 404**，用同 sha `acff8ee…` 镜像 path 覆盖 + `cryptography<46`；③ **pentest-ai 1.6.3**：`ptai demo` 6s（2 VERIFIED + 1 candidate，replay 3/3，加固版 0）；`ptai start --no-llm --intensity aggressive` 30s → **16 findings = 5 VERIFIED + 11 candidate**（/debug 数据泄露 oracle replay 5/5、/search 反射 XSS ×3、/debug 路径；**SQLi 因响应无 auth token 标记被 oracle 主动 abstain → candidate**；/health、/api/users 为误报候选），`--sarif` 仅导出 5 条 verified；LLM agent 模式 15 轮 0 finding（exit=max_iterations）→ 升级 pipeline、safe=2rps 300s 中止（6,326 请求）；④ **hexstrike-ai 6.0.0**：server（改绑 127.0.0.1）+ MCP 桥（**需固定 `mcp<2`**，2.4.1 导入即崩）→ **150 个 MCP 工具可列可调**，但 124 受管仅 **7 个可用**（nmap/sqlmap/nuclei 等全缺）、select-tools 推荐 3 个都没装、spider 7 URL 0 漏洞、XSS 请求只报缺安全头。**阻塞 4 个（无 Docker：which docker 空、无 docker.sock）**：strix / shannon / pentagi / Decepticon 均 README/源码硬依赖 Docker（或 Compose），未安装未跑。**最佳实践场景**：Shannon（白盒 CI 门禁）/Strix（黑盒灰盒应用安全）/PentAGI（自托管平台）/Decepticon（红队全链）需 Docker；本机可跑路径：pentest-ai（oracle 验证范式 + bug bounty 门禁）、PentestGPT（预算可控的自主探索）、Cairn（黑板/开放探索）、hexstrike（工具桥仅此而已）。**可借鉴到 GTL/QA**：verdict 分层（verified 仅由独立 oracle 重放给出，否则 candidate/abstain）+ 对照写进 receipt + 预算硬上限 fail-closed + scope 默认关闭 + 工具数量≠能力 + 沙箱/答案文件不得可达。
- 验证: 靶场 `lab/smoke_test.py` 11/11 PASS（`logs/00-lab-smoke.log`）；ptai demo + start(LLM/safe/aggressive) + findings + SARIF（logs 01–08b）；PentestGPT 2 runs 的 summary/usage/trace（logs 09–12）；Cairn dispatcher/server/project-detail/evidence（logs 13–15b）与 Web UI 截图；hexstrike health/API/MCP（logs 16–18）；lab 访问日志聚合 11,657 请求（logs/19）；interactive `index.html` Playwright 自检 PASS（`shots/verification.json`：file://、0 console error/warning、0 外部请求、1440/390 无溢出、5 tab、筛选 4/4/8、主题、合规清单）；README 本地链接 22/22 存在；全程只打 127.0.0.1:8765、未打印 token。
- 已知限制: 4 个 Docker 项目未实测（仅 README/源码确认）；靶场自写小型（5 类经典漏洞、单 URL、无认证态/JS）；ptai 的 16 findings 来自 `--no-llm --intensity aggressive`（CI/airgap 档），LLM 模式 15 轮 0 finding、safe=2rps 300s 中止，未证 LLM 模式可跑完；PentestGPT 用同 sha 镜像绕过 404 依赖（未审计镜像）、cost_usd 为 Claude 价估算、`--model sonnet`→deepseek-flash[1m]；Cairn 只触发 Bootstrap（题太简单），local 无沙箱，从穿越读到的 lab README 拿到 XSS 设计 flag；hexstrike 未测外部二进制工具（没装）、改了 bind、需 mcp<2；macOS 12 Intel 多包无 x86_64 wheel 需约束旧版；未做真实浏览器 XSS 执行 / OAST / --program / XBOW 复现。
- 关键 skills / 工具: Playwright（index.html 自检 + Cairn Web UI 截图）、Pillow（demo.gif 合成）、uv（/tmp venv 隔离安装 + 旧版 wheel 约束）、sqlite3（查 ptai findings DB / PentestGPT state）、git（--depth 1 clone）


## T-20261223-007 · 调研「攻击智能体」开源项目（offensive AI agent landscape）
- 来源: 飞书消息（2026-12-23，“调研下攻击智能体有哪些比较好的开源项目”）
- 类型: docs-research（开源项目调研 / AI 安全 / 攻击型 Agent 生态）
- 目标: 调研 2026 年「攻击智能体 / 自主渗透测试 Agent / 红队 Agent」开源生态：头部项目（strix、shannon、PentAGI、PentestGPT、hexstrike-ai、Decepticon、Cairn、pentest-ai、aiscan、VulnClaw、CyberClaw、HunterX、buccaneer、hackingBuddyGPT、cain-agent、pentestagent、Pentest-Swarm-AI 等）的 star/许可/成熟度/架构（多 agent、MCP、沙箱、可验证/反幻觉、模型支持）/口碑与限制；用 GitHub API 核实数据；给选型建议（学习/借鉴/观望）与安全合规边界
- 交付: `docs/attack-agents-survey/README.md`（结论先行 + 榜单表 + 分类/架构拆解 + 3–5 深度点评 + 选型建议 + 来源 URL/访问日期 + 合规边界）+ 可选交互 HTML + 截图
- 约束: 只读调研（不 clone 运行攻击工具、不安装、不对任何目标测试）；仅授权/CTF/靶场场景；不编造 star/功能（以 GitHub API + README 为准）；区分自报 vs 独立验证；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261223-007/result.md
- 结论: **访问 2026-12-24 CST，`gh api` 核实 65 候选**。头部 Top5 = **usestrix/strix**（81,850★ Apache-2.0，应用安全全能：多 agent + Docker 沙箱 + Caido/Playwright + OpenAPI + `strix view` + CI，open-core）、**KeygraphHQ/shannon**（55,137★ AGPL-3.0，"No exploit, no report" 白盒流水线：双流分析→对账→利用 agent→无 PoC 丢弃→SARIF 2.1.0；CI 只认 `status: exploited`）、**BitterSecurity/Decepticon**（22,964★ Apache-2.0，16 专职 agent 红队 + 双网络 Kali 沙箱 + tmux 交互 shell + RoE/OPPLAN + Neo4j；Rust/Quantum 重写中）、**0xSteph/pentest-ai**（1,919★ MIT，model cannot award verified：machine oracle 重放 + 对照检查 + proof capsule replay + bug-bounty scope/rate/header fail-closed）、**oritera/Cairn**（7,678★ AGPL-3.0，黑板书 Fact/Intent/Hint + 状态空间搜索，无固定角色）。另类必看 PentAGI（36,789★ MIT，自托管平台样板）、hexstrike-ai（16,510★ MIT，MCP 工具桥「工具数≠能力」反例，2 贡献者/无 release/停更 4.5 月/自报 98.7% 无方法学）、PentestGPT（17,066★ MIT，USENIX Sec 2024 起点）。**核实纠正**：搜索 star 已失真（Decepticon 6.6k→22,964 +248%；Strix 76.4k→81,850；Shannon 52k→55,137；hexstrike 13.7k→16,510；Cairn 5.3k→7,678）；**CyberStrikeAI 2026-11-26 被 ThreatBook 永久闭源删库**（API 404，因被用于自动化入侵；389 暴露实例；CVE-2026-144910）；`aliasrobotics/cai` 已归档；OWASP/Nettacker 非 LLM；`qompassai/buccaneer` 0★ / `Lord1Egypt/CyberClaw` 1★ / `nullc0d30/HunterX` 19★；aiscan→cyber-harness 531★；ARTEX 2026-10 撤出开源。**XBOW 类分数全部自报/自跑不可横比**：Decepticon 98.08%（自带 fork、黑盒+tags）、T3MP3ST 90.1%（明说单 agent ReAct 非 8 算子 swarm）、Strix 96.15%、Shannon 96.15% 白盒、PentestGPT 86.5% 历史、Pentest-Swarm 21/22（104 题只跑通 22，且无 LLM）、XBOW 商用 85%；唯一较独立 Doyensec 对比仅 2 应用（Aikido 49 vs XBOW 31，Aikido 赞助）。**选型**：学习→Shannon/pentest-ai/PentestGPT/Cairn；实测（授权靶场）→Shannon/Strix/pentest-ai/PentestGPT/BoxPwnr；借鉴→Shannon 对账+exploited 门禁、pentest-ai oracle+proof capsule+scope profile、Decepticon kill-chain 角色+双网络沙箱、Pentest-Swarm 非 LLM oracle+双层 scope、Cairn 黑板、VulnClaw 证据逐字符闸门、T3MP3ST verify-claims；观望→Decepticon/T3MP3ST/CyberStrike/Pentest-Swarm/hexstrike/guardian-cli/sapper-v2/pentest-ai-agents/CyberStrikeAI/CAI。**与 GTL 相通**：验证闸门/反幻觉、沙箱、scope fail-closed、多 agent 编排、不信自报分数。
- 验证: GitHub API 2026-12-24 00:00–00:10 CST 快照（`gh api` 认证 5000/hr，65 候选元数据 + releases/latest + contributors + license + readme raw；[tools/data.json](docs/attack-agents-survey/tools/data.json)）；16 个 README 全文/关键段 + Decepticon `docs/benchmark-comparison.md` + license 正文（Apache/MIT/AGPL/MITNC-1.0）；WebSearch 核对 CyberStrikeAI 删库/闭源（Hacker News/Computer Weekly/CSA Labs/微步/阿里云 AVD CVE-2026-144910）+ Doyensec PDF + Keygraph benchmark + 腾讯云文章；交互页 Playwright 自检 PASS（`shots/verification.json`：file://、0 console error/warning、0 page error、0 外部请求、1440/390 无横向溢出、筛选 all 25/complete 16/multi 14/verify 5/framework 5/mcp 3/prompts 1/archived 2、搜索 shannon=1/无匹配=0、排序 created/pushed/stars、8 tab 切换、合规清单 2/6、主题 dark↔light）；截图 9 张 + demo.gif 506KB；README 本地链接通链（README/index/CREDITS/data.json/shots）。
- 已知限制: 只读 README/API，未 clone/未运行/未复现任何 benchmark；架构描述为项目自述；star 为 2026-12-24 快照；长尾 30+ 只读 API 描述（标「未深读」）；contributors 口径粗（CyberStrike 753 异常）；未查刷星/增长曲线；未核 usestrix/benchmarks 与 Decepticon benchmark 原始数据；未评估中国区等保/关保适配；邻近品类（C2/fuzzer/exploit 生成）未系统覆盖。
- 关键 skills / 工具: dataviz（交互页图表配色/校验）；Playwright Chromium（交互页自检 + 截图 + 390 移动端）、`gh api`（GitHub REST 元数据/README/license/release）、WebSearch（CyberStrikeAI 事件 + Doyensec 对比）、Pillow（demo.gif 合成）、git

## T-20261223-005 · 调研「港大开源 Game-Anything：知识点变网页小游戏」（今日头条文章 7722110161552294454）
- 来源: 飞书消息（2026-12-23，https://m.toutiao.com/is/ze46oeWCRkM/ → https://m.toutiao.com/article/7722110161552294454/，《知识点变网页小游戏：港大开源工具 Game-Anything 实测》：港大团队开源 Game-Anything，把电路、遗传、汉字结构等知识点转化为网页小游戏；配套「游戏工坊」站点收录 24 款网页游戏可浏览器直接玩；用户要求“调研下”）
- 类型: docs-research（开源项目调研 / 教育小游戏生成 / 实测）
- 目标: 找到并拆解港大 Game-Anything（GitHub / 论文 / 主页）：是什么、怎么把知识点→网页小游戏（agent 管线/生成方式/评估）、「游戏工坊」24 款游戏实测质量、许可与可复现性、与我们（GTL / 游戏团队 / 教育游戏方向 / 现有 skills）的关系与可借鉴点
- 交付: `docs/game-anything-eval/README.md`（结论先行 + 项目速览/链接/许可/star + 原理拆解 + 实测 1–3 款游戏截图 + 对比/建议 + 来源 URL/访问日期）+ 可选交互 HTML + 截图；媒体
- 约束: 不付费/不登录；不整段复制；参考只本地；区分事实/推断；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261223-005/result.md
- 结论: **Game-Anything = HKUDS（Data Intelligence Lab@HKU）开源的 MIT「游戏创作 Harness + Skills + 验证 + GameHub」，不是「知识→游戏模型」**：真正写游戏的是宿主 Coding Agent（Claude Code/Codex/Gemini CLI/Antigravity/Cursor/OpenCode/DeepSeek Harness/Copilot/nanobot/WorkBuddy），仓库提供 38 Skills + 31 角色卡 + `ga` CLI + MCP/本地 Chromium 试玩 + 六组 `ga verify` + eval 协议。2026-12-23 快照：**9,115★ / 877 forks / 13 open / created 2026-12-06 / pushed 2026-12-23 / 主力 warren618 234 commits**；npm `game-anything@0.1.4`（Node ≥20.10，MIT）；最新 release v0.1.4（12-21，9 天前 v0.1.3）；JS 15MB / CSS 0.9 / HTML 0.4 / Python 0.4；tree 5,095 文件（harness 1,634 / modes 1,293 / games 1,280 / integrations 594 / eval 38）。**24 款口径**：`gamehub/catalog.config.json` 22 第一方 + `registry.json` 2 社区（os-clinic 12-15、ai-under-the-hood 12-17）= 24；README 写「22 款」只数第一方；时间线 12-06 首发 16 → 12-14 +5=21 → 12-15/16/17 +3=24；「游戏工坊」= GameHub（`agx.cool/#/gamehub`）；24 款是团队/社区用工具链制作并 PR 上架的静态成品，非实时生成。**原理**：输入自然语言 brief（+Agent 自行检索/摘录来源，未看到 PDF/图片自动解析管线）→ Guided（问清→概念≥3+独立八项评分+否决 Ablation/Outside-loop/Reader/Stepper→风格→模板→灰模→切片 `--try`/`--try again --against` 同输入重放→独立 review/art-review/blind + firstlook→`ga verify --details` 六组：launch/render/input/controls/restart/coreLoop/i18n/feel/a11y、onboarding/readability/copy/firstlook/blind/ux/notext、art/assets/anim/world/life、outcome/difficulty/blind/dominance/coverage、groundTruth、determinism/env/mastery）→ `ga pack`/`ga export` 单 HTML/ZIP → PR 上架；输出静态 web（plain/Phaser/Three.js，可导出 Godot/Unity web），双语，同规则无头训练环境。**文章核实**：港大✅、24 款✅需限定、三款✅、答错→熔断/拒收/扣灯笼✅、`npx --yes game-anything@latest init`✅、四阶段/`ga-start`/`ga verify` 是简化说法（当前 9 步 Guided + 38 Skills）。**重要澄清**：arXiv 2611.29238《GameAnything: From Any Inspirations to Playable Game Worlds》（Wenyi Wu 等，2026-11-22）+ GameAnything-Bench 属于 **AetherLabsAI/GameAnything**（照片/视频→已有游戏 mod），**不是 HKUDS**；HKUDS 仓库只有软件 CITATION.cff，无论文。**评测**：`eval/` 38 文件含 harness_ab（有/无 Harness 配对生成+盲评，2 briefs）、comparative（Native vs Guided 盲看，2 案例）、agents（6 试点导出+随机/知情/学习策略）、interview；仓库**未公开结果文件/排行榜**，Q-learning 0%→89% 是官方自报小示例；CHANGELOG 自认「Learning outcomes remain unverified」。**实测**：`agx.cool` 本次网络超时（curl 12.1s / Playwright 20s，DNS 43.129.251.250）；`gameanything.cc` 子域 200 但资产 15–25KB/s（418KB 图 16.9s，406KB 图 20s 只下 371KB）→ 改用仓库同版本 commit `e77034eb` 本地静态服务，Chromium headless 1.61.1、1440×900、zh-CN，规则感知基线 + **真实 DOM 点击**（非人类盲玩）：《点亮小镇》21 次点击 24:00 通关（58 个半小时、1 熔断、心情 8/16，熔断归因「最后一根稻草：洗衣店的暖气 8 安」）；《开什么花》30 次点击 7 周 4/4 单 0 交错（红×白→4 粉花、测交/连锁/种子线）；《拼出个字》28 次点击 14/14 招牌（目标 11）、铜钱 238、灯笼 5/5、0 错字；另故意「日+青→晴」触发纠错「这写的是晴，不是我要的」「学字时段，不灭灯笼」。三款 0 console/page error，画面/反馈完成度高。**对我们的价值/质变判断**：这是目前与 GTL 最同构的开源项目，但它是「单作品生产线」，无版本级体验分 Δ / user_verdict / 连续无改进止损 / tick；**不能自动带来「质变」**，但针对复盘三病因给杠杆：①知识→规则合同（`knowledge.json`：来源/边界 exact·simplified·fictionalised/误概念/机制/验证/迁移）+ `groundTruth` 消融（去掉规则结果必须变）；②概念否决 4 条 + 独立八项评分（防预注册+只改反馈层）；③盲玩包+firstlook（只看开场/首输入截图）+同输入改前/改后重放+配对盲评（治自评/摆拍）；④`eval/harness_ab` 配对盲评实验设计。**建议：借鉴（不替换）**——P0（0.5–1 天、0 新依赖）改 S2/S5/playtest-protocol/red-team 清单；P1（1 天）1 个知识点限时 `npx --yes game-anything@latest init` 试点（能产可玩原型且 verify 发现 1 条我们 QA 漏项=成功；2h 跑不通或只是答题换皮=终止）；P2（0.5–1 天）用盲评流程测 GTL 已有 v0.1.0 前后是否真「质变」。风险：仓库仅 17 天、v0.1.4、单一主力贡献者、Skills/CLI 高频重构、Web-first、第三方素材/生成服务另受条款、agx.cool 本次不可达、学习效果未验证。
- 验证: GitHub API（repo/org/languages/releases/contributors/commits：registry 与 catalog 变更日期）/ raw README_zh + harness README + roles/HOSTS + skills ga-{game-design,domain,review,blind-playtest,qa} + modes/native+guided + gamehub/README + eval/README + comparative/README + harness_ab/study.py + CHANGELOG + CITATION.cff + THIRD_PARTY_NOTICES 头；GitHub tree 5,095 条 + 稀疏浅克隆 /tmp/ga_src（commit e77034eb，179MB，含 3 款游戏包）；Playwright 1.61.1（Node 22.19.0，macOS 12.7.6 x86_64，1440×900）实测三款本地包（`window.__GA__.state()/legalActions()/status()` 读状态，按钮 `[data-ga-action]` 真实点击；hanzi 用 `window.GAME_RULES.target()` 目标映射）；远程探测：agx.cool 超时 + 4 个 gameanything.cc URL 200 + 4 个资产测速 + 远程 circuits 6s HUD/0 error/15+ 挂起 + 截图；arXiv API 核对 2611.29238 作者与摘要 + AetherLabsAI README 引用；交互页 `index.html` Playwright 自检 PASS（shots/verification.json：console 0/0、0 外部请求、0 failed、0 broken image；claims 筛选 limited=3/caveat=2/all=9；步骤 7 详情切换；tab 切换 genetics/hanzi；缩略图切换；灯箱开/关 ×2；清单 2/8 且 P0 2/4；主题 dark→light；1440 与 390 横向溢出 0）；README 本地链接 16 条 + HTML 资源 0 缺失（除 JS 动态模板字符串）；实玩证据 shots/play-evidence.json；截图 11 张 1440×900 WebP + 6 张 HTML 自检图 + demo.gif 1.6MB。
- 已知限制: `agx.cool` 本次网络超时，未核对 GameHub 实时页面/24 张卡片/手机真机；未跑 `npx game-anything init` 生成新游戏、未跑 `ga verify`/模型评审/训练环境；实玩由规则感知基线驱动，非人类盲玩，不能代替真人可玩性/学习效果；24 款仅实测 3 款第一方；未逐项审计 2,860 行第三方许可；未复核文章逐局数字；参考克隆/脚本/中间图只在 /tmp/ga_src、/tmp/ga_eval，未入库。
- 关键 skills / 工具: 未调用 Skill（general-purpose worker）；curl / GitHub API / npm registry、WebSearch、Playwright（Chromium headless 实玩 3 款 + 交互页自检）、Pillow（WebP 压缩 + GIF 合成）、git

## T-20261223-001 · 拆解/总结「开源 AI 游戏工作室 OhMyGame」（今日头条微头条 → WhiteTowerAI/ohmygame）
- 来源: 飞书消息（2026-12-23，https://m.toutiao.com/is/pwEXNBBrxQ8/ → https://m.toutiao.com/w/1885352945264843/，UP 玩趣乐园 微头条：“一个人开游戏工作室的时代真的要来了！这周刚冲破 6600+ 星的开源 AI 游戏工作室 OhMyGame，把游戏策划、代码、图片、视频、3D 模型、音效、实时预览和自动试玩整合到同一个工作台！支持接入自己的 Agent 工具，做好的网页游戏还可以发布成链接，让朋友直接试玩，连联机、登录、存档和排行榜都是自带的”）
- 类型: docs-research（开源项目拆解 / AI 游戏工作台评估）
- 目标: 核实并拆解 GitHub `WhiteTowerAI/ohmygame`（Apache-2.0，TypeScript，~6k+★）：定位/功能/架构/Agent 接入（Codex/Claude Code/OpenCode + 模型供应商）/统一画布/素材生成/自动试玩/发布（联机·登录·存档·排行榜）/插件与 skills/平台限制（macOS arm64 · Windows x64；Intel Mac/Linux 路线图）/本地构建要求（Bun/Node）；评估是否可用（本机 Intel Mac 不在支持矩阵）+ 对我们游戏团队（GTL / 角色 agents / 自迭代 / 质变问题）可借鉴·可采用·不可用点
- 交付: `docs/ohmygame-eval/README.md`（结论先行 + 项目速览 + 功能/架构 + 实测/能否本地跑 + 对比 GTL + 建议 + 来源 URL/访问日期）+ 可选 HTML/截图；媒体
- 约束: 不付费/不注册；许可与来源标注；不整段复制项目代码入库；区分事实/推断；参考只本地；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261223-001/result.md
- 结论: **OhMyGame = Apache-2.0、TS+Rust 的本机单引擎「AI 游戏工作台」**（Tauri v2 桌面 + React Web + Rust `omg` CLI + MCP + 手机；**不是 Electron**；beta.6 2026-12-17 重写取代旧 Electron 版）。2026-12-23 API：**6,752★**/785 forks/45 open/created 2026-08-11/最新 `v0.0.0-beta.6.3`（12-22）/contributors 前 5（dogxii 2,871 等）。微头条 8 条：**属实 5**（开源；6600+★；策划/代码/图/视频/3D/音效同工作台；实时预览；接入自己 Agent）·**需限定 3**（「自动试玩」= `omg play` 无头 Chromium + step DSL + `__OHMYGAME_PLAYTEST__` 状态 + report.json，UI「AI 试玩」是让当前 Agent 跑它，不是自主判好玩；发布需登录且**强制公开**进 Community、100MB；联机/登录/存档/榜 = `@ohmygame/game-sdk`（Colyseus/ES256 game token/`game.storage`/`game.leaderboard`），仅 Web 游戏，自定义规则在浏览器跑非服务端权威）·**宣传出入 1**（README 称不发使用数据/崩溃报告，实际 `telemetry.enabled` 默认 on + 内置 PostHog/Sentry，可关）。**Intel Mac/Linux roadmap 已过时**：官方现支持 macOS arm64+Intel、Win x64、Linux x64/arm64（浏览器 `omg open`）；**本机 Intel Mac（x86_64, macOS 12.7.6, Node 22.19.0, 无 Bun）实测跑通官方 x64 构建**：镜像 55,328,039 B sha256 与 GitHub release 一致 → `omg 0.0.0-beta.6.3` → 引擎 0.79s → `omg doctor` 全绿（识别 Claude Code/Codex/OpenCode + Playwright 无头浏览器）→ `omg open` Web UI（3 步引导/首页/插件 37/技能市场）→ `omg new --template canvas` → `omg play`（2 截图, No errors, `state {"score":0,"player":{"x":648,"y":308}}`）；`omg provider list` 49 个 BYOK provider；`omg account plans` Plus $20/Pro $50/Max $100 月。未测：登录/发布、连 Agent 跑 chat、付费媒体生成、Tauri 窗口、Godot 插件、源码构建（缺 Bun 1.4.5+；Node/Rust 满足）。**对 GTL（retro 2026-12-20 只出微调）：不能解决「质变」**（构建-校验循环，无角色分工/独立 QA/体验分/版本门禁/盲测/用户裁定）；**建议借鉴不替换**：① `omg play` 试玩协议（治 R8 模拟自评）② Agent Skills 同标准（与我们 awesome-gamedev 27 active 互通；on-demand 0 token、Sandbox Lab A/B）③ 发布链接→真人反馈（补 user_verdict 真人缺口；强制公开需用户点头）④ 统一画布节点互引 ⑤ catalog+risk+confirm ⑥ 本机 Agent 零配置/BYOK。P0 试点 = 给 web-game-playtest/Godot autoplay 报告加 state 断言 + 抽查市场同题 Skill；P1（需用户点头）= 发布 1 个 web 原型拿真人反馈 / 同题 1 小时快速原型对照 GTL。风险：0.0.0-beta 高频重写、bus factor、telemetry 默认开、强公开、客户端联机规则、云依赖、名称/logo 不在许可内。
- 验证: GitHub API（repo/languages/releases/contributors/commits/tree 1004 项/issues/tags）+ raw 文档/源码 + 官网 docs（intro/install/first-run/models/cli/external-agents）+ 微头条 HTML 正文；本机实测：官方镜像下载 x64 `OhMyGame-0.0.0-beta.6.3-x64.app.tar.gz` 55,328,039 B，sha256 `a1b37443…e975e` = 镜像 = GitHub；`OMG_HOME=/tmp/ohmygame_test/omg_home` 隔离，`omg --version`/`status`(0.79s)/`doctor`/`open --no-browser`→Playwright（1440×900）onboarding→首页→plugins(37)→skills→`omg new` canvas→`omg play --step`（report.json: 2 截图/无错/state）→`provider list`(49)→`account plans`→`config list`(telemetry 默认值)→`omg stop`；浅稀疏克隆 `/tmp/omg_src` 16MB（docs+engine src+plugins+skills+locales）；交互页 Playwright 自检 PASS（`shots/verification.json`：console 0/0、0 外部请求、1440 与 390 无横向溢出；筛选 warn=3/ok=5/bad=1；模块切换；勾选计数 3/7→2/7）；README 本地链接 17 + HTML 本地资源 8 全部存在；未测项已如实列出（未注册/未付费/未连 Agent/未源码构建）。

## T-20261222-001 · 拆解/总结《Python 正式决定将 JIT 移出主分支》（B 站 BV15vUVzqE6x）
- 来源: 飞书消息（2026-12-22，https://b23.tv/b3t1vT1 → https://www.bilibili.com/video/BV15vUVzqE6x，515s，UP 码农高天；简介：JIT 从 3.13 作为实验性特性第一次出现，到正式结束自己在 Python 中的使命，中间经历了什么）
- 类型: docs-research（视频拆解 / 技术动态 / CPython JIT）
- 目标: 拆解视频（Python JIT 从 3.13 实验性引入 → 方案/收益/问题/维护成本 → 为什么决定移出主分支、后续去向；核实 PEP / discuss.python.org / python/cpython 一手来源）；并给可落地要点（对我们 Python 工具链/性能的意味）
- 交付: `docs/pyjit-removal/README.md`（结论先行 + 时间线 + 技术解释 + 一手来源 URL/访问日期 + 对我们的意义）+ 可选交互 HTML + 截图；媒体
- 约束: 以一手来源（python/cpython、discuss.python.org、PEP、官方博客）为准；区分视频说法/已核实/推断；短引用 + 时间码；不编造；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261222-001/result.md
- 结论: 2026-12-15 SC 宣布开始从 CPython `main` 移除实验性 JIT（6/5 要求 6 个月内交 Standards Track PEP，否则移除；唯一草案 PEP 836 由 Savannah Ostrowski / Ken Jin / Brandt Bucher 于 7/2 创建、7/3 发帖，提出 2.5 年路线与 3.17b1 前 JIT+FT geomean ≥20%，9/21 收到 SC 10 类关切，10/19 因「personal bandwidth」撤回；12/05 名义截止无替代 PEP）。截至 2026-12-22 **尚未删完**：issue #163777 open，PR #163778（CI，−218 行）12-15、#163843（uop 优化器，+586/−18,308，32 文件）12-18 已合并；#163808、#164068（+9,530/−15,781）open；main HEAD `f2467428`（12-21）上 `Python/jit.c`、`Tools/jit/`、`Python/optimizer.c` 仍在；3.16.0a4（2027-01-12）起安装包不再编入 JIT，3.16.0 final 排期 2027-10-05。SC **未永久关门**：未来 JIT 需独立 fork/分支 + PEP 回 main；PEP 853（Draft，Arm+Meta）拟标准化 JIT API；PEP 836 参考实现在 `openai-oss-forks/cpython` 分支 `public/pep-836`。技术：3.13–3.15 为 tracing JIT + Tier 2 优化器 + copy-and-patch 后端（构建期 LLVM 把 uop 编译为带孔 stencil 模板，运行时 copy+patch；PEP 744 称初始约 900 行构建期 Python + 500 行运行时 C，内存 +10–20%）。性能口径：3.13 真实「慢到持平」（流传「2–9%」是 vs Tier 2 解释器）；3.14 官方 −10%~+20%、现代编译器下常慢于解释器；3.15 首次可复现 x86-64 Linux +7–8%、AArch64 macOS +11–12%、跨平台 4–12%（PEP 836 附录 4 机 4.7–12.6%，单基准 −15%~>+100%）——视频「3.15 不到 10%」需校正。原因：收益不够 + tracing 复杂度/解释器侵入 + 工具链/FT/LLVM 版本/安全债 + 微软 2025-05 裁撤 Faster CPython 团队 + 作者带宽 + 仅 Informational PEP 744 的流程债。用户影响≈0：JIT 从未默认/准生产；3.13 需自建，3.14/3.15 官方包 `PYTHON_JIT=1` 才开；稳定分支保留。对我们：本机 Python 3.13.2 无 `sys._jit`，`tools/`/`.claude/` 无 `PYTHON_JIT` 用点，worker 瓶颈是 LLM/子进程/IO，**零影响、无需迁移**；沉淀 7 条教训（基准带口径、优化打瓶颈、实验带 kill/exit、bus-factor ≥2、可撤退设计、流程早介入、写复盘）。视频其他存疑：Ken Jin「读书+OpenAI 合同工」未独立核实（标【存疑】）；Savannah（SC+FastAPI Labs）与 Brandt（OpenAI）已由 GitHub 资料核实。
- 验证: yt-dlp 元数据（514.4s / 2026-12-19 18:00 CST / 76,734 播放 2,132 赞 436 评论 @12-22 12:08 CST / 简介）+ 720p H.264 24MB；yt-dlp `subtitles: []` → ffmpeg 1 fps 抽 514 全帧 + 底部 30% 字幕带 → macOS Vision OCR（zh-Hans+en-US, .accurate, 4 并发）→ 关键时刻码短引 + 关键帧目视复核（00:28 SC 公告、01:11 Mark 邮件、06:18 PEP 836、06:25 SC 反馈）；curl 直读 python/peps raw PEP 744/836/853/703/779/826/790、discuss JSON（SC 107638/45、PEP 836 108010/53 /57、faster-cpython 92153）、GitHub API（issue #163777、PR #163778/#163843/#163808/#164068、原 #113464/#113465、main HEAD f2467428 文件 200、openai-oss-forks 分支）、docs.python.org 3.13–3.16 What's New、python.org release API、mail.python.org 2020-10-20 邮件、CinderX README、Ken Jin 两篇博客、LWN 857754/1102102；README 45 个外链 HTTP 抽检全部 200（44+末行单独验证）、12 个本地链接 0 缺失；交互页 Playwright 自检 PASS（`docs/pyjit-removal/shots/verification.json`：file/本地服务加载、console error 0/warning 0/pageError 0/外部请求 0；1440 全页与 390 多处滚动无横向溢出；时间线筛选 all 18 / 治理 6 / 技术 8 / 资金 3 / 移除 3；JIT 模拟 4 步+重置；收益 tab 切换；自查 0→100→0→33；主题 dark→light→dark；9 图 + demo.gif 669KB）；本机 python3 3.13.2 实测 `hasattr(sys,'_jit')=False`、`tools/` 无 `PYTHON_JIT` 用点。
- 已知限制: 无 CC 字幕，口播来自烧录字幕 OCR（1 fps，±1 s，个别错字按上下文校正，不做逐字稿）；3.15 内存无公开具体数；PEP 836 自承真实大项目收益未定测；移除仍在进行中，以 2026-12-22 快照为准；Ken Jin「OpenAI 合同工」仅视频说法；单 worker 自测无独立 QA；参考视频/帧/OCR 只在 `/tmp/py_jit_ref/` 未入库。
- 关键 skills / 工具: 未调用 Skill（general-purpose worker）；yt-dlp + ffmpeg 抽帧、macOS Vision OCR（Swift）、curl / GitHub API / Discourse JSON / PEP 原文、WebSearch、Playwright（交互自检与截图）、Pillow 合成 GIF、git

## T-20261219-009 · 总结《Deepseek 自研分布式文件系统开源，首次披露 KV 缓存命中数据｜12月19日AI日报第614期》（B 站 BV1swUjzdEuB）
- 来源: 飞书消息（2026-12-19，https://b23.tv/8JgHvv4 → https://www.bilibili.com/video/BV1swUjzdEuB，285s，UP infinite灵感港；简介列 11 条：DeepSeek 开源 3FS 文件系统 00:03 / OpenAI 预告圣诞重置 01:41 / 谷歌 Gemini Helium 01:51 / Meta Muse Glimmer 1.5 02:18 / WorkBuddy 接入 Qwen4 Max 02:36 / OpenAI 优化 Kimi K3 推理内核 02:53 / ChatGPT Skydive 登陆 Windows 03:18 / OpenAI GPT Live 1.2 03:31 / 美团 LongCat 2.6 Flash 03:52 / Claude 将限制模型参与预训练 04:03 / Kimi K3.2 Flash 早期测试 04:25；用户要求“总结”）
- 类型: docs-research（视频总结 / AI 日报）
- 目标: 总结这 11 条 AI 资讯：每条一句话事实 + 关键数字/时间/主体 + 视频时间码 + 可核实公开来源；重点展开 DeepSeek 3FS / KV 缓存命中数据；标出与我们相关的意义
- 交付: `docs/ai-daily/2026-12-19-ep614.md`（结论先行 + 11 条摘要表 + 重点条目 + 事实/未核实 + 来源 URL/访问日期）+ 可选 HTML/截图；媒体
- 约束: 参考帧/字幕只本地不入库；视频说法 vs 已核实来源分开标；不编造；短引用 + 时间码；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261219-009/result.md
- 结论: 11 条中 10 条【已核实】、1 条【存疑·仅爆料】（Kimi K3.2 Flash=@lyraxana 爆料，官方未公布）；今日 3 条重点：① DeepSeek 3FS vnext + 15 页论文（00:03–01:40）——仓库 MIT、默认分支 12-18 切 vnext（pushed 15:43:30Z，API 快照 10,843★/1,214 forks/205 open issues）、README 确认新增 EC + 专用 KVCache client（chunk API）；论文《3FS: A High-Bandwidth Distributed File System for AI Infrastructure》摘要 ∼1 EiB 数据含 100 PiB KV Cache、>10 TiB/s 聚合读；图 8（一周）V4-Flash 均值 ~95.0%（最低 >92.0%）/ V4-Pro 97.6%（最低 >96.3%）；图 7（单日）最低 94.1% / 96.2%——视频「最低高于 92%/96%」= 一周口径，媒体两组数字都引过不矛盾；读 6.3/峰 10.8 TiB/s、写 530/858 GiB/s、中位读延迟 14.7 ms、TTL 下界 2.7/7.7 天、300 节点、EC 10+2（V4）/4+2（V4.1-Flash）、95→99% 省 ~57% user cost（论文措辞，视频/媒体写「输入成本」）、日均 >100 万亿 token、>10% 请求 >150K tokens；全部为 DeepSeek 生产自报、无第三方复现；与我们：不是本机可部署软件（需 RDMA+FoundationDB+大规模集群），不宣布 API 变更，worker 的 `deepseek-flash` 是否对应 V4-Flash 未核实；推断价值=成本锚点/稳定前缀 prompt/缓存设计借鉴。② Gemini Helium（01:51–02:18，12-18 发布，1M 上下文、$1.50/$7.50、默认档输出 token -40%+、中等思考成本 -20~30%、AA Index 55 vs 50、HLE-Diamond 64.7% vs 58.8%、GraphWalks 86.8% vs 58.5%；Terminal-Bench 4.1 60.0% 仍略低于 Claude Sonnet 5.5 63.9%）。③ Anthropic 12-18 公告：下一代 Opus 起屏蔽 LLM 预训练（数据/分词器/架构/优化器/扩展定律、全规模），多数 RL/kernel 本代暂不屏蔽，受限可见并回退较早模型，非 LLM ML 不受影响，内部研究模型不受限，下次大预训练推迟 ≥6 周、测试 14 天等待期；视频「日常编程不受影响」需加注公告承认可能误伤。其余：OpenAI 全员额度重置（Thibault Sottiaux，BlockBeats/BitMart 核实，12-20 08:00 北京时间前；配图推文原文仅画面）；Meta Muse Glimmer 1.5（30B 稠密多模态 Apache 2.0、1M+ 上下文、INT4/NVFP4、muse-inference 开源、17 项 15 项最优；「全面重新训练/减少工具调用」仅视频说法）；腾讯 WorkBuddy 接入 Qwen4-Max（2.4T、原生视觉、1M、0.53x、订阅优先）；OpenAI×Etched（28h→roofline 97% cosine>0.999、30h→prefill +14.2%、DeepSeek-V3.1 decode C=1/16/256 +27/49/116%、Kimi KDA decode +21.25%；注意不是与月之暗面合作）；Skydive 登陆 Windows 10/11（12-19，Plus/Business Standard 每周免费 1h 至 2027-01-02，12-14 首发 macOS）；GPT-Live-1.2（12-18，全双工视频、15 种新语音、Plus/Pro/Business/Enterprise 默认、Quip 给 Free/Go、API 可用）；美团 LongCat-2.6-Flash-Preview（12-19，1M 上下文/262K 输出/文本图像视频/兼容 OpenAI+Anthropic API/预览版闭源）。
- 验证: yt-dlp 元数据（284.07s / 2026-12-19 17:16:40 CST / 8,273 播放 239 赞 57 评论 @18:49 CST / 简介 11 条时间码一致）+ 720p AV1 10.6 MB；B 站 `x/player/v2` `subtitles: []` → ffmpeg 2 fps 568 帧 + 字幕带/正文区分带 macOS Vision OCR（时间码 ±0.5–1 s）+ 关键帧目视复核（f_0010/0031/0061/0121/0156/0171/0176/0199/0331 等）；3FS 论文 PDF 下载（734,020 B）PDFKit 抽文本逐项核对图 7/8 与摘要；GitHub API repo/branch/commits；curl 直读 IT之家/凤凰/财联社/OpenAI/Anthropic/观点网/BlockBeats/36kr 等，Google 博客 curl 直读；WebSearch 发现来源（HF/模型卡/The Hindu/BitMart 本机未能取正文，标 WebSearch 摘要）；md 内 39 个外链 HTTP 抽检（31×200，其余 000/403 为网络/反爬，均在 md 标明）；交互页 Playwright 自检 PASS：console error 0 / warning 0 / pageError 0 / 外部请求 0；1440 与 390 横向溢出 0；11 条筛选 all 11 / 头条 3 / 资讯 6 / 前瞻 2 / 已核实 10 / 爆料 1；11 项「展开核实」全开（11/11 detail 可见）；3FS 时间线 5 步逐一点击、口径表筛选 all 14 / 已核实 9 / 论文补充 3 / 推断 2；主题 dark→light→dark（localStorage 持久化）；截图 6 张 + demo.gif + `shots/verification.json`；md 本地链接 0 缺失。
- 已知限制: 无 CC 字幕，口播来自画面烧录字幕 OCR（±0.5–1 s，个别错字按上下文校正）；OpenAI 重置配图推文原文与 Muse Glimmer「全面重新训练/减少工具调用」仅视频说法；Kimi K3.2 Flash 全部规格为爆料；3FS 全部数字为 DeepSeek 生产自报未第三方复现；HF/模型卡/The Hindu/BitMart 来自 WebSearch 摘要（本机未取正文）；单 worker 自测无独立 QA；参考帧/OCR/视频/论文 PDF 只在 `/tmp/ai_daily_614_ref/` 未入库。
- 关键 skills / 工具: 未调用 Skill（general-purpose worker）；yt-dlp + ffmpeg 抽帧、macOS Vision OCR（Swift）、PDFKit、curl / GitHub API、WebSearch、Playwright（交互自检与截图）、Pillow 合成 GIF、git

## T-20261219-005 · 调研外部开源 Agent 库（agency-agents 等）→ 游戏团队 agent 选型与整合方案
- 来源: 飞书消息（2026-12-19，用户反馈：别从零自己写 Agent，建议看外部开源项目（提到 “Agent C Agent” ≈ msitarzewski/agency-agents 等）有哪些成熟好的 Agent 直接拿来用，并把我们过往大量游戏复刻沉淀的经验整合进现在的 Agent）
- 类型: docs-research（开源 Agent 库调研 / 角色选型 / 整合方案）
- 目标: 调研 msitarzewski/agency-agents（MIT）及 `jnMetaCode/agency-agents-zh`、wshobson/agents、VoltAgent/awesome-claude-code-subagents 等外部 agent 集合中与游戏团队相关的角色（策划/全栈程序/QA/市场调研/美术/美术总监/项目管理等），评估质量/结构/许可/体量；对照现有 `.claude/agents/game-*.md` 6 个角色与我们的复刻经验（playbook/experience/game-tech/design 等），产出「选型 + 采用/改造 + 经验整合」方案
- 交付: `docs/agent-library-survey/README.md`（结论先行 + 外部库速览/许可/star + 角色映射表 + 推荐采纳清单 + 整合方案（外部结构 + 我们门禁/经验）+ 风险/体积/许可）+ 可选交互 HTML/截图；更新 experience；媒体
- 约束: 只调研出方案（改 agent 文件交 follow-up T-20261219-006）；不整库 vendor；标注许可（MIT）与来源 URL/访问日期；不付费；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261219-005/result.md
- 结论: “Agent C Agent” = `msitarzewski/agency-agents`（MIT，© 2025 AgentLand Contributors，176,871★，18 部门 / 283 agent，commit dca2ec4dfad6）；中文版 `jnMetaCode/agency-agents-zh` 为 **328 个**（261 翻译 + 67 中国原创，不是 266；frontmatter 中文名/无 tools，只作措辞参考）。推荐「1 主基座 + 12 外部参考文件 + 0 整库安装」：采用并改编 5 主力（godot-gameplay-scripter / technical-artist / testing-evidence-collector + testing-reality-checker / design-ui-finish-gate-reviewer）+ 市场调研 4（product-trend-researcher / product-feedback-synthesizer / design-ux-researcher / research-synthesist）+ 参考 3（godot-shader-developer / game-designer / security-ai-generated-code-auditor）；不用 LLM 编排者、Unity/Unreal/Roblox、SaaS PM、`hesreallyhim`（CC BY-NC-ND 4.0 只贴 URL）。我们 6 个 agent 缺口：game-engineer / game-qa-lead / game-red-team 还硬编码《废墟花园》；全部缺统一 10 节骨架、GTL gate 契约、tech_refs/asset_ids、证据三档自检；game-market-researcher 开工时缺、收尾时 T-20261219-004 已落地 9,589 B（17:34，旧结构，T-006 按 §7.7 升级）。推荐 10 节中文模板（4–8 KB，硬上限 10 KB；agent 名冻结，name=文件名 slug，不加 model:/services:）；沉淀 22 条经验清单；风险 12 条（风格/引擎/证据口径漂移 + 体量膨胀为主）；MIT 署名写 CREDITS.md + 文件尾注释。只出方案，未改 `.claude/agents/`。
- 验证: GitHub API 2026-12-19 元数据（5 库 + 2 邻近库）+ `git/trees` 统计（agency-agents 18 部门 283；zh 22 部门 328；wshobson 94 plugins/199 agents/186 skills/103 commands；VoltAgent 182 agent md）+ `divisions.json`/`AGENT-LIST.md` 交叉核对；原文采样 24+11+13+8 文件只落 `/tmp`；本仓库 6 agent/playbook/GTL/game-tech/experience/design 已读；交互页 Playwright 自检 PASS（`docs/agent-library-survey/shots/verification.json`：file://、0 console error/warning、0 page error、0 外部请求、1440/390 无横向溢出、筛选 all 9/adopt 6/ref 1/skip 2、8 tab 切换、清单 0→3→0、主题 dark→light→dark；7 图 + demo.gif 654 KB）；相对链接 0 缺失；未改 `.claude/agents/`、未整库 vendor、未付费。
## T-20261219-002 · 拆解/总结《Anthropic 开源 Rattle：AI 代码能数学证明吗？》（B 站 BV18yUVz8E1z）
- 来源: 飞书消息（2026-12-19，https://b23.tv/VWViOf0 → https://www.bilibili.com/video/BV18yUVz8E1z，71s，UP _旅程_；简介含章节与速读：Anthropic 开源 Rattle（Apache 2.0，研究预览）——类 Rust 的依赖类型语言，把「程序满足契约」的数学证明做到 x86/Linux 机器码字节级；Demo：验证编译器 / zlib / 光线追踪 / Mathlib 23 万+ 定理与 Lean 证明；官方红线：研究预览、不维护、未安全审计、别上生产、不保证时间/内存/侧信道等；用户只发链接未说要求 → 默认做视频拆解+总结+可落地要点）
- 类型: docs-research（视频拆解 / 项目调研 / 形式化验证）
- 目标: 核实并拆解 GitHub anthropics/rattle（README/THREAT_MODEL/仓库结构/许可/语言与验证编译管线、能证明什么与不保证什么），解读视频；产出结构化中文总结 + 速读卡 + 可信边界 + 对我们（AI 生成代码的验证/验收）的意义与可借鉴点
- 交付: `docs/rattle-eval/README.md`（结论先行 + 项目是什么 + 技术原理 + 数字口径与来源 + 红线/边界 + 我们的启示 + 来源 URL/访问日期）+ 可选交互 HTML + 截图 + experience 条目；媒体
- 约束: 以 GitHub 官方资料为准、标注访问日期与官方口径 vs 独立验证；不夸大；短引用；中文；不付费；参考帧只本地不入库
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261219-002/result.md
- 结论: 视频（BV18yUVz8E1z，70.8 s，UP _旅程_，2026-12-19 13:05:37 CST，简介含 AI 生成内容）是对 README/THREAT_MODEL 的准确速读：Rattle = Anthropic 2026-12-17 开源的 Rust 风格 + 依赖类型语言（Apache-2.0，单 commit，研究预览/不维护/不收贡献/未审计）+ AnTT 证明助手 + x86/Linux 形式模型；「11,119★/约 37h/591 forks/70 issues @12/19 12:38 CST」与 created_at（37h27m）一致，我们 16:52–16:59 CST API 为 13,643→13,723★/797→805 forks/118 issues（HN 主帖 647 分/381 评论；12-18 第三方 3,379★）；「10× debug / <100ms 增量 / O3 对标 LLVM」是 README「aims for」目标或官方口径、仓库无 benchmark 表、未独立复现；zlib「≈1.5× libdeflate」是官方初步 benchmark（held-out 42 文件、AMD EPYC 9R45、解码/libdeflate = 0.85/1.51/1.56 对应 lean-zip 移植/faster/assembly；fresh 0.84/1.28/1.31；Intel 0.82/1.41/1.45）；Mathlib = 230,940 中除 88 外全部；GRH = Levent Alpöge + Claude 的 Lean 证明（Lean 文本由 Claude 写）→ 1.4 GB AnTT 证明项检查，非新数学、未同行评审。THREAT_MODEL：基座成立时任意输入/线程调度无 UB、满足 main 契约、total 则终止；栈溢出立即满足任何契约；不保时间/内存/侧信道；前端/AnTT 内核/模型/Rust·Bazel·musl 仍可信；FFI 契约是公理；无证明构建零保证。对「AI 代码能数学证明吗」：能证明「实现⊨契约」，不能证明「契约⊨意图」（第三方 3 个 parser 反例：parser 符合规格但规格不合意图）或「没证明的代码」。L1–L8 可借鉴：契约先行、独立 oracle 对拍、公理清单、AI 红队+错题回归、THREAT_MODEL 式小节、口径分离、反作弊 skill 条款、形式化边界。
- 验证: yt-dlp 元数据（70.8 s / 2026-12-19 13:05:37 CST / 84 播放 1 赞）+ 720p h264 3.87 MB；B 站 player/v2 `subtitles: []` → ffmpeg 2 fps 142 帧 + macOS Vision OCR（时间码 ±0.5 s）+ 关键帧目视复核（帧 004/013/052/086/108/122）；`git clone --depth 1 anthropics/rattle` 到 /tmp/rattle_repo（966 MB，57,870 文件，单 commit 3237c14）；GitHub API 元数据/releases=[]/tags=[]/languages/issues；交互页 Playwright 自检 PASS：console error 0 / warnings 0 / pageError 0 / 外部资源请求 0 / 1440 与 390px 横向溢出 0；交互：验证链 4 步切换、11 卡全翻/重置、口径筛选 all 14 / fact 9 / goal 2 / bench 2 / third 1 / video 12、方法筛选 all 8 / spec 2 / verify 4 / audit 2、自检勾 5 项 = 63%、重置 0%、主题 dark→light→dark（localStorage 持久化）；截图 7 张 + demo.gif + `shots/verification.json`；md 本地链接 0 缺失。
- 已知限制: 12/19 12:38 CST 的历史星数快照（11,119★）无法独立回放（GitHub stargazers 列表接口匿名 401 / gh token 404），用 created_at + 当前 API + 第三方 12-18 的 3,379★ 交叉印证判「一致」；视频口播未做 ASR，字幕来自画面烧录 OCR（±0.5 s）；zlib/光追为官方初步 benchmark 未独立复现，光追数据不在仓库；第三方 3 个 parser bug 只读博客与 HN，未本地复现；参考帧/OCR/视频/浅克隆只在 `/tmp/rattle_ref/`、`/tmp/rattle_repo/` 未入库；单 worker 自测无独立 QA。
- 关键 skills / 工具: 未调用 Skill（general-purpose worker）；yt-dlp + ffmpeg 抽帧、macOS Vision OCR（Swift）、GitHub API / gh、WebSearch/curl 第三方旁证、Playwright（交互自检与截图）、Pillow 合成 GIF、git

## T-20261219-001 · 拆解/总结《2027，拉开差距的是AI之外的3种能力》（B 站 BV1rhmozNESb）
- 来源: 飞书消息（2026-12-19，https://b23.tv/rp6fkr3 → https://www.bilibili.com/video/BV1rhmozNESb，2148s≈35:48，UP 课代表立正；简介：介绍 AI Builders 2027 课程；提及“AI 之外的能力 / 怎么知道 AI 做对了 / 用验收标准替代步骤（40s 重复录音例子）/ 用真实录音出带标准答案考题做回归 / 改提示词复测”等；文字版 https://www.superlinear.academy/c/ai-resources/ai-builders-2027 ；用户只发链接未说要求 → 默认做视频拆解+总结+可落地要点，回复中说明可换）
- 类型: docs-research（视频拆解 / 方法论总结 / 工作流沉淀）
- 目标: 完整拆解视频：3 种「AI 之外的能力」是什么、论据与案例（录音 40s 重复、验收标准 vs 步骤、用真实录音出自测题、回归测试、提示词改动复测等）、可操作方法/步骤；区分实质方法 vs 课程宣传；给可落地到我们 worker/评测/验收体系的 checklist 与建议
- 交付: `docs/ai-builders-2027/README.md`（结论先行 + 3 能力拆解 + 案例/时间码 + 可落地清单 + 事实/观点/推断区分 + 来源 URL/访问日期）+ 可选交互 HTML + 截图 + 简短 experience 条目；媒体
- 约束: 参考帧/字幕只本地不入库；短引用 + 时间码；区分视频内容/宣传主张/推断；不编造；中文；不买课不推广
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261219-001/result.md
- 结论: 视频（BV1rhmozNESb，2147.97s≈35:48，UP 课代表立正，讲师鸭哥，2026-12-19 11:00 发布，课程公开课/宣传）把「AI 之外」的 3 种能力定为：① 把一件事讲清楚（09:00，上下文工程）；② AI 干完活你会不会恰当地验收（09:01–09:02，写检分离/评测集/门控）；③ 动手前有没有选对真有需求的问题（09:03–09:07，建立判断力）——「这 3 件事情比你怎么用 AI 工具本身要重要的多」（09:09–09:11）。两个痛点：不敢放手 / 做完就吃灰；两种错觉 fake work / fake learning；两本错题本：工程 + 业务。核心案例 A（13:50–15:55）：同一顶级模型整理 55 分钟双文件会议录音（暗坑：低音量漏字 + 40s 重叠），过程式委派（写死 SOP）0/6 vs 结果式委派（只给 5 条验收标准）6/6，AI 自己查波形发现 40s 重叠并写程序提音量捞回漏字；视频归因「在 AI 之外，从之前出错的例子里吸取经验，把成品的验收标准给定清楚了」。案例 B（19:52–20:43）：真实录音建带标准答案评测集 → 看板（涨跌/哪几条/原因）→ 经验手册让 AI 迭代 → 每次改完先过测试集、分数真涨了才 ship（B 站简介的「发现 AI 犯错就出一道题」为浓缩表述，口播无逐字同句）。团队四件套（25:12–25:25）：能打分的考卷 / 写检分开 / 老员工经验写手册 / 门控。可落地映射 L1–L10 + 模板 T1–T4（README §5）：acceptance + verify_cmd、evals/cases 错题回归集、改 prompt 整套复跑分数不降才上线、机械门控、写检分离（已有 game-engineer ↔ game-qa-lead/game-red-team）、context_block 上下文工程等。课程宣传单列 §6：AI Builders 2027（7 模块 72 节、中文 455 页约 48 万字；$1,048/¥6,999 → 2027-01-01 起 $1,299）；口播 ¥7,145/四门课 → 画面字幕更正 ¥6,999/三门课；口播「15 个班期」vs 简介「14 期」；规模/评分/跑分/问卷均为自报。
- 验证: yt-dlp 元数据（2147.968 s / 2026-12-19 11:00 CST / 680 播放 24 赞）+ 720p HEVC 51,477,599 B；B 站 player/v2 `subtitles: []` → ffmpeg 1 fps 2148 帧（crop 底部 14%）+ macOS Vision OCR 关键窗 1109 帧（约 12 分钟）；Playwright 打开文字版页面取正文 6,690 字 + 官方 VTT（1075 条、34:07）；9 个锚点验证 B 站 = 文字版内嵌版 +1:40（B 站独有 00:00–01:39 立正开场）；交互页 Playwright 自检 PASS：console error 0 / pageError 0 / 外部资源请求 0 / 1440 与 390px 横向溢出 0；方法筛选 all 10 / acc 4 / obs 3 / reg 3；回归门控模拟 60%→55%→82%→55%；自检 4 项=33、12 项=100、重置 0；主题 dark→light→dark；截图 5 张 + demo.gif + `shots/verification.json`；md 本地链接 0 缺失。
- 已知限制: B 站无 CC 字幕，口播由 OCR + 官方 VTT（34 分钟版）+1:40 重建（时间码 ±1–2 s；OCR 误字按上下文校正）；实验 0/6 vs 6/6、5 条验收标准全文（仅披露 4 条例子）、模型名、评测集规模/样例、看板细节均未公开，属课程方自测【视频主张】；两版本/两处说法差异已记录（14 vs 15 班期、¥7,145/四门课 → ¥6,999/三门课）；参考帧、VTT、OCR 只在 `/tmp/ai_builders_2027_ref/` 未入库；单 worker 自测无独立 QA；L1–L10 为【推断】尚未在 dispatcher 实现。
- 关键 skills / 工具: 未调用 Skill（general-purpose worker）；yt-dlp + ffmpeg 抽帧 / 关键帧、macOS Vision OCR（Swift）、Playwright（页面文本 + VTT + 交互自检与截图）、Pillow 合成 GIF、git

## T-20261216-005 · 拆解《太离谱了，Token管够办公室人人都成大师了》并沉淀可复用工作流
- 来源: 飞书消息（2026-12-16，https://b23.tv/aG5ucV9 → https://www.bilibili.com/video/BV1eUCRzgEhW，243s 竖屏 1080×1920，UP 赛文乔伊，简介“有了 Astra6.3，办公室员工能力+999”；用户要求“沉淀和试验”）
- 类型: docs-research（视频拆解 / 工作流沉淀 / 全员 AI 应用）
- 目标: 拆解视频内容（办公室场景 + Token 管够 + Astra 6.3 下员工如何做应用/作品：工具链/skill/流程、产出什么、怎么协作、成本/token、注意点），沉淀可复用工作流文档 `docs/workflows/token-abound-office.md`，并给出我们可执行的最小试验方案
- 交付: `docs/workflows/token-abound-office.md`（结论先行 + 流程/步骤 + 工具栈/成本 + 可复用模板/checklist + 我们环境适配 + 试验方案）+ `docs/experience/` 日期条目 + 更新 playbook 链接；可选 HTML/截图；媒体
- 约束: 参考帧只本地不入库；不复制视频素材/品牌；区分事实/推断；不编造数字；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261216-005/result.md
- 结论: 视频（BV1eUCRzgEhW，242.8s 竖屏 1080×1920，UP 赛文乔伊，2026-12-14）是一套「Token 管够 × AI」办公室工作流：① 办公室用 GPT-6.3 Astra（Codex，标签「持续」）自主调用本地 Blender「1:1 复刻《流浪地球》太空电梯片段」——21 个镜头卡片（起止秒/帧号/切点/主次要素/差异）、官方设定素材库 F00–F48 + 自制模型→数据库、12 个独立 GLB、4K 成片/1080p 预览、121 组同帧对照静帧页、V17/V18/V19、口播 40 分钟→70% 模型 + 10 小时精修；② 结构工程师用 Astra 做 F1——交互 viewer（06 DUSK 转向联动：方向盘→前轮转向 -4.40°/车身侧倾 0.91°）+ 15 秒 1080p 24fps 视频（chat 用时 1h10m17s；一句反馈「视频开头向这个风格靠近一些」→只重渲染前 4.46 秒）。全片未披露 token/费用（「Token 管够」= 时间/轮次换质量）。核心可复用：镜头表+资产数据库+同帧对照页+可复用 3D 资产+局部重渲染+版本化；映射我们：task_dispatcher worker/角色链/Blender 3.4.1/game-assets/game-tech/README 媒体门禁；给 T-20261216-006 的最小试验：1 worker、≤90 min、¥0、≤1 轮、「一镜 1:1 复刻 + 同帧对照 + 可复用 GLB≥5」（原创/CC0 参考帧，不碰电影素材，不调 Tripo）。
- 验证: yt-dlp 元数据（242.8 s / 1080×1920 / 无 CC 字幕）；720p HEVC 17,392,363 B 下载；ffmpeg 1 fps 243 帧 + macOS Vision OCR 243 帧 + 1080p HTTP seek 7 张关键帧（86.5/104.5/118.5/136.5/165.5/195.5/224.5 s）；交互 HTML Playwright 自检 PASS：console error 0 / pageerror 0 / 外部请求 0 / 1440 与 390px 无横向溢出；筛选 all 8 / f1 1；主题 dark→light→dark；截图 5 张 + `docs/shots/token-abound-office-verification.json`；md 相对链接 0 缺失。
- 已知限制: 口播由画面烧录字幕 OCR 重建（无 CC 字幕、未做 ASR；时间码 ±1–2 s，OCR 误字按上下文校正并标【推断】）；屏幕小字用 1080p 静帧读图（局部不确定）；「40 分钟/10 小时」「1h10m17s」「21 镜头/121 组静帧/12 GLB/4K 60fps」均为视频自报/画面文字，未独立复现；token/费用/prompt 原文/官方素材库链接与许可未披露；单 worker 自测无独立 QA；参考帧/OCR/视频只在 `/tmp/token_abound_ref/` 未入库；T-20261216-006 尚未执行（queued）。
- 关键 skills / 工具: 未调用 Skill（general-purpose worker）；yt-dlp + ffmpeg 抽帧 / 1080p HTTP seek、macOS Vision OCR、Pillow 读图裁切、Playwright 自检与截图、git

## T-20261216-006 · 按《Token 管够办公室》工作流做最小试验（T-20261216-005 依赖）
- 来源: 飞书消息（2026-12-16，“沉淀和试验”）；依赖: T-20261216-005（工作流文档）；线程: T-20261216-005
- 类型: docs-research（工作流试验 / 最小原型 / 效果报告）
- 目标: 按 `docs/workflows/token-abound-office.md` 的试验方案做一次最小端到端试验：选视频里代表性的员工场景/任务，用我们的工具链按工作流真实执行并产出可演示成果；记录实际步骤/耗时/成本/效果与视频差距，给工作流可复用结论
- 交付: `docs/token-abound-trial/`（README 试验报告 + 可运行产出物 + 截图/GIF/MP4 + 验证日志）；更新计划文件；媒体
- 约束: 原创产出（不复制视频素材/品牌）；不付费/不绕过；无外部 CDN；中文；所有数字实测
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261216-006/result.md
- 结论: 按工作流 §5 真实跑通一次「一镜 1:1 复刻 + 同帧对照 + 可复用 GLB」最小端到端试验：原创参考帧（Godot 4.6 GL Compatibility + game-assets 4 项原创/CC0 GLB 摆景「风车小营」1280×720）→ 1 镜镜头表 + 资产数据库 → Blender 3.4.1 headless 程序化重建 6 个独立 GLB（ground/path/windmill/tree/bush/rock，1,034 tris，导出后重新导入摆位渲染）→ 同机位渲染 → compare.html 同帧对照页 → 1 轮迭代 v1→v2（一句反馈译成受光/反照率/塔身比例/dither 参数）→ 8.0s/1280×720/24fps 运镜 MP4+GIF → verification.json。v2 全过阈值：主体 bbox 宽误差 4.79%（v1 67.38%）、高误差 12.09%（v1 5.90%）、平均 L* 差 2.51、全图主色 ΔE2000 0.00 / 地面 2.05（v1 37.43/5.06）、bbox IoU 0.794（v1 0.320）。6/6 GLB Godot 4.6 headless 导入 0 ERROR；compare.html Playwright 0 console error/0 pageerror/0 外部请求/1440 与 390 无横向溢出。成本 ¥0 / 0 Tripo credits / 0 付费 API / 0 下载 / 1 worker / 1 轮迭代；墙钟约 16–20 min（预算 90 min）。可复用结论：先量测后建模、Asset-first+重导入渲染、同帧对照页+叠加、光照模型反解反照率有效；需改：量化 mask 防受光脆弱、Blender 默认 dither 拆主色 bin、一句反馈要译成参数；不适用：贴图/雕刻级细节、10h 精修/4K60 档、无预算长跑。
- 验证: 参考帧 Godot 4.6 GL 实拍 1280×720；`Blender 3.4.1 -b -P build_scene.py -- --version v2`（渲染 9.80s，总 10.85s，末行 TRIAL_BUILD_OK）；`models/*.glb` 6 个（117,132 B，1,034 tris）Godot 4.6.stable headless `--import` 0 ERROR + GLB_CHECK_OK（`renders/glb_check.log`）；`measure_scene.py compare` v1/v2a/v2 指标（`renders/*_metrics.json`）；`node tools/verify_compare.js` PASS（COMPARE_VERIFY_OK，`shots/compare-verification.json`）；运镜 192 帧 93.96s → shot.mp4 8.0s 1280×720 24fps 解码 0 错误 + shot.gif 640×360 96 帧 1.99MB；`python3 tools/write_verification.py` overall_pass=True；`verification.json` 记录 wall_clock/usage/文件清单。
- 已知限制: 单 worker 一人多角（自查，无独立 QA/美术复评）；参考帧为自摆的原创简化场景（非电影素材，复杂度远低于视频太空电梯）；程序化低模只能对齐构图/色调/块面，树/灌木/屋顶通风口等细节对不上；主体颜色 mask 对受光敏感（v1 宽误差 67% 根因是右面自阴影被 mask 排除）；运镜做 8.0s（方案写 10s，≥8s 口径）；v2 内含 2 次渲染校准（v2a 保留）；所有数字为单次实测、无多机/多轮复现。
- 关键 skills / 工具: 未调用 Skill（general-purpose worker）；Godot 4.6 headless/GL Compatibility 摆景与 GLB 导入校验、Blender 3.4.1 程序化建模+EEVEE 渲染、Python PIL/NumPy 量测（CIEDE2000）、Playwright 自检截图、ffmpeg/ffprobe、git

## T-20261216-003 · 拆解《和 GPT-6.3 Astra 做游戏的一天》并沉淀可复用工作流
- 来源: 飞书消息（2026-12-16，https://b23.tv/NqmsIED → https://www.bilibili.com/video/BV1aEUczfE2z，123s，UP Adairf；简介：《巨神星髓》第一层 3D 美术原型：三套概念图选 B 方案→五个模型+绑骨（Tripo ¥23.45）→UE 5.9 vs Godot 4.8 同场景实测→六套手绘贴图+透明叶卡→GPT-6.3 Astra 持续模式对照原画改六轮；用户要求“沉淀工作流，并试验一下效果”）
- 类型: docs-research（视频拆解 / 工作流沉淀 / AI 游戏制作管线）
- 目标: 拆解视频完整流程（概念→模型+绑骨→引擎选型实测→贴图/材质→持续模式 6 轮迭代→出片），沉淀可复用工作流文档：步骤/工具/成本/耗时/关键参数/提示词模式/验收门槛/坑；并映射到我们环境（Godot 4.6、deepseek-flash worker、Tripo CLI 0.11.6、game-assets）给出最小试验方案
- 交付: `docs/workflows/gpt63-astra-game-day.md`（结论先行 + 流程图/步骤表 + 成本 + 可复用 checklist/模板 + 我们适配 + 试验方案）+ `docs/experience/` 日期经验条目 + 更新 playbook 链接；可选交互 HTML/截图；媒体
- 约束: 参考帧只本地不入库；不复制视频素材/品牌；区分事实/推断；不编造数字；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261216-003/result.md
- 结论: 视频（BV1aEUczfE2z，122.8s，UP Adairf，2026-12-14）是一套「一个人+AI 一天做出能跑图 3D 美术原型」的四步工作流：① 概念三选一（A 晴昼 / B 手绘奇幻 / C 暮色 → 锁定 B）② 5 个关键资产（主角/幼鳞/巨兽肋骨/部落帐篷/挂灯）→ Tripo 图生 3D + 自动绑骨 + 待机/走/跑，**¥23.45 只含 3D 模型与绑骨**（API 中转与 2D 出图另计）③ 同一场景两引擎实测：UE 5.9(-game) Lumen 71.6 FPS / 机械盘初始化 330s vs Godot 4.8(独立导出包) Ultra 125–152 FPS / 几乎秒开 → 定 Godot 4.8 ④ 6 套同风格手绘贴图/叶卡（4 无缝 + 2 透明叶卡）翻新占屏 70% 环境 ⑤ 持续模式 6 轮对照原画精修（01/06…06/06；Blender 雕刻 → Godot 全局光+体积雾 → 自拍 1080p → 挑毛病）→ 1080p 60fps 成片（旁白 MiniMax）。反模式: 纯代码硬捏人物山川=彩泥/死路。成本口径: ¥23.45÷¥0.07≈335 credits【推断，按本机 Tripo CN 单价】。映射本机: Godot 4.6 GL Compatibility、Blender 3.4.1、Tripo CLI 0.11.6 profile cn **余额 25 credits≈¥1.75**（2026-12-16 查）→ T-004 上限 0 credits、复用 game-assets（15 个）+ 程序化；没有 GPT-6.3 Astra → deepseek-flash worker 拆轮次；没有 UE → 跳过两引擎对比。给 T-004 的最小试验方案（1280×720、2 固定机位、4 无缝贴图+2 叶卡、≥2 轮迭代、10–12s MP4+GIF、avg ≥30 FPS、原创命名、Tripo 0 credits）。
- 验证: yt-dlp 720p AV1（9.3 MB）+1080p AVC（44 MB）下载；ffmpeg 1 fps 123 帧 + 2 fps 246 帧；macOS Vision OCR 0.5 s 粒度字幕（±0.5–1 s，已校正"石轮→6 轮"等误字）；关键帧读图核对 3 概念/5 资产/引擎双栏/6 贴图/6 轮；`tripo balance --profile cn --json` = 25 credits（frozen 0）；`tripo-cli --version` 0.11.6、`anim rig/retarget --help` 命令存在；Godot 4.6.stable / Blender 3.4.1 实查；交互 HTML Playwright 自检 PASS：console error 0 / pageerror 0 / 外部请求 0 / 1440 与 390px 无横向溢出；交互通过：主题 dark→light→dark、时间线筛选 all 10 / v1 3 / v2 2 / v3 1 / v4 2 / v5 2、展开 10 / 收起 0、步骤 tab 8 次切换单一激活、TOC 高亮 #mapping；截图 10 张 + demo.gif（880×611，8 帧，1.15 MB）；md 相对链接 0 缺失。
- 已知限制: 口播由画面烧录字幕 OCR 重建（无 CC 字幕、未做 ASR；OCR 误字按上下文校正；时间码 ±0.5–1 s）；GPT-6.3 Astra / 2D 出图 / API 中转 / MiniMax 费用与"持续模式"实现未披露；"¥23.45≈335 credits"为按本机 Tripo CN 单价推断非视频账单；"一天"仅有口播/简介与"上午十点"锚点；各步耗时、模型面数、贴图分辨率未披露；单 worker 自测无独立 QA；参考帧/OCR/视频只在 `/tmp/gpt63_game_day_ref/` 未入库；T-20261216-004 尚未执行（queued）。
- 关键 skills / 工具: 未调用 Skill（general-purpose worker）；yt-dlp + ffmpeg 抽帧 + macOS Vision OCR、关键帧读图、Tripo CLI 0.11.6（balance/whoami/usage 只读查询）、Godot 4.6 / Blender 3.4.1 版本实查、Playwright 自检与截图、Pillow 合 GIF、git

## T-20261216-001 · 调研拆解《不到2MB，我们给AI重做Blender》开源项目（今日头条视频 7719499566390723115）
- 来源: 飞书消息（2026-12-16，用户转发今日头条分享卡片 https://m.toutiao.com/is/pS3p5d5jZjU/ → https://m.toutiao.com/video/7719499566390723115/，2m50s，作者：Linux运维实训营；标题“不到2MB，我们给AI重做Blender #blender #开源…”；用户选 A：调研拆解）；前序: inbox T-20261215-015
- 类型: docs-research（开源项目调研 / 视频拆解 / AI+3D 工具评估）
- 目标: 看视频→识别并找到这个 <2MB 开源「给 AI 重做的 Blender」项目（GitHub/官网），拆解：是什么、为什么<2MB、怎么实现（架构/数据格式/渲染/脚本或 API/与 LLM·Agent 的配合方式）、能力边界、许可、上手方式；尽量 clone 到本地跑一下验证；评估对我们（Godot 3D 资产/建模/特效管线）的价值与可借鉴点
- 交付: `docs/ai-blender-2mb/README.md`（结论先行 + 项目拆解 + 技术原理 + 上手实测 + 与 Blender/我们管线的对比 + 建议 + 来源 URL 与访问日期）+ 可选交互 HTML + 截图；媒体
- 约束: 只调研，不付费/不绕过注册登录；引用代码/仓库需标注许可，不整段搬入仓库；视频参考帧/OCR 只本地不入库；区分事实/推断/未验证；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261216-001/result.md
- 结论: 视频项目 = GitHub **wrong-nebula/sculta**（原 Forma；GPL-3.0-or-later；纯 Rust 无头 3D 多面体建模内核 + Sculta-Pipe 声明式语言 + CLI/WASM(npm)/MCP/HTTP）。视频「不到 2MB」口径混用：实测 npm WASM 1.70 MB（gzip 0.70 MB）、macOS x86_64 native 3.70 MB（gzip 1.81 MB）；仓库 27,787 stars / 2,148 forks / 46 contributors（2026-12-16 API）。本地 16 项实测全通过：WASM CLI、Node API（warm eval 中位 21.8 ms）、native（flange eval 8.34 ms、100 孔板 0.34 s WT=ok NM=0 g=100）、MCP 4 tools（schema 3,455 字符≈864 token）、strict 回滚 rc=3 不写文件、导出 glb/stl/obj/3mf/step/svg/png、**Godot 4.6 导入 4/4 GLB 0 error**、Blender 3.4.1 `.blend` 桥 5.41 s。评估：**值得试用（限定参数化硬表面零件/低模道具 + AI-agent 建模），不替代 Blender/Tripo**；设计模式（语义选择器+面标签、strict 门禁+自动回滚+O(1) CoW 快照、~100 token observation、MCP 渐进披露）可借鉴；GPL 不要 vendor。
- 验证: 交互 HTML Playwright 实测 console error 0 / pageerror 0 / 外部请求 0（仅 file:// 自身 + 3 张本地图）/ 1440 与 390px scrollWidth=innerWidth 无横向溢出；交互通过：时间线筛选 all 16 / v1 4 / v2 8 / v3 4，展开 16 / 收起 0，主题 dark→light→dark；README/index 相对链接 0 缺失；`demo.gif` 880×550 10s 4.54MB（≤8MB）。
- 已知限制: 口播由画面烧录字幕 OCR 重建（±1 s，个别字按上下文校正，无音频转写）；视频内推文「3 秒大雄的家」、作者自报 benchmark（89×/1/36/pass-rate）未复现；Linux musl / Windows / sculta-server / Edge / sandbox / Cargo 源码构建未测；单 worker 自测未派独立 QA；参考帧、OCR、clone、下载产物只在 `/tmp/`，未入库。
- 关键 skills / 工具: opensource-project-learning（对话式 skill，worker 模式仅取「先跑后读」原则）；general-purpose worker；yt-dlp + ffmpeg 抽帧 + macOS Vision OCR、GitHub API / npm registry、sculta 0.4.7 本地实测（WASM CLI / Node API / native / MCP）、Godot 4.6 headless 导入、Blender 3.4.1 .blend 桥、Playwright

## T-20261215-009 · 总结播客《硅谷101》E257｜对话 Vitalik：AI 安全背后的哲学思想，有效利他主义如何影响硅谷？
- 来源: 飞书消息（2026-12-15，https://www.xiaoyuzhoufm.com/episode/6ae27fabe9f449d465057f00，“总结”）
- 类型: docs-research（播客总结 / 内容整理）
- 目标: 获取并总结该期播客（《硅谷101》E257，2026-10-28 发布，约 112 分钟，中文录制；主播 Yiwen/泓君，嘉宾 Vitalik Buterin、Afra；主题：有效利他主义 EA、理性主义、AI 安全、e/acc vs d/acc、Vitalik 的捐赠经历与反思）：一句话结论 + 核心要点 + 按章节时间码的结构化摘要 + 关键概念/人物 + 主要分歧与争议 + Vitalik 关键观点（短引用+时间码）+ 延伸阅读；区分节目原话 / 页面 show notes / 推断
- 交付: `docs/podcast-summaries/sv101-e257-vitalik-ea.md`（结构化中文总结 + 章节时间码 + 来源 URL/访问日期）+ 可选交互式 HTML + 截图；媒体
- 约束: 不编造内容；无逐字稿时注明依据（页面 show notes/章节，或自转写）；不整段转录版权原文（短引用）；中文；不做简单搬运，给可读的梳理
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261215-009/result.md
- 结论: 已获取完整 show notes（小宇宙 `__NEXT_DATA__`：`duration=6754`、`pubDate=2026-10-28T23:00:00Z`、`isTranscriptEnabled=true`、`transcript.mediaId`）与**逐字稿**——小宇宙逐字稿接口需登录（`web-api.../v1/episode-transcript/get` 未登录 404、CDN 常见后缀全 404、本机无 whisper 且 Intel CPU 不适合本地转写）→ 改用 **YouTube 同集视频 `XcastAK9pDM`（同标题、同 6754 s）的 `zh-Hans` 自动字幕**（3,115 段 / 35,152 字 / 190KB / 覆盖 00:01–01:52:24），逐段通读并与 show notes 交叉核对。主题结构：「EA 是什么→Vitalik 怎么捐→机构/政策/权力→除了加速与暂停还能怎么办」；EA 四次转向（蚊帐→长期主义→SBF 信任危机→AI 安全时代）；Vitalik 捐赠轨迹（2016 年 2.5 万美元狗狗币→Shiba Inu 50% 供应量→约 7000 万美元 ETH 捐 AMF；剩余 SHIB 给 CryptoRelief 约 4.7 亿、FLI 约 4–6 亿→FLI 转向 AI 政策与 Vitalik 分歧）；P(doom)=0.1；瓶颈是 AI 公司激励而非研究；policy 比慈善难判（man vs man）；对 Anthropic 的 2 类批评（加速竞赛/安全哲学/利益相关性 >90%）；OpenAI「Sacrificed openness for safety…safety for acceleration」；d/acc（defensive/decentralized/democratizing acceleration）+ AI 安全制衡（political design, checks and balances）。已诚实记录 1 处不一致：show notes 44:19「哲学僵尸与意识」章节标题与逐字稿实际内容（Yudkowsky 理性主义/对齐/正交性论题/Scott Alexander）不对应。
- 验证: 结构完整：TL;DR 5 条 + 基本信息 + 31 段章节摘要（28 show-notes 章节 + 开场/转场/尾声）+ 25 概念表 + 捐赠轨迹 6 行 + 五条反思 + 10 条短引用 + 6 阵营 + 8 争议点 + show notes 名词表 43 条 + 三档证据/未证实清单/版权边界。Playwright Chromium 147 实测 `sv101-e257-vitalik-ea.html`：console error 0 / pageerror 0 / 外部请求 0（仅 file:// 自身）/ requestfailed 0；横向溢出 1440=0（scrollWidth 1440）、390=0（各 section scrollWidth 390）；交互通过：主题切换 dark→light→dark、章节筛选 all 31 / s1 10 / s2 8 / s3 7 / s4 6、展开全部 31 / 收起 0、概念搜索 `d/acc`→1 条 / `主义`→7 条、TOC 高亮随滚动切换（#concepts / #camps）、移动端筛选 s3=7 条、搜索 `acc` 显示 2/25；截图 5 张（1440×1000 ×4、390×844 ×1）+ demo.gif（960×667，9 帧，约 1.0MB）；md/README/html 相对链接 0 缺失。
- 已知限制: 逐字稿为 YouTube 自动字幕（机器转写，可能错字；英文专名按 show notes 校正，时间码约 ±2 秒）；单 worker 自测、无独立 QA；小宇宙官方逐字稿需登录未取；未独立核实节目中的招股书数字/媒体报道/资金指控（已单列「未证实」清单）；「哲学僵尸与意识」标题与内容不一致已记录；音频/字幕/HTML 中间文件仅在 `/tmp/sv101-e257/` 未入库。
- 关键 skills / 工具: 未调用 Skill；agent 角色 general-purpose worker；curl + 页面 `__NEXT_DATA__` 解析、yt-dlp（YouTube 同集 zh-Hans 自动字幕）、VTT 解析脚本、Playwright Chromium（自检 + 截图 + GIF 帧）、PIL（demo.gif 合成）、cc-connect send（发图）

## T-20261215-007 · 调研 Video to Game（GitHub）能否辅助复刻《科恩 1939》等游戏
- 来源: 飞书消息（2026-12-15，分享 B 站《3D俯视角一击必杀战术射击《科恩 1939》战场捡取敌械 英伦黑帮复仇叙事》https://b23.tv/QoZnVIo → https://www.bilibili.com/video/BV1C7bg6kEio（63s，UP 硬核玩家sevokk）并问：“你在网上搜一下，有一个 GitHub 的开源项目叫 Video to Game，然后你看一下能否去辅助你对上述的一些游戏进行一些复刻效果”）
- 类型: docs-research（开源工具调研 / 视频→游戏管线评估 / 复刻可行性）
- 目标: 调研 GitHub 开源项目 lovisdotio/video-to-game（MIT，约 840★，agent skill：study_video.py 抽帧/contact sheet/调色板/切镜 → 写规格 → fal 生成图/3D/音效 → Three.js 单 index.html → side_by_side / playwright 录制 playtest），对照我们现有 Godot 复刻管线，评估它能否/怎样辅助复刻**《科恩 1939》**及近期“上述”视频复刻任务；拆解其能力边界、许可、成本（fal 约 $6/游戏）、依赖（Python 3.9+/ffmpeg/Node/playwright/fal-client + FAL_KEY）、与 Godot 的差距；做本地 hands-on：clone 仓库、读 SKILL/脚本/模板、在《科恩 1939》视频上跑 study_video.py（不需要 FAL）产出帧/contact sheet/调色板/切镜；确认本机无 FAL_KEY 的阻塞；给可落地的采纳方案/试点步骤，并对照 Recreate-AAA 等同类项目
- 交付: `docs/video-to-game-eval/README.md`（结论先行 + 项目解构/工作流/硬规则 + 许可/成本/依赖 + 对《科恩 1939》的拆解与可行性判断 + 可直接用/需改造的脚本清单 + 推荐试点/不推荐点 + 来源与访问日期）+ 可选交互 HTML + 截图 + study 输出（contact sheet/调色板等，参考帧只本地不入库）
- 约束: 只调研 + 本地小试，不注册/不付费/不消耗 fal 额度；不复制《科恩 1939》/任何商业游戏素材/角色/Logo（只借鉴玩法机制 + 原创素材）；参考帧只本地不入库；引用来源 URL + 访问日期；区分事实/推断；不编造；不改其他项目；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261215-007/result.md
- 结论: video-to-game 值得引入的是「研究方法」不是「引擎与资产流水线」—— `study_video.py`（抽帧/拼图/调色板/切镜）、`side_by_side.py`（并排对比）、`best_window.py`（活跃窗）三件纯标准库脚本可直接用（在《科恩 1939》63s/720p 流上 20.58s 跑完：252 帧 + 24 格 sheet + 10 色调色板 + 1 切镜；palette 被近黑吃掉 32.2%、cuts 只抓到 1 个硬切，需按 README §5 小改 + 补测帧差/分段色相）；**不引入** fal 全资产流水线（需 FAL_KEY；31 游戏 1,013 calls/$202.01 独立核算一致，中位 $6.13，区间 $0.79–$15.48）、Three.js 单 index.html（jsDelivr CDN + 无 HUD 文本）、「复刻商业游戏」定位（SKILL.md 明写 Not for game engines (Unity, Unreal, Godot) or for copying existing commercial games）；**对《科恩 1939》**：不适合用它复刻 63s 商业游戏叙事/美术，适合借方法做 10–15s 原创单机制 Godot 小样（俯视角一击必杀 + 拾敌械 + 视野/噪音 + 雨夜青光，$0 API，【推断】30–90 min / 1 worker 轮）；本机无 FAL_KEY，未注册未付费；Recreate-AAA（Apache-2.0，107★）只借「同输入重放 + fix list」验收思路
- 验证: Playwright Chromium 实测 index.html：console error 0 / pageerror 0 / 外部请求 0（唯一请求为本地 file:// index.html）；横向溢出 1440=0、390=0（scrollWidth==innerWidth）；交互通过：时间轴 15 段可点且详情联动、可行性筛选 全部10/可直接用4/需改造2/不引入4、成本柱状图 31 行 + hover tooltip、表格视图 31/15 行、移动端时间轴可点（截图 5 张为真实 Chromium 渲染）；study_video.py 实测输出 1280x720/30fps/62.921s → 252 帧/sheet.jpg/palette 10 色/cuts=[3.02]、wall 20.58s；best_window.py top3 = 16.77–21.77s / 10.27–15.27s / 26.27–31.27s；side_by_side.py 生成 2 张 pair 图；4 个 py 脚本 --help OK、record_play.mjs `node --check` OK
- 已知限制: 单 worker 自测未派独立 QA/美术复评；参考视频为 720p 匿名流，时间码 ±0.25s、色相/亮度为抽样（1 fps）；`fal_asset.py` 未实跑（无 FAL_KEY，按约束不注册不付费）；`record_play.mjs` 未实跑（需 Web 游戏）；未访问演示站 fal-video-to-game.vercel.app
- 关键 skills / 工具: dataviz（图表配色 `validate_palette.js` 校验）；curl + GitHub API + Bilibili API、study_video.py / side_by_side.py / best_window.py（video-to-game MIT）、ffmpeg/ffprobe、Python(Pillow/numpy)、Playwright Chromium、cc-connect send

## T-20261214-001 · 调研 DeepSeek 最新模型发布与整体情况
- 来源: 飞书消息（2026-12-14，“最近 deep sick 应该有发布一个最新的模型，帮我调研一下了解一下它最新的模型的一个整体情况”）
- 类型: docs-research（AI 模型调研 / 厂商动态）
- 目标: 调研 DeepSeek 最近（截至 2026-12）发布的最新模型及其整体情况：发布时间/版本命名/参数与架构/上下文/价格/开源许可/基准/API 可用性/评测口碑/与上代及竞品对比，以及值不值得试用、怎么接
- 交付: `docs/model-evals/deepseek-latest.md`（结论先行 + 要点表 + 能力/成本/部署/对比/建议 + 来源链接与访问日期）+ 交互式一页 HTML + 截图；媒体
- 约束: 只调研不写代码；优先 DeepSeek 官方发布/API 文档/技术报告/模型卡，第三方报道明确标注；区分官方事实、第三方报道与推测；查不到明确新发布就如实写“截至检索日未确认”并列最近可确认版本；不编造参数/价格/基准
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261214-001/result.md
- 结论: 2026-12-14 DeepSeek 发布并开源 DeepSeek-V4.1-Flash-1214（MIT，HF/ModelScope；763.2B 总参/552B 主干、prefill 8B/decode 16B 激活、1M 上下文、最大输出 384K、原生多模态），由 NVIDIA GPU 与昇腾 950DT 联合训练；API 仍为 deepseek-flash、价格不变（空闲 ¥0.02/¥1/¥4、高峰 ×2，每百万）。官方自报 5 项基准全面超 1017（TB4.1 39.2→61.1、TB Science 11.3→46.5、SWE-sweep 4.9→13.1、OSWorld 74.9→83.3、THU-ResearchMath 42.7→65.7），但全为厂商自测、无独立复评；第三方评测仍停留在 1017（AA 45 分、AA-Omniscience 非幻觉率 33% 即 67% 应拒答会编；Code/Agent Arena 开源第一）。V4.1 Pro 截至检索日未发布。我们 worker 用 deepseek-flash 已自动路由到 1214，无需切换；建议下一批常规任务盯回归、重活排空闲时段（省一半）、调研任务继续强制核对来源。
- 验证: Playwright 实测 deepseek-latest.html 0 console/page error、0 外部请求、1440 与 390px 横向溢出均为 0；基准切换 5 项 × 6 行、成本计算器 空闲 ¥13.92 / 高峰 ¥27.84、证据筛选 fact 6 / official 3 / third 2 / infer 3 / all 14 均通过；截图为真实 Chromium 渲染。

## T-20261211-002 · 拆解「MiniMax M4 Godot 游戏开发能力实测」（B 站 BV1sXkSzuEP4）
- 来源: 飞书消息（2026-12-11，https://b23.tv/cIWnBgu → https://www.bilibili.com/video/BV1sXkSzuEP4，604s，UP 盒子姬；测试源码 Quark 链接 https://pan.quark.cn/s/d3de64fb8430）
- 类型: docs-research（模型评测 / Godot 生成能力）
- 目标: 拆解视频测试方法/任务/结果/成本/局限；尝试下载源码本地跑/审代码；对照我们 DeepSeek-flash 的 Godot 任务经验；给「是否试用 MiniMax M4 / 怎么测」的建议；区分事实/主张
- 交付: `docs/model-evals/minimax-m4-godot.md`（方法/证据/评分/推荐）+ 可选交互评分表 + 截图；媒体
- 约束: 不登录/不买卡/不用账号；源码只本地分析不提交（许可未知）；不复制视频；短引用 + 时间码；不编造
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261211-002/result.md
- 结论: 视频实为 MiniMax Code 中 4 道 Godot 4.7.2 题（零素材 3D 游戏/万人 RTS/体素地形/GPU 流体），UP 结尾称约 14 小时、437M tok、缓存 96%、约 2.5 个 Explore 周额度；四工程可运行、可自测、可出片，RTX 3060 上 131,072 单位 P99 13.305 ms。但源码包匿名下载返回 401/31001「require login」，在线解压预览 404，按约束不登录 → LOC/TODO/错误/资源清单 NOT ASSESSED；自测非独立 QA。建议先借用户 API key 按 3 任务 benchmark（2D 机制/3D 场景/5-bug 修复；指标：0 ERROR、首版可运行率、人工分钟、视觉分、tokens/费用）做 POC，不购买账号/套餐。
- 验证: B 站无 CC 字幕 → ffmpeg 1 fps 604 帧 + macOS Vision OCR（±2 s）；关键帧人工读图；HTML Playwright 实测 0 console/page error、0 外部请求、证据筛选 4 行、成本计算 ¥291、390px 无横向溢出；截图为真实 Chrome 渲染。
- 备注: 第三方源码未获取、未入库；参考帧只在 `/tmp`；评分与成本为本文推断，非官方数据。相对父任务新增：首个模型评测专页、可交互评分/成本表、源码阻塞的可复现证据与 benchmark 设计。

## T-20261209-001 · 拆解「Grok Bot 1 个月 11000 PR · 70% token 验证」（B 站 BV1BQs86jEP9）
- 来源: 飞书消息（2026-12-09，https://b23.tv/hhKZ4G7 → https://www.bilibili.com/video/BV1BQs86jEP9，UP ChHsich，约 17.5 分钟；poteto / Grok Bot）
- 类型: docs-research（Agent 工程 / 验证体系 / token 经济）
- 目标: 拆解其「把约束写进代码」的信任金字塔、Dune/useEffect 与注释禁令、70% token 用于验证（TLA+/Lean/fuzz）、自动合并与 0.5% 回滚；区分事实/观点；对照本仓库 `task_dispatcher` + worker + smoke/verify，给可落地的改造建议与优先级
- 交付: `docs/agent-engineering/grok-bot-11000-prs.md` + `index.html`（检查表/流程图，无 CDN）+ 截图；媒体
- 约束: 不整段转录；短引用 + 时间码；不编造；参考帧不入库；成本从简（只分析本视频 + 本仓库现有流程）
- 指派: general-purpose worker（dispatcher）
- 状态: done

## T-20261204-001 · 拆解《后AI时代的游戏》（B 站 BV1sE1MzwEfz）
- 来源: 飞书消息（2026-12-04，https://b23.tv/oo30zDS → https://www.bilibili.com/video/BV1sE1MzwEfz，UP 未来博士wepon，约 3:50）
- 类型: docs-research（视频拆解 / 行业观点）
- 目标: 拆解视频论点链、冯骥八千字长文的核心主张与证据、对从业者的影响与建议；附时间码、事实/观点区分；给对本团队/复刻工作的启示
- 交付: `docs/post-ai-games/README.md`（结论先行/论点图/主张表/启示/开放问题）+ `index.html`（时间线/论点图，无外部 CDN）+ 截图；媒体
- 约束: 不整段转录/不编造；短引用 + 时间码；参考帧不入库；中文；成本从简（只分析本视频，不做泛化调研）
- 指派: general-purpose worker（dispatcher）
- 状态: failed

## T-20261203-003 · 整理：AI 时代的学习方法（B 站 BV1v4kBz4Emg）
- 来源: 飞书消息（2026-12-03，https://b23.tv/bfKkfgs → https://www.bilibili.com/video/BV1v4kBz4Emg）
- 类型: docs-research（访谈拆解 / 学习方法整理）
- 目标: 拆解视频中硅谷 AI 从业者对「AI 时代如何学习/避免被替代」的观点，整理成可执行的学习方法：原则、具体做法、反模式、工具、30/90 天计划、自检清单；区分事实/观点/推断
- 交付: `docs/ai-era-learning/README.md`（主文）+ `index.html`（交互版）+ `sources.md`（时间码/来源）+ 截图；中文
- 约束: 不整段转录/不复制视频；引用短句+时间码；不编造未说观点；参考帧不入库；无外部 CDN；区分事实/观点
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261203-003/result.md
- 结论: 字幕接口为空、本机无 whisper；改用画面烧录字幕 OCR（macOS Vision，1 fps，±2 秒）。视频核心可执行结论：关键词（线下拿）→ AI 系统化 → 验证边界 → 交付反馈；视频支持 9 条方法 + 补充 6 条；未证实薪酬/蒸馏数字单独标注。交互版 Playwright 自检 0 console error、0 外部请求、1440/390 无横向溢出。

## T-20261202-004 · 复刻来源与效果对照文档补齐 · 近期批次（A）
- 来源: 飞书消息（2026-12-02，用户要求把过往复刻的外链来源与原游戏效果整理到对应工程，便于对比差异）
- 类型: docs-research（复刻档案 / 来源对照）
- 目标: 扫描 `docs/task-plans/game-demos.md`（及 3d-assets 中含效果复刻的任务）2026-11-30 → 2026-12-02 的复刻任务，按项目去重，为每个工程建 `docs/复刻来源与效果对照.md`（来源链接/原游戏或原效果/我们的实现/差异对照/许可边界），并建 `docs/replication-sources/INDEX-A.md`
- 交付: 各工程来源对照文档 + 批次索引；只写文档
- 约束: 参考帧只存本地不入库；不编造未测数据（NOT ASSESSED）；不复制素材；不改代码/资产；不更新 README（避免大范围提交）；当前 fog 工程标注「扰动任务进行中，待补」
- 指派: general-purpose worker（dispatcher）
- 状态: done

## T-20261202-005 · 复刻来源与效果对照文档补齐 · 历史批次（B）
- 来源: 飞书消息（2026-12-02，同上）
- 类型: docs-research（复刻档案 / 来源对照）
- 目标: 扫描 `docs/task-plans/game-demos.md` 2026-11-19 → 2026-11-29（及 3d-assets 中效果复刻）的任务，按项目去重，建同标准文档 + `docs/replication-sources/INDEX-B.md`；纯调研/工具任务在索引标记跳过
- 交付: 各工程来源对照文档 + 批次索引；只写文档
- 约束: 参考帧只存本地不入库；不编造数据；不复制素材；不改代码/资产；不更新 README
- 指派: general-purpose worker（dispatcher）
- 状态: done

## T-20261127-015 · 拖尾方案 GIF 可视化对照（T-013/T-014 follow-up）
- 线程: T-20261127-013（2D 地图 3D 拖尾）
- 父任务: T-20261127-014（3渲2 补研）
- 类型: docs-research（可视化 PoC / GIF 证据）
- 目标: 补 GIF 动画，直观对比 3渲2 管线下的拖尾：RT 内拖尾、骨骼世界变换→地图空间 2D ribbon、混合、真 3D/粒子/残影对照；展示 RT 边界、origin 偏差、y-sort/树遮挡
- 交付: `docs/shots/2d-map-3d-trail-*.gif` + 更新报告/HTML 内嵌 + 对照 contact sheet + 截图；媒体
- 约束: 只做可视化/文档，不改游戏代码；原创简单场景；不复制素材；GIF 3–6s 可循环、标注模式/问题；无外部 CDN
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261127-015/result.md
- 文档: `docs/2d-map-3d-trail-3to2-pipeline.md` §12.6「GIF 证据」（条件/六段读数/能证明与不能证明/复现/实现陷阱）；`docs/2d-map-3d-trail-options.md` §7.1.1（内嵌 contact sheet + 2 GIF + 六段表）；交互 HTML 新增 01.6「GIF 证据」模式切换
- 验证: Playwright（Chromium，file://）0 console/page error、0 外部请求；6 模式 canvas hash 互异；暂停 350ms 稳定、播放 350ms 变化；交互 HTML 6 个 GIF 切换 naturalWidth=960、caption/active 同步；1440/390px 均 0 横向溢出；GIF 95→0 帧差 0.63–1.01× 普通帧差（无接缝）；capture tool 重跑得字节相同 GIF（sha256 一致）
- 备注: 修了 Chromium 首次 canvas 读回为空的白帧竞态（PNG<20KB 重试）；修了等轴左手投影直接拼物理 RT 相机导致的 145px 假 Δ（镜像 screen-x 后 10.5px）；读数均为几何模拟，非引擎实测

## T-20261127-014 · 补研：3渲2/RT 角色 + 骨骼绑定 3D 拖尾（T-013 follow-up）
- 线程: T-20261127-013（2D 地图 3D 拖尾调研）
- 父任务: T-20261127-013（done）
- 类型: docs-research（3渲2 / RenderTexture / 骨骼拖尾 / 2D 排序）
- 目标: 针对“3D 角色先渲到 RT，再当 2D 对象绘制”的管线，分析骨骼绑定拖尾放在哪一层：角色 RT 内 / 骨骼世界变换→地图空间 2D ribbon / 独立 3D pass+合成 / 混合；处理 RT 边界、相机投影、2D y-sort/遮挡、像素风格、移动端性能
- 交付: 更新 `docs/2d-map-3d-trail-options.md` + 新增 `docs/2d-map-3d-trail-3to2-pipeline.md` + 交互 HTML 增加 3渲2 模式/架构图 + 截图；媒体
- 约束: 只研究/写文档，不改代码；原创图表；引用引擎文档；区分事实/推断；给默认推荐与决策树
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261127-014/result.md
- 验证: Playwright（Chromium）file:// 加载 0 console/page error、0 外部资源；三栏切换/校准/深度代理/滑杆/矩阵 3渲2 预设/RT 计算器实测；1440 与 390px 无横向溢出；截图为 2× DPR

## T-20261127-013 · 调研：2D 地图角色移动的 3D 拖尾技术方案与可行性
- 来源: 飞书消息（2026-11-27，“类似幻唐志/梦幻西游手游的 2D 地图，角色移动时要 3D 拖尾特效，有哪些技术方案，评估可行性”）
- 类型: docs-research（2D/2.5D 渲染 / 拖尾 VFX / 移动端性能）
- 目标: 给出 3D 拖尾在 2D 地图中的可选技术路线、2D/3D 融合与排序/遮挡、移动端性能预算、引擎映射、分档推荐与 PoC 验收
- 交付: `docs/2d-map-3d-trail-options.md` + 交互式 HTML（对比矩阵/权重评分/筛选/方案卡）+ 截图；来源与事实/推断区分
- 约束: 只研究/写文档，不改代码；原创图表；不复制游戏素材；结论先行；覆盖 Unity/Cocos/Godot/Unreal/Three.js；移动端低端机可行性；给推荐而非罗列
- 指派: general-purpose worker（dispatcher）
- 状态: done

## T-20261125-006 · 沉淀「打击感」设计经验：浏漓顿挫与 Godot 实现参数
- 来源: 飞书消息（B 站《打击感从哪里来？杜甫一千年前就写过》，https://b23.tv/fyoa1l9，2026-11-25，2:58）
- 类型: docs-research
- 目标: 拆解视频的打击感层次（对手反应/刀停/声响/节奏），结合只狼、怪猎 0.2s 等案例，沉淀成可执行的 hit-feel 设计/审计 playbook、参数范围与 Godot 实现映射
- 交付: `docs/game-feel-hit-impact-playbook.md` + 交互 HTML 检查表 + `docs/templates/hit-feel-audit.md` + 截图；来源 URL/访问日期
- 约束: 只研究/写文档，不改代码；不复制视频/游戏素材；区分公开事实/作者观点/推断；参数给范围并标注来源；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done

## T-20261121-040 · 续跑 Godot 程序化地图调研（T-020 重试）
- 线程: T-20261121-020（程序化地图）
- 父任务: T-20261121-020（failed）；原 T-021 阻塞于此
- 类型: docs-research
- 目标: 复用 T-020 失败前产物，补完 Godot 程序化地图技术方案/案例/2–3 个复刻目标 brief，解除 T-021 阻塞
- 交付: `docs/godot-procgen-survey.md` + 交互 HTML + 截图；明确 T-021 实现 brief
- 约束: 只调研/写 brief；案例可查证；区分 Godot 原生/插件/非 Godot；不复制素材；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261121-040/result.md
- 结论: 复用 T-020 已落盘正文并补完交付与复核。3 个 demo 在 Chrome 150 headless 实测 0 console error（CA 连通块 1 / BSP 21/21 可达 / 噪声 5 河 7 POI）；案例复核修正 7 项（Cassette Beasts 原文 404→Wayback、Dome Keeper 删未证实细节、Lumencraft 补 Steam 程序化证据、Brotato 补固定竞技场证据、Road to Vostok/ΔV 改为未证实、loothammer 改为 README MIT）；T-021 brief 已就绪（A：BSP+TileSet Terrain 64×48 ≤50ms；B：噪声生物群系 96×64 ≤100ms；C 可选）。微基准沿用 T-020 数据、未重跑（版本已复核）。
- 后续: T-20261121-021（复刻实现，依赖改为本任务）

## T-20261121-041 · 续跑 AI 半成品 4 步抢救法（T-028 重试）
- 线程: T-20261121-028（AI 半成品抢救）
- 父任务: T-20261121-028（failed）
- 类型: docs-research
- 目标: 复用失败前产物，完成 playbook + 交互 HTML + taste/clarify/judge 模板
- 交付: `docs/ai-half-finished-rescue-playbook.md` + 交互 HTML + `docs/templates/` + 截图；媒体
- 约束: 只调研/写模板；不复制《烬谷盗火录》素材；模板可直接用于 dispatcher/worker prompt；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261121-041/result.md
- 结论: 4 招落成 7 步 SOP + 10 层 triage + 3 模板；交互版含 triage 向导（12 症状/10 层/JSON 导出）、否决清单编辑器（本地保存/Markdown 导出）、裁判 rubric（5 套/加权/P0 门禁/反谄媚自检）；Chrome 150 交互自测 0 控制台错误。相对 T-028 新增 HTML、2 张截图与自测证据，正文方法结论不变。
- 后续: 无（T-028 线程收口）

## T-20261121-038 · 拆解「挑战极限，一局搞定，你能顶住几波进攻」并给复刻 brief
- 来源: 飞书消息（今日头条链接，https://m.toutiao.com/is/Xt1ba_Px_vo/，文章 ID 7690271997971939903，2026-11-22）
- 类型: docs-research
- 目标: 先识别链接里的游戏/演示与真实的波次进攻机制，再给可复刻的 Godot 波次生存 vertical slice brief
- 交付: `docs/wave-defense-teardown.md`（结论先行；游戏/来源识别；核心循环/波次/难度/升级/反馈；复刻范围与验收；IP 边界；来源）+ 截图；媒体
- 约束: 只研究/写 brief，不做实现；链接页无元数据，需尝试页面 JSON/yt-dlp/搜索交叉识别；不复制游戏素材/IP；不确定处明确标注
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261121-038/result.md
- 结论: 链接是《奔奔王国》来源账号（疑似官方）的 182s 竖屏广告创意，不是完整实机；真实游戏开局约 3 波塔防后转城建/SLG，另有 20 波联盟活动；已给单场地 8 波 Godot 4.6 GL 复刻 brief（5 种敌人/2 种塔/3 个决策点/失败重开分数），并附 IP 边界与验收

## T-20261121-036 · 调研 · 小游戏换皮/重皮肤管线（B 站 BV16gs36aECJ）
- 来源: 飞书消息（B 站《同一个小游戏，一个晚上换了三套皮》，https://b23.tv/BxqFSUh，2026-11-21）
- 类型: docs-research
- 目标: 拆解“布局参考 → 风格模型洗 → 4K 修字 → 设定表切零件 → 文件名映射进游戏”的换皮流程，转成适用于本仓库的 reskin kit 规格与工具替代方案
- 交付: `docs/reskin-pipeline-teardown.md`（结论先行 + 步骤/参数 + 提示词模板 + 零件 manifest + 工具替代 + 验收 + IP 边界 + 来源）+ 交互 HTML 检查表 + 截图；媒体
- 约束: 只研究/写规格，不复制《末日小队》素材/界面；风格只做通用描述，不点名模仿在世艺术家；区分魔触（商业工具）与开源替代；不写入代码
- 指派: general-purpose worker（dispatcher）
- 状态: done

## T-20261121-033 · 调研 · 玩法创新方法与案例库（Game Designer 能力建设）
- 来源: 飞书消息（2026-11-21，“AI 做游戏越来越便宜，后续更需要玩法创新；策划 agent 是否具备，若不具备帮我推动积累”）
- 类型: docs-research
- 目标: 系统调研玩法创新的方法、案例与评估/验证流程，产出 game-designer 可复用的创新框架、评分表、案例库与针对当前项目的 idea seeds
- 交付: `docs/design/gameplay-innovation-research.md`（结论先行 + 方法/案例/评分/流程/反模式 + 来源）+ 交互 HTML（约束卡/评分器）+ 截图；媒体
- 约束: 只调研/写方法，不改代码；案例必须可查证（Balatro/Slay the Spire/Baba Is You/Outer Wilds/Hades 等），区分事实/推断；不复制 IP
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261121-033/result.md
- 备注: 10 个案例 / 24 个 idea seeds / 3 个一页 brief；交互版含约束卡随机器、五项评分器、案例卡；已发 2 张截图到飞书。

## T-20261121-032 · 调研 · 鬼灭「无限城」AI 3D 动作游戏 + MotionStage 工具
- 来源: 飞书消息（B 站《7.9万人玩过的鬼灭游戏，我是怎么用 AI 做出来的｜附开源动作工具》，https://b23.tv/MsgL53G，2026-11-21）
- 类型: docs-research
- 目标: 拆解作者用 AI 做 3D 动作游戏的流程/三个坑，并核实开源工具 MotionStage（MIT）的能力与接入方式，给本仓库 3D 动作/Blender 管线建议
- 交付: `docs/motion-stage-and-ai-3d-game-teardown.md`（结论先行 + 流程/坑 + MotionStage 技术/许可/导出 + 接入方案 + IP 边界 + 来源）+ 工具截图/证据；媒体
- 约束: 只研究，不复制鬼灭 IP/游戏素材/角色；MotionStage 为 MIT，可研究/试用但保留许可；不改游戏代码；区分作者自述与验证
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261121-032/result.md

## T-20261121-030 · 调研 · Blender 二次元女性角色管线（供美术 Agent 能力建设）
- 来源: 飞书消息（2026-11-21，“如果不具备，调研怎么把这个能力补全到美术 agent，持续迭代到接近原神品质”）
- 类型: docs-research
- 目标: 调研可复现的 Blender 二次元可爱女性角色管线（比例/脸/眼/发/服装、建模/拓扑/UV/贴图、toon/描边、绑定、导出、验收），并给出 agent skill/toolkit 设计
- 交付: `docs/agent-capabilities/blender-anime-pipeline.md`（结论先行 + 管线对比 + 许可/版本 + 质量分级 + skill 草案 + 来源）+ 截图；不写游戏代码
- 约束: 只调研；优先开源/免费工具；核实插件许可与 Blender 3.4/4.2 兼容；区分“可达风格化”与“原神级生产管线”；不复制 IP；面向 Intel HD 渲染限制
- 范围补充: 必须覆盖 Tripo 图生 3D（API/计费/输出/接入），并与 TripoSR 等方案对比
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 线程: T-20261121-029（能力建设）
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261121-030/result.md

## T-20261121-028 · 调研 · AI 半成品游戏 4 步抢救法（B 站 BV1AVs461EFQ）
- 来源: 飞书消息（B 站《AI给的半成品差点意思？4招妙手回春！》，https://b23.tv/VmLeMCN，2026-11-21）
- 类型: docs-research
- 目标: 拆解视频 4 个方法（分层诊断、先问清楚、否决清单=taste、AI 互评/中立裁判），转成适用于本仓库多 agent 流水线的 SOP、模板与验收清单
- 交付: `docs/ai-half-finished-rescue-playbook.md` + 交互 HTML（triage 向导/否决清单/裁判 rubric）+ `docs/templates/` 模板 + 截图；来源
- 约束: 只调研/写模板，不改代码；不复制《烬谷盗火录》素材；区分视频观点与验证；模板要能直接用于 dispatcher/worker prompt
- 指派: general-purpose worker（dispatcher）
- 状态: failed（已由 T-20261121-041 续跑收口）
- 后续: T-20261121-041（failed 重试；补齐交互版/截图/自测）

## T-20261121-027 · 调研 · 独立开发者 10 个开源游戏工具链（B 站 BV11D4j64Eh3）
- 来源: 飞书消息（B 站《一个人做游戏：引擎、美术、3D、配音、NPC，10 个开源工具全覆盖》，https://b23.tv/AYWbnRR，2026-11-21）
- 类型: docs-research
- 目标: 核实视频提到的 10 个开源工具的许可/能力/成熟度/硬件/集成成本，给出适合本仓库的采用矩阵与最小工作流
- 交付: `docs/open-source-solo-gamedev-toolkit.md`（结论先行 + 工具对比表 + 采用矩阵 + 风险/许可 + 来源）+ 交互 HTML（工具筛选/管线图）+ 截图；媒体
- 约束: 只调研不安装/不改造；以官方仓库/文档核实版本与许可；区分视频 claim 与已验证事实；AI 语音/美术注意版权与肖像/声音授权；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261121-027/result.md
- 结论: 本仓库主线 Godot + Blender；Whisper/OpenVoice/TripoSR/ComfyUI/SB3/Ren'Py 值得按需评估；ML-Agents（锁 Unity 6）与 RVC（声音授权风险）不进主线；ComfyUI/TripoSR 在本机 Intel Mac 需云端 GPU。视频 claim “TripoSR A100 <0.5s”“OpenVoice V2 MIT 免费商用”已用官方 README 核实。

## T-20261121-020 · 调研 · Godot 程序化地图生成技术方案与优秀案例
- 来源: 飞书消息（2026-11-21，“godot在程序化地图生成这块有哪些技术方案，以及优秀效果案例然后复刻”）
- 类型: docs-research
- 目标: 系统调研 Godot 4.6 程序化地图生成的技术方案与优秀效果案例，给出 2–3 个可复刻目标与实现 brief（含参数/验收/许可）
- 交付: `docs/godot-procgen-survey.md`（结论先行 + 技术对比表 + 案例表 + 推荐 + brief）+ 交互式 HTML + 截图；来源 URL/访问日期
- 约束: 只调研不改进游戏代码；区分 Godot 原生/插件/非 Godot 可移植；案例必须可查证，标注许可；不复制版权素材；面向 Godot 4.6 GL Compatibility / Intel HD
- 指派: general-purpose worker（dispatcher）
- 状态: failed → 产物由 T-040 补完（2026-11-22）
- 产出: 正文 HTML 在失败前已落盘；T-040 补齐截图/复核/交付，见 `docs/godot-procgen-survey.md` §7.4
- 备注: 失败原因 `API Error: Connection closed mid-response`；`docs/godot-procgen-survey.md` 与 HTML 当时已写入（16:38/16:41）但未截图、未发送、未提交
- 后续: T-20261121-021（复刻实现）、T-20261121-022（3D 海岛 deep dive）

## T-20261121-022 · 调研 · Godot 3D 海岛生成方案（T-020 follow-up）
- 来源: 飞书消息（2026-11-21，“帮我调研下 godot 如何生成 3d 海岛”）
- 线程: T-20261121-020（程序化地图调研）
- 父任务: T-20261121-020；不硬依赖（可与 T-020 并行；若 T-020 报告已出则复用其结论）
- 类型: docs-research
- 目标: 聚焦 Godot 4.6 的 3D 海岛生成：高度场/岛屿遮罩/噪声/侵蚀、网格与碰撞、水面/海岸、植被散布、LOD/分块、性能与插件选型；给可落地实现方案
- 交付: `docs/godot-3d-island-survey.md`（结论先行 + 方案对比 + 推荐栈 + MVP 步骤/参数/验收 + 来源）+ 交互 HTML（高度场/岛屿遮罩/海岸线可视化）+ 截图
- 约束: 只调研不写游戏代码；区分 Godot 原生/插件/非 Godot；核实许可与版本；面向 GL Compatibility / Intel HD；不复制版权素材
- 指派: general-purpose worker（dispatcher）
- 状态: done
- depends_on: []
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261121-022/result.md
- 结论: 默认高度场路线（257² 高度场 / 8×8 分块 / HeightMapShape3D / 预生成岸线深度图水面）；低多边形为风格化备选；体素只作后续扩展；实测 257² 生成约 1.0–1.6 s（不含侵蚀），侵蚀需离线

## T-20261121-010 · 调研 · 回合制游戏法术表现性能分析与审计方法
- 来源: 飞书消息（2026-11-21，“回合制游戏的法术表现性能分析审计一般如何处理”）
- 类型: docs-research
- 目标: 调研业界对回合制游戏法术/VFX 表现做性能分析与审计的通用做法，形成可套用到 `godot-battle/` 的审计协议、预算表与验收门槛
- 交付: `docs/spell-vfx-performance-audit.md`（结论先行 + 四层拆分 + Godot/Unity/Unreal/Three.js 映射 + 测量项/工具链/流程/门槛/报告模板）+ 交互式 HTML 检查表 + 截图；来源与访问日期
- 约束: 只调研不改进游戏代码；区分公开事实与推断；不复制素材；面向 Godot 4.6 GL Compatibility / Intel HD 6000 与移动档位；中文
- 指派: general-purpose worker（dispatcher）
- 状态: done

## T-20261120-001 · 拆解 Unity 仿绝区零 Demo
- 来源: 飞书消息（B 站 BV1FVsp6FELe，2026-11-20）
- 类型: docs-research
- 目标: 拆解「Unity | 2027届-仿绝区零Demo」的战斗、动画、渲染、UI 与制作范围，输出可复刻方案
- 交付: `docs/zzz-unity-demo-teardown.md` + 交互 HTML（复用现有设计系统）+ 截图；来源/时间点
- 约束: 只研究，不在本机安装 Unity；不复制视频/游戏素材；引用创作者/仓库；图表原创
- 指派: detached general worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261120-001/result.md

## 队列

（空）

## 已完成

## T-20261119-004 · 拆解 Windows 双击安装 APK 的开源项目
- 来源: 飞书消息（B 站 BV1XcsK6AEFs，2026-11-19）
- 类型: docs-research
- 目标: 识别视频中的 GitHub 开源项目，拆解它让 Windows 双击 APK 安装的原理、依赖、兼容性、安全风险与可复现步骤
- 交付: `docs/apk-on-windows-teardown.md` + 交互 HTML（复用现有设计系统）；来源/时间点；HTML 截图
- 约束: 只做研究，不在本机安装 Windows 工具；引用原始仓库/文档；不复制视频画面/素材；不确定处明确标注
- 指派: detached general worker（dispatcher）
- 状态: done
- 产出: /Users/ks_128/.cc-connect/tasks/done/T-20261119-004/result.md

## T-20261119-001 · 拆解 Rogue 程序化关卡生成算法
- 来源: 飞书消息（B 站 BV14Un16fEvz，2026-11-19）
- 类型: docs-research
- 目标: 拆解视频中的程序化关卡生成算法，输出技术讲义 md + 交互 HTML，并给出可在代码/Godot 中复刻的最小算法清单或示例
- 交付: `docs/procedural-generation-teardown.md`、`docs/procedural-generation-teardown-交互版.html`；可选最小算法 demo；结构校验/截图
- 约束: 只研究算法与设计思路；图表/文字原创，不复制视频画面/素材；需标注视频时间点与来源
- 指派: general-purpose
- 状态: done
- 产出: 上述 md/html；`docs/procedural-generation-demos/{generators.py,verify.py}`（ALL_GENERATORS_OK、21 seeds 连通）；`docs/shots/procedural-generation*.png`
