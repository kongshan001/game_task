# game-market-researcher · 经验条目（EXPERIENCE）

> 模板见 [`../TEMPLATE.md`](../TEMPLATE.md)；状态 `active` / `superseded`；每任务新增 ≤3 条，必须有来源 + 证据。
> 当前：12 条（active 12 / superseded 0）· 最近更新 2026-12-23

## E-20261219-001 · 同一来源多处转载只算 1 条证据

- 场景/问题：品类/口碑调研中，同一篇评测或同一条差评被多个聚合站转载，容易被误计成“多方证据”；外部资料还常缺访问日期与置信度。
- 做法：每条痛点/机会带来源 + URL + 访问日期 + 置信度（高/中/低）；同一原始来源去重只算 1 条；优先官方页/商店页/可复核评论；外部方法只借抽象结构、不整段复制。
- 效果/证据：T-20261219-005 据此选用 `research/research-synthesist.md` 的来源分级法（“同一来源被引 100 次仍是一条证据”），写入 agent §5 来源分级与 §8 G1 成功指标。
- 来源：T-20261219-005 / `docs/agent-library-survey/README.md` §3.5；`docs/experience/2026-12-19-agent-library-survey.md`；外部 `agency-agents` `research/research-synthesist.md`（MIT，访问日期 2026-12-19）
- 适用范围/限制：S1 品类扫描、S7 证据引用；无法核验原始研究时置信度标低/中，不补造来源。
- 状态：active

## E-20261219-002 · 体验分 6 维冻结 rubric + Δ 阈值 + 模拟标注

- 场景/问题：如何把“玩家是否更喜欢这一版”从主观判断变成团队可用、可被用户覆盖的判定信号。
- 做法：6 维固定权重（fun 20 / clarity 15 / novelty 20 / depth 15 / polish 15 / replay 15）加权总分保留 1 位；每维必须挂证据，无证据标 `NOT ASSESSED` 且总分封顶 6.0；`Δ ≥ +0.5` 且过门禁 + `perceivable_delta=true` 才 positive，|Δ| < 0.5 为 flat，≤ −0.5 为 negative；5 类模拟玩家标【模拟推断】；rubric 冻结，改动需用户批准。
- 效果/证据：GTL 设计 §4.1/§4.3；`tools/game_team_loop.py finalize` 按此算 verdict/streak；T-20261219-004 隔离演练 v0.2 全链 Δ +0.9 → positive，基线体验分 5.9 回填通过。
- 来源：T-20261219-003 / `docs/workflows/game-team-loop.md` §4；`docs/experience/2026-12-19-game-team-loop.md`
- 适用范围/限制：S7 玩家体验复盘；无真人试玩时只是模拟推断；rubric 变更写入 `docs/game-team/CHANGELOG-rubric.md` 且只影响后续版本。
- 状态：active

## E-20261219-003 · 先核来源性质与许可，再引用（star 不是质量）

- 场景/问题：外部调研容易把高星仓库/高赞评论当可靠证据；有的仓库是资源清单而非 agent 库，或采用不可复制许可。
- 做法：引用前核对仓库性质（文件树/许可证/提交 SHA）与数据时效；例如 `hesreallyhim/awesome-claude-code` 60,331★ 实为资源清单且 CC BY-NC-ND 4.0 → 不复制；`msitarzewski/agency-agents` 176,871★ / 283 agents，中文版 328 个（261 译 + 67 原创）按 2026-12-19 API 快照记录。
- 效果/证据：`docs/agent-library-survey/README.md` §2/§3.5；`CREDITS.md` 记录来源 URL/commit/许可/日期；排除了 CC BY-NC-ND 内容与 SaaS 工具噪声。
- 来源：T-20261219-005 / `docs/agent-library-survey/README.md` §2；`docs/experience/2026-12-19-agent-library-survey.md`
- 适用范围/限制：S1 外部检索/竞品/工具评估与来源记录；star/issue 数字会变，必须标访问日期。
- 状态：active

## E-20261219-004 · WebFetch 被域名安全校验拦截时：改用 WebSearch 摘要取原话并封顶置信度

- 场景/问题：S1 品类调研需要「原话 + URL + 日期」，但本机 WebFetch 对 steamcommunity.com / store.steampowered.com / rockpapershotgun.com / polygon.com / news.17173.com / metacritic.com 全部返回 `Unable to verify if domain ... is safe to fetch`（2026-12-19 实测，6 个域名 0 成功）。
- 做法：不要伪造抓取或原话；改用多轮并行 WebSearch（每轮 4 条）拿 URL + 摘要中的引号原话；每条 quote 记 attribution + url + 访问日期；在 `S1_market.json.source_notes` / `gate.checks[quote_provenance]` 与 md §7.2 写明「原话来自 WebSearch 摘要、置信度上限=中、待人工复核」；玩家自报数字（外挂率/在线/流水）与二手聚合站（SteamStat/Steamyze/WorthIt）单独标「二手聚合、非精确事实」。
- 效果/证据：T-20261219-008 产出 8 top_games / 9 pain_points（46 条 quote）/ 8 opportunities / 3 profile，全部带 URL + 访问日期 2026-12-19；WebFetch 6 个域名全部失败已在 gate.notes 记录。
- 来源：T-20261219-008 / `godot-extraction-raid/docs/team/v0.1.0/S1_market.json`（`source_notes`、`gate.checks`）
- 适用范围/限制：所有依赖 WebFetch 的角色/任务；网络恢复后应对关键原话做一次工具/人工复核以提升置信度；摘要原话不得写成「已逐字核验」。
- 状态：active

## E-20261219-005 · 2D 俯视角搜打撤对标分两层：「2D PvE 单机」与「3D PvPvE 头部」

- 场景/问题：搜打撤 top 榜多为 3D PvPvE（Tarkov / ARC Raiders / Delta Force / Hunt 1896 / 暗区），但基线 `godot-extraction-raid` 是 2D 俯视角单机 PvE；直接套 3D 头部痛点会把外挂 / 匹配 / 撤离点蹲守等 PvP 专属问题带进来。
- 做法：S1 版图分两层取证——2D 层用 Escape from Duckov（~10.5 万评 84–85%）、ZERO Sievert（~1.5 万评 85%）、Quasimorph（82–83%）；3D 层用 Tarkov / ARC Raiders / Delta Force / Hunt / 暗区；每条痛点加 `transferable_to_2d_pve` 字段（可迁移 / 部分迁移 / 不直接迁移）；PvP 专属痛点只作「公平/透明是 PvE 天然优势」的反面论据。
- 效果/证据：T-20261219-008 `S1_market.json`：9 条痛点 = 5 条可迁移（P1–P5）+ 2 条部分迁移（P7/P8）+ 1 条 PvP 专属不迁移（P6）+ 1 条直接支持单人 PvE 定位（P9）；8 条机会中 5 条映射既有 seed（B2/B9/B1/B7/B4/B8）+ 3 条新增方向。
- 来源：T-20261219-008 / `godot-extraction-raid/docs/team/v0.1.0/S1_market.md` §2–§4
- 适用范围/限制：2D 俯视角 / 单人 PvE 搜打撤；3D PvPvE 项目仍应直接研究 PvP 痛点（外挂、匹配、蹲撤离点）；长尾 2D 小盘评价样本少，只作方向参考。
- 状态：active

## E-20261220-001 · S7 打「策略/布局」类分数前先读输入处理代码验证玩家能动性

- 场景/问题：S2 叙事写「装包/布防——把物品放进 6×4 格，决定受击面哪一格」（成功句「装什么、放哪格」），但只读设计文档会把「设计意图」当「可玩现实」→ depth / H1 虚高，红队会质疑证据与实物不一致。
- 做法：打 depth/H1 分前 grep 输入处理与落位逻辑：`backpack_panel.gd _unhandled_input`（仅 选中/使用(U)/丢弃(X)/关闭，无换格/拖拽）与 `inventory.gd _find_spot`（按 y→x 首格自动落位）→ 确认「放哪格」只能靠拾取顺序/使用/丢弃间接控制；写成 finding + 扣 depth + 进 next_backlog #1（S7 只读不改代码）。
- 效果/证据：T-20261220-004 发现 F1「背包内无换格」：depth 6.4（未给更高）、next_backlog #1「背包内换格（把已装物品移到指定格）」、md §4.4；`backpack_panel.gd` L203–244、`inventory.gd` L87–92 可复核。
- 来源：T-20261220-004 / `godot-extraction-raid/scripts/backpack_panel.gd` L203–244 · `godot-extraction-raid/scripts/inventory.gd` L87–92 · `S7_player_review.json.findings F1`
- 适用范围/限制：任何 S7「策略/布局/站位」类主张（凡说「玩家可选 X」）；不适用于纯表现层维度；只读代码，不改实现、不代替 S2 规格。
- 状态：active

## E-20261220-002 · S7 基线补算与 Δ：先算未取整加权和，再按 1 位小数相减并在 md 披露

- 场景/问题：v0.1 首次 S7 要同 rubric 补算 v0.0.0 基线并给 Δ；若用未取整值相减（7.06−5.61=+1.47）而 total 写 7.1/5.6，复算 7.1−5.6=+1.5 会对不上，容易被质疑口径/刷分。
- 做法：总分先按 Σ(权重×分) 算未取整值（写入 `experience.weighted_sum_unrounded`），round 1 位得 total；`delta_vs_prev = round(total_n − total_prev, 2)`（用取整后的 7.1−5.6=+1.5），md 同时披露未取整 +1.47；`baseline_experience` 写 total + dims 供 finalize 首次回填（append-only）。
- 效果/证据：T-20261220-004：v0.1 = 1.36+1.095+1.56+0.96+1.095+0.99 = 7.06 → 7.1；基线 5.61 → 5.6；Δ +1.5（未取整 +1.47）；权重与 `state.config.experience_weights` 完全一致（rubric v1）。
- 来源：T-20261220-004 / `S7_player_review.json.experience`、`.baseline_experience`；`tools/game_team_loop.py` `extract_experience`（L1414–1431）与 finalize baseline 回填（L1724–1739）
- 适用范围/限制：所有 S7 评分（rubric v1 冻结权重）；finalize 会用 `baseline_experience.dims` 复核 total；真实结果取整规则按 `round(...,1)`。
- 状态：active

## E-20261220-003 · S7 必查 finalize 的 collect_media 选取规则（GIF 字典序陷阱）

- 场景/问题：`tools/game_team_loop.py collect_media()` 按 `sorted(shots.iterdir())` 取**第一个** `.gif`/`.mp4`，before/after 也只取前 3 张 → 若 shots/ 里旧摆拍 GIF（`demo.gif`，S3b）字典序早于真实逻辑 GIF（`demo_b2_s4.gif`），finalize 版本卡会把摆拍图当证据；`before[]`/`after[]` 前 3 也可能混入 25%/4× 派生图。
- 做法：S7 写 gate.notes 前读 `collect_media()`（L1469–1489）并手动模拟 `sorted()` 结果；在 gate.notes + findings 标出最终会被选中的文件名；交 S8 处理（重命名/清理或改选取规则），S7 只读不删旧证据。
- 效果/证据：T-20261220-004：sorted 后 `demo.gif`（S3b 摆拍 2.10MB）< `demo_b2_s4.gif`（真实逻辑 3.65MB）→ finalize 会取 `demo.gif`；`before[]` 前 3 含 `before_04b_combat_25pct.png`；`after[]` 前 3 含 `after_b2_block_backpack_4x.png`。写入 S7 F4 + gate.notes ①。
- 来源：T-20261220-004 / `tools/game_team_loop.py` L1469–1489 · `S7_player_review.json.findings F4`
- 适用范围/限制：有多个 GIF / 派生图混放 `shots/` 的版本（S3b 摆拍 + S4 真实逻辑同目录）；仅当 finalize 未改选取规则时成立。
- 状态：active

## E-20261220-004 · 纸艺 / 微缩 diorama 品类对标分三层：纸艺美术向 / 无目标 cozy 造景 / 同生态 Web 纸艺

- 场景/问题：`papercraft-town`（`web-papercraft-town`，单页浏览器纸艺小镇）在 Steam 没有单一品类标签可直接对标：只拿纸艺游戏（Lumino City / Yoshi's Crafted World / Tearaway / Paper Trail）或只拿 cozy 造景（Tiny Glade / Townscaper / Dorfromantik）都会漏掉一半差评。
- 做法：S1 版图分三层取证——① 纸艺 / 手工美术向（Lumino City、Yoshi's Crafted World、Tearaway、Paper Trail、A Fold Apart）；② 无目标 cozy 造景 / 玩具 + 相邻小品（Tiny Glade、Townscaper、Dorfromantik、Summerhouse、Islanders、Minami Lane、Usagi Shima）；③ 同生态 Web 纸艺作品（xikhar/papercraft、Pop-up Advent Calendar、Stet、Popfold）——每层只写「可抽象借鉴的结构」；`top_games[]` 只收前两层 8 个商业作品，Web 同类放 `web_peers[]` 次级观察；每条痛点加 `transferable_to_baseline`（直接适用 / 部分适用）。
- 效果/证据：T-20261220-006 `web-papercraft-town/docs/team/v0.1.0/S1_market.json`：8 top_games + 5 web_peers、9 pain_points、8 opportunities、3 profiles；G1 pass（7 checks）。
- 来源：T-20261220-006 / `web-papercraft-town/docs/team/v0.1.0/S1_market.md` §2；外部 URL 访问 2026-12-20（见 `SOURCES.md`）
- 适用范围/限制：cozy diorama / 纸艺 / 无目标玩具品类；不适用于有明确核心循环的传统品类（直接对标即可）；同生态 Web 作品许可未逐一核实。
- 状态：active

## E-20261220-005 · 无目标 cozy 造景品类的中心痛点是「30 分钟就腻」，机会优先「新动词 + 可读反馈 + 轻目标」而非加内容量

- 场景/问题：无目标 diorama 玩具（Townscaper / Tiny Glade / Summerhouse）Steam 高好评，但媒体分与差评都集中「好看但没事可做」；容易误判成「加更多装饰 / 素材」即可解决。
- 做法：S1 用三方证据夹逼——WorthIt 差评样本（Townscaper 3/5 差评提 boring fast、Tiny Glade 1/4 提 boring quickly、1/5 提教程/控制、1/7 称 tech demo）、SteamStat 分类（Tiny Glade build area 35/120、manual customization 28/120；Townscaper lack of life 35/120）、媒体分（Tiny Glade MC 74 / IGN 7/10「slim content」/ PC Gamer 60；Lumino City 媒体 56% 中评）→ 主痛点 P1/P2/P3/P5；机会清单优先「纸艺动词（收放即动词）/ 可读因果反馈 / 轻目标」，并在 backlog 写 NEG（加装饰/换色/加建筑、100% 收集清单不进）。
- 效果/证据：T-20261220-006 `S1_market.json`：9 pain_points 中 P1/P2 严重度=高；8 opportunities（O1「收放即动词」首推 + O3 作验收可读性条件）；`backlog_suggestions` 8 条含 1 条 NEG。
- 来源：T-20261220-006 / `web-papercraft-town/docs/team/v0.1.0/S1_market.md` §1/§3/§4/§6；URL 访问 2026-12-20
- 适用范围/限制：无目标 cozy 造景 / 玩具类 S1；带核心循环的品类不能用「无目标」解释差评；WorthIt / SteamStat 为二手聚合，置信度中，不能当原话。
- 状态：active

## E-20261220-006 · S7 体验复盘用 "Play like a newcomer" 6 项探针 + awkward second round（Game Loop v3.0）

- 场景/问题：S7 打 `fun` / `clarity` / `replay` 分时常只凭截图或整体观感，缺少「第一次玩的人会在哪犹豫」的可复述证据；表格类/街机类也缺少固定探针。
- 做法：按 `game-loop/references/playtesting.md`：① 第一次犹豫、误导性提示、闭眼也能赢的套招；② 深思策略 vs 无脑策略（如每个节拍都按）对比；③ 晚期失误后多久能回到有趣部分；④ 按类型选探针（平台跳跃：早跳/边缘跳/晚一拍/落地按住；解谜：已知盘面解→错步→撤销→换种子；无尽/街机：被动玩法/冒险路线/普通局+失败后重开是否清零）；⑤ awkward second round：拿上局结束时的输入立刻/稍晚/按住再试，看是否跳结算/多花一步/焦点落点/能用原控制重开；⑥ 难度尖峰：同种子早/中/晚输入各 N 次，数实际次数与首次失败位置。S7 证据按「探针 → 观察 → 期望」记录，并注明 bot 成功率只是该 bot 的证据，不写成真人试玩或玩家偏好。
- 效果/证据：T-20261220-010 从上游 v3.0.1 `skills/workflows/game-loop/references/playtesting.md`（2026-12-14，Apache-2.0）提炼；原文有 "A bot's success rate is evidence about that bot. Do not present it as a human playtest or a measured player preference."，可直接当 S7【模拟推断】的约束；本地 active `.claude/skills/game-loop/references/playtesting.md`。
- 来源：T-20261220-010；https://github.com/gamedev-skills/awesome-gamedev-agent-skills（commit `4a1a306d`，v3.0.1，访问日期 2026-12-20，Apache-2.0）；`docs/workflows/game-dev-skill-router.md`
- 适用范围/限制：S7 玩家视角体验复盘与 S1 机会提炼；Web/触屏项目额外看小屏与横向持握；不替代真人 playtest（模拟仍标【模拟推断】）。
- 状态：active

## E-20261223-001 · 真人反馈是独立一档：发布链接 → 真人原话 → `user_verdict`；模拟玩家仍只标【模拟推断】

- 场景/问题：S7 体验分只有 5 类【模拟推断】玩家、`user_verdict: null`（retro R8）——「模拟自评」再多也补不上真人口；没有渠道把原型递给 2–3 个真人。
- 做法：S7 把「模拟玩家」与「真人反馈」分两表列：真人反馈只记原话 + 来源/日期（如朋友试玩 2–3 人，经用户同意的链接），写入 `user_verdict` / 备注；渠道可借 OhMyGame「发布链接」思路（`omg share publish` → 公开 URL），但**需账号且强制公开进 Community、无 unlisted** → 任何发布需用户点头，或改用自托管静态链接；不登录/不实际发布。
- 效果/证据：OhMyGame 发布流程与限制（`docs/ohmygame-eval/README.md` §2.7：「强制公开」decisions 2026-12-09、100 MB、需 `omg account login`）；retro R8（S7 5/5 标【模拟推断】、`user_verdict: null`）。
- 来源：T-20261223-002；`docs/ohmygame-eval/README.md`；`docs/game-team/retro/2026-12-20-user-critique.md`；https://github.com/WhiteTowerAI/ohmygame（访问日期 2026-12-23，Apache-2.0）
- 适用范围/限制：无真人时 S7 仍只能标【模拟推断】、不得伪造真人；`user_verdict` 只由用户/真人裁定；发布链接≠好玩证明。
- 状态：active
