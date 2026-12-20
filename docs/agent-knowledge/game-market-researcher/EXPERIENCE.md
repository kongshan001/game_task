# game-market-researcher · 经验条目（EXPERIENCE）

> 模板见 [`../TEMPLATE.md`](../TEMPLATE.md)；状态 `active` / `superseded`；每任务新增 ≤3 条，必须有来源 + 证据。
> 当前：3 条（active 3 / superseded 0）· 最近更新 2026-12-19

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
