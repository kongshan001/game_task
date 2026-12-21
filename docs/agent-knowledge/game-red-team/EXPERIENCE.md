# game-red-team · 经验条目（EXPERIENCE）

> 模板见 [`../TEMPLATE.md`](../TEMPLATE.md)；状态 `active` / `superseded`；每任务新增 ≤3 条，必须有来源 + 证据。
> 当前：6 条（active 6 / superseded 0）· 最近更新 2026-12-20

## E-20261205-001 · 夜景实为黄昏 + `sun_on` bool 事故（uniform 语义审查）

- 场景/问题：报告宣称“夜景/河灯会”完成，但截图仅为黄昏；水 shader 太阳高光只接 `sun_on`（夜间仍 true）与 `sun_color`，未乘 `sun_energy`。
- 做法：核对截图时间/帧数晚于代码并含真实夜；检查 sun/spec 类 uniform 是否传能量/夜因子而非 bool；用真实夜机位复拍；对照目标 L*。
- 效果/证据：godot-valley-life `night_camp` 机位出现 **L*89.7** 整片白河；07/09 实为黄昏（只等 12 帧/0.2 s）；外放复评 4.2/10 REJECT。
- 来源：T-20261205-005 / `docs/experience/2026-12-05-valley-life-presentation-review.md`
- 适用范围/限制：视觉/光照类审计；数值阈值按项目目标定。
- 状态：active

## E-20261219-001 · 数据口径校正：别把 A 项目指标套到 B 项目 / 工具宣称要实测

- 场景/问题：历史报告/经验出现“Swarmforge 36.8 FPS / 714 dc”“Action Forge 250+ 动画”等误写或夸大。
- 做法：引用前回原项目 README/TECH/迭代记录核对；区分 2D 生产与 3D WIP；工具宣称按实测内置库计数而非站点外资源；默认怀疑“完美分/零问题”（完美分=红旗）。
- 效果/证据：playbook §0.1 校正：36.8 FPS / 714–727 dc 属 Legionfall（Swarmforge 2D 实际 2932 单位 94.0 FPS / 125 dc）；Action Forge 内置库 85（UI）/89（manifest）非 250+，自动映射 17 骨。
- 来源：T-20261126-009 / T-20261126-013 / T-20261126-023 / T-20261127-018 / T-20261127-020；`docs/workflows/game-replication-playbook.md` §0.1、§4.9
- 适用范围/限制：指标/工具能力/案例引用核查；外部快照需标访问日期。
- 状态：active

## E-20261219-002 · 发布链假阳性：`git add --ignore-errors` 遇不存在 pathspec 返回 128

- 场景/问题：任务声称已提交，但 `git.json` 是 `no_changes` 假阳性；`commit_paths` 含未创建目录导致 rc=128 且一个文件都不暂存。
- 做法：审计交付时核对 `git.json` + 实际 `git show --stat <sha>` / `git status`；检查 `commit_paths` 每个 pathspec 是否存在；确认产物确实入库。
- 效果/证据：T-20261219-004 实测 rc=128；`tools/game_team_loop.py` tick 过滤 `commit_paths`（设计差异 D4）；隔离演练覆盖。
- 来源：T-20261219-004 / `docs/experience/2026-12-19-game-team-loop-impl.md`；`docs/game-team/README.md`
- 适用范围/限制：本机 git CLI；其他发布器需类似核对。
- 状态：active

## E-20261219-003 · 外部来源不可验证指标与许可红线

- 场景/问题：外部 agent 库成功指标含“80% 准确率 / 15+ 来源 / A+”，不可验证；`awesome-claude-code` 为 CC BY-NC-ND 4.0。
- 做法：引用外部内容前核对来源/许可/commit/访问日期；不可验证指标不得写入验收；CC BY-NC-ND 不复制；只借结构不借噪音；同一来源去重。
- 效果/证据：T-20261219-005 调研：`agency-agents` 176,871★ / 283 agents（MIT @ `dca2ec4dfad6`）、zh 328 个、`awesome-claude-code` CC BY-NC-ND 4.0 未使用；`CREDITS.md` 记录 13 条短引用署名。
- 来源：T-20261219-005 / `docs/agent-library-survey/README.md` §2；`docs/agent-library-survey/CREDITS.md`；`docs/experience/2026-12-19-agent-library-survey.md`
- 适用范围/限制：外部资料/agent/工具评估；星数为 2026-12-19 快照。
- 状态：active

## E-20261220-001 · 「好截图、坏游戏」攻击面：bot 绕过/完美时机、测试没动状态、声称做不到的试玩（v3.0）

- 场景/问题：实现者用理想路径或脚本 bot 截到好画面，但普通玩家按真实控制（迟到/漏按）不可达；测试断言的值本来就已经成立；报告写了没真正做的试玩。
- 做法：红队复测按 3 条攻击：① 用普通控制 + 迟到/漏按/按住再试重放，禁止 bot 绕过菜单或完美时机；看上局结束输入立刻/稍晚/按住（跳结算/多花一步/焦点落点）；② 验证每个「状态变化」断言真的变了：先立起始态、触发不同结果、重开测反相（"A test passes without moving"）；canvas 坐标用元素矩形而非屏幕坐标；③ 核对「已试玩/已测设备」：`game-loop` 规定 "Never claim a playtest you couldn't perform"；bot 成功率只是该 bot 的证据，不能写成真人试玩或玩家偏好；黑帧/远端请求/按住键无效都是红旗。
- 效果/证据：T-20261220-010 读上游 v3.0.1 `game-loop/SKILL.md`（Gotchas）、`game-loop/references/playtesting.md`、`web-game-playtest/SKILL.md`（Gotchas/Verify）；本地 active `.claude/skills/{game-loop,web-game-playtest}/`。
- 来源：T-20261220-010；https://github.com/gamedev-skills/awesome-gamedev-agent-skills（commit `4a1a306d`，v3.0.1，访问日期 2026-12-20，Apache-2.0）；`docs/workflows/game-dev-skill-router.md`
- 适用范围/限制：S0/S6 后红队对抗审计的输入/试玩/证据面；与既有「自动红旗」条目互补；不改变「≥3 条可复现问题」门槛。
- 状态：active

## E-20261220-002 · 性能/观感结论要过「噪声与基线」两关：≥3 runs、spread 大于改动=噪声、A/B 同相机/曝光/时间/种子、eval 方法自述（v3.0）

- 场景/问题：单次 run 的 FPS/帧时间被当结论；A/B 两张图相机或曝光或时段不同；把 batched 描述测试当 held-out 泛化证据。
- 做法：① 要求同路线同机 ≥3 runs，改机小于 run 间 spread = 噪声；② 「保留观感」的对比看最亮 accent、玩家轮廓、繁忙瞬间（按 play size）；③ 光照/视觉 A/B 必须同相机、同曝光、同时间、同种子再比 with/without（`game-visuals` Verify）；④ 引外部 eval 先读方法说明：上游 `evals/GAME-LOOP.md` 自述 `batched description tests`、描述在同批 365 请求上边看边改 "not a held-out test"，只能当 routing 选择测量，不能写成模型能力/游戏质量结论；⑤ 性能测量主结论要 fresh 进程/断 vsync 对照，最后在目标帧率上限复测。
- 效果/证据：T-20261220-010 读上游 v3.0.1 `performance-optimization/SKILL.md`、`game-visuals/SKILL.md`、`evals/GAME-LOOP.md#routing-review`（410 requests, precision 96.85%, recall 99.21%）；本地 `third_party/awesome-gamedev-agent-skills/evals/GAME-LOOP.md`。
- 来源：T-20261220-010；https://github.com/gamedev-skills/awesome-gamedev-agent-skills（commit `4a1a306d`，v3.0.1，访问日期 2026-12-20，Apache-2.0）；`docs/workflows/game-dev-skill-router.md`
- 适用范围/限制：S6/S0 对性能、视觉、外部引用数字的质疑；本仓库压测口径（loadavg/P95）优先。
- 状态：active
