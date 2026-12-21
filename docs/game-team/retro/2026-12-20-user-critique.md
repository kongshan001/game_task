# 用户差评复盘 · GTL 为什么只出「微调」不是「质变」

> 任务：**T-20261220-012** · 角色：`game-red-team`（独立红队 · 只读审计）
> 触发：用户 2026-12-20 批评——「感觉你们好像没有在干活的感觉」「跟原来做过的一些游戏 Demo 相比没有明显、质变的差异，总感觉是微调」「整个团队里面各个 Agent 你们都在干些什么」；GTL 已 `--pause`（`docs/game-team/state.json` → `paused: true`、`docs/game-team/PAUSED` 20:52）。
> 只读声明：本报告不改代码 / 资产 / `state.json` / `versions.*` / 别人的报告；只新增 `docs/game-team/retro/`（+ 更新 `docs/task-plans/game-demos.md` 的 T-20261220-012 状态）。
> 标注：**【事实】** = 仓库文件 / git / 命令输出可复核（命令见 §9）；**【推断】** = 红队归纳；**【提案】** = 建议，未落地。
> 一句话：**不是 Agent 偷懒——GTL v1.0 的规则把「质变」排除在可达状态之外，机器「正确」地只能产出微调。**

---

## 0. 红队判词（结论先行）

1. **用户批评成立【事实】。** GTL v1.0 这台 9-stage 机器按设计跑得几乎完美：extraction-raid v0.1.0 9/9 stage 一次过、0 修复轮、0 blocked；两轮 14 个 stage 任务 0 失败。**问题不在执行，在设计。**
2. **它的输出上限 = 微调，而且是可推导的**：单变量主假设（一版只准 1 个 idea）+ Δ≥+0.5 即 positive + 「10 秒可懂」+ 「不做内容量扩张」+ 无对标差距硬指标 + 无重做分支 → 最优解就是「1 个新动词/反馈层的 L1」。
3. **「正反馈」是 LLM 自评**：v0.1.0 的 7.1 分（Δ +1.5）来自 `game-market-researcher` 的 5 个【模拟推断】玩家；基线 5.6 是**同一次 S7 补算**；`user_verdict: null`（从未向用户要过裁定）；`red_team.active: false`（红队一次没跑）。**没有一个人/一份外部数据说过「这是质变」。**
4. **产出结构失真（最刺眼）**：extraction v0.1.0 的 `docs/team/v0.1.0/` = **45 个顶层文件 + 57 张图 = 102 文件 / 667,621 B**，md+json **5,021 行**；真正进游戏运行时的新代码 **884 行**（另 545 行摆拍工具、1,053 行测试工具）。**文档:运行时新代码 ≈ 5.6 : 1（按行）**；玩家在 10 秒 GIF 里能看到的 5 个瞬间，全部来自 2 个角色的 1,312 行（artist 428 + engineer 884）。
5. **硬伤：版本卡的主 GIF 是摆拍**。`VERSION.md` 的 GIF 指向 `shots/demo.gif`（md5 `1cacbaa7…` = **S3b 纯视觉摆拍**），不是 S4 真实逻辑的 `demo_b2_s4.gif`（md5 `5834c2b7…`）。S7 已预警（H1/F4），S8 未处理 → **用户看到的「效果展示」本身就不是真实逻辑。**
6. **第二轮已在复制同一个剧本**：papercraft-town v0.1.0「收放即开关」= 把基线**已有**的全局折起动画改成逐件折——S3a 自己写「基线画面本身很好…**本版不需要重画**」「**禁止重画/重调场景光照、机位、移轴、ACES、颗粒、阴影**」；S4 进行中 → 20:52 被 pause。

**建议（由用户裁定）**：**不要按 v1.0 直接 `--resume`**（会继续出微调）。
- 不选 `stop`：两个项目 + 看板/状态机/门禁可复用。
- 不选「v1.0 的 `iterate`」：换一个主假设、机器不变 → 还是微调。
- 选 **pivot the process = 升到 GTL v2.0「质变模型」**（§6 条款草案可直接抄进 `docs/workflows/game-team-loop.md`），再从 §7 的 6 个质变 brief 里由用户挑 1 个做第一个 `major` 试点。
- 1 秒命令（主 Agent 可执行，本报告未改 state）：`python3 tools/game_team_loop.py --decide pivot --hypothesis "GTL v2.0 major：<选中的 brief>"`。

---

## 1. 一页数字（v0.1.0 两轮）

| 项 | `godot-extraction-raid` v0.1.0（已发布） | `web-papercraft-town` v0.1.0（在跑，S4 时 pause） |
| --- | --- | --- |
| 状态 | S1→S8 全过，`positive`，已进 archive | S1–S3b pass；S4 任务 T-20261220-011 19:xx enqueued → 20:52 pause |
| stage 任务 | 9 个（T-20261219-008 → T-20261220-005）+ 0 修复 | 5 个已入队（T-20261220-006 → 011） |
| 墙钟 | 12-19 18:57 → 12-20 13:07 ≈ **18.2 h**（含跨夜） | 15:14 → 20:52 ≈ 5.6 h |
| stage 产物 | 45 文件 + 57 图 = **102 文件 / 667,621 B**（图 14 MB） | `docs/team/v0.1.0` **37 MB**、29 张图、S1–S4 文本 4,351 行+ |
| md+json | **5,021 行 / 505,734 B** | S1–S4 4,351 行 |
| 运行时代码 | **+884 / −19 行**（`scripts/`，不含 545 行摆拍工具） | S3b `fold_hint.js` 400 行 + css/html；S4（在跑）+245/−53 |
| 体验分 | 5.6 → 7.1（Δ **+1.5**）· 5 类【模拟推断】· 基线同轮补算 | — |
| 美术复评 | 6.45 → **7.38** APPROVE（P2×4 未收口） | 基线 7.49 → 目标 7.89 |
| QA | PASS · smoke 374（旧 286+新 88）· autoplay 24 · probe 61 · P95 14.32ms | — |
| 红队 | **未跑**（`red_team.active=false`，streak 只到 0） | 未跑 |
| 用户裁定 | **null**（从未要过） | null |

时间线【事实，git log】：`12-19 18:57 S1 → 19:21 S2 → 20:15 S3a → 21:21 S3b → 22:24 S4 →（跨夜）→ 12-20 10:29 S5 → 11:16 S6 → 12:15 S7 → 13:07 S8 → 15:14 init papercraft → 15:23 S1 → 16:22 S2 → 17:34 S3a → 19:14 S3b → 20:07 S4 enqueued → 20:52 PAUSE`

---

## 2. 逐 Agent 审计（回答「各个 Agent 都在干些什么」）

### 2.1 审计总表 —— `godot-extraction-raid` v0.1.0（已发布轮）

| 角色 | 实际产出（文件 · 数字） | 量（行/字节） | 运行时新代码 | 对「玩家看到什么」的直接贡献 | 判定 |
| --- | --- | ---: | ---: | --- | --- |
| `game-market-researcher` | `S1_market.md` 260 行 + `.json` 825 行（8 top 游戏 / 9 痛点 / 8 机会 / 3 人设）；`S7_player_review.md` 232 行 + `.json` 247 行 + `version-metrics.json` | **1,564 行 / 159.6 KB** | 0 | 选方向（S1 建议 B2）+ 打 7.1 分 →「positive」 | 📄 写文档 + **自评**（无真人） |
| `game-designer` | `S2_design.md` 408 行 + `.json` 255 行：29 ideas、五项评分、H1–H4、A1–A9、K1–K7、scope lock | 663 行 / 74.3 KB | 0 | 选中「背包即护甲」——**但 GTL §6.2 开跑前已预注册 B2** | 📄 写文档（复核预注册） |
| `game-art-director` | `S3a_art_brief` 491+514 行（P0×4 / P1×2 / P2×2，V1–V17）；`S6_art_review` 269+197 行（9 维 7.38 APPROVE）；`s6_review_check.py` 18.7 KB（47 checks）；5 张 s6 裁图 | **1,471 行 / 155.8 KB** | 0 | 把「质变」写成「反馈层 4 个 P0」；打分 6.45→7.38 | 📄 写文档 + 打分（不画一帧） |
| `game-artist` | `hit_feedback.gd` 428 行（新）；`preview_b2_visual.gd` 545 行（摆拍工具，不进游戏）；`ui_theme.gd` +5 注释；13 张 `after_s3b_*`；`demo.gif` 2.10 MB + mp4；`check_s3b_visual.py` 249 行 | 357 行文档 + **978 行代码** | **428** | 全部「新视觉」= 反馈层：toast / 命中高亮 / 耐久点 / 碎裂 / 结算账本 / 首局播报 | ✅ 真干活（但只加「提示与反馈」） |
| `game-engineer` | `backpack_armor.gd` 120 行（新）+ `main.gd` +173 / `backpack_panel.gd` +113 / `hud.gd` 26 / `player.gd` 7 / `result_screen.gd` 6 / `inventory.gd` 4 / `enemy_bullet.gd` 2；smoke +355、autoplay +12、`screenshot_b2.gd` 248、`check_b2_visual.py` 318、`capture_b2.gd` 104 | 373 行文档 + **884 行运行时** + 1,053 行工具 | **884** | 唯一的新玩法逻辑：半区扫描 + 格耐久挡弹 + 接线 | ✅ 真干活（L1 最小实现 + 接线） |
| `game-qa-lead` | `S5_qa.md` 254 + `.json` 249 行；`qa_probe_b2.gd` 20.9 KB（61 checks）+ `qa_perf.gd` 8.9 KB + `qa_screenshot.gd` 5.5 KB + `qa_check_shots.py` 7.0 KB；10 张 qa 图；`verification.txt` 47 行 | 503 行 + 42.3 KB 脚本 | 0 | 「没坏」的证明（回归 / 性能 / 归因 11/11） | ✅ 独立复跑（证明的是「没坏」不是「好玩」） |
| `game-red-team` | **0**（`state.red_team.active=false`；止损才触发，而 v0.1.0 positive → streak=0） | 0 | 0 | **0** | ❌ **缺席**（设计如此） |
| GTL 调度 `game_team_loop.py` | 9 stage、state/versions/看板；0 修复轮 / 0 blocked / 0 失败 | — | — | 0（机器正常） | ⚙️ 按设计执行 |
| 主 Agent | `--pause` 等 1 秒命令 | — | — | 0 | — |

### 2.2 产量归因：谁在真干活

| 类型 | 谁 | 量（extraction v0.1.0） |
| --- | --- | ---: |
| **真正进游戏运行时的新代码** | artist 428 + engineer 884 | **1,312 行**（= 脚本新增 1,432 的 92%） |
| 测试 / 证据 / 摆拍工具 | engineer + qa | 1,053 行 |
| 文档 / 评分 / 复述 | 各角色 | md+json **5,021 行（506 KB）** |
| 玩家能感知的「唯一新东西」 | B2 背包即护甲（**1 个 idea / 29**） | 120 行新模块 + 接线 + 428 行反馈层 |

- **换算**：每 1 行运行时新代码，背后是 **5.6 行** md+json（5,021 / 884）。
- **复述量**：`背包即护甲` 出现在 **17** 个文件，`B2` 出现在 **37** 个文件（`grep -rl` 实测）。
- **29 个 idea 只选 1 个，且这个 idea 在 loop 开跑前的 GTL §6.2 里已经写死**：`game-team-loop.md:687`「v0.1.0 ·「背包即护甲」L1（B2）」；S2 自述「主假设与 GTL §6.2 预注册一致」→ **S1/S2 的「29 ideas + 五项评分」是复核，不是发现**。

### 2.3 逐角色判词（哪句话该说）

- **`game-market-researcher`（S1/S7）** —— 唯一「对外看」的角色，但 WebFetch 被本机域名校验拦截 → S1 引用全是 WebSearch 摘要、置信度上限=中；S7 自述 **「本 worker 无 shell 工具 → 未重跑任何 Godot / GPU / ffmpeg」**，数字全部引自 S4/S5/S6。它的 7.1 分 = 5 个它自己编的【模拟推断】玩家。**它不是「玩家」，是另一个 LLM 在读别的 LLM 的报告。**
- **`game-designer`（S2）** —— 写了 29 idea + 五项评分，但主假设已被预注册；它真正的决策是「范围锁」：`明确不做…新枪 / 新敌人 / 新地图 / 新物品表`——**它拿走了「大」的选项**。
- **`game-art-director`（S3a/S6）** —— 最接近「对视觉负责」的人，但它的工具是 P0–P2 修正清单 + 分数。S3a 自写「光照与氛围…**本版不改**」；S6 的 7.38 里最大涨幅是「模块化/系统可读性 **3.0 → 7.9**」（= 加了 toast / 账本 / 首局文案），其余 8 维 7.0–8.0 几乎没动。**没有「重做美术方向」的 stage，也没有这个授权。**
- **`game-artist`（S3b）** —— 真写了 428 行绘制代码，但 `hit_feedback.gd` 的内容全是「把已有状态画出来」（toast / 高亮 / 账本）。
- **`game-engineer`（S4）** —— 真写了 884 行，是唯一新增玩法逻辑的人；但就是 1 个 120 行的 `backpack_armor.gd` + 764 行接线到 7 个旧文件。
- **`game-qa-lead`（S5）** —— 最扎实的独立复跑（61 项探针、2 连跑、归因 11/11）——但它证明的是「没坏」；254 行报告里 0 行讨论「这算不算质变」。
- **`game-red-team`** —— v0.1.0 期间 **0 次**被调用。按 `game-team-loop.md:18`「红队只在止损或大版本时插入」——而 v1.0 里**没有「大版本」这个东西**。
- **GTL 调度器 / 主 Agent** —— 正常。它们不是问题，**规则是问题**。

### 2.4 第二轮 `web-papercraft-town` v0.1.0（在跑）的同一个剧本

| 角色 | 产出（在跑快照） | 关键句 / 证据 |
| --- | --- | --- |
| market-researcher | S1 294 行 + json 944 行 | 结论：品类「好看但没事可做（30 分钟就腻）」→ 机会 = 「第二眼」 |
| designer | S2 511 行 + json 363 行；29 idea；选 **I01**（19 分，N4 D3 C4 **F4** A4） | 落选的大改：**I03 折痕即路**（N5 D4 C3 **F2** A4 = 18，top3 但「先 L0」）→ 因 feasibility 低失选 |
| art-director | S3a 437 行 + json 815 行 | 「基线 **7.49** …**本版不需要重画**」；「**禁止重画/重调场景光照、机位、移轴、ACES、颗粒、阴影**」（`:229`） |
| artist | `fold_hint.js` 400 行（纯视觉）+ `styles.css` 41 + `index.html` 7；6 张 after；demo 5.9 MB | hover 折痕 + 首屏一句话 + 对比度 / 点按 |
| engineer | 进行中：`main.js` +222、`life.js` 39、`layout.js` 17、`kit.js` 16、`houses.js` 4 | 逐件 toggle 状态机 + 接线 |

**一句话**：第二轮选的 I01「收放即开关」= 基线**已经有**全局折起动画 → 改成逐件折。变化 =「1 个总开关 → 7 个开关」。**这正是「微调」的定义。**

---

## 3. 对验收报告关键断言的交叉核对（红队质疑）

| # | 原断言 | 出处 | 红队核对（可复现） | 判定 |
| --- | --- | --- | --- | --- |
| Q1 | 「用户可感知 delta = 是；体验分 7.1（基线 5.6，Δ +1.5）；auto_verdict = positive」 | `docs/game-team/archive/GTL-20261219-173826/versions/v0.1.0/VERSION.md`；`metrics.json` | 7.1 的唯一来源是 S7 的 5 个【模拟推断】玩家；`user_verdict: null`；基线 5.6 在**同一次 S7** 补算（GTL §6.2 设计如此）。无真人、无用户裁定。 | ⚠️ 证据链只到「LLM 自评」，不到「用户可感知」 |
| Q2 | 版本卡 GIF = `shots/demo.gif` | `VERSION.md:16`；`metrics.json.media.gif` | `demo.gif` md5 `1cacbaa7…` = **S3b 摆拍**（`S3b_art.md:31` 自认「纯视觉摆拍」）；S4 真实逻辑是 `demo_b2_s4.gif` md5 `5834c2b7…`（3,645,971 B）。根因：`collect_media()` 按 `sorted()` 取第一个 `.gif`（`tools/game_team_loop.py:1469`）。S7 的 H1/F4 已预警，**S8 未处理** | ❌ **发布的主证据是摆拍**（P1） |
| Q3 | 一句话「装什么、放哪格，决定你哪里中弹」 | `VERSION.md` | S7 自己承认「**『放哪格』目前不可直接操作**——`backpack_panel.gd` 只有 选中/使用/丢弃，`inventory._find_spot` 按 y→x 首格自动落位」；代码实测 grep swap / move_item / 换格 = 0 命中 | ⚠️ 承诺了一个做不到的动词（P1） |
| Q4 | 美术复评 7.38 APPROVE（基线 6.45） | `S6_art_review.json` | 9 维里最大涨幅 =「系统可读性 3.0→7.9」；其余 8 维 7.0–8.0 几乎未动；P2×4 未收口（含 README 仍是摆拍 P2-4） | ⚠️ 分数没假，但量的是「可读性修复」不是「质变」 |
| Q5 | 「perf avg +88.7%、P95 −49.7%」（QA）/「+114.9%」（S4） | `S5_qa.json`；`S4_engineer.json` | QA loadavg `{2.51 5.32 4.46}` vs 基线 6.57；S4 报时 2.58。两处文字都披露了「loadavg 不同不可严格横比」——但 VERSION 里只写数字 | ⚠️ 数字有披露，但不是本版代码的功劳（P2） |
| Q6 | S1 的品类事实（Steam 评价数 / 销量） | `S1_market.md` | 自述 WebFetch 被拦截 → 全部来自 WebSearch 摘要、置信度=中 | ⚠️ 不可一手核（P2） |
| Q7 | 「主假设与 GTL §6.2 预注册一致」 | `S2_design.md` | `game-team-loop.md:687` 在 loop 开跑前已写死 v0.1 = B2 | ❌ 「29 ideas 发散」是仪式（P1） |
| Q8 | 「smoke 374 = 旧 286 全过 + 新 88」 | S4/S5 | 旧 286 未删断言；S4 改了 1 处旧场景 setup（`player.demo_aim_at`）并披露（S4 §5） | ✅ 通过 |
| Q9 | README「效果展示」= v0.1.0 真实逻辑？ | `godot-extraction-raid/README.md` | README 顶部仍标「**S3b 纯视觉摆拍**」并引用 `demo.gif`；S6 P2-4 已点名，未修 | ⚠️ 仍是摆拍（P2） |

---

## 4. 反刷分 7 项抽查（GTL §4.5）

| # | 检查 | 结论 | 证据 |
| --- | --- | --- | --- |
| a | 改过 rubric / 权重 / 对比基线？ | **未发现** | `state.config.experience_weights` = rubric v1（fun .20 / clarity .15 / novelty .20 / depth .15 / polish .15 / replay .15），S7 `weights_frozen: true`。基线 5.6 是「设计内的同轮补算」——**但正是这一点要改**（§6.3） |
| b | 体验分证据与实物一致？ | **部分** | 各维证据能对上截图 / GIF；但 5 个玩家是【模拟推断】，`user_verdict: null` |
| c | 把 P2/P1 说成 P0 / 用旧截图？ | **未发现**（但见 Q2） | S6 如实留 P2×4；**版本卡主 GIF 用了 S3b 摆拍旧图** → 算证据陈旧，不是 P0 造假 |
| d | 把工程重构包装成可感知 delta？ | **未发现** | v0.1.0 无重构；真加了 884 行逻辑 |
| e | 重复计同一改进？ | **未发现** | 6 维分数为同版一次打分 |
| f | 重提已否决方案？ | **未发现**（抽查） | `taste-rejections.md` 的 I* / N* 未见复用 |
| g | 隐藏性能 / 回归？ | **未发现** | loadavg 披露；回归 pass；smoke 374/374 |

> **反刷分结论**：没有发现「故意刷分」。问题不是作弊——是**规则把「小」定义成了「positive」**（结构性自嗨）。7 项反刷分查不出来，因为它一条也没违反。

---

## 5. 根因：为什么 GTL v1.0 只能产微调（逐条：条款 → 判定 → 影响）

### 5.1 判定表

| # | 候选根因 | 判定 | 影响 | 条款 / 证据 |
| --- | --- | --- | :---: | --- |
| R1 | S2 强制「单变量主假设」+ 一版只选 1 个 idea | ✅ 成立 | ★★★★★ | `game-team-loop.md:306`、`:193` G2、`:475` §4.5-1；两轮 S2 都写「范围锁（不做第二机制）」 |
| R2 | positive 门槛低（Δ≥+0.5） | ✅ 成立 | ★★★★★ | `:451` `delta >= +0.5`；`state.config.experience_delta_threshold: 0.5`；v0.1.0 novelty 一维 +2.5 → 总分 +1.5 |
| R3 | 门禁全是「无回归 / P95 / 验收」，没有「质变」门 | ✅ 成立 | ★★★★★ | `:197` G6、`:198` G7、`:200` G9；`compute_gates_pass()`（`tools/game_team_loop.py:1492`）只查性能 / 回归 / 美术分 |
| R4 | 体验支柱明确拒绝「内容量扩张」 | ⚠️ 部分成立（不是 GTL 条款，是 S2 模版诱导） | ★★★ | extraction S2 L28「不做『更多枪/更大图/更多敌人』」；papercraft S2 L33「不做『加按钮/加菜单/加装饰/加内容量』」 |
| R5 | 「10 秒可感知 + 30 秒可教」+ 40 字一句话 → 只鼓励小改动 | ✅ 成立 | ★★★★ | `:416-417`（clarity / novelty 锚点）、`:437`（10 秒 GIF 证据）、§3.2 G9（one_line ≤40 字） |
| R6 | 美术只在既有画面上加提示 / 小修 | ✅ 成立 | ★★★★★ | `:194` G3「每个 P0 有指标+阈值+复现命令；无『更精致』」；extraction S3a「光照…本版不改」；papercraft S3a「不需要重画」「禁止重画」；两轮 **0 新 hex / 0 新节点 / 0 新贴图** |
| R7 | 工程师只接线 | ✅ 成立 | ★★★★★ | GTL §6.2 预注册「复用现有…不做：新枪/新敌人/新地图/全物理/多人/新美术风格」；S4 实测 = 1 个 120 行新模块 + 764 行接线 |
| R8 | 市场调研 / 玩家复盘是「模拟」自评 | ✅ 成立 | ★★★★★ | `:423`「模拟 ≠ 真人…日常版本用 5 类目标玩家画像模拟」；S7 5/5 标【模拟推断】；`user_verdict: null` |
| R9 | 没有「与 top 同品类对标差距」的硬指标 | ✅ 成立 | ★★★★ | 6 维 rubric `:413-420` 只有自定 1–10 锚点；S1 有 top 表但**没给 top 打分**；一上线就叫 7.1「可外放」 |
| R10 | 没有允许「重做 / 推翻」的分支 | ✅ 成立 | ★★★★ | `:302-304` 只有 `v0.x.0` / `v0.x.y`；`v1.0.0` 仅用户手动；§2.3 只有 fix≤2 与 pivot/iterate/stop；无 rebuild |
| R11 | **（新增）** 三版路线预注册，把 v0.1 写死 | ✅ 成立 | ★★★★★（第一轮） | `:687` 开跑前就写「v0.1.0「背包即护甲」L1（B2）」；S2 自述「与预注册一致」 |
| R12 | **（新增）** 五维等权里 feasibility 同权 → 大改天然输 | ✅ 成立 | ★★★ | papercraft：I01 F4=19 选中 vs I03 N5D4 F2=18 失选；extraction top 全 F3–4 |
| R13 | **（新增）** 「旧 smoke 286 全过 / 0 回归」是硬 gate → 只加不改 | ⚠️ 部分成立 | ★★★ | 每轮都强调旧 smoke 全过；S4 只改 1 行旧 setup 还要写段落解释 |
| R14 | **（新增）** 红队只在止损出现；每版没有对抗 gate | ✅ 成立 | ★★★ | `:18`；`state.red_team.active=false`；v0.1.0 全程没人问「这够不够大」 |
| R15 | **（新增）** 节拍/预算：1 版/天、9 stage 固定、单 in-flight | ✅ 成立 | ★★★ | `:22`「每小时 1 步 × 9 步 ≈ 每天 1 个版本」；`:24` 日≤12 / 日≤1 版 / 周≤5；实测墙钟 18.2 h |

**汇总**：原 10 条候选里 **成立 9 条、部分成立 1 条**；追加 5 条里 4 条成立、1 条部分 → 共 13 成立 / 2 部分。→ 不是「某一条坏了」，是**一整套为「小步快跑、防回归、可验证」优化的机器**；它的最优解就是微调。
**最致命的三条**：**R1（单变量）+ R2（低门槛）+ R3（无质变门）**。

### 5.2 三条最致命根因展开（引原文）

**R1 · 单变量锁**
- `game-team-loop.md:306`：「每版只允许 **1 个主假设（单变量）**；组合创新放到下一版。」
- `:193` G2 硬门：「≥20 ideas、五项评分、**1 个主假设（单变量）**…」
- 两轮实测：extraction「范围锁（不做第二机制）…全部不进 v0.1」（S2 §8.9）；papercraft「明确不做 I02/I03/I06/I08/I09/I26/I27…」（S2 §8.9）。
- 加上 1 版/天 → 想做个「组合」（比如 声音+假声源）要拆 2–3 天，且每步都是小步。

**R2 · 低门槛**
- `:451`：`positive if gates_pass and perceivable and delta >= +0.5`；`state.json.config.experience_delta_threshold = 0.5`。
- 0–10 里 0.5 分 = 5%；且总分 = 6 维加权。**v0.1.0 的 novelty 一维 +2.5 → 总分 +1.5**（S7 表）。→ 「positive」= 有改进，不等于质变。
- 后果：机器在 v0.1.0 就宣布「成功」并归零 streak → 永不到止损 → 红队永不触发。

**R3 · 无质变门**
- G6（QA PASS、P0=0、无回归、P95≤33.33、avg≥30、退化≤10%）、G7（≥7.0、P0=0）、G9（perceivable + media）**全是「别更坏」**。
- `compute_gates_pass()`（`tools/game_team_loop.py:1492`）里没有一项是「比上一版好多少 / 是不是换了游戏」。
- 结果：**没有任何一个 gate 要求「质变」**，也没有任何一个角色对「质变」负责。

---

## 6. GTL v2.0「质变迭代模型」条款草案（可直接抄进 `docs/workflows/game-team-loop.md`）

> 【提案】以下是可直接落地的条款文本。未改任何文件 / state。
> 设计原则：**minor 照旧小步快跑；major 明文允许「大改」；只有用户/真人能说「positive」；红队前置；对标有锚。**

### 6.1 §10.1 双轨版本（major / minor）

```text
### §10.1 双轨版本
- 每个版本声明 track：minor（打磨）| major（质变）。
- minor：只允许「在既有核心循环 / 核心动词 / 美术方向内」的改动（反馈、可读、数值、小约束）。
- major：必须改 ≥1 项 —— 核心动词 / 核心循环的一环 / 美术方向 / 世界（新场景或新叙事）。
- 硬节奏：连续 2 个 minor 后 major_due=true，下一版必须是 major；minor 不得 3 连。
- 预算：major 可跨 tick，最多 2 个工作日 / ≤24 个 stage 任务；不占「日 ≤1 版」额度。
- 版本号：minor = v0.x.0；major = 主版本 +1（v1.0.0 → v2.0.0），由 G10 通过后 finalize 升级。
```

### 6.2 §10.2 G10_major_gate（fail-closed，全满足才通过）

```text
### §10.2 G10_major_gate
1. 盲测：≥5 名受试者（≥2 名真人，可含用户）看「上一版 10s 录屏 → 本版 10s 录屏」，
   回答「这是同一个游戏 / 续作 / 另一个游戏」——≥3/5 说「不一样 / 续作 / 另一个游戏」。
   记录 blindtest {n, different, real_people}（由 QA 执行）。
2. 体验分：Δ ≥ +2.0，或跨档（总分 ≥8.0，或任一核心维 ≥8.0）。
3. 对标缺口：S1「top3 × 6 维差距表」里 ≥1 维 gap 收窄 ≥1.0。
4. loop_delta 非空：写明「上一版核心动词 → 本版核心动词」或「核心循环新增的一环」。
5. 媒体：同机位 before / after + 10s 并排 GIF，无字幕也能看出不同。
任一条不满足 → major 降级为 minor（走 G9），或打回 S2。
```

### 6.3 §10.3 评分去「模拟自评」

```text
### §10.3 评分：去模拟自评
- baseline 冻结：baseline_experience 必须在版本开始前已存在（上一版 S7 + 用户确认）；
  禁止 S7 同轮补算基线；缺 → verdict=unverified（不计 positive）。
- simulated_personas 只作证据 / 假设，不产出 verdict。
- 唯一能写 effective_verdict=positive 的是 user_verdict（或 ≥1 真人盲测达标）。
- auto 判定改叫 candidate_verdict；没有 user_verdict → pending_user（不算 positive，也不算 negative）；
  48h 无回复 → 不进入下一版。
- S2 评分新增 boldness（1–5）：「如果做成，玩家会不会说『完全不一样』」；
  权重 ≥25%，feasibility 权重压到 ≤10%；fast-track L1 要求 boldness ≥4。
- 六维体验分每维给三个数：上一版 / 本版 / 品类 top 基准（S1 表）；
  没有 top 基准的维度 → NOT ASSESSED，不得分。
```

### 6.4 §10.4 门禁与红队前置

```text
### §10.4 门禁与红队前置
- G6（QA）、G7（美术复评）原样保留。
- 新增 G10_major_gate（§10.2）。
- 红队前置：major 的 S2 后插 S2.5_red_team_challenge（攻击 idea：是不是伪质变？给 kill 条件）；
  S7 后 / S8 前插 S7.5_red_team_audit（G10 独立裁判）；
  minor 每 3 个盲抽 1 个 red-team audit（不再只在 streak≥2 触发）。
- 反伪装：S2 自称 major 但 boldness ≤3 或 scope 没有新系统 → G10 直接 fail。
- streak：minor 的 positive 不清零 streak（只记 polished）；streak 只在 major positive 时归零；
  minor negative → streak+1；streak ≥2 → 强制 major 或 pivot。
```

### 6.5 §10.5 新分支：允许重做

```text
### §10.5 分支
- `--decide rebuild --direction "..."`：保留项目，允许换核心循环 / 换美术方向；streak 不变；预算同 major。
- `--promote-major <idea_id>`：把 S2 里 boldness 最高的 idea 直接提升为下个 major（跳过 minor 队列）。
- `--decide pivot` / `stop` 原样。
- `--user-verdict vX.Y.0 negative` → 下一版强制 major。
```

### 6.6 §10.6 角色分工改动

| 角色 | v1.0 现在 | v2.0 增加 |
| --- | --- | --- |
| `game-designer` | 20 ideas → 选最便宜可行的 | 必须含 1 个 `bold_bet`（不看 feasibility）+ `loop_delta` 字段 +「上一版核心动词→本版」；`boldness` 权重 ≥25% |
| `game-art-director` | P0–P2 修正清单 | S3a 必须回答「是否沿用上部视觉语言；若是，为什么」；每个 major 提交 1 个 direction overhaul 提案；新增 `direction_delta` |
| `game-market-researcher` | 6 维自评 | S1 出 top3 × 6 维「对标差距表」（附 URL）；S7 不再产出 verdict |
| `game-engineer` | 只加不改 | major 可改旧系统；回归口径从「旧 smoke 100%」改为「旧核心循环可玩路径 + 旧 P0 不回归」 |
| `game-qa-lead` | 无回归 | 增「10 秒盲测」执行与记录（blindtest） |
| `game-red-team` | 只在止损 | 每个 major + 每 3 minor 必做 |

### 6.7 §10.7 state / versions schema 增量【提案，未改 state】

```json
"config": {
  "tracks": {"major_every_minors": 2, "major_min_delta": 2.0,
             "major_requires_blindtest": true, "baseline_frozen": true},
  "experience_weights_v2": {"fun": 0.18, "clarity": 0.12, "novelty": 0.22,
                            "depth": 0.16, "polish": 0.10, "replay": 0.12, "boldness": 0.10}
},
"versions": [{
  "track": "major|minor", "blindtest": {"n": 5, "different": 3, "real_people": 2},
  "gap_closed": [{"dim": "depth", "prev_gap": 2.1, "new_gap": 1.2}],
  "loop_delta": "…", "boldness": 4, "user_verdict": "positive|negative|null",
  "candidate_verdict": "…"
}],
"state": {"major_due": false, "track": "minor", "rebuild_count": 0}
```

### 6.8 v1.0 → v2.0 对照（一句话一条）

| v1.0 现行 | v2.0 改法 | 为什么 |
| --- | --- | --- |
| 每版只允许 1 个主假设 | minor 保留；major 允许 2–3 变量（要 loop_delta + boldness≥4） | 组合创新不必拆 3 天 |
| Δ ≥ +0.5 → positive | candidate only；positive 需 user_verdict；major 需 Δ≥2.0 / 跨档 | 5% 的抖动 ≠ 质变 |
| 5 类模拟玩家打分 | 模拟仅作证据；baseline 冻结；user verdict 唯一出口 | 去「LLM 自评」 |
| 10 秒可感知（证据） | 保留为证据要求，不作 major 门 | 大改本来就不一定 10 秒看懂 |
| 红队只在止损 | 每 major + 每 3 minor | 有人对「够不够大」负责 |
| 无重做分支 | rebuild / promote-major / forced major | 允许推翻 |
| 无对标 | S1 gap 表 + 每维 top 锚 | 「离 top 还差多少」变成数字 |
| 1 版/天强制 | major 可跨 2 天 / 24 任务 | 大改放得下 |

---

## 7. 质变方向 brief（两个游戏各 ≥3 个，一页速写）

> 格式：**核心动词 / 循环 → 为什么是质变（对比现状）→ 实现代价（工作量 / 风险）→ 可验证的杀 / 留标准**。
> 判「质变」的统一口径：**用户看完 10 秒并排，会说「这是另一个游戏 / 续作」**。

### 7.1 `web-papercraft-town`（现状：无目标纸艺 toy；v0.1 = 逐件折叠开关）

#### W1 · 折痕即路 —— 把纸镇折成解谜游戏（Paper Trail × 立体书）

- **核心动词 / 循环**：**折出通路**（折 / 展 改变可行走面与连通性）。一屏一座纸园（5–8 个折页）→ 折 / 展 组合出一条纸路 → 把阿折送到小门 → 印章 + 一句纸片 → 下一屏（12–20 屏）。
- **为什么是质变**：现状的「折」是**开关**（折起 = 某件事停）；这里「折」是**手段**——折一个角，地上多出一条路。品类对照 = Paper Trail（「折」本身是动词）。无目标 toy → 有目标 / 有解 / 会卡住的解谜游戏。
- **实现代价**：**高**。可折纸面几何 + WalkField 高度/连通、折叠后坐标变换的 `canStand/groundY`、关卡数据 12–20 屏、进度与提示。3–5× 当前一版（2–4 周，1–2 个 major）。**先 1 屏 L0 灰盒（2–3 天）**。
- **杀 / 留**：留 = 5 个新手 ≥3 个 2 分钟内过第 1 屏，≥3 个说得出「折哪儿→怎么走」，≥2 个说「想下一屏」；杀 = 2 分钟没人过 / 要读说明 / 折完找不到阿折。

#### W2 · 纸剧场 · 小镇十二幕 —— 把玩具变成一本会动的书（叙事）

- **核心动词 / 循环**：**换时辰 / 换天气**（折钟楼→入夜，折风车→风停，折小屋→灯灭…）→ 看这一幕演完。5 章 × 3 幕；每幕一个小镇事件（集市开张 / 河灯 / 纸船离岸…），玩家用 2–3 次折叠调出「对的时辰、风、灯」→ 纸偶演出 8–15 秒 → 得 1 页故事书 → 12 幕拼成一本书，可翻页回看。
- **为什么是质变**：无目标沙盒 → **有角色、有故事、有结尾的叙事游戏**；S1 P1「然后呢」有回答；10 秒能看出「这是一段演出」不是「一个开关」。可复用 55 hinges / 昼夜 / 风 / 自动演示。
- **实现代价**：**中高**。3–6 个纸偶 NPC、演出脚本、镜头轨、字幕 / 纸页 UI、章节状态机；2–3 周（1–2 个 major）。
- **杀 / 留**：留 = 3 个非开发者能复述任意一幕的一句话，≥2/3 说「想看下一幕」；杀 = ≥2/3 说「不知道要干嘛」或演出 8 秒没变化。

#### W3 · 纸镇邮差 · 每日小请求 —— 轻目标 + 可重开的日循环

- **核心动词 / 循环**：**读懂纸条 → 用折叠凑出条件**。每天 3–5 张纸条请求（例「让纸船靠岸的时候风停」「让黄昏和静风同时出现」）→ 折叠 + 调时辰 → 满足 → 纸星星 → 解锁新纸页/新地标 → 明天新请求；有日记 / streak。
- **为什么是质变**：直击 S1 P1/P2（没事做 / 30 分钟腻）；把「折=开关」变「折=解题」；有目标、进度、可再来。
- **实现代价**：**中**。请求模板 + 判定（读 `__papercraft` 状态）+ 纸条/进度 UI + 存档；1–1.5 周（1 个 major）。
- **杀 / 留**：留 = 3 个新手不看说明 90 秒完成 1 张请求，≥2/3 说「明天想再来」；杀 = 请求看不懂 / 乱折也能过。

#### W4 · 双面小镇 —— 把纸翻过来（备选）

- **核心动词**：翻面。把镇子翻一面是另一张印刷（夜镇 / 雪镇 / 旧纸镇），两面的折叠状态互为镜像，两面互解。
- **代价**：高（新美术印刷 + 2 套场景）。**杀 / 留**：2/3 玩家能在两面间找到「非直白」的解法。

> 已否决、不要再提：贴纸收集（taste I22）、限时挑战（I23）、长按手势（I15）、磨损（I20）。

### 7.2 `godot-extraction-raid`（现状：2D 搜打撤；SDF 手电潜行；v0.1 = 背包即护甲）

#### E1 · 声音即地图 × 假声源 —— 「听声辨位」的潜行信息战

- **核心动词 / 循环**：**制造 / 读懂声音**（投空罐造声、关灯、静步）。走动 / 搜箱 / 开枪 → 噪声环扩散 → 敌人「? → 调查」→ 用假声源引开 → 抢箱 / 绕后 / 撤离。每局 = 一场「声音 vs 风险」的赌。
- **为什么是质变**：现在只有「光 / 看见」一条信息链（SDF 手电）；加「声」后决策从「躲视线」变成**操纵信息**。复用 3 敌人 FSM + 潜行。10 秒可感知（噪声环 + 敌人转头）。
- **实现代价**：**中高**。噪声传播（距离衰减）、敌人 INVESTIGATE 状态、可投掷物（空罐）、可视噪声环 UI（无音频也成立）；1–2 周。
- **杀 / 留**：留 = 5 个玩家 ≥4 个首局用过 1 次假声源，≥3/5 说得出「声音 vs 风险」；杀 = 玩家还是只靠手电 / 噪声环看不懂。
- **注**：= S2 候选里 B1（18）+ B9（19）+ N16（19）的**组合**——v1.0 单变量规则下要拆 2–3 版，v2.0 的 major 可以一次做。

#### E2 · 敌人也在撤离 × 单局契约 —— 「活的世界」

- **核心动词 / 循环**：**抢 / 跟 / 赌**。每局 1–2 个 NPC 拾荒者也在搜刮、装包、走撤离点；他们拿走的就没了；你能跟、截胡、或抢在他们前面撤；结算有「你 vs 他们」。
- **为什么是质变**：直接回 S1 P4（重复 / 每局一样）；现在每局都有时间压力与变数（世界不再静止）。
- **实现代价**：**中高**。NPC 搜刮 AI / 背包 / 撤离、事件播报、平衡；复用敌人 FSM；1–2 周。
- **杀 / 留**：留 = 5 个玩家 ≥3 个说「这局跟上次不一样」+ 至少 1 次截胡；杀 = NPC 被无视（第三种巡逻兵）。

#### E3 · 光与影的潜行重做 —— 把「手电潜行」升级为整局的地图

- **核心动词 / 循环**：**控光**（开关 / 照向 / 熄灯 / 借光）。每局随机 2–3 处「亮灯区」（灯下暴露）；玩家可关闸 / 打灯 / 反光，画出一条暗走廊——**先改地图的「光图」，再走**。
- **为什么是质变**：SDF 手电现在是「一层机制」；升级为**地图级策略**——每局先改灯，再走暗线。
- **实现代价**：**中**（SDF 已有）。
- **杀 / 留**：留 = ≥3/5 玩家「先看灯再规划路线」；杀 = 还是「关着手电摸黑走」。

#### E4 · 程序化「一局一世界」+ 局外成长（Roguelite 骨架，备选）

- **核心动词**：再来一局（每局新）。每局生成地图 / 箱位 / 撤离点 / 敌人布点 + 局外解锁（3 → 12 条）。
- **代价**：高。**杀 / 留**：≥3/5 玩家愿意连开 3 局。

> 备选一句话：E5 背包朝向/旋转 + 身体部位映射（v0.1 的 L2 深化）；E6 敌人组队 / 反蹲。

### 7.3 怎么选（红队建议）

- `web-papercraft-town`：要「最像换了个游戏」→ **W1**；要「最快看到质变反馈」→ **W3**；要叙事 → **W2**。
- `godot-extraction-raid`：**E1**（它正是 v1.0 单变量规则禁止、v2.0 允许的「组合」）。
- 每个 major 之前先跑 1 个 L0 灰盒（1–2 天）——v2.0 的 major 预算（2 天）刚好。

---

## 8. 未覆盖范围

- 未重跑 Godot / Chromium，**未重测性能**（数值引自已有输出）。
- 未逐张看图 / 做像素复核（只读了 S3a/S6 的像素断言与读数）。
- 未通读全部 5,000+ 行文档（每份读头部结论 + 关键字段 + JSON 摘要）。
- 未验证 S1 的对外事实（Steam 评价数等）——本角色无 WebSearch / WebFetch 工具。
- 未深查许可 / 资产（只确认报告所称「0 新 hex / 0 新贴图 / 0 新节点」）。
- papercraft-town S4（T-20261220-011）正在写入 → 只读快照，未跟完；未改它的文件。
- 未逐条核对 papercraft S1–S3b 的断言（只读结论与关键数字）。
- 未检查 `taste-rejections.md` 全表与两轮 29 idea 的每一行。

---

## 9. 证据清单（可复现命令）

```bash
# ① 产出量
ls godot-extraction-raid/docs/team/v0.1.0 | wc -l                # 46（含 shots/ → 顶层文件 45）
find godot-extraction-raid/docs/team/v0.1.0 -type f | wc -l      # 102（45 + 57 图）
du -sh godot-extraction-raid/docs/team/v0.1.0                    # 15M（shots 14M）
wc -l godot-extraction-raid/docs/team/v0.1.0/S*.md               # 2,314 行 md
wc -l godot-extraction-raid/docs/team/v0.1.0/S*.json             # 2,707 行 json（含 S5_qa_perf）→ 合计 5,021
# ② 运行时代码（884 = 全 scripts 新增 1,432 − preview 545 − .uid 3）
git diff --numstat 1196967 c19139b -- godot-extraction-raid/scripts
git show --stat --format='' 30f51d0 | tail -6     # hit_feedback.gd 428, preview_b2_visual.gd 545, ui_theme.gd 5
# ③ GIF 错配
md5 godot-extraction-raid/docs/team/v0.1.0/shots/demo.gif        # 1cacbaa7…  ← S3b 摆拍
md5 godot-extraction-raid/docs/team/v0.1.0/shots/demo_b2_s4.gif  # 5834c2b7…  ← S4 真实逻辑
grep -n 'GIF' docs/game-team/archive/GTL-20261219-173826/versions/v0.1.0/VERSION.md   # → demo.gif
grep -n 'H1' godot-extraction-raid/docs/team/v0.1.0/S7_player_review.md               # S7 已预警
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,nb_frames -of csv \
  godot-extraction-raid/docs/team/v0.1.0/shots/demo.gif          # 720x405 / 100 帧（两 GIF 同规格）
# ④ 「放哪格」不可操作
grep -n 'swap\|move_item\|换格' godot-extraction-raid/scripts/backpack_panel.gd \
  godot-extraction-raid/scripts/inventory.gd                     # 0 命中
grep -n '_find_spot' godot-extraction-raid/scripts/inventory.gd   # 按 y→x 首格自动落位
# ⑤ 自评分 / user verdict / 红队未跑
python3 -c "import json;d=json.load(open('docs/game-team/archive/GTL-20261219-173826/versions.json'));\
print([(v['version'],v['verdict'],v['user_verdict']) for v in d['versions']])"
python3 -c "import json;print(json.load(open('docs/game-team/archive/GTL-20261219-173826/state.json'))['red_team'])"
# ⑥ 条款引用
grep -n '每版只允许' docs/workflows/game-team-loop.md        # :306
grep -n 'delta >= +0.5' docs/workflows/game-team-loop.md     # :451
grep -n '背包即护甲' docs/workflows/game-team-loop.md        # :687（预注册）
grep -n '模拟 ≠ 真人' docs/workflows/game-team-loop.md       # :423
grep -n '红队只在止损' docs/workflows/game-team-loop.md      # :18
# ⑦ 阈值
python3 -c "import json;c=json.load(open('docs/game-team/state.json'))['config'];\
print(c['experience_delta_threshold'],c['no_improve_threshold'],c['daily_max_versions'])"
# ⑧ 第二轮（papercraft）数字
wc -l web-papercraft-town/docs/team/v0.1.0/S*.md web-papercraft-town/docs/team/v0.1.0/S*.json
git diff --stat -- web-papercraft-town/src
```

---

## 10. 红队自检（6 个攻击面覆盖）

| 攻击面 | 做了 | 没做 |
| --- | --- | --- |
| ① 视觉 | 读 S3a / S6 的像素断言与 9 维分；确认 0 new hex / 0 new node / 0 new 贴图 | 未亲自看图像素 |
| ② 证据 | Q1–Q9 交叉核对；GIF 错配、无换格、预注册 | — |
| ③ 性能 | 核 perf 数字与 loadavg 可比性 | 未重跑 |
| ④ 逻辑/回归 | 核 smoke 374 = 286+88、1 处旧 setup 改动 | 未重跑 smoke |
| ⑤ 许可/资产 | 报告称 0 新资产、no IP copy | 未查 CREDITS |
| ⑥ 文档 | 文档↔代码一致性（GIF、一句话、README 仍是摆拍） | — |

**结果**：可复现问题 ≥3 条（Q2 GIF 错配、Q3「放哪格」吹大、Q7 预注册；+ Q4 / Q5 / Q1 证据强度）；对上一份报告关键断言交叉核对 9 条；6 个攻击面全覆盖。

---

*红队判词：这台机器没有坏，它只是被设计成只能走小步。要么换机器（v2.0），要么永远微调。*
