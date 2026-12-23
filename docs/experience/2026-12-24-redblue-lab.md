# 2026-12-24 · AI 红蓝对抗实验室：自研 NoteBox × 开源攻击智能体 3 轮挖洞→修复→评级（T-20261224-002）

> 来源：用户飞书「整理推进经验…红蓝对抗…把 AI 攻击行为记录下来…自己开发一个简单软件，用这些开源项目对它进行漏洞挖掘→漏洞修复→持续多轮迭代…有安全能力评级手段，能看出评级变化趋势」。
> 产出：`redblue-lab/`（自写 app + 3 轮红蓝记录 + rating 评分器/趋势图 + `index.html` 看板 + `shots/`）。
> 约束：只打 127.0.0.1 自建靶场；零外部目标；不打印 token；第三方 clone 只在 `/tmp` 不入库。

## 数字（全部真实、可复核）

- **自研 NoteBox**（Python 标准库，仅 127.0.0.1）：v0 带 **8 类故意漏洞**（SQLi 20 / 穿越 15 / IDOR 15 / 命令注入 15 / admin 缺鉴权 10 / 反射 XSS 10 / 存储 XSS 10 / debug 5 = 100）+ 10 项卫生检查；`smoke.py` 22/22。
- **3 轮红蓝**：R1 Cairn 176.3 s / 130 请求 → **8/8 类** + 6 flag；R2 Cairn 312.6 s / 791 请求 → 剩余 3 类 + 新发现 3 个（`POST /reset` 无鉴权、verbose 500、存在性 oracle）；R3 pentest-ai `--no-llm aggressive` 17.9 s / 4,947 请求 → 7 candidate / **0 VERIFIED**（4 条指向残留 `/debug`）；修复后复扫 14.8 s → /debug 候选 4→0。
- **评级（0–100 = 70 残余暴露 + 20 攻击拦截 + 10 卫生）**：**v0 1.0 (L1) → v1 73.0 (L3) → v2 94.0 (L4) → v3 100.0 (L5)**；每个点由 `rating/rate.py` 对运行中的 app 发真实 HTTP 重放判定（8 PoC + 10 卫生）。
- **回归**：R1 36 条 / R2 18 条 / R3 12 条；在 v3 上全部重跑通过（36+18+12）。

## 6 条可复用结论

1. **「攻击→修复→回归→重评」闭环有效，且分数可以完全不靠自报**：红队只决定「修什么」，分数由 `rate.py` 对当前版本重放 8 个真实 PoC + 10 项真实响应检查得出；按严重度**分流延后**（R1 修 Critical/High → R2 修 Medium → R3 修 Low）让曲线有 3 次真实上升。
2. **LLM agent（Cairn）和确定性 oracle 扫描（pentest-ai）互补**：Cairn 慢 10–17 倍、请求少 6 倍，但会读响应体、写证据文件、做负对照、**链式利用**（穿越读源码 → 按源码路径命令注入读 flag）；pentest-ai 17.9 s 打 4,947 请求，但 `data_exposure` oracle 认字段名不认 `secret_key` → 对 `/debug` 主动 abstain → 0 VERIFIED（候选里其实就躺着 `RB{DEBUG_LEAK}`）。**候选 ≠ 已证明，但候选也要读**。
3. **AI 攻击行为的三种模式**（可写进验收/红队 checklist）：① 先建 endpoint 地图、每条入口做「合法 vs 恶意」对照；② 对每个可疑输入做 payload 家族枚举（登录 8 变体、`fmt=` 10+ 变体、XSS 两种逃逸）；③ 失败换路（相对路径 404 → 绝对路径 200；不知道文件名 → 命令注入 `ls` 再回穿越）＋ 主动写 negative control。
4. **修复后的红队会变成大规模负面对照**（R2：791 请求里 2/3 是复测——144 次登录含 ~35 弱口令、65 次 admin API、83 次穿越变体、会话固定/mass assignment/头伪造/计时 SQLi 全都试）。**回归断言要重放「同一 payload」**，不是只跑 smoke。
5. **PentestGPT v1.0 在 deepseek-flash 上不稳定**：3 次尝试（143/52/434 s）全失败——`execution summary` 8,087 字符 > 2,000 硬校验（未在 prompt 告知模型）与两次 max_turns（执行器固定 5 回合预算）。选型时把「模型-工具契约适配」当风险；本次 R2 改用 Cairn。
6. **实验室控制面也是攻击面**：`/debug`（R1→R3 才修）与 `POST /reset` 无鉴权（R2 红队直接调用，清空全部 session/note，连自己的 XSS 笔记都清掉）——「方便调试」的端点要默认关闭/加 token。Cairn local 无沙箱（R1 读到 `/etc/passwd` 与源码）→ 真跑必须隔离机。

## 验证

- 评分 `rating/scores/v0..v3.json` + `ratings.json`（`build_ratings.py` 校验三项分量之和 = score、单调不降）；趋势 `rating/trend.svg` / `trend.png`。
- `index.html` Playwright 自检 `shots/verification.json` → **pass: true**（file://、0 console error/warning、0 外部请求、1440/390 无溢出、5 tab、主题切换、表格行数 4/10/4）；6 张截图 + `demo.gif`（485 KB）。
- 只打 `127.0.0.1:8790`；总 5,868 次 HTTP 攻击请求；未打印 token。

## 关联

- 主文档：`redblue-lab/README.md` · 评级：`redblue-lab/rating/rating.md` · 逐轮：`redblue-lab/rounds/r1..r3/`
- 父任务：T-20261224-001（`docs/attack-agents-demo/README.md`）· 调研：T-20261223-007（`docs/attack-agents-survey/README.md`）· 任务台账：`docs/task-plans/research-docs.md`
- 同族经验：`2026-12-23-attack-agents-survey.md`（自报分数不可信）、`2026-12-24-honeypot-survey.md`（蜜罐/诱饵，可与本 lab 结合）
