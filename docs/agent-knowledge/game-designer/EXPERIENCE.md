# game-designer · 经验条目（EXPERIENCE）

> 模板见 [`../TEMPLATE.md`](../TEMPLATE.md)；状态 `active` / `superseded`；每任务新增 ≤3 条，必须有来源 + 证据。
> 当前：9 条（active 9 / superseded 0）· 最近更新 2026-12-23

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

## E-20261219-006 · S2 gate JSON 的机读字段：main_hypothesis / idea / visual_delta / next_hypothesis

- 场景/问题：GTL `S2_design.json` 是 tick 与后续 stage 的唯一机读合同；字段名写错会导致 `state.hypothesis` 为空、`visual_delta` 缺省 true（保守误跑美术链）或 finalize 取不到 idea 五项分。
- 做法：按 `tools/game_team_loop.py` 实际解析写：① 顶层 `status` + `gate.pass`（`read_gate_file` 只校验这两项）；② `main_hypothesis{id, one_line, acceptance, kill_criteria}`（`extract_hypothesis`，缺省回退顶层 `acceptance`/`kill_criteria`）；③ 顶层 `idea`（或 `top_idea`）含 id/novelty/depth/clarity/feasibility/audience/total（`extract_idea`）；④ 顶层 `visual_delta`（`extract_visual_delta` 读顶层或 `gate.visual_delta`，缺省 true）；⑤ 顶层 `next_hypothesis`（`extract_next_hypothesis` 在 S7 缺失时回退读它）。`acceptance`/`kill_criteria` 写成短字符串数组，便于 `build_task_prompt` 用 `json.dumps` 注入下一棒。
- 效果/证据：`tools/game_team_loop.py` L403–476（read_gate_file / extract_visual_delta / extract_hypothesis）、L961–977（advance_after_pass：visual_delta → state.flags 并跳过 ART_STAGES）、L673–678（state.hypothesis 注入 S4/S5/S6/S7 prompt）、L1359–1378（extract_idea）、L1381–1391（next_hypothesis 回退）；T-20261219-010 的 `S2_design.json` 按此写。
- 来源：T-20261219-010 / `tools/game_team_loop.py`（L403–476, L961–977, L1359–1391）；`docs/workflows/game-team-loop.md` §2.1 / §2.4
- 适用范围/限制：GTL v1.0 的 `game_team_loop.py` 当前实现；脚本解析逻辑改动后需重核；仅针对 GTL `S2_design.json`（其他 stage 字段见各自 prompt）。
- 状态：active

## E-20261219-007 · 跨基线复用 seed 分数时，按当前基线重校 feasibility（只动有证据的项）

- 场景/问题：T-034 的 B1–B10 分数是在 `godot-fog-harbor` 语境下打的；GTL 试点基线换成 `godot-extraction-raid` 后直接沿用会误判门槛（B2 仍按 F3=19 fast-track；B3 仍按 F4=18）。
- 做法：逐条对照当前基线 TECH 的已存在系统重校 F（及其它被证据改变的维度），在 S2 md 写「重校表」列变化 + 证据路径，未变的标「沿用 T-034」。本轮：B2 F3→F4（基线已有 6×4 网格 + 2×1/2×2 占格 + hitscan + `enemy_bullet` 步进弹丸 + `player.hurt` + demo API + 286 项 smoke，TECH §1/§4/§6/§7/§12）→ 19→20（L1 直通）；B3 F4→F3（基线无战争迷雾，TECH §10/§11）→ 18→17（先 L0）。
- 效果/证据：`godot-extraction-raid/docs/team/v0.1.0/S2_design.md` §5.1 重校表；B2 = 5/4/3/4/4 = 20、B3 = 4/3/4/3/3 = 17；其余 8 个 B seed 分数不变。
- 来源：T-20261219-010 / `godot-extraction-raid/docs/TECH.md` §1/§4/§6/§7/§12；`docs/design/gameplay-innovation-portfolio.md` §2.2
- 适用范围/限制：seed 池跨项目/跨基线复用评分时；重校只允许有仓库证据的维度，不凭感觉抬分/压分；无证据的变化仍标【提案】。
- 状态：active

## E-20261220-001 · S2 评 feasibility 前先用 grep 把每条 idea 挂到基线的具体状态源/文件行

- 场景/问题：S1 只给方向（O1–O8），S2 若凭「感觉可行」打 F4/F5 会评出做不出来的方案；对 web 单页项目（`web-papercraft-town`，Three.js r180）尤其容易漏看「状态源是否已存在」。
- 做法：评分前列「基线可挂钩状态源」表——逐条 grep 关键状态/API/数据流（`HingeSet.setOpen`/`hinges.list`、`layout.canStand/onBridgeDeck/groundY`、`houses.js glowables`、`life.js puffs/petals`、`flora.js clouds`、`main.js triggerSpot/windBoost/pinSpeed/applyMood`、`__papercraft.getState`），把每条 idea 的 F 分挂到「复用的系统 + 文件位置」；需要新几何/新状态机的打 F2 并注明先 L0。并给「单变量 × 多实例」定式：一个规则（折起 = 关掉它负责的世界状态）+ 3 个现有实例（风车→风、桥→路、小屋→烟灯）仍算单变量。
- 效果/证据：T-20261220-007 S2：29 ideas 评分；I01 收放即开关 F4 依据 = 55 铰链 HingeSet（TECH §2.1(2)）、5 热点 Raycaster（§2.1(8)）、windBoost/pinAngle/clouds/petals/glowables/canStand 全现成（`web-papercraft-town/docs/team/v0.1.0/S2_design.md` §5.3）；I03 折痕即路因需新几何 + WalkField 打 F2 → 先 L0；gate 13 项 checks。
- 来源：T-20261220-007 / `web-papercraft-town/docs/team/v0.1.0/S2_design.md` §5.3/§6；`web-papercraft-town/docs/TECH.md` §2.1；`web-papercraft-town/src/{kit,layout,houses,life,flora,main}.js`
- 适用范围/限制：任何 S2 评分（尤其无历史 seed 的新项目/新基线）；只读代码不改代码；F 分仍标【提案】，以 S4 实测为准。
- 状态：active

## E-20261220-002 · S2 写性能 acceptance 前先对 compute_gates_pass 阈值核基线：基线不达标要在 S2 写清复测条件

- 场景/问题：GTL `finalize` 的 `compute_gates_pass` 硬校验 `perf.fps_avg ≥ 30` 且 `perf.p95_ms ≤ 33.33`；`web-papercraft-town` v0.0.0 的 `docs/perf.json` 是 loadavg 8.7 的受扰样本（36.8 fps / P95 49.9ms，about:blank rAF 同刻 ~44 fps；TECH §4/§7），**基线本身不过 P95 门禁** → 若 S2 照抄「性能过线」而不写条件，S5 会被 fail-closed 卡住或被迫造假。
- 做法：S2 读 `tools/game_team_loop.py compute_gates_pass` + `docs/perf.json` + TECH 性能备注，在 acceptance/风险里写明：① 阈值原样（avg ≥30 / P95 ≤33.33ms / 相对基线退化 ≤10%）；② 复测窗口条件（loadavg <4 且同机 about:blank rAF ≥55 fps，记录 loadavg）；③ 若窗口内仍不达标，S5 在 gate.notes 写明环境受扰并交 tick/用户裁定，不篡改数字；④ 写进 `S2_design.json.gate.notes`。
- 效果/证据：T-20261220-007 `S2_design.md` §8.6 A7 + §9 R4 + `S2_design.json.gate.notes`；依据 `tools/game_team_loop.py` L1492–1509、`web-papercraft-town/docs/perf.json`（fpsAvg 36.8 / frameMsP95 49.9 / loadavg 8.69）、TECH §4/§7。
- 来源：T-20261220-007 / `tools/game_team_loop.py` L1492–1509；`web-papercraft-town/docs/perf.json`；`web-papercraft-town/docs/TECH.md` §4/§7
- 适用范围/限制：所有 GTL 项目的 S2 性能 acceptance；阈值以当时 `state.config` 为准（本 loop：perf_avg_min 30.0 / perf_p95_limit_ms 33.33 / perf_regression_max_pct 10）。
- 状态：active

## E-20261220-003 · 用「值得演给朋友看的瞬间」+ 玩家原话→可测实验表 写 brief（Game Loop v3.0）

- 场景/问题：S2 brief 容易写成功能清单，玩家可感知的「高光瞬间」说不清；玩家口语（手感飘 / 点按发迟 / 太空 / 想放松）到可测机制的翻译慢。
- 做法：① 每个 top idea 先写一句「玩家会演给朋友看的瞬间」：玩家做什么、什么变了、为什么会想换个方式再来一次；写不出就换想法或改动作/视角/媒介。② 用 `game-loop/references/direction.md` 的「原话 → 可测实验」表：飘=看起跳/滞空/下落/落地，比更快下落 vs 更清晰落地声/姿态；点按发迟=分别查输入、状态变化、显示响应（延迟动画/缺输入缓冲/掉帧）；空=跟第一条路线，加移动地标/声音变化/等待中的决策；放松=少时间压力/可撤销错误/柔和淡出。③ 竖切 pitch 增补 one-minute slice（一句话承诺 + 可展示目标质量）。④ 无真人 playtest 时 RESULT 只写 provisional。
- 效果/证据：T-20261220-010 读上游 v3.0.1 `game-loop/SKILL.md`（Find the part worth playing twice）、`references/direction.md`（Understand what they mean / Plan a larger game）、`prototype-fast/SKILL.md`（vertical slice；"Without a playtest yet, mark the result provisional"）；本地 active `.claude/skills/game-loop/`、`.claude/skills/prototype-fast/`。
- 来源：T-20261220-010；https://github.com/gamedev-skills/awesome-gamedev-agent-skills（commit `4a1a306d`，v3.0.1，访问日期 2026-12-20，Apache-2.0）；`docs/workflows/game-dev-skill-router.md`
- 适用范围/限制：S2 brief / 玩法创新 top3 brief / 竖切 pitch；不改「≥20 发散→五项评分→1 主假设」与 kill 条件；真人 playtest 仍是最终证据。
- 状态：active

## E-20261223-001 · S2 验收写成可执行 `playtest.steps`（`expect state`）+ 项目用一页「统一画布」串证据

- 场景/问题：S2 的 `acceptance[]` 常停在文字描述（「玩家能感知 XX」），到 S5 才临时找口径；产物堆成大量 md/图（v0.1.0：102 文件 / 5.6:1 文档:运行时代码），关系靠翻目录。
- 做法：① S2 给每个新动词/新状态配 1 条可执行断言（写成 `expect state <path> <op> <value>`，放 `<project>/docs/team/<ver>/playtest.steps`，模板 `docs/game-team/templates/PLAYTEST_STEPS.template.md`），S5 直接复跑；② 用 `docs/game-team/templates/PROJECT_CANVAS.template.md` 一页串起 S1/S2/S3a/S3b/S4/S5/VERSION/资产/链接（仿 OhMyGame canvas 节点互引思想，轻量 md，不引新工具）。
- 效果/证据：模板 + 协议已落地（`docs/workflows/playtest-protocol.md`、`docs/game-team/templates/`）；OhMyGame 画布节点可互引文档/图/视频/3D/音频且 `.ohmygame/canvas/` 数据独立（`docs/ohmygame-eval/README.md` §2.2）。
- 来源：T-20261223-002；`docs/game-team/templates/PLAYTEST_STEPS.template.md`、`docs/game-team/templates/PROJECT_CANVAS.template.md`；https://github.com/WhiteTowerAI/ohmygame（访问日期 2026-12-23，Apache-2.0）
- 适用范围/限制：S2 仍守 GTL v1.0 规则（每版 1 个主假设、五项评分、visual_delta）；可执行断言替代不了 S5 独立验收与 S7 体验分；画布是索引，不改门禁/看板。
- 状态：active
