# game-designer · 经验条目（EXPERIENCE）

> 模板见 [`../TEMPLATE.md`](../TEMPLATE.md)；状态 `active` / `superseded`；每任务新增 ≤3 条，必须有来源 + 证据。
> 当前：3 条（active 3 / superseded 0）· 最近更新 2026-12-19

## E-20261121-001 · 玩法创新流水线能杀项目，不只是选点子

- 场景/问题：新概念容易“拍脑袋”或堆功能换皮，缺少低成本淘汰机制。
- 做法：2–3 条体验支柱 + 1 个核心动词 + 三层循环；≥20 个一句话方案（≥3 种方法：约束卡/减法、跨域类比、组合矩阵等），每个写“玩家放弃了什么”；五项 1–5 分（novelty/depth/clarity/feasibility/audience），任一 ≤2 须书面解释；门槛 ≥20 且无 ≤2 → L1，18–19 fast-track，16–17 先 L0，<16 kill；top 3 一页 brief 写可证伪 H1–H4 + kill 条件；taste 否决 ≥5 条 append-only；playtest 5 人 × 2 轮。
- 效果/证据：搜打撤 B2「背包即护甲」五项 N5 D4 C3 F3 A4 = 19 → fast-track L1，成为 GTL 试点 v0.1 主假设（`docs/design/gameplay-innovation-portfolio.md` §3.2）；方法全文 §0/§3/§5.2。
- 来源：T-20261121-033 / `docs/design/gameplay-innovation-research.md` §0、§3、§5.2；`docs/experience/2026-12-19-game-team-loop.md`
- 适用范围/限制：评分是相对当前团队（1–3 人、Godot 4.6、Intel HD 6000、4 周 L1）的粗评分，不是作品排名；无证据的分数标【提案】。
- 状态：active

## E-20261219-001 · 每版单一主假设 + `visual_delta` + 反刷分

- 场景/问题：一版塞多个变量导致无法归因；工程重构容易被包装成体验提升。
- 做法：S2 只选 1 个主假设（单变量）+ 可量化验收 + kill 条件；`visual_delta=false` 时跳过美术链（waiver），QA 用 `git diff --stat` 复核未动视觉文件；≥20 ideas 中 ≥10 个本版新产；无用户可感知 delta 不算版本；永远对比上一版。
- 效果/证据：GTL §2.1/§4.5；`tools/game_team_loop.py` tick 依 `S2_design.json.visual_delta` 跳过 S3a/S3b/S6；T-20261219-004 演练覆盖 visual_delta 分支、G2 缺失重试与 S5/S6 REJECT 回退。
- 来源：T-20261219-003 / T-20261219-004 / `docs/workflows/game-team-loop.md` §2.1、§4.5；`docs/game-team/README.md`
- 适用范围/限制：组合创新放下一版；单变量可能拉长周期；`visual_delta` 缺省按 true（保守跑美术链）。
- 状态：active

## E-20261128-001 · brief 写“核心差异 + 非目标 + 验收”，可直接当合同

- 场景/问题：brief 只写“像 XX / 更好玩”会导致实现、QA、美术各自理解不同。
- 做法：用“玩家反复做 __，因为 __，但 __”定义核心差异；明确非目标（如不做第二关/联网/养成/抽卡）；写可测验收口径与 IP 边界；数值未验证标 `[PLACEHOLDER]` 并给待实测计划；必要时用 Core Loop / Mechanic Spec / Onboarding Checklist 模板。
- 效果/证据：修仙 auto-battler 用「押阵接管」（自动能通关、手动点卡可优化、托管连续再战）+ 非目标写成 brief，被实现/QA 当验收合同；最终 QA/AD REJECT 是因 VFX 池 P1 与画面，不是 brief 缺失。
- 来源：T-20261128-001 / `docs/design/cultivation-autobattler-brief.md`；`docs/workflows/game-replication-playbook.md` §2.1
- 适用范围/限制：brief 只解决“做什么/怎么验收”，不替代独立 QA/美术门禁。
- 状态：active
