# S7 · 玩家体验复盘 — v0.1.0（B2 背包即护甲 · 第 1 次尝试）

> 任务：`T-20261220-004`（GTL `GTL-20261219-173826` · v0.1.0 · S7_player_review · 第 1 次尝试）· 根任务 `T-20261219-008` · 父任务 `T-20261220-003`（S6 独立美术复评）
> 角色：`game-market-researcher`（市场调研 / 深度玩家 · 独立评分，非实现者）· 生成：2026-12-20 12:35 CST
> 输入：`S1_market.*`、`S2_design.*`、`S3a_art_brief.*`、`S3b_art.*`、`S4_engineer.*`、`S5_qa.*`、`S6_art_review.*`、`docs/perf.json`、`shots/*`、`docs/game-team/state.json`、`docs/game-team/versions.json`
> 只读声明：**未改** `state.json` / `versions.*` / `VERSIONS.md` / 其他 stage `.json` / 工程代码 / 资产 / `README.md` / `docs/perf.json`；新增仅 `S7_player_review.{md,json}`、`version-metrics.json`（+ 本角色知识库 `EXPERIENCE.md`，不在本任务 commit_paths）。
> 标注：**【事实】** = 本仓库文件 / 已落盘输出可复核；**【推断】** = 基于证据的归纳；**【模拟推断】** = 5 类模拟玩家画像（**不是真人试玩**）；**【提案】** = 给下一棒的建议。
> 证据边界：本 worker 无 shell 工具 → **未重跑** Godot / GPU / ffmpeg；数值全部引自 S4/S5/S6 已落盘原始输出（S5 QA、S6 美术总监各自独立复跑过：smoke 374、autoplay 24、QA 探针 61、B2 视觉 36、S3b 视觉 32、S6 自写 47 项）。外部来源沿用 S1（访问日期 2026-12-19，WebSearch 摘要，**置信度上限=中**）；本轮无新外部检索。

---

## 0. 结论（先读）

**Verdict：`auto_verdict = positive`（按 GTL §4.3）** · `gate.name = G8_player_review` · `gate.pass = true` · `status = pass`

- **体验分 7.1 / 10**（v0.1.0）vs **基线 5.6**（v0.0.0 同 rubric 补算）→ **Δ = +1.5**（≥ +0.5 正反馈线；未取整 7.06 − 5.61 = +1.47）。
- **`perceivable_delta = true`**；一句话（31 字 ≤40）：**「背包里的物品现在真的会挡子弹——装什么、放哪格，决定你哪里中弹」**；媒体证据：`shots/demo_b2_s4.gif`（3,645,971 B ≤8MB / 10.0s / 100 帧 / 720×405）+ 同场景 before/after 合图 `shots/s6_review_before_after_block_hud.png`。
- **六维：fun 6.8 / clarity 7.3 / novelty 7.8 / depth 6.4 / polish 7.3 / replay 6.6**——**每维都有证据，无 `NOT ASSESSED` 维度，未触发 6.0 封顶**。
- **主因**：novelty +2.5（5.3→7.8，「背包格=受击体积」是品类里可 10 秒感知的新约束，S1 品类抽象里只有「容量 + 护甲/安全箱」）；clarity +1.5（首局播报 + toast 迷你格 + 正/背标 + 结算账本，QA 归因 11/11=0 fail）；fun +1.3（10s GIF 五事件可读）。
- **差在哪（扣分）**：
  1. **【S7 新发现】「放哪格」目前不可直接操作**——`backpack_panel.gd` 只有 选中 / 使用 / 丢弃（`_unhandled_input` 无换格），`inventory._find_spot` 按 y→x 首格自动落位 → 玩家只能靠**拾取顺序 / 使用 / 丢弃**间接影响布局，策略空间小于 S2 §7.1「装包/布防」叙事 → depth 6.4、next_backlog #1（不阻断本版，但 v0.2 必须补）。
  2. **K5 单一最优解中风险【模拟推断】**：固定扫描序（正 行0→1 / 背 行3→2，列 0→5）+ 每格 1 发耐久 → 「正面最前格放最便宜的 1×1」可能成事实最优；无平衡枚举 sim、无真人数据 → NOT ASSESSED，列 backlog #4/#6。
  3. **堆叠整叠 1 耐久**：medgel ×3 整条 1 耐久、一发全毁（S4 §8 已知限制）→ 模拟玩家读作「不公平」。
  4. S6 的 P2×4 未收口（账本「损毁 M 件」量词 / 世界层浮字 4.85:1 / V16 口径 / README 仍是 S3b 摆拍）+「连挡 ×N」无视觉直证。
- **门禁核对**：S5 QA PASS（p0=0 p1=0 smoke 374 autoplay 24 probe 61 归因 11/11=0）· S6 7.38 APPROVE（P0=0 P1=0 P2=4）· perf QA avg 96.29 / P95 14.32ms / dc 232（vs v0.0.0 51.04 / 28.46ms / 230，无退化）· 回归 pass → **gates_pass = true**。
- **未评估**：真人 playtest（K1 真人 60 秒 / K3 装包计时 / H1–H4 真人）→ v0.3；10 分钟浸泡；K5 平衡 sim；1920×1080；「连挡 ×N」视觉。**模拟 ≠ 真人**：5 类模拟玩家与 H1–H4 均为【模拟推断】。
- **交接**：`S8_release`。**S8 注意**：`tools/game_team_loop.py collect_media()` 按 `sorted(shots)` 取**首个 `.gif`** → `shots/demo.gif`（S3b 摆拍 2.10MB）字典序早于 `shots/demo_b2_s4.gif`（真实逻辑 3.65MB）→ finalize 会把摆拍 GIF 写进版本卡；建议 S8 前处理（见 §7 隐患 H1；S7 未改他人文件）。

---

## 1. 体验分表（6 维冻结权重 · rubric v1）

> 权重 = `state.config.experience_weights`（冻结未改）：fun .20 / clarity .15 / novelty .20 / depth .15 / polish .15 / replay .15。总分 = Σ(权重 × 维度分)，保留 1 位小数。

| 维度 | 权重 | 基线 v0.0.0 | **本版 v0.1.0** | Δ | 证据（文件 / 数值 / 现象） |
| --- | ---: | ---: | ---: | ---: | --- |
| 核心乐趣 fun | .20 | 5.5 | **6.8** | +1.3 | `shots/demo_b2_s4.gif`（10s 五事件：播报→挡下 toast/世界浮字/MINT 弧→开包命中→碎裂→损毁 toast 6.0–6.9s→结算账本）；`shots/s6_review_before_after_block_hud.png`（before 只有挨打无通道 → after 有挡弹三通道）；首 60 秒：0.0s 播报「背包格会替你挡子弹 · 受击先打最靠边的物品格」3.2s（V15：0.5s MINT 3079 → 3.5s 2998 / diff 20.1）；autoplay 4 步挡弹（`S5_qa_autoplay_output.txt` L16–19） |
| 清晰可教 clarity | .15 | 5.8 | **7.3** | +1.5 | 首局播报 `after_b2_raid_start_announce_1280x720.png`；toast 4× `s6_review_crop_toast_4x.png`（6×4 迷你格命中格 MINT 实心 + 图标 +「挡下 · 便携示波器」+「耐久 2→1」）；背包 `after_b2_block_backpack_1280x720.png`（正/背字标、分隔线 y=319、3px 命中框、底部提示「受击半区：行 0–1 正 / 行 2–3 背」、反馈行）；账本 `s6_review_crop_ledger_4x.png`；**QA 归因 total=11 fail=0**（`S5_qa.json`）；首操作代理 901ms；0.3s 仍在 / ~1.7s 消失（QA 探针） |
| 新鲜差异 novelty | .20 | 5.3 | **7.8** | +2.5 | 与 S1 品类抽象对照：2D 搜打撤（Duckov / ZERO Sievert / Quasimorph）是「网格背包=容量 + 护甲/安全箱」；本版把**格子变成受击体积**（S2 §4 WebSearch 2026-12-19 未发现同类；S2 idea novelty 5/5）；**10 秒可感知**：GIF 1.5–2.3s 挡下、6.0–6.9s 损毁、9–10s 账本；灰盒测试仍成立（S2 §3：子弹→背包格→耐久 −1→空位打中玩家→账本）；只借抽象结构、0 复制（素材/UI/文案原创，0 新 hex） |
| 决策深度 depth | .15 | 5.6 | **6.4** | +0.8 | 新取舍：容量/价值/防御不能全要（S2 §1）；耐久 = max(1, 占格数)（1×1=1 / 2×1=2 / 2×2=4，QA 61/61 覆盖 9 物品）；急救凝胶既是药也是盾；堆叠整叠 1 耐久（medgel ×3 一发全毁，S4 §8）；正/背半区由 `from_dir·aim_dir` 决定（θ=90°→front / dot<0→back，QA 61/61）→ 转身/走位可改受击半区；**K2 代理**：10 发期望伤害 空包 90 vs L1 正 54 / 背 45 / 满 24×1×1 0（`S5_qa_probe_b2_output.txt` L19）；三连发逐发重扫（scope 2→1→损毁 + medgel 损毁）。**扣分**：背包内无换格（`backpack_panel.gd` 仅 选中/使用/丢弃；`inventory._find_spot` 首格自动落位）→ 「放哪格」只能间接控制；每局 3–5 取舍成立、未到多层流派 |
| 完成度 polish | .15 | 6.2 | **7.3** | +1.1 | S5 QA PASS：P0=0 P1=0；smoke **374/374**（旧 286 + 新 88，2 连跑一致）；autoplay **24/24**；QA 探针 **61/61**；headless **0 ERROR / 0 WARNING**；S6 **7.38 APPROVE**（P0=0 P1=0）9 维 7.0–8.0，S6 自写 47/47 + 复跑 5 项；perf QA 96.29 / 14.32ms / dc 232（B2 激活 87.92 / 15.53 / 254；S4 109.67 / 13.12 / 232）；回归 pass（旧 286 / 旧 autoplay 20 / 存档 schema 不变 / 0 新 hex / 0 shader 改）。**扣分**：S6 P2×4（账本量词 / 世界层浮字 4.85:1 / V16 口径 / README 摆拍）+「连挡 ×N」无视觉直证 |
| 再玩意愿 replay | .15 | 5.4 | **6.6** | +1.2 | 【模拟推断】5 类玩家 3/5 想马上再来一局（硬核 / 轻中度 / 品类老玩家；H3 阈值 ≥3/5 恰达线）；结算账本「挡下 3 发 · 损毁 2 件」→「下一局换一套装包」钩子（S2 30 分钟循环；V7/V8 账本）；**扣分**：同一地图 9 箱 8 敌（无新内容）、「换布局」受限于无换格、无真人再开数据 |
| **总分** | **1.00** | **5.6** | **7.1** | **+1.5** | Σ = 1.36 + 1.095 + 1.56 + 0.96 + 1.095 + 0.99 = **7.06 → 7.1**；基线 = 1.10 + 0.87 + 1.06 + 0.84 + 0.93 + 0.81 = **5.61 → 5.6**；Δ = 7.1 − 5.6 = **+1.5**（未取整 +1.47） |

> 封顶规则：6/6 维有证据 → **未触发**「无证据 NOT ASSESSED → 总分 ≤6.0」。锚点口径：1–2 不可用 / 5–6 可玩 demo / 7–8 可外放 / 9–10 标杆（GTL §4.1）。

### 1.1 基线 v0.0.0 同 rubric 补算（`baseline_experience`）

| 维度 | 分 | 基线证据（v0.0.0 快照 = T-20261215-004 后、B2 之前） |
| --- | ---: | --- |
| fun | 5.5 | `shots/before_02_map_1280x720.png`、`before_04b_combat_1280x720.png`（完整循环：搜箱/交火/潜行/撤离/升级）；`docs/extraction_demo.gif`、`docs/stealth_demo.gif`；autoplay 20/20（`docs/迭代记录.md` §7.3）；「能玩」但无 B2 之外的独特钩子 |
| clarity | 5.8 | `before_02_map` 开局播报「行动开始 · 搜刮补给箱，或撑到 01:30 激活撤离点」+ HUD 5 面板 + 键位提示（「背包中按 U 使用」「R 换弹 · Shift 冲刺」）；完整键位仍靠 README；基线未测首操作时长 |
| novelty | 5.3 | 2D 俯视角搜打撤 + 2D SDF 手电软阴影潜行（T-20261215-004）→「有效组合」；品类同赛道已有 Escape from Duckov / ZERO Sievert / Quasimorph（S1 §2，访问 2026-12-19）；无新动词 |
| depth | 5.6 | 每局取舍：搜哪箱 / 24 格拿什么 / 打或潜（手电开关 ×0.55 侦测）/ 撤离时机 / 3 项升级；固定 1 图 9 箱 8 敌 |
| polish | 6.2 | E0 headless 0/0 · smoke 286 · autoplay 20/20 · perf raid avg 51.04 / P95 28.46ms / dc 230 / loadavg 6.57（`state.metrics.baseline`、`docs/perf.json.previous_task`）；S6 用同 9 维视觉 rubric 给基线 **6.45**（`S6_art_review.json.baseline_v0_0_0`）；已知限制：无音频、单图、无变种 |
| replay | 5.4 | 5 分钟一局 + 3 项永久升级 + 器材柜 + 存档；「可能」再开；单图固定 → S1 P4 重复风险；无真人数据 |
| **合计** | **5.6** | Σ = 1.10 + 0.87 + 1.06 + 0.84 + 0.93 + 0.81 = 5.61 → 5.6 |

> 口径说明：v0.0.0 从未做过 S7（`versions.json` 的 baseline `experience.total = null`，GTL §6.1 约定「在 v0.1 S7 用同 rubric 补算」）。基线分只用于算 Δ，**不重写** `versions.json`（finalize 会自动回填 baseline experience）。

---

## 2. 用户可感知 delta

- **`perceivable_delta`：是（true）**
- **一句话变更（≤40 字，玩家语言）：`背包里的物品现在真的会挡子弹——装什么、放哪格，决定你哪里中弹`**（31 字；与 S2 A8 预注册一致；无「重构 / 优化 / 修复」字样）
- **媒体证据**（全部 `godot-extraction-raid/docs/team/v0.1.0/shots/`，真实 GPU 1280×720、真实逻辑路径）：
  - **10s GIF**：`demo_b2_s4.gif` — 720×405 / 10fps / 100 帧 / 10.0s / **3,645,971 B（3.48 MiB ≤8MB）**；MP4 `demo_b2_s4.mp4`（741,328 B）
  - **同机位 before/after**：`s6_review_before_after_block_hud.png`（`before_04b_combat_1280x720.png` ↔ `after_b2_block_hud_1280x720.png`，同场景「中庭·PLAZA」同 HUD 版式）
  - **关键帧**：`after_b2_block_hud_1280x720.png`（世界层「挡下」+ MINT 弧 + HUD toast）、`s6_review_crop_toast_4x.png`、`s6_review_backpack_4x_full_vs_block.png`、`after_b2_block_backpack_1280x720.png`、`after_b2_destroy_backpack_1280x720.png`、`s6_review_crop_ledger_4x.png`、`after_b2_result_success_ledger_1280x720.png`、`after_b2_result_death_ledger_1280x720.png`
  - 证据体量：`before_*` 12 张 + `after_b2_*` 13 张 + `qa_*` 10 张 + `s6_review_*` 5 张（S7 glob 实测 after_b2_* = 13 张；S5 文档写 14 张为计数口径差，不阻断；S6 实测 shots/ ≈14.4MB ≤15MB 预算）
- **10 秒看点（GIF 序列，S6 抽帧复核）**：0s 开局播报 → 1.5–2.3s 挡下（toast MINT + 世界层「挡下」+ 朝来袭方向的弧，**无受伤红边**）→ 开包命中态（3px MINT 框 + 命中格最亮 + 反馈行）→ 损毁碎裂 0.5s → 6.0–6.9s 损毁 toast（CORAL「损毁 · 急救凝胶 / 耐久 1→0 · 已从背包移除」）→ 9–10s 结算账本「背包挡弹 · 挡下 3 发 · 损毁 2 件」。
- **A8 对照**：`perceivable_delta=true` ✓ · 一句话 ≤40 字 ✓ · 体验分 Δ +1.5 ≥ +0.5 ✓。
- **诚实注脚**：一句话里的「放哪格」在 v0.1 **只能通过拾取顺序 / 使用 / 丢弃间接控制**（无背包内换格，见 §4.4 F1）——「装什么」已完全可操作，「放哪格」是 v0.2 的必补项。

---

## 3. 5 类模拟玩家（【模拟推断】· 不是真人试玩）

> 口径：GTL §4.1「模拟 ≠ 真人」；日常版本用 5 类目标玩家画像模拟并明确标【模拟推断】；真人 playtest 在 v0.3 前执行。**以下所有分数与引语均为【模拟推断】，不得当作真人数据引用。**

| 画像 | 分（1–10） | 【模拟推断】理由（原话式归纳） |
| --- | ---: | --- |
| **硬核**（计算型：会算规则、找最优解） | **7** | 「规则确定性好：θ≤90° 正面、行 0→1 扫、占格=耐久，每发都能算清」；「但**不能主动换格**，只能靠先捡谁；最优解可能是正面最前格放最便宜的 1×1——深度停在『谁在最前』」；「medgel ×3 一发全毁反直觉」。**想再开：是**（试布局） |
| **轻中度**（碎片时间 PvE 独狼 · S1 U1 阿澈） | **7** | 「播报一句话就懂『背包会挡子弹』；掉血变挡弹、toast 迷你格告诉你哪格、结算还告诉你挡了几发」；「5 分钟一局、可暂停，不查 wiki」；「第一局不一定想到去调布局」。**想再开：是** |
| **新人**（第一次玩搜打撤） | **6** | 「首局播报 + 高亮帮我明白为什么这次没掉血」；「但正/背半区规则藏在背包底部小字，得被哨兵打一次才懂；键位多（WASD/鼠标/F/Tab/E/U/R/Shift）」；「第一局只顾着活下去」。**想再开：否（先消化）** |
| **品类老玩家**（Tarkov / ZERO Sievert / Duckov · S1 U2 老 K） | **8** | 「**不是换皮**：网格背包当受击体积是品类里没见过的新约束，10 秒 GIF 就能看出子弹被物品挡住」；「结算『挡下 3 发 · 损毁 2 件』正好对上『每发可解释』」；「但只是 L1：2 个半区 + 简化投影、不能换格、堆叠整叠一发全毁」。**想再开：是** |
| **美术向**（看可读性 / 视觉） | **7** | 「沿用既有色板（0 新 hex），toast / 账本 / 命中框字大且清晰（WCAG 最低 6.39），S6 7.38」；「世界层『挡下』浮字被光照压暗（4.85:1，P2-2）、账本『损毁 2 件』量词（P2-1）、角色剪影没变」。**想再开：不确定（先看下版优化）** |

- 均值 **7.0**；**想再开 3/5**（硬核 / 轻中度 / 品类老玩家）→ H3 阈值 ≥3/5 **恰达线**。
- `replay_intent`：**【模拟推断】3/5 想马上再来一局（试布局 / 看账本）；2/5 需要可构筑性（换格）或更多内容才再开。**

---

## 4. 客观证据核对（QA / 美术 / 性能 / 回归）

### 4.1 硬门禁（全部引自已落盘输出，S5/S6 独立复跑）

| 项 | 实测 | 阈值 | 结果 | 来源 |
| --- | --- | --- | --- | --- |
| QA verdict | **PASS** · P0=0 · P1=0 | PASS + P0=0 | ✅ | `S5_qa.json` |
| smoke | **374/374**（旧 286 + 新 88；2 连跑一致） | failures=0；新 ≥30 | ✅ | `S5_qa_smoke_output.txt` |
| autoplay | **24/24**（旧 20 + 4 步挡弹） | 全过 + ≥1 步挡弹 | ✅ | `S5_qa_autoplay_output.txt` |
| QA 探针 | **61/61** · 归因 **11/11 = 0 fail** | 归因 = 0 | ✅ | `S5_qa_probe_b2_output.txt` |
| headless | 0 ERROR / 0 WARNING | 0/0 | ✅ | `S5_qa_headless_output.txt` |
| perf（QA 独立） | **avg 96.29** / P95 **14.32ms** / P99 15.37 / 1% low 61.16 / dc max **232** / node 117 / loadavg `{2.51 5.32 4.46}` | avg≥30 且 ≥45.9；P95≤33.33 且 ≤31.3；dc≤280 | ✅ | `S5_qa_perf.json` |
| perf（B2 激活 5s） | avg 87.92 / P95 15.53ms / dc max 254（12 发 12 挡） | ≤280 提案 | ✅ | `S5_qa_perf.json` |
| perf（S4） | avg 109.67 / P95 13.12ms / dc max 232 / node 117 / loadavg `{2.58 2.81 2.70}` | 同上 | ✅ | `docs/perf.json` |
| vs 基线 v0.0.0 | 51.04 / 28.46ms / dc 230（loadavg 6.57）→ avg +88.7% / P95 −49.7% / dc +2 | 退化 ≤10% | ✅ 无退化 | `S5_qa.json` |
| 回归 | 旧 286 全过（git diff 0 删除行）、旧 autoplay 20、存档 schema 5 键/4 字段不变、新一局清零、0 新 hex、0 shader 改 | 无回归 P0=0 P1 不增 | ✅ | `S5_qa.json` |
| 美术复评 | **7.38 / APPROVE** · P0=0 · P1=0 · P2=4（9 维 7.0–8.0，基线 6.45） | ≥7.0 且 P0=0 | ✅ | `S6_art_review.json` |
| 媒体 | `demo_b2_s4.gif` 3,645,971 B（≤8MB）· 10.0s / 100 帧 / 720×405；MP4 741,328 B | GIF ≤8MB；before/after + 10s GIF | ✅ | `S5_qa.json` · `S6_art_review.json` |
| 范围 | 仅 1 个新机制（`backpack_armor.gd` + 7 文件接线 + 3 工具）；无新敌人/地图/物品表/物理 | K7 / 单变量 | ✅ | `S4_engineer.md` §2/§6 |

### 4.2 H1–H4（S2 §8.5 · 模拟 + QA 可观测代理；真人在 v0.3）

| # | 假设 | 通过线 | 本版（模拟 / 代理） | 判定 |
| --- | --- | --- | --- | --- |
| H1 | 玩家会为了挡弹调整背包 / 布局 | ≥4/5 首局至少一次 | **【模拟推断】4/5**（硬核 / 轻中度 / 品类老玩家 / 美术向会在看到「挡下 · 耐久 2→1」后调整；新人 1/5 不会）。**限定**：v0.1 能做的「调整」只有 丢弃 / 使用 / 拾取顺序（无换格） | 模拟达线（"调整"口径弱） |
| H2 | 说得出装包 / 站位策略 | ≥3/5 说出 ≥1 条 | **【模拟推断】4/5**：「便宜货/急救凝胶放正面挡枪，贵重品放背侧」「面向敌人被打正面、背对被打背侧」「占格多的能多挡几发」「半区空着直接掉血」 | 模拟达线 |
| H3 | 想再来一局 | ≥3/5 | **【模拟推断】3/5**（硬核 / 轻中度 / 品类老玩家） | 恰达线 |
| H4 | 可读 / 不烦：装包 <30s；0 次「不知道哪格中弹」；首操作 ≤60s | 3 项 | 装包：**【模拟推断】** 1 次调整 2–3 步 ≈5–10s（**真人计时 NOT ASSESSED**，K3）；「不知道哪格中弹」：**QA 归因 11/11 = 0 fail**；首操作：**QA 代理 901ms**（headless 进程启动→基地可交互；真人 NOT ASSESSED） | 代理/模拟 pass |

### 4.3 K1–K7 kill 条件逐条（S7 侧）

| # | kill 条件 | 本版证据 | 结论 |
| --- | --- | --- | --- |
| K1 | 5 人中 ≥3 人 60 秒说不出「背包挡子弹/哪格中弹」，或 QA「受击无法归因」>0 | QA 归因 **0/11**；【模拟推断】4/5 说得出（同 H2）；真人 60 秒测试 **NOT ASSESSED**（v0.3） | **未触发**（真人待 v0.3） |
| K2 | 空包 10 发受击期望伤害 ≤ 任意典型装包 | QA 信息性代理（每发 9 伤害、忽略无敌帧）：**空包 90** vs L1 正面 54 / L1 背侧 45 / 满 24×1×1 **0** → 非空包更优（`S5_qa_probe_b2_output.txt` L19） | **未触发**（代理仅 2 种装包；终判需 backlog #6） |
| K3 | 装包平均 >30 秒，或背包操作步数 > 战斗操作步数 | **NOT ASSESSED**（无真人计时）；【模拟推断】1 次调整 2–3 步 ≈5–10s；且无换格功能 → 操作步数天然少 | NOT ASSESSED |
| K4 | 做不出可玩 10 分钟 / smoke 新断言 <30 或不稳 / P95>33.33 或 avg<30 经 1 轮未解 | smoke 新 **88 ≥ 30** 且 2 连跑稳定；P95 14.32 ≤33.33；avg 96.29 ≥30；autoplay 完整循环 24/24（10s wall、300s 局） | **未触发** |
| K5 | 某一物品或某一布局永远占优（≥4/5 模拟玩家同一选择且说不出理由） | **【模拟推断】中风险**：固定扫描序 + 每格 1 发 → 「正面最前格放最便宜的 1×1」可能事实最优；无平衡枚举 sim、无真人 → **NOT ASSESSED**（不判触发） | NOT ASSESSED（列 backlog #4/#6） |
| K6 | 10s GIF 展示不出「子弹被背包物品挡住」，或 S7 判无差异 | `demo_b2_s4.gif` 1.5–2.3s 挡下（toast+弧+浮字）、6.0–6.9s 损毁、9–10s 账本；S7 判有可感知差异（§2） | **未触发** |
| K7 | 成立需要 >1 个新系统（全物理/新物品表/新敌人/新地图） | 仅 1 个新机制（`backpack_armor.gd` + 接线）；无新敌人/地图/物品表/物理 | **未触发** |

### 4.4 S7 自身新发现（不改他人文件，写进 backlog / notes）

- **F1（深度缺口 · 代码级）**：`scripts/backpack_panel.gd` `_unhandled_input`（L203–244）只有 选中 / 使用(U) / 丢弃(X) / 关闭，**没有背包内换格或拖拽**；`scripts/inventory.gd` `_find_spot`（L87–92）按 y→x 首格自动落位，`add_item` 只往首个空位放 → 玩家对「放哪格」的唯一影响是**拾取顺序、使用（急救凝胶）、丢弃后重捡**。S2 §7.1 的「装包/布防——把物品放进 6×4 格」在 v0.1 只落地了一半 → depth 6.4（未给更高）+ next_backlog #1。
- **F2（K5 中风险）**：扫描序固定（正 行 0→1 / 背 行 3→2，行内列 0→5）且耐久 = 占格数（1 格 = 1 发）→ 正面最前格的物品吃掉该半区**直到损毁**的全部子弹；「把最便宜的 1×1 放最前」可能是事实最优 → 需枚举布局 / 10 发期望 sim 验证（backlog #4/#6）。
- **F3（anti-intuitive 规则）**：堆叠整叠 1 耐久——medgel ×3 一条目 `dur_max = max(1, 1×1) = 1`，一发损毁整叠 ×3（S4 §8 已知限制；QA 探针「medgel 整叠损毁」）→ 模拟玩家读作「不公平/反直觉」（backlog #4）。
- **F4（S8 隐患）**：`tools/game_team_loop.py collect_media()`（L1469–1489）按 `sorted(shots.iterdir())` 取**第一个 `.gif`**；`demo.gif`（S3b 摆拍）字典序早于 `demo_b2_s4.gif`（真实逻辑）→ finalize 的版本卡 GIF 会指向摆拍。同理 `before[]` 前三 = `before_02_map_1280x720.png`、`before_04b_combat_1280x720.png`、`before_04b_combat_25pct.png`（含 25% 派生图），`after[]` 前三 = `after_b2_block_backpack_1280x720.png`、`after_b2_block_backpack_4x.png`、`after_b2_block_hud_1280x720.png`。**S7 只读不改** → 交 S8 处理（重命名/清理或调整 finalize 的选取规则，并顺手换 README 效果展示）。
- **F5（计数口径差 · 非阻断）**：`S5_qa.json` 记 `after_b2_* 14 张`，S7 glob 实测 **13 张**（12×1280×720 + 1×4×）；按实测 13 写，不改 S5 文件。

---

## 5. 是否正反馈（GTL §4.3 规则 · 自动判定）

| 条件 | 结果 | 依据 |
| --- | --- | --- |
| `gates_pass` | **true** | S5 `status=pass`；QA P0=0；P95 14.32ms ≤33.33；avg 96.29 ≥30；S6 APPROVE 7.38 ≥7.0 且 P0=0；`regression.verdict=pass` |
| `perceivable` | **true** | `perceivable_delta=true` ∧ one_line_change 非空（31 字）∧ before/after + GIF 真实存在 |
| `delta` | **+1.5** | 7.1 − 5.6（均同 rubric v1；未取整 7.06 − 5.61） |
| **`auto_verdict`** | **positive** | `gates_pass ∧ perceivable ∧ delta ≥ +0.5` |
| `user_verdict` / `effective_verdict` | null / pending | 用户可在看板「认可/不认可」覆盖自动判定；S7 不代替用户裁定 |

> 若用户不认可 → `effective_verdict ≠ positive`（计 streak）；若用户认可 → 保持 positive（streak → 0）。最终由 `finalize`（S8）写入 `versions.json`。

---

## 6. 下版 backlog（≥3 条）与下一版假设

> 交 v0.2.0 S1/S2 裁决；不改 `docs/game-team/backlog.md`（finalize 会 append）。注：backlog #1 的「背包内换格」指把**已装物品移到指定格**（非被否的 N18「背包朝向旋转」——N18 仍保持否决/暂缓，不在本建议内）。

| # | 建议 | 证据 / 来源 | 建议 owner | 验收方向 |
| --- | --- | --- | --- | --- |
| 1 | **背包内换格**（把已装物品移到指定格，2 步内）——让「放哪格」从自动落位变成可操作（v0.2 Branch A 必做；非 N18 背包朝向旋转） | S7 F1：`backpack_panel.gd` 无换格；`inventory._find_spot` 首格自动落位；S2 §7.1 成功句「放哪格」 | game-designer → game-engineer | 面板内 2 步内把 1 件物品移到指定格；H1 ≥4/5 首局主动改布局 |
| 2 | **方向性受击预告（N6 意图公开，S2 top3 19 分）**——开火前 0.5s 亮出将命中的背包格，配合换格 / 转身形成「站位改判」 | S2 §7.2（v0.2 Branch A 首选）；pre-registered GTL §6.2 | game-designer | 同 S2 §7.2 H1–H4：≥4/5 主动走位/转身改判；≥3/5 说得出取舍 |
| 3 | **S6 P2×4 收口**：P2-1 账本「损毁 M 件」→「项」或 Σcount；P2-2 世界层浮字/弧改挂 ui_layer（峰值 ≥6:1）；P2-3 V16 口径改「背包多边形区 G 均值差 ≥20」；「连挡 ×N」补静态帧/抽帧直证 | `S6_art_review.json.p2` | game-artist / game-engineer | 重拍后 V7/V8/V1/V11/V16 仍过；连挡帧直证 |
| 4 | **耐久 / 堆叠规则 1 轮调参**：堆叠整叠 1 耐久（medgel ×3 一发全毁）反直觉；固定扫描序 + 1 格 1 发 → 「最便宜 1×1 放最前」可能单一最优（K5） | S4 §8 已知限制；S7 F2/F3 | game-designer（数值）+ game-engineer | 5 种典型装包 × 10 发期望 sim；无 ≥4/5 无理由同选；仍非空包最优（K2） |
| 5 | **首局真人 5 人 60 秒可读性 + 装包计时（K1/K3）** | GTL §4.1（v0.3 前真人 playtest）；S2 §8.5 口径 | 用户 / game-qa-lead | ≥4/5 说得出「背包挡子弹/哪格中弹」；装包 <30s；0 次「不知道哪格中弹」 |
| 6 | **K2/K5 平衡 sim（终判）**：3 种典型装包（便宜盾 / 贵重盾 / 混合）× 10 发期望 + 无敌帧语义；枚举「最优布局」 | QA 代理仅 L1 2 种装包（90 vs 54/45/0） | game-engineer / S7 | 空包 10 发期望 ≥ 任一典型装包 → 不触发 K2；无单一最优 → 不触发 K5 |
| 7 | **README 效果展示换真实逻辑产物**：`after_s3b_*` + `demo.gif` → `after_b2_block_hud` / `after_b2_block_backpack` / `after_b2_result_success_ledger` + `demo_b2_s4.gif` | S6 P2-4；S7 F4（finalize 取 gif 字典序） | S8（或 game-artist） | 相对链接 0 缺失；引用 4 文件真实存在；版本卡 GIF = 真实逻辑演示 |

**`next_hypothesis`（可证伪）**：
> **v0.2.0（GTL §6.2 Branch A 预注册）**：把 B2 从「能用」推进到「能读、可构筑」——加入**背包内换格**（把已装物品移到指定格，非被否 N18 背包朝向旋转；让「放哪格」可操作）+ 1 件占格「防弹板」+ 敌人开火前 0.5s 亮出将命中的背包格（N6）；若成立，则 **≥4/5** 模拟/真人玩家能说出 ≥1 条「带什么 / 放哪格 / 怎么站」策略并**首局至少一次主动改布局**，送受击归因可读率 **≥90%**，体验分相对 v0.1.0 **Δ ≥ +0.5**；若 **<3/5 说得出策略** 或 **Δ < +0.5** → 该扩展不成立，S2 须换假设（或评估 Branch B · B9 假声源）。

---

## 7. 未评估项 · 证据边界 · 隐患

**NOT ASSESSED（本版不判）**
- **真人 playtest**：5 人 60 秒 K1、装包计时 K3、首操作真人时长、H1–H4 真人版 → v0.3（GTL §4.1）。
- **K5 单一最优解**：无布局枚举 / 平衡 sim；仅【模拟推断】中风险（F2）。
- **10 分钟浸泡稳定性 / 内存泄漏**：仅 10s perf + 5s B2 激活采样。
- **1920×1080 实机、手柄 / 触屏、音频**：基线已知限制，沿用基线 NOT ASSESSED。
- **「连挡 ×N」文案的视觉直证**：仅 smoke 逻辑断言（combo=1→2、1.5s 清零）；S6 已列 NOT ASSESSED。
- **「首 60 秒想继续」的真人答案**：fun 6.8 含【模拟推断】。

**证据边界**
- 本 worker 无 shell 工具 → **未复跑**任何 Godot / GPU / ffmpeg 命令；全部数值引自 S4/S5/S6 已落盘输出（S5 QA 与 S6 AD 各自独立复跑：smoke 374、autoplay 24、QA 探针 61、B2 视觉 36、S3b 视觉 32、S6 自写 47）。
- 外部来源沿用 S1（访问日期 2026-12-19；WebSearch 摘要，**置信度上限=中**；WebFetch 当日被拦截）；S7 引用外部仅作品类抽象对照（Duckov / ZERO Sievert / Quasimorph → 「网格背包=容量」），**同源去重后只作 1 条方向证据**，不作数值依据。
- 模拟 ≠ 真人：§3 的 5 类玩家、§4.2 的 H1–H4、§4.3 的 K1/K5 模拟部分均为【模拟推断】。
- 无新 IP 复制：仅沿用 S1/S2 的抽象结构对照；未复制任何竞品素材 / UI / 文案 / 数值。

**隐患（交 S8 / 下一棒，S7 未改）**
- **H1**：`collect_media()` 取首个 `.gif` → `shots/demo.gif`（S3b 摆拍）会压过 `shots/demo_b2_s4.gif`（真实逻辑）；`before[]`/`after[]` 前 3 张含 25%/4× 派生图（F4）。
- **H2**：README「效果展示」仍是 S3b 摆拍（S6 P2-4）。
- **H3**：S4/S5/S6 文档无阻断性错误；仅 S5 notes 已记录的 S4 文案差异（2 连跑多 1 行暂停计时文案）+ F5 的 after_b2_* 计数差（S5 14 vs 实测 13）——沿用，不重复计。

---

## 8. G8 自检

| 检查项 | 结果 | 证据 |
| --- | --- | --- |
| 6 维各有证据（无 NOT ASSESSED 维度） | ✅ 6/6 | §1 表；`S7_player_review.json.experience.dims` + `dim_evidence` |
| 权重冻结未改 | ✅ | 与 `state.config.experience_weights` 完全一致（rubric v1） |
| 总分 = Σ(权重×分)，1 位小数 | ✅ 7.06 → 7.1 | §1；基线 5.61 → 5.6 |
| v0.0.0 同 rubric 补算 `baseline_experience` | ✅ 5.6 | §1.1；`S7_player_review.json.baseline_experience` |
| Δ 按规则 + 正反馈判定 | ✅ +1.5 ≥ +0.5 → auto positive | §5；GTL §4.3 规则 |
| `perceivable_delta` 挂媒体 | ✅ true | GIF 3.65MB + before/after 合图 + 关键帧 |
| `one_line_change` ≤40 字玩家语言、无「重构/优化」 | ✅ 31 字 | §2 |
| 5 类模拟玩家 1–10 分 + 理由 + 【模拟推断】 | ✅ 5/5 | §3 |
| `next_backlog` ≥3 | ✅ 7 条 | §6 |
| `next_hypothesis` 可证伪 | ✅ 含阈值（≥4/5 / ≥90% / Δ≥+0.5 / <3/5 判不成立） | §6 |
| H1–H4 / K1–K7 逐条 | ✅ | §4.2 / §4.3 |
| 未越界（不改 state/versions/其他 stage json/代码/资产/README） | ✅ | 只写 `S7_player_review.{md,json}`、`version-metrics.json`（+ 本角色知识库） |
| 未伪造真人试玩 | ✅ | 全部标【模拟推断】；真人 → NOT ASSESSED |
| gate json 字段完整 | ✅ | `stage/version/task_id/generated_at/status/gate{name,pass,checks[],notes}/artifacts[]/next` |

**G8 判定：pass**（见 `S7_player_review.json.gate`）。交接：`S8_release`（`python3 tools/game_team_loop.py finalize --version v0.1.0`）。

---

## 9. 相对父任务（T-20261220-003 · S6）新增

- 首次给出 **v0.1.0 体验分 7.1（6 维 + 证据）** 与 **v0.0.0 基线同 rubric 补算 5.6**，Δ **+1.5** → GTL §4.3 `auto_verdict = positive`。
- 首次给出 **`perceivable_delta=true` + 31 字一句话 + 媒体挂载**（A8 通过）。
- 首次给出 **5 类模拟玩家**（7/7/6/8/7，均值 7.0，3/5 想再开）+ H1–H4 模拟/代理结论 + K1–K7 逐条（K3/K5 NOT ASSESSED）。
- 首次产出 `version-metrics.json`（experience / perceivable_delta / one_line_change / next_hypothesis / next_backlog / perf / smoke_checks）。
- 新发现 F1（背包内无换格 → 「放哪格」不可直接操作）、F2（K5 中风险）、F3（堆叠整叠 1 耐久）、F4（finalize 取 gif 字典序隐患）、F5（after_b2_* 计数差）→ 7 条 next_backlog + next_hypothesis。
- 未改任何他人文件；经验回流 `docs/agent-knowledge/game-market-researcher/EXPERIENCE.md` +3 条。
