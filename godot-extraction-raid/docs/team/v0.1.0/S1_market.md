# S1 · 市场 / 品类调研 — 2D 俯视角「搜打撤」· v0.1.0

> 任务：`T-20261219-008`（GTL `GTL-20261219-173826` · v0.1.0 · S1_market · 第 1 次尝试）
> 角色：`game-market-researcher`（市场调研 / 深度玩家）· 生成：2026-12-19
> 项目：`godot-extraction-raid`（残响中继站 / Afterwave Relay）· 品类：`2d-extraction-raid`（2D 俯视角搜打撤）
> 外部检索访问日期：**2026-12-19**（全部）· 检索方式：WebSearch（WebFetch 被本机域名安全校验拦截，见 §7.2）
> 标注约定：**【事实】** = 有公开来源可复核（URL + 访问日期）；**【推断】** = 基于公开证据的归纳，未实测；**【模拟推断】** = 模拟玩家画像，非真人访谈；**【提案】** = 交给 S2 裁决的候选，不是最终机制。

---

## 1. 结论（先读）

1. **品类已分两层，我们的对标应取「2D 俯视角单机 PvE」而不是硬套 3D 头部**：【事实】2026 年搜打撤头部是 3D PvPvE（Escape from Tarkov、ARC Raiders 累计 1700 万套、Delta Force 日活 5000 万级、Arena Breakout: Infinite、Hunt: Showdown 1896），但它们在服务稳定性 / 外挂 / 匹配 / 惩罚设计上普遍失血（ARC 用户分 7.3、Delta Steam 57–58% Mixed、Tarkov 1.0 首发 ~30% 好评）；而 2D 俯视角单机 PvE 已被验证：**Escape from Duckov ~10.5 万评 84–85% Very Positive（峰值 299,126 同时在线）**、**ZERO Sievert ~1.5 万评 85%**、**Quasimorph 82–83%**。基线项目 `godot-extraction-raid` 就在这条被验证的赛道上。
2. **最共性且可直接迁移到单机 2D 的差评痛点是 5 条**：新手门槛高 / 死了不知道为什么（P2）、背包与 UI 操作繁琐（P3）、后期重复 / 刷 / 难度陡增（P4）、任务与目标不透明（P5）、死亡惩罚过重 →「越玩越穷」（P1）。PvP 专属的外挂 / 匹配 / 撤离点蹲守（P6）不直接迁移，只作为「公平与透明是 PvE 天然优势」的反面论据。
3. **玩家要的不是「更多枪、更大图」，而是「每一发子弹、每一次死亡、每一格背包都能被理解」**：【推断】把 P2 + P1 + P3 + P4 翻成玩家语言就是——「死得明白、输了还能开、整理不心烦、后面有变化」。这与现有 seed 池高度对齐：**B2 背包即护甲（19）** 正好把「背包格 = 可解释的受击信息」放在 10 秒可感知的位置；B9 假声源（19）/ B1 声音即地图（18）/ B7 敌人也在撤离（18）各自对上「信息可读」与「反重复」。
4. **机会清单（8 条）**：O1 受击/死亡归因可读化、O2 背包整理轻量化、O3 失败可承受的损失分级（单机版回收/投保）、O4 多解撤离/目标路径、O5 可读的声音/信息层（可视噪声环，无音频也成立）、O6 首局 30 秒可教 + 死亡归因前置、O7 局内「敌人也在做事」的变化源、O8 单人 PvE 短局定位。其中 **B2 / B9 / B1 / B7 / B4 / B8 为已有 seed 映射**，其余标「新增」【提案】；最终选哪个机制由 S2 五项评分裁决。
5. **给 S2 的建议**：v0.1.0 仍以 **B2 背包即护甲** 为主假设（GTL §6.2 已预注册），但把 O1/O2/O6 写成 B2 的**验收可读性条件**（不改主假设、不叠加第二个机制）——对应 B2 的 H4「装包 <30s 且无『不知道哪格中弹』」；一次只赌 1 个玩家可感知的变量。
6. **风险与未评估项**：本轮 WebFetch 被拦截，所有原话来自 WebSearch 摘要，**置信度上限为「中」**；NGA / Steam 帖的具体日期与玩家自报数字（外挂率、好评率）为玩家/媒体转述，S2 引用前建议人工复核；无真人试玩（S1 不做试玩）；人设为【推断】不是真人访谈。

---

## 2. 品类版图（top 游戏 · 8 个 + 长尾 2D 观察）

> 口径：2026-12-19 访问快照；数字来自公开检索摘要（SteamDB / 媒体 / 统计聚合站），跨站口径不一，按区间理解、不作精确值。所有「可抽象借鉴」只写**抽象结构**；不复制任何作品的角色 / 素材 / UI / 文案 / 商标 / 数值表达。

| # | 游戏（中/英） | 玩法标签 | 平台 / 发售 | 2026-12 快照信号 | 来源 + 访问日期 | 可抽象借鉴的结构（不复制素材/UI/商标） |
| --- | --- | --- | --- | --- | --- | --- |
| G1 | 逃离塔科夫 / **Escape from Tarkov** | 硬核拟真、第一人称、PvPvE、搜打撤鼻祖 | PC（Steam 1.0 2025-11-15） | IGN 6/10（2025-12-02）；Steam 首发 ~30% 好评 → 后 ~49% Mixed，简中一度 6% | IGN 2025-12-02；KitGuru；新快报 2025-11-19（访问 2026-12-19） | 风险-回报循环、网格背包 + 仓库、任务/保险、撤离点压力 |
| G2 | **ARC Raiders** | 第三人称 PvPvE、科幻、可单可组、外来 AI 威胁 | PC / PS5 / Xbox（2025-10-30） | 累计 1700 万套（Nexon Q3 2026）；Steam 峰值 ~50 万 → 3.5–3.8 万（2026-09）；Metacritic 用户 7.3；PvE 测试 86% 想保留 | 163 / criticalhits 2026-11；Extraction Compass；Metacritic；Eurogamer（访问 2026-12-19） | 外部 AI 威胁 + 玩家合作/冲突；PvE 选项需求；gear fear 张力 |
| G3 | 三角洲行动 / **Delta Force** | 免费 PvPvE 搜打撤（烽火地带）+ 大战场 | PC / 移动（国服 2024-09 起） | DAU 5000 万级（2026 H1，GameLook 转述）；Steam 57–58% Mixed（~20 万评）；2025-10 撤离点超载更新引信任危机 | GameLook 2026-08；SteamDB；163；17173 2025-10-21（访问 2026-12-19） | 多撤离点 / 任务撤离点 / 保险箱；教训：惩罚对称、别「教玩家玩」 |
| G4 | 逃离鸭科夫 / **Escape from Duckov** | 2D 俯视角、单机 PvE、卡通 | PC（2025-10-16） | ~10.5 万评 84–85% Very Positive；峰值 299,126 CCU（2025-10-27）；首月 300 万套；2025-12 MOD 事件后近期 ~56% Mixed、在线 30 万→1 万 | 17173 2026-01-28 / 2026-04-10；TechNode 2025-10-19；mefmobile；Steam 评论（访问 2026-12-19） | 2D 俯视角单机可行性；死亡回收（墓标）；可调难度；任务驱动 |
| G5 | 零希沃特 / **ZERO Sievert** | 2D 像素俯视角、单机 PvE、枪械改装、基地升级 | PC（1.0 2024-10-23） | ~1.5 万评 85% Very Positive；60 万+ 套；2026 年仍在更新（Locked and Loaded / Overload） | mefmobile；SteamStat；WorthIt；Steam 评论（访问 2026-12-19） | 2D + 多图 + 基地升级；反面：教程弱 / 后期 grind / UI 繁琐 |
| G6 | **Hunt: Showdown 1896** | 第一人称 PvPvE 赏金撤离、恐怖 | PC / 主机（1896 引擎升级 2024） | 1896 更新后 Steam 差评潮（UI / 卡顿 / 外挂）；24h 在线约 2 万 | Metacritic；Steam 评论；SteamStat（访问 2026-12-19） | 赏金目标驱动的撤离；声音线索的抽象原则 |
| G7 | **Quasimorph** | 回合制 2D 俯视角搜打撤、Roguelike | PC（1.0） | ~7–9 千评 82–83%；近期 Mostly Positive | SteamStat；WorthIt；Steamyze（访问 2026-12-19） | 回合制 + 网格背包 + 撤离电梯；反面：重复 / 教程差 / RNG |
| G8 | 暗区突围：无限 / **Arena Breakout: Infinite** | 硬核 PvPvE、免费、身体部位伤害 | PC（Steam 正式版 2025-09-15） | Mostly Positive 73–78%（2.1–9 万评）；30 日均 ~25.4k CCU（2026-10-27） | Extraction Compass；Gamechosis；Steam（访问 2026-12-19） | 身体部位 / 保险 / 伪装潜入 / 任务撤离点 |

**长尾 / 次级观察（不进 top 表，只记方向）**

- **Gray Zone Warfare**：0.5「Rogue Ops」（2026-10-22）加藏身处/制作；100 万+ 套；71% Mostly Positive；~7.1k CCU——PvE-first 但 PvP 区并存。
- **Marathon**（Bungie，2026）：The Verge 评「too demanding: too much time, too much wasted effort, far too much failure」；已引入 PvE 测试/转向——「过度惩罚需求」的反例。
- **Marauders**：等重做，几乎无在线（~10 CCU）——社区服/更新断供的警示。
- **2D / 俯视角小盘（长尾）**：火湖（Steam 75%，17173 2026-10-30 评「会平等惩罚每一个贪逼的搜打撤」）、不可撤离区（克苏鲁像素俯视角，2025-04-04）、查无此地（俯视角 PVE 1–4 人，2026-10-14 EA）、27 号幸存者（2026-02-04）、虚空潜者：逃出深渊（3 人无 PvP，2027-01-20）、Raiders of Blackveil（EA 2025-12-15，褒贬不一）、野兽托邦：掠夺者、EscapeFromSeoul。**共性**：小体量 PVE 搜打撤前期死亡率高、「窝囊期」明显；评价两极分化【推断：来自 17173 2025-10-02 与 NGA 推荐帖】。
- **品类共识**：搜打撤已从「有没有新游戏」进入「供给过剩 + 口碑筛选」阶段；2025 下半年起多家大厂产品因运营/惩罚/技术翻车（17173 2026-01-20 2025 翻车游戏盘点把塔科夫/三角洲列入）【事实，媒体盘点】。

---

## 3. 口碑 / 差评痛点（9 条 · 原话 + 来源 + 日期）

> 说明：原话均取自 2026-12-19 WebSearch 返回的页面/评论摘要（WebFetch 被拦截，未直接抓取全文）；带引号的英文/中文片段为摘要中的**原话片段**；「归纳」行是本文作者的概括，不是原话。置信度 = 高/中/低；本轮上限为「中」（原话来自搜索摘要，未逐字复核全文）。
> 去重：同一媒体多篇文章只计 1 个来源（如 17173 鸭科夫系列 2 篇合并计）；Steam 评论按 app id 计 1 源；SteamStat / Steamyze / WorthIt 的百分比统计标「二手聚合」，不当原话。

| # | 痛点 | 玩家原话摘录（节选） | 主要来源 | 日期 | 置信度 | 频次 / 严重度 | 对应玩家感知变化 | 对 2D 单机 PvE 可迁移 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P1 | **死亡惩罚过重 → 越玩越穷 / gear fear 两级失衡** | Polygon：「…private trophies…」「antithetical to the spirit of the game」「a misstep」；Steam 讨论标题「Game has 0 gear fear and it kinda sucks」；NGA：「撤离失败一把，前两把收益清零」「一旦破产就很难翻身」；Steam 差评：「even on relaxed settings, if you die once, you have to grind lower level areas」 | Polygon；Steam 讨论 1808500；NGA 47515180 / 45284538；Steam 评论 3167020 / 1782120 | 访问 2026-12-19 | 中 | 跨 6 源 / 5 作品；严重度 **高** | 「输一局白玩两局」→ 要「失败可解释、损失有上限、下一局仍想开」 | ✅ 可迁移 |
| P2 | **新手门槛高 / 系统不解释 / 死了不知道为什么** | IGN：「hands-off approach to onboarding」「why I died instantly in one raid but survived getting shot 20 times in the next」「atrociously organized, as if they were designed specifically to offend you」；ZERO Sievert：「you don't actually get a tutorial and the opening is cold and not clear」「does very little to introduce you to its many mechanics and systems」；开发者：「When players are discovering core mechanics by accident rather than through intentional guidance, it's a sign we need to communicate better.」 | IGN 2025-12-02；Gertlush Gaming；Steam 1782120；CBR；WorthIt | 2025-12-02 / 访问 2026-12-19 | 中 | 跨 4 作品 + 1 聚合；严重度 **高** | 「死得不明不白」→「我能说出是哪一发 / 哪一步 / 哪个决定」 | ✅ 可迁移 |
| P3 | **背包 / 仓库 / UI 操作繁琐** | ZERO Sievert：「The UI and the menus are clunky as hell, nothing goes smooth or intuitively」「Not having a 'grab all' button, and, worst of all, not being able to sort all stash tabs at once is a deal breaker.」；CBR：「fumbling in the menu trying to drop a battery」；The Escapist：等队友翻菜单/制作/配装 15–30 分钟 | Steam 1782120；WorthIt；CBR；The Escapist；Metacritic ARC Raiders | 访问 2026-12-19 | 中 | 跨 4 作品；严重度 **中** | 「整理 5 分钟、开打 30 秒」→「装包本身就是玩法」 | ✅ 可迁移 |
| P4 | **后期重复 / 刷 / 难度陡增（留存断崖）** | ZERO Sievert：「boring… very repetitive」「95% going to a place and at best shooting someone」；Quasimorph：「Extremely repetitive」「10% fighting enemies and 90% looting every single container and corpse」「The mission modes are way too repetitive」；NGA 鸭科夫：「后期明显难度激增」；ARC：「after a week of raiding, there is simply no 'wow factor' left to justify the grind」；17173：「后期重复刷、作业感重」 | SteamStat / Steamyze / WorthIt（二手聚合）；Steam 1782120 / 2059170 / 3167020；Metacritic ARC；17173 2026-01-28 | 2026-01-28 / 访问 2026-12-19 | 中 | 跨 5 作品；严重度 **高** | 「后面都是同一件事」→「每局/每张图都有个还没试过的新变量」 | ✅ 可迁移 |
| P5 | **任务 / 目标不透明，要查 wiki** | 塔科夫差评摘要：「Endless quest grinds」「players must rely on the wiki just to understand objectives」；IGN：「vague mission/exit descriptions」「no in-game map showing your position or extraction points」；Marathon 论坛：「no tool tips no waypoint marker nothing」；VGC：「barrage of items and proper nouns」 | Metacritic Tarkov；IGN 2025-12-02；Bungie 论坛；VGC | 2025-12-02 / 访问 2026-12-19 | 中 | 跨 3 作品；严重度 **中** | 「不知道下一步去哪」→「进局前 10 秒就知道目标与路线选项」 | ✅ 可迁移 |
| P6 | **外挂 / 匹配不公 / 老鼠与撤离点蹲守（PvP 环境信任）** | IGN 塔科夫：「unmitigated plague」；Hunt 1896：「the absolute worst menu I've ever seen」「newest update just screwed the SBMM」；ARC：「all risk, no reward for those who bring crafted items」；三角洲：撤离点 5 人超载被称「撤离点大逃杀」「官方教我玩游戏」、B 站公告评论 55.5 万；暗区：「土豆雷、阴狙、手雷炸撤离点」「你都不让我撤了那我卸载」 | IGN；Steam 594650 / Metacritic Hunt；Metacritic ARC；163；17173 2025-10-21；NGA 45284538 | 2025-10-21 / 访问 2026-12-19 | 中 | 跨 4 作品；严重度 **高（PvP 专属）** | 「输给更强的对手」→「输给不透明/不公平的系统」→ 信任崩塌；反证：公平/透明是 PvE 的天然优势 | ❌ 不直接迁移（只作反面论据） |
| P7 | **掉线 / 服务器 / 技术问题导致装备与进度丢失** | 新快报：「From items disappearing, quests not completing, raid disconnects... it can be a nightmare.」；Hunt 1896：卡顿/崩溃/命中判定（差评摘要）；鸭科夫：脚步音频 bug 一年未修、MOD 安全漏洞；暗区：「隐形敌人」bug | 新快报 2025-11-19；Metacritic Hunt；17173 2026-01-28；9game 资讯 | 2025-11-19 / 访问 2026-12-19 | 中 | 跨 4 作品；严重度 **高** | 「不是输给游戏，是输给 bug/服务器」→ 任何失败都必须可归因、不吞进度 | ⚠️ 部分迁移（单机=崩溃/丢档） |
| P8 | **规则收紧 / 惩罚不对称 → 不信任「官方教我玩游戏」** | 三角洲 2025-10-05 撤离点超载更新后：「官方教我玩游戏」「撤被掰成单选题」「10 月 10 日集体罢游」；NGA：「装备是搜打撤，地图却按大逃杀要求清图」；The Escapist：「avoiding combat is usually the easiest way to succeed」「If you're well-geared, that's just more to lose.」 | 163；17173 2025-10-21；NGA 47515180；The Escapist | 2025-10 / 访问 2026-12-19 | 中 | 1 起主要事件 + 2 佐证；严重度 **中** | 「我想怎么玩就怎么玩」→「系统在逼我按策划意图玩」 | ⚠️ 部分迁移（单机=难度/规则透明度） |
| P9 | **PvPvE 强制 / 单人 PvE 供给缺口** | Eurogamer/Embark 调研：ARC PvE 测试后「86% of surveyed players asked for it to stay」、51% 对专用 PvE 有兴趣；新快报转述：制作人投票「近 70% 玩家只玩 PvE」；Duckov（2D 单机）峰值 299,126 在线、~10.5 万评 84–85% | Eurogamer；新快报 2025-11-19；mefmobile；TechNode 2025-10-19 | 访问 2026-12-19 | 中 | 跨 3 来源；严重度 **中** | 「想玩搜打撤但不想被挂/被队友/被 PvP 节奏绑住」→「我一个人 10 分钟也能爽一把」 | ✅ 直接支持定位（见 §4 O8） |

### 3.1 痛点详情与逐字证据（补充表里放不下的部分）

**P1 死亡惩罚过重 / gear fear 两级失衡**
- 原话（Polygon 论 ARC Raiders 远征）：玩家把稀有武器当 "private trophies" 留在仓库；要求仓库 ≥500 万金币才能拿满技能点的设计被称 "antithetical to the spirit of the game" / "a misstep" — 说明**「损失威胁」与「鼓励囤积」是两个方向，都要小心**。
- 原话（Steam 讨论《ARC Raiders》标题）："Game has 0 gear fear and it kinda sucks"；帖内："nothing feels like it has any significant meaning"、"everything is abundant"、"all risk, no reward for those who bring crafted items" — 反面：**没有损失张力也会流失**。
- 原话（NGA 三角洲）："撤离失败一把，前两把收益清零"；「暗区突围：无限」："一旦破产就很难翻身"。
- 原话（Steam 差评 逃离鸭科夫）："even on relaxed settings, if you die once, you have to grind lower level areas"。
- 原话（Steam 高赞差评 ZERO Sievert，101–203 helpful）：“it makes the grind feel worse, the equipment less useful, and the enemies more overpowered. everything feels tedious”。
- 【推断】玩家感知变化：从「每局都值得认真装包」退化成「输一局就白玩两局」→ 需要**可解释的损失 + 可承受的损失上限 + 失败后仍有可带走的东西**。

**P2 新手门槛 / 死亡归因**
- IGN 塔科夫 1.0 评测（6/10，2025-12-02）：“hands-off approach to onboarding”；“beat their heads against its unforgiving mechanics for dozens of hours before claiming even a single victory”；“why I died instantly in one raid but survived getting shot 20 times in the next”；“atrociously organized, as if they were designed specifically to offend you”；“absolutely atrocious UI”。
- ZERO Sievert：Gertlush Gaming 评测 “you don't actually get a tutorial and the opening is cold and not clear”、“just an image with text”；Movies Games and Tech “fails to explain these mechanics and it is unfairly difficult for new players”；Steam 长评（Placenta Salad）“does very little to introduce you to its many mechanics and systems”；开发者回复 “When players are discovering core mechanics by accident rather than through intentional guidance, it's a sign we need to communicate better.”
- Quasimorph 二手聚合（WorthIt，300 条评论）："poor tutorial/unexplained mechanics (~1 in 4 negative reviews)"、"unfair one-shots/RNG deaths (~1 in 4)"。
- CBR 论 ARC Raiders：“the genre has a significant onboarding issue”。
- 【推断】玩家感知变化：「死得不明不白」→「每次死亡我能说出是哪一发、哪一步、哪个决定」。

**P3 背包 / 仓库 / UI**
- ZERO Sievert Steam 差评：“The UI and the menus are clunky as hell, nothing goes smooth or intuitively”；“finger pain from holding ctrl”；WorthIt 引用：“Not having a 'grab all' button, and, worst of all, not being able to sort all stash tabs at once is a deal breaker.”
- 二手聚合：WorthIt「Clunky inventory and UI (~1 in 8 negative reviews)」；Steamyze「32 条（432 条评）不喜欢操作/背包」。
- ARC Raiders：Metacritic 用户评 “repetitive and boring” inventory management；CBR “fumbling in the menu trying to drop a battery”；The Escapist “waiting 15–30 minutes while squadmates fiddle with menus, crafting, and loadouts”。
- 鸭科夫（NGA 归纳）：仓库/背包小、超重、地图大导致来回跑。
- 【推断】玩家感知变化：「整理 5 分钟、开打 30 秒」→「整理本身就是有意义的取舍，不是操作税」。

**P4 后期重复 / 刷 / 难度陡增**
- ZERO Sievert：“boring… very repetitive”；“95% going to a place and at best shooting someone”；SteamStat 120 条英文差评中 17 条提 “Excessive grind”；Steamyze 432 条中 29 条提 “late-game enemies overturned, broken ballistics mechanic, unfair difficulty spike”（均为二手聚合，置信度中/低）。
- Quasimorph：“Extremely repetitive”；“10% fighting enemies and 90% looting every single container and corpse”；“The mission modes are way too repetitive”；“50+ hours of repetitive scenarios for one playthrough”（Steamyze 引）。
- 鸭科夫：NGA「后期明显难度激增」；Steam 差评 “under the hood... a grind-heavy rogue-like”；17173「后期重复刷、作业感重」。
- ARC Raiders Metacritic：“after a week of raiding, there is simply no 'wow factor' left to justify the grind”；“Easily gets boring if playing solo after a bit”。
- 【推断】玩家感知变化：「后面都是同一件事」→「每局都有一个还没试过的新变量（目标/对手/信息）」。

**P5 任务 / 目标不透明**
- 塔科夫：「Endless quest grinds」「players must rely on the wiki just to understand objectives」「Gunsmith weapon-assembly quests」；IGN：“vague mission/exit descriptions”“no in-game map showing your position or extraction points”。
- Marathon：VGC 评测 tutorial 未能介绍 “barrage of items and proper nouns”；Bungie 论坛 “no tool tips no waypoint marker nothing”。
- 鸭科夫：条件击杀任务被称「坐牢」；「killing '矮鸭' twice didn't complete the quest」（bug，NGA 归纳）。
- 【推断】玩家感知变化：「查 wiki」→「进局前 10 秒就知道这局目标与路线选项」。

**P6 外挂 / 匹配不公 / 撤离点蹲守（PvP 专属）**
- IGN 塔科夫：作弊是 “unmitigated plague”；评测者称前 10 小时因外挂转 PvE；玩家自报 “~every third raid a cheater”（玩家估计，非核实）。
- Hunt: Showdown 1896：Steam 差评 “the absolute worst menu I've ever seen”“like navigating a maze designed by someone who hates players”“newest update just screwed the SBMM”；ping abuser、外挂；高星局 MMR 争议。
- ARC Raiders：Metacritic 用户评 cheaters/exploiters/griefers、“all risk, no reward for those who bring crafted items”；Game*Spark 转述 Reddit：ratting、extract camping、出生点过近。
- 三角洲：2025-10-05 撤离点 5 人「超载」机制被视为「把合作撤离变成撤离点大逃杀」（163 / 17173 2025-10-21：B 站公告评论 55.5 万、出现 10 月 10 日罢游呼吁、iOS 单日流水降约六成——媒体转述，未独立核实）。
- 暗区突围：「土豆雷、阴狙、手雷炸撤离点」「你都不让我撤了那我卸载」；新手被「炸鱼装备全丢→重新起装→再丢→破产」。
- 【推断】玩家感知变化：「输给更强的对手」→「输给不透明/不公平的系统」→ 信任崩塌。**对单机 PvE 的启示**：公平与透明是 PvE 的天然优势，不要用不可解释的随机/黑箱。

**P7 掉线 / 服务器 / 技术问题**
- 新快报（2025-11-19）：塔科夫 1.0 首发服务器过载、断线丢装备；「From items disappearing, quests not completing, raid disconnects... it can be a nightmare.」；简中好评一度 6%。
- Hunt 1896：卡顿/崩溃/内存泄漏/命中判定/断线；「literally unplayable」（组队 / UI）。
- 鸭科夫：脚步音频 bug 一年未修、MOD 安全漏洞（17173 2026-01-28）。
- 暗区：「隐形敌人」bug（9game 资讯）。
- 【推断】玩家感知变化：「不是输给游戏，是输给 bug/服务器」→ 失败必须可归因、不吞进度（单机对应：崩溃 / 丢档 / 不可复现 bug）。

**P8 规则收紧 / 惩罚不对称 → 设计信任**
- 三角洲 2025-10-05 更新：撤离点 5 人超载 + 削弱「深蓝」→ 玩家称「官方教我玩游戏」「撤被掰成单选题」「留谁」引发队内矛盾；10 月 10 日罢游呼吁；官方 10-08 致歉未平息（163 / 17173）。
- NGA 三角洲：「装备是搜打撤，地图却按大逃杀要求清图」「越打越弱」。
- The Escapist（ARC Raiders）：“avoiding combat is usually the easiest way to succeed”；“If you're well-geared, that's just more to lose.”
- Polygon（MW4 DMZ）：“exfil camping commonplace”。
- 【推断】玩家感知变化：「我想怎么玩就怎么玩」→「系统在逼我按策划意图玩，且惩罚不对称」。单机对应：不要在版本里偷偷改规则/加隐藏惩罚；改动要可读、可预期。

**P9 PvPvE 强制 / 单人 PvE 供给缺口**
- Eurogamer（ARC Raiders PvE 回归，2026-11）：PvE 测试期间“nearly half of all raids were played in PvE”；“86% of surveyed players asked for it to stay”；Embark 调研：37% friendly co-op / 27% mixed / 34% pure PvP，51% 对专用 PvE 有兴趣。
- 新快报 2025-11-19 转述：制作人 Nikita Buyanov 的投票显示近 70% 玩家只玩 PvE（媒体转述，未独立核实）。
- Duckov：2D 单机 PvE、峰值 299,126 在线、~10.5 万评 84–85%【事实】。
- **反面注脚**：ARC 的部分玩家称 PvE “barebones”、solo “Easily gets boring if playing solo after a bit” → 单机 PvE 不能只是「删掉 PvP」，必须保留自己的压力源（AI 威胁 / 时限 / 资源 / 取舍）。
- 【推断】玩家感知变化：「想玩搜打撤但不想被挂、被队友、被 PvP 节奏绑住」→「我一个人 10 分钟也能完整享受风险-回报」。

---

## 4. 机会清单（8 条 · 只给方向，不给最终机制）

> 口径：每条 = 痛点映射 + 玩家感知变化 + 只借抽象结构的说明 + 映射现有 seed 或标「新增」；**机制/评分/取舍由 S2 `game-designer` 裁决**（本表不是设计规格）。「只借抽象结构」= 只借信息结构 / 规则模式 / UX 原则，不借素材、角色、UI 布局、文案、数值表达、商标。

| # | 映射痛点 | 机会方向（只给方向） | 玩家感知变化 | 映射 seed / 新增 | 只借抽象结构说明（不复制什么） |
| --- | --- | --- | --- | --- | --- |
| O1 | P2, P1, P7 | **受击 / 死亡归因可读化**：把「为什么掉血/挡下还是没挡住/哪一格中弹」做成当场可读 + 结算复盘 | 「死得不明不白」→「我能说出是哪一格/哪一发/哪个决定」 | **B2 背包即护甲（19）** + 新增（归因面板 / 复盘卡）【提案】 | 借 Into the Breach「公开意图 → 失败可归因」的抽象信息原则 + Tarkov 反例；不复制任何 UI/文案/图标/数值 |
| O2 | P3, P1 | **背包 / 仓库整理轻量化（少点击、多决策）**：一键整理 / 对比 / 受击覆盖预览，把时间还给「带什么、放哪格」 | 「整理 5 分钟、开打 30 秒」→「装包本身就是玩法」 | **B2** 补强 + 新增（整理 UX）【提案】 | 借 ARC「one-button stash unloading」、Zero Sievert 玩家诉求「grab all / sort all tabs」的抽象 UX 原则；不复制界面布局/图标/文案 |
| O3 | P1, P9 | **失败可承受的损失分级（单机版）**：可回收掉落点 / 单格投保 / 局外回收等「损失上限」方向 | 「输一局白玩两局」→「输了还有下一次，且我知道能拿回什么」 | 新增；可与 **B8 单局契约（19）** 组合【提案】 | 借 Duckov「死亡地点留墓标可捡回」、ARC「Safe Pocket / Loot Kit」的抽象「损失上限」原则；不复制名称/道具/数值/UI |
| O4 | P8, P4, P5 | **多解撤离 / 目标路径（不做单选题）**：固定撤离 + 条件撤离 + 任务撤离等可读路径，选冒险还是保底由玩家自己选 | 「被系统逼清图 / 蹲点」→「我选的是冒险还是保底」 | **B4 移动撤离点（18）** + **B8 单局契约（19）** + 新增（多路径可读呈现）【提案】 | 借暗区「固定+随机+任务撤离点」的抽象结构 + Delta Force 超载事件教训；不复制地图/名物/数值 |
| O5 | P2, P4, P1 | **可读的「声音 / 信息」层（无音频也能成立）**：脚步/枪声/搜箱声 → 可视化噪声环 / 图标 / 敌人听觉态，让「制造声音 vs 安静」成为可读取舍 | 「敌人像开了天眼」→「我在控制我能被听到多少」 | **B1 声音即地图（18）**、**B9 假声源（19）** | 借 Hunt: Showdown「声音暴露位置」的抽象原则 + 品类通用噪音传播；不复制其音效/怪物/图标/UI |
| O6 | P2, P5 | **首局 30 秒可教 + 死亡归因前置**：把教学放进第一局（搜/打/撤/装包各一次），第一次受击就给可读解释，不做长教程 | 「读文档 / 查 wiki」→「30 秒看懂、打一局懂」 | 新增；挂 **B2 的 H4**（「装包 <30s 且无『不知道哪格中弹』」）【提案】 | 借 ZERO Sievert 开发者回应（「靠意外发现机制 = 沟通失败」）与 CBR「onboarding issue」的抽象 UX 原则；不复制其教程/文本 |
| O7 | P4 | **局内「敌人也在做事」的变化源（反重复）**：给 PvE 局加一个会变化的目标/事件（例如 NPC 搜刮者带着战利品走向撤离），让同一张图每局产生不同决策 | 「每局都一样」→「这局我遇到的是另一个想撤的人/事」 | **B7 敌人也在撤离（18）** | 借 Lethal Company「配额压力」与品类 NPC 搜刮者的通用概念；不复制其角色/怪物/素材/数值 |
| O8 | P9, P6 | **单人 PvE 短局定位（无外挂、无匹配、无队友拖累）**：6–10 分钟一局、可暂停、可重开，服务碎片时间玩家；用 PvE 自己的压力源（AI 威胁 / 时限 / 资源）替代 PvP 紧张感 | 「搜打撤必须组队/被挂打」→「我一个人 10 分钟也能爽一把」 | 新增（定位机会）；基线 `godot-extraction-raid` 本身就是 2D 单人 PvE | 借 Tarkov 媒体转述「~70% 玩家 PvE-only」、ARC PvE 测试「86% 想保留」的抽象需求结论；不复制任何游戏内容 |

**优先级建议（【提案】，供 S2 参考；不代替 S2 的五项评分）**

- **v0.1.0 只赌 1 个主假设**：维持 **B2 背包即护甲（19 分）**——它同时命中 P2/P3/P1 三条高频痛点，且 10 秒可演示、复用现有 6×4 背包 / hitscan / 撤离。O1 + O2 + O6 作为 **B2 的验收可读性条件**（受击归因、整理 <30s、首局能懂），不新增第二个机制。
- **v0.2.0 候选（v0.1 positive 时）**：B9 假声源（19）或 B1 声音即地图（18）+ O5（可视噪声环，无音频依赖）；或按 GTL Branch A 做「B2 可读化 + 可构筑」。
- **新增候选（交 S2 评分，不直接进 backlog 主序列）**：O3 损失分级、O4 多撤离路径、O6 首局引导、O8 单人 PvE 定位（定位类，不需要单独做机制）。

---

## 5. 目标用户画像（3 个 · 【推断】基于公开评论归纳，非真人访谈）

> 标注：以下人设为【模拟推断 / 推断】——从 §3 的公开评论与条目中归纳，**不是真人访谈或试玩数据**；不得当作已验证事实引用。

### 5.1 「碎片时间 PvE 独狼」阿澈（28 岁，上班族）
- **场景**：工作日 21:00–23:00，每次 30–60 分钟；周末偶尔连玩。PC / 掌机；常开一局 10 分钟以内的游戏。
- **为什么玩**：想体验「搜刮 → 紧张 → 撤离成功」的短循环；不想被 PvP 外挂、匹配和队友拖累（对应 P6/P9）；喜欢单机进度（仓库/升级）。
- **动机 / 核心诉求**：10 分钟一局、可暂停、失败有可理解复盘、别让我查 wiki、别让我整理 5 分钟背包。
- **阻碍**：新手期被硬核系统劝退（P2）；死了不知道原因（P2）；死亡惩罚太重（P1）；任务看不懂（P5）。
- **证据锚点**：CBR「onboarding issue」；IGN 塔科夫「hands-off onboarding」；ARC PvE 需求 86%；Duckov 单机 2D 成功；新快报 PvE-only 转述。

### 5.2 「搜打撤品类老玩家」老 K（32 岁，硬核）
- **场景**：PC，键鼠；玩过 Tarkov / 暗区 / 三角洲 / ARC Raiders / Duckov / ZERO Sievert；每个赛季回坑数周。
- **为什么玩**：追求风险-回报、装包/构筑、可讨论的策略与「10 秒可感知的新约束」；对「换皮 + 堆数值」高度敏感，会在社区发长评。
- **动机 / 核心诉求**：新动词/新约束而非新枪新图；每局 3–5 个有意义取舍；后期有变化；规则改动可预期、不「教我玩」（P8）。
- **阻碍**：后期重复/难度陡增（P4）；gear fear 失衡——要么被惩罚劝退、要么「0 gear fear」没张力（P1）；官方反复改规则消耗信任（P8）。
- **证据锚点**：Polygon gear fear 文；Steam 讨论「Game has 0 gear fear」；Metacritic ARC「no 'wow factor' left」；NGA 三角洲「越打越弱」；GTL 创新池五项评分口径。

### 5.3 「背包整理 / 构筑分享者」小鹿（24 岁，轻中度 + 内容传播）
- **场景**：PC；喜欢网格背包、枪械改装、属性对比；会截图分享「防弹背包布局」「这把枪怎么配」。
- **为什么玩**：整理与布局本身就是乐趣（像解谜/俄罗斯方块），想要「哇我这个布局挡住两发」的可截图瞬间；在社媒/群里发 GIF。
- **动机 / 核心诉求**：整理动作轻快、受击覆盖可预览、对比读值清晰、有可传播的瞬间（10 秒 GIF 能看懂）。
- **阻碍**：UI 笨、缺对比信息、整理比战斗久（P3）；受击判定不可读就不知道布局有没有用（P2/O1）。
- **证据锚点**：ZERO Sievert「grab all / sort stash」诉求；ARC「one-button stash unloading」；SteamStat「clunky inventory/UI ~1 in 8」；B2 brief 的「10 秒可展示背包挡弹」。

---

## 6. 下版 backlog 建议（交 S2 / S7 裁决，不直接改 `docs/game-team/backlog.md`）

1. **v0.1.0 主假设：B2 背包即护甲（19）**（GTL §6.2 已预注册；`state.backlog` 已有）。验收里补 O1/O2/O6 的可读性条件（并入 B2 的 H4，**不**作为独立机制）：受击 1.5 秒内可说出哪一格被击中 / 哪件物品挡下；装包 <30s；无「不知道哪格中弹」。
2. **v0.2.0 候选（v0.1 positive 分支）**：B9 假声源（19）/ B1 声音即地图（18）→ O5（可视噪声环）；或按 GTL Branch A「B2 可读化 + 可构筑」。
3. **新增 backlog 候选（先由 S2 五项评分，不直接排期）**：
   - `N1` 受击归因面板 / 死亡复盘卡（O1）；
   - `N2` 一键整理 + 受击覆盖预览（O2）；
   - `N3` 损失分级：单机版回收 / 单格投保（O3）；
   - `N4` 多撤离路径：固定 / 条件 / 任务（O4，可与 B4 合并）；
   - `N5` 首局 30 秒引导 + 死亡归因前置（O6）。
4. **明确不建议进 backlog**：任何 PvP/多人/外挂治理类（P6 不可迁移，且超 L1 范围）；单纯「加枪 / 加地图 / 加敌人」的内容扩张（不命中痛点，违反「结构 > 内容量」）。
5. **风险提醒（交 S2）**：一版只赌 1 个主假设，禁止把 O1–O8 都塞进 v0.1；借鉴 Duckov 墓标 / ARC Safe Pocket 等只借「损失上限」抽象原则，必须用本项目原创名词/表现/数值；不要建立与原作 1:1 对应的表达。

---

## 7. 来源与边界

### 7.1 来源清单（访问日期均为 **2026-12-19**；仅引用事实与短摘录，不复制素材）

**品类版图 / 规模 / 平台**
- mefmobile《7 Solo Extraction-Shooter Alternatives to Incursion Red River (2026)》：<https://mefmobile.org/solo-extraction-shooter-alternatives-to-incursion-red-river-7-games-ranked/> — Zero Sievert / Duckov 评论数、销量、更新；Atomic Exile 等。
- Rock Paper Shotgun《The best extraction shooters on PC…》：<https://www.rockpapershotgun.com/the-best-extraction-shooters-on-pc-or-how-i-learned-there-are-other-games-like-arc-raiders>
- TechNode（2025-10-19）：<https://technode.com/2025/10/19/bilibilis-duck-themed-extraction-shooter-escape-from-duckov-sells-over-300000-copies-within-three-days/>
- 17173（2025-10-02）：<https://news.17173.com/content/10022025/070004651_3.shtml> — 2D/俯视角搜打撤推荐与 PvE 共性。
- 17173（2026-06-15）：<https://news.17173.com/content/06152026/180134683.shtml> — 查无此地。
- 163（销量/流失）：<https://www.163.com/dy/article/LBD43S010526K1KN.html>；criticalhits（ARC 17M）：<https://criticalhits.com.br/games/arc-raiders-chega-a-17-milhoes-de-unidades-mas-vendas-desaceleram/>
- Extraction Compass 玩家数：<https://extraction-compass.com/en/player-counts/>；coe.gg 2026 榜单：<https://coe.gg/best-extraction-shooters/>
- GameLook（2026-08，Delta Force DAU/Steam 数据转述）：<http://www.gamelook.com.cn/2026/08/600454/>
- SteamDB Delta Force charts：<https://steamdb.com/en/tools/steam-charts/delta-force>
- 3DM《不可撤离区》：<https://dl.3dmgame.com/pc/148373.html>；163《野兽托邦：掠夺者》试玩：<https://m.163.com/dy/article/LDHK8T5V0526K1KN.html>

**口碑 / 差评（原话与数据）**
- IGN《Escape From Tarkov Review》（2025-12-02，6/10）：<https://www.ign.com/articles/escape-from-tarkov-review>（中文：<https://www.ign.com.cn/escape-from-tarkov/57649/review/tao-chi-ta-ke-fu-ign-ping-ce-6-fen>）
- 新快报（2025-11-19）：<https://news.ycwb.com/ikinvjjtjb/content_53802832.htm>；KitGuru：<https://www.kitguru.net/gaming/matthew-wilson/escape-from-tarkov-launches-to-mixed-reviews-on-steam/>
- Metacritic 用户评：Tarkov <https://www.metacritic.com/game/escape-from-tarkov/user-reviews/?platform=pc>；ARC Raiders <https://www.metacritic.com/game/arc-raiders/user-reviews/?platform=pc>；Hunt: Showdown <https://www.metacritic.com/game/hunt-showdown/user-reviews/?platform=pc>
- Steam 差评页：Duckov <https://steamcommunity.com/app/3167020/negativereviews/?l=english&p=1&browsefilter=mostrecent>；ZERO Sievert <https://steamcommunity.com/app/1782120/negativereviews?l=english&browsefilter=toprated>；Quasimorph <https://steamcommunity.com/app/2059170/negativereviews/?l=spanish&browsefilter=toprated>；Hunt 1896 <https://steamcommunity.com/app/594650/negativereviews>
- Steam 讨论「Game has 0 gear fear and it kinda sucks」：<https://steamcommunity.com/app/1808500/discussions/0/669474588663707765/>
- 二手聚合：SteamStat ZERO Sievert <https://steamstat.io/app/1782120>；Steamyze ZERO Sievert <https://steamyze.com/games/1782120/zero-sievert/>；WorthIt ZERO Sievert <https://worthit.games/games/1782120-zero-sievert>；SteamStat Quasimorph <https://steamstat.io/app/2059170>；WorthIt Quasimorph <https://worthit.games/games/2059170-quasimorph>
- 17173 鸭科夫（2026-01-28）：<https://news.17173.com/content/01282026/105357370.shtml>；（2026-04-10）：<https://news.17173.com/content/04102026/164702552.shtml>；（2026-10-30 火湖）：<https://news.17173.com/content/10302026/103621237.shtml>
- NGA：俯视角搜打撤推荐帖 <https://ngabbs.com/read.php?tid=47476487>；鸭科夫 <https://ngabbs.com/read.php?tid=45387423>；三角洲「越打越弱」<https://ngabbs.com/read.php?tid=47515180>；暗区 <https://ngabbs.com/read.php?tid=45284538>
- 163《三角洲行动》国庆翻车：<https://www.163.com/dy/article/KBHD7JS9051481US.html>；17173（2025-10-21）：<https://news.17173.com/content/10212025/152537543.shtml>
- Polygon（ARC Raiders gear fear）：<https://www.polygon.com/arc-raiders-gear-fear-expeditions/>；The Escapist：<https://www.escapistmagazine.com/news-arc-raiders-good-but-extraction-shooters-boring/>；The Verge（Marathon）：<https://www.theverge.com/games/940214/marathon-bungie-season-two-turnaround-destiny-changes>
- Game*Spark（2026-09-28）：<https://www.gamespark.jp/article/2026/09/28/172852.html>；Eurogamer（ARC PvE 回归）：<https://www.eurogamer.net/arc-raiders-pve-returns-permanent-map>
- VGC Marathon 评测：<https://www.videogameschronicle.com/review/marathon-review/>；CBR：<https://www.cbr.com/arc-raiders-extraction-shooter-not-miserable/>；Gertlush Gaming ZERO Sievert 评测（2023-04-10）：<https://gertlushgaming.co.uk/zero-sievert-review-steam/>；Movies Games and Tech（2023-04-10）：<https://moviesgamesandtech.com/2023/04/10/review-zero-sievert/>

**仓库内依据（非外部）**
- `docs/workflows/game-team-loop.md` §1.2 / §4 / §6.2（S1 契约、rubric、v0.1 预注册 B2）
- `docs/game-team/state.json`（category、backlog、config）；`docs/game-team/taste-rejections.md`（当前仅模板行，无已否决 seed）
- `docs/design/gameplay-innovation-research.md` §5.2（B1–B8 搜打撤 seed）；`docs/design/gameplay-innovation-portfolio.md` §2.2 / §3.2（B2 brief、B9/B10、8 条否决）
- `godot-extraction-raid/docs/TECH.md`、`README.md`（基线：6×4 背包、9 战利品、3 敌人、300s 局、SDF 手电、smoke 286、P95 28.46ms）

### 7.2 检索边界与诚实声明

- **WebFetch 不可用**：本机对所有测试域名（steamcommunity.com / store.steampowered.com / rockpapershotgun.com / polygon.com / news.17173.com / metacritic.com）均返回 `Unable to verify if domain ... is safe to fetch`。因此本报告的原话来自 **WebSearch 返回的页面/评论摘要**，不是直接抓取全文；**置信度上限为「中」**，关键原话在 S2 引用前建议人工复核。
- **日期口径**：所有来源的「访问日期」= 2026-12-19；有明确发布日期的文章已标注（IGN 2025-12-02、新快报 2025-11-19、17173 系列 2026-01-28 / 2026-04-10 / 2026-10-30、Game*Spark 2026-09-28 等）；NGA / Steam 帖未取得单帖日期，统一按访问日期记。
- **玩家自报数字**：外挂率（「每三局一个挂」「80%」）、好评率区间、在线数、流水等为玩家/媒体转述或第三方聚合站快照，跨站口径不一，**不作为精确事实**，仅用于判断方向与量级。
- **去重**：同一媒体多篇只计 1 源；同一 Steam app 的评论计 1 源；多语言转载不重复计。SteamStat / Steamyze / WorthIt 的统计标「二手聚合」，不计作原话。
- **IP / 许可边界**：本报告只记录公开事实与抽象结构；**未复制**任何竞品的素材、角色、UI、文案、商标、数值表达；未下载任何图片/视频帧（无 `shots/` 产物）；参考帧只存 `/tmp` 的规则本轮未触发。引用短句均标注来源与访问日期，版权归各自所有者。
- **未越界**：未修改 `docs/game-team/state.json`、`versions.json`、`versions.html`、`VERSIONS.md`、其他 stage 的 `.json`、已发布版本目录；未写设计规格/评分裁决/代码/资产；未做 QA / 美术放行；未伪造真人试玩。
- **未评估项**：真人 playtest（S1 不做）；Steam 页面原文逐字核验（WebFetch 被拦）；各游戏销量/在线精确值（跨站口径不一）；NGA/Steam 帖具体发布时间。

---

## 8. G1 自检

| 检查项 | 结果 | 证据 |
| --- | --- | --- |
| top_games ≥5（名称/标签/平台/来源+日期） | ✅ 8 个（+ 长尾观察） | §2 表；`S1_market.json.top_games` 8 条 |
| pain_points ≥5（原话 + 来源 + 日期） | ✅ 9 条（P1–P9），每条带原话、URL、访问日期、置信度、频次/严重度、感知变化 | §3 表 + §3.1 详情；json `pain_points` 9 条 |
| opportunities ≥5（痛点映射 + 感知变化 + 只借抽象结构 + seed/新增） | ✅ 8 条（O1–O8） | §4 表；json `opportunities` 8 条 |
| profile 2–3 人设 | ✅ 3 个（标【推断】非真人访谈） | §5；json `profile` 3 条 |
| 来源带 URL + 访问日期；同源去重 | ✅ 全部 2026-12-19 访问；已去重 | §7.1；json `source_notes` |
| 无 IP 复制 | ✅ 仅抽象结构；无素材/角色/UI/商标/数值表达 | §4「只借抽象结构」列；§7.2 |
| 未越界 | ✅ 只写 `godot-extraction-raid/docs/team/v0.1.0/S1_market.*`（+ 本角色知识库回流） | 未改 state/versions/其他 stage |
| 原话可追溯 | ⚠️ 部分可追溯（WebFetch 被拦 → 搜索摘要原话，置信度 ≤ 中） | §7.2 已写明，gate.checks 含 `quote_provenance` |

**G1 判定：pass**（见 `S1_market.json.gate`）。交接：`S2_design`（`game-designer`）。

> 相对上下文新增：本文件为 GTL v0.1.0 的首个 S1 产出（无父 S1）；相对既有 seed 池（B1–B9）新增了品类版图两层划分、9 条带原话的痛点、5 个新增机会方向（O1/O2/O3/O6/O8 中未映射 seed 的部分）与 3 个人设。
