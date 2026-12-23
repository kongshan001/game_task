# game-qa-lead · 经验条目（EXPERIENCE）

> 模板见 [`../TEMPLATE.md`](../TEMPLATE.md)；状态 `active` / `superseded`；每任务新增 ≤3 条，必须有来源 + 证据。
> 当前：10 条（active 10 / superseded 0）· 最近更新 2026-12-23

## E-20261128-001 · 先跑独立小探针再跑大 harness；对象池加 t/ttl 断言

- 场景/问题：smoke 覆盖逻辑/UI 但不覆盖 VFX 生命周期；大 harness 截图能暴露现象，但定位根因需要最小复现。
- 做法：为运行期 bug 写独立最小探针（1 条命令）；每个对象池加 `t` 递增 + ttl 到期断言；先复现再定性；bug 报告写命令 + 期望 vs 实际 + 日志。
- 效果/证据：`godot --path godot-cultivation-autobattler -s tools/qa_probe_vfx.gd` → `title_vfx_active=52`、`after_title_enter_vfx_active=0`；2s 后 `ttl=0.5` 仍 `t=0.0/visible=true` → REJECT（P1）。
- 来源：T-20261128-004 / `docs/experience/2026-11-28-cultivation-qa.md`
- 适用范围/限制：运行期状态机/对象池/VFX；逻辑层仍用 headless smoke。
- 状态：active

## E-20261204-001 · 性能必须 fresh 进程 + 反节流 + 记 loadavg

- 场景/问题：headful 浏览器/窗口被遮挡或后台节流，同一构建测出 29.7 FPS / P95 50ms（loadavg 39）。
- 做法：性能单独脚本、fresh 进程 + 反节流参数 + bringToFront；记录 `loadavg`；多次/成组报 avg/P50/P95/P99/1% low/dc；不拿截图里的 FPS 当性能；同场景重复差 15–50% 要披露。
- 效果/证据：web-pixel-breath 同一构建 29.7 FPS / P95 50ms → 反节流后 59.6 FPS / P95 18.5ms（loadavg 28.9）；45/45 检查。
- 来源：T-20261204-006 / `docs/experience/2026-12-04-pixel-spring-chain.md`；`docs/workflows/game-replication-playbook.md` §2.5/§5
- 适用范围/限制：浏览器项目（Playwright）与 Godot 桌面探针同理。
- 状态：active

## E-20261205-001 · 截图必须晚于代码 + 等够光照过渡（夜景 ≥90 帧 @60）

- 场景/问题：截图标注“夜”但实为黄昏（`debug_end_dusk()` 后只等 12 帧/0.2 s），导致证据失效。
- 做法：核对截图时间戳晚于代码改动；光照过渡等 ≥90 帧 @60（1.2 s）；shot list 包含真实夜/河灯会；截图躲状态窗口；区分素材预览 vs 运行时证据。
- 效果/证据：godot-valley-life 07/09 标“夜”实为黄昏；真实夜地面 L*0.8、夜河 L*89.7、天空 L*40.4；外放复评 4.2/10 REJECT。
- 来源：T-20261205-005 / `docs/experience/2026-12-05-valley-life-presentation-review.md`；`docs/experience/2026-12-04-pixel-spring-chain.md`
- 适用范围/限制：E1 视觉证据验收；任何带昼夜/天气过渡的项目。
- 状态：active

## E-20261220-001 · QA 探针放 docs/team/<ver>/，-s 可跑且不污染 tools/

- 场景/问题：S5 QA 要独立探针/独立 perf/独立截图，但 task `commit_paths` 通常只含 `<proj>/docs/team/<ver>/` 与 `docs/verification.txt`；探针放 `tools/` 会留未提交尾巴，且 `tools/perf_extraction.gd` 固定写 `docs/perf.json`（Engineer 文件）会被覆盖。
- 做法：把 QA 探针写在 `<proj>/docs/team/<ver>/`（`qa_probe_*.gd` / `qa_perf.gd` / `qa_screenshot.gd` / `qa_check_*.py`），用 `godot --headless --path <proj> -s docs/team/<ver>/qa_probe_b2.gd` 运行（`-s` 相对 project 根）；perf 探针把 OUT 改到 `res://docs/team/<ver>/S5_qa_perf.json`；报告 §13 注明新增探针。
- 效果/证据：T-20261220-001：`qa_probe_b2.gd` → `QA_B2_PROBE_OK checks=61 failures=0`；`qa_perf.gd` → `QA_PERF_OK`（写 `S5_qa_perf.json`）；`qa_screenshot.gd` → `QA_SHOTS_OK count=5` → `qa_check_shots.py` 14/14；`git status` 无 `tools/` 改动，产物全在 `commit_paths` 内。
- 来源：T-20261220-001 / `godot-extraction-raid/docs/team/v0.1.0/S5_qa.md` §13
- 适用范围/限制：Godot 4.6 `-s`（`extends SceneTree`）与 Python 脚本；不适用于禁止在项目内新增 `.gd` 的项目。
- 状态：active

## E-20261220-002 · 性能复验要加「新机制激活」采样，别只跑官方 god 场景

- 场景/问题：`perf_extraction.gd` 的 raid 场景 `demo_god=true`（与基线同场景），新机制的挡弹/反馈路径不执行 → toast/高亮/碎裂/世界层 FX 开销在标准 perf 里完全看不见。
- 做法：QA perf 探针沿用官方协议（fresh 进程/vsync off/预热 2s/10s 采样）之外，再加 5s「新机制激活」段：每 1.5s 一轮 3 连发挡弹（0.12s 间隔，先重摆固定布局），记录 avg/P95/P99/1% low/dc，单独写 `S5_qa_perf.json`。
- 效果/证据：T-20261220-001：标准 raid avg 96.29 / P95 14.32ms / dc max 232；B2 激活 avg 87.92 / P95 15.53ms / dc max 254（+22，仍 ≤280 预算）/ 12 发 12 挡。
- 来源：T-20261220-001 / `godot-extraction-raid/docs/team/v0.1.0/S5_qa_perf.json`
- 适用范围/限制：事件驱动的新机制（命中反馈/弹窗/粒子）；5s 段只作补充，不替代 10s 官方协议，也不用于与基线横比。
- 状态：active

## E-20261220-003 · 「旧断言全过」核 diff 删除行 + 新断言计数 + 2 连跑 diff

- 场景/问题：实现者可能改一行旧测试 setup 让新机制下旧测试继续过（本次旧 smoke 仅 +1 行 `demo_aim_at`），只看 checks 总数无法判断旧断言是否被删/改弱。
- 做法：① `git diff <prev> <cur> -- <smoke> | grep '^-'` 非 `---` 行为 0（只增不删）；② `grep -c '^PASS  <新机制前缀>'` 得新断言数，old = total − new 对账；③ 2 连跑 `grep -E '^(PASS|FAIL)'` 逐行 diff，只允许计时数值行不同；④ 对唯一新增 setup 行复核语义并写入报告观察项。
- 效果/证据：T-20261220-001：smoke `checks=374 failures=0`，旧 smoke diff 删除行 **0**，新 B2 断言 **88**（374−88=286 旧），2 连跑仅 3 行计时文案不同（2 处 build_ms + 1 处暂停计时）。
- 来源：T-20261220-001 / `godot-extraction-raid/docs/team/v0.1.0/S5_qa.md` §3 A1/A9
- 适用范围/限制：任何「旧断言全过」的回归验收；若实现者重排了函数（无删除行但 hunk 上下文变动）需另看 diff 上下文。
- 状态：active

## E-20261220-004 · 浏览器可玩性验收用 web-game-playtest 模式：before→input→after + 失败/替代路径 + 同 tab 重开（v3.0）

- 场景/问题：浏览器游戏 QA 常只截「打开成功」一帧，不能证明输入→状态变化；canvas 先于 loader/physics 就绪就按键；按住键没反应；高 DPI 点错位；黑帧被 JS 断言掩盖。
- 做法：按 `web-game-playtest`：① 选可观察 before → input → after（如 score 0 → 向右走到拾取 → score 1），加一条失败/替代路线 + 同 tab 重开，查一次动作只计一次（聚焦按钮按住激活键可能因 key repeat 多次触发）；② 等到可交互控件或玩法状态再发真实 keys/clicks/taps/drags，不改被测状态强行通过；③ 截开场/游玩/结果，看整个 viewport（控件遮玩家、空白渲染器、文字裁切、布局跳动），至少 1024×600 与手机横竖屏；④ 读 console/pageerror/失败请求/HTTP 失败，状态变化与截图要一致；⑤ canvas 点击用元素矩形分数坐标（高 DPI 下 buffer 更大）；按住键用 `down`→过状态过渡→`up`（单击可能落在两 tick 之间）；「每条都存黑帧」要查渲染器/context/page errors；离线 `--file` 可查外部请求并记 HTML SHA-256；runner 退出码 0/1/2，成功也要打开 `report.json` 与 PNG。
- 效果/证据：T-20261220-010 读上游 v3.0.1 `skills/web-engines/web-game-playtest/SKILL.md`（Last verified 2026-12-14 with Node.js 24 and Playwright 1.66；runner needs Node 22+）与 `references/browser-plans.md`；本地 active `.claude/skills/web-game-playtest/`；与本仓库 Playwright 探针做法一致。
- 来源：T-20261220-010；https://github.com/gamedev-skills/awesome-gamedev-agent-skills（commit `4a1a306d`，v3.0.1，访问日期 2026-12-20，Apache-2.0）；`docs/workflows/game-dev-skill-router.md`
- 适用范围/限制：浏览器/离线 HTML 游戏的可玩性证据（S5）；P95/GPU 性能仍按本仓库 Godot 口径；不 `npm i` / `npx playwright install`；touch 模拟不能测手机 GPU 速度。
- 状态：active

## E-20261220-005 · "awkward second round" 与旧存档升级测试（game-loop playtesting v3.0）

- 场景/问题：只测正常通关会漏掉：上局结束时的输入提前/延迟/按住触发跳过结算、多花一步或进入下一屏；键盘焦点跑到意外位置；版本更新后旧存档被新版本读坏。
- 做法：① 拿上一局结束时的输入立刻再试、稍晚再试、按住再试；查是否跳过结算、花两步、在下一屏生效；查键盘焦点落点；试「用刚才的控制直接重开」；② 更新测试：留一份 disposable 旧存档副本 → 新版本在相同测试路径打开（离线 HTML 换路径可能拿到新 storage）→ 故意打出更差结果 → 关闭再开 → 核对实际存储进度；说明如何先保留原始存档，绝不拿玩家唯一存档做实验；③ 输入要有种子/存档 fixture/设备/时间；确定性规则测试（直接调 `collect()`）不能代替真实输入路径（不能证明拾取可达）；④ 同种子早/中/晚输入各 N 次，统计首次失败位置。
- 效果/证据：T-20261220-010 读上游 v3.0.1 `skills/workflows/game-loop/references/playtesting.md`（Try the awkward second round / Build a repeatable route）；本地 `.claude/skills/game-loop/references/playtesting.md`。
- 来源：T-20261220-010；https://github.com/gamedev-skills/awesome-gamedev-agent-skills（commit `4a1a306d`，v3.0.1，访问日期 2026-12-20，Apache-2.0）；`docs/workflows/game-dev-skill-router.md`
- 适用范围/限制：S5 回归/输入类 bug 攻关；GTL 回合制/重开/存档版本变更时必测；本仓库 S5 证据链（E0/E1/E2）不变。
- 状态：active

## E-20261220-006 · S5 判定 headless 结果要核「日志行 + 非零断言」（v3.0 CI 模式）

- 场景/问题：`godot --headless` 返回 0 但日志有 `SCRIPT ERROR`/`ERROR`/`Parse Error`；或 runner 收集到 0 个测试打印 `Results: 0 passed, 0 failed` 被当 PASS。
- 做法：验收时除 exit code 外：① grep `^\s*(SCRIPT ERROR:|ERROR:|Parse Error:)`（import 与 test 两份日志都查）；② 要求结果行匹配 `^Results: [1-9][0-9]* passed, 0 failed`（排除 0 断言）；③ 记录 `pipefail` 以保留 `tee` 前退出码；④ 自己的 smoke 保持末行 `*_SMOKE_OK checks=N failures=0` 且 N>0。对象泄漏警告（`ObjectDB instances were leaked`）不算失败但报告要注明。
- 效果/证据：T-20261220-010 读上游 v3.0.1 `skills/godot/godot-gdscript-headless-testing/SKILL.md`（2026-12-16 4.8 实测）；与既有 `docs/workflows/game-dev-skill-router.md` §8.3「必须 grep SHADER ERROR，不能只看 exit 0」一致。
- 来源：T-20261220-010；https://github.com/gamedev-skills/awesome-gamedev-agent-skills（commit `4a1a306d`，v3.0.1，访问日期 2026-12-20，Apache-2.0）；`docs/workflows/game-dev-skill-router.md`
- 适用范围/限制：Godot headless 证据（E0）；本仓库现有 smoke 以末行 OK 为准，纳入 CI 前先跑一次确认日志格式。
- 状态：active

## E-20261223-001 · S5 自动化试玩按 playtest-v1：state 断言 + failedRequests + 三态错误 + 多玩家隔离（`--players ≤4`）

- 场景/问题：S5 QA 只有截图/模拟玩家打分时，无法客观证明「新状态真的发生了」；浏览器游戏的 console error / page error / 失败请求 / 外部请求容易漏记（retro R8 / R10）。
- 做法：按 `docs/workflows/playtest-protocol.md`（playtest-v1，借鉴 OhMyGame `omg play`）：步骤文件 `playtest.steps`（`wait/press/hold/click/type/expect/shot/snapshot`）→ `playtest_report.json`（`steps[]`、`expects[]`、`stateSnapshots[]`、`screenshots[]`、`consoleErrors[]`、`pageErrors[]`、`failedRequests[]`、`players[]`、`durationMs`、`verdict`）；`verdict=pass` 需全步骤 + 全 `expect state` + 三类错误均 0 + 截图 ≥1；多玩家 `--players N`（≤4）每人独立 browser context / Godot 进程；S5 QA 把它当 G6 的**必要非充分**自动化证据（G6 门禁不变：headless/smoke/autoplay/perf/无回归）。
- 效果/证据：协议 + 模板 `docs/game-team/templates/PLAYTEST_STEPS.template.md`、`PLAYTEST_REPORT.template.json`；OhMyGame 本机实测 `omg play` → `2 screenshots, No errors, state {"score":0,"player":{"x":648,"y":308}}`（`docs/ohmygame-eval/README.md` §2.6 / §3.2）。
- 来源：T-20261223-002；`docs/workflows/playtest-protocol.md`；https://github.com/WhiteTowerAI/ohmygame（访问日期 2026-12-23，Apache-2.0）
- 适用范围/限制：自动试玩只证明能跑/状态对/0 报错/可复现，**不证明好玩/质变、不等于真人试玩**；Godot 端用 `PLAYTEST_STATE` 行 + wrapper 汇总；截图/性能仍真实 GPU。
- 状态：active
