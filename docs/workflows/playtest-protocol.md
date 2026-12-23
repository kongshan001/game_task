# 试玩协议 v1（Playtest Protocol）—— Web Playwright + Godot autoplay 共用

> 任务：T-20261223-002（follow-up of T-20261223-001「OhMyGame 拆解」）· 2026-12-23
> 来源：借鉴 OhMyGame `omg play` 的 step DSL + `window.__OHMYGAME_PLAYTEST__` 状态钩子 + `report.json`（`WhiteTowerAI/ohmygame`，Apache-2.0，访问日期 2026-12-23；**只借协议结构，不复制代码**。详见 [`docs/ohmygame-eval/README.md`](../ohmygame-eval/README.md) §2.6 / §4.2）。
> 一句话：**用一份最小 DSL（步骤文件）+ 一个状态钩子（Web `window.__GAME_PLAYTEST__` / Godot `PLAYTEST_STATE` 行）+ 一份统一报告（`playtest_report.json`），把「自动试玩」从「截图 + 文字打分」变成可复现、有状态断言、有错误清单的客观证据。**
> **边界（先读）：自动试玩只证明「能跑、状态对、无报错、可复现」——不证明好玩、不证明质变、不等于真人试玩。** 体验分是 S7 的事（模拟 ≠ 真人，retro R8）；质变是 major gate / `user_verdict` 的事（[`retro/2026-12-20-user-critique.md`](../game-team/retro/2026-12-20-user-critique.md) §6）。实现者不得用自己的自动试玩给自己签 S5 QA。

---

## 0. 与现有 S5 QA（G6）的关系

- **自动化证据之一（E1）**：`game-qa-lead` 在 S5 QA 中把 `playtest_report.json` 的 `verdict` / `steps` / `expects` / `stateSnapshots` 作为「新逻辑真的发生了」的客观证据；`consoleErrors` / `pageErrors` / `failedRequests` 直接喂 G6 的「0 console ERROR / 0 失败请求」检查。S5 的 `S5_qa.json` 的 `gate.checks[]` 可加一项，例：`{"id": "playtest", "pass": true, "value": "steps=12/12 expects=4/4 failedRequests=0", "report": "<project>/docs/team/<ver>/playtest_report.json"}`。
- **不改 G6 门禁**：仍需 headless 0 ERROR + smoke 末行 OK + autoplay/回归 + 性能预算（avg ≥ 30、P95 ≤ 33.33ms、退化 ≤ 10%）。`playtest verdict=pass` 是**必要非充分**条件，不替代任何现有门禁。
- **与 S7 的分工**：S7（`game-market-researcher`）可引用 `stateSnapshots` 作「新动词真的发生了」的客观证据，但**不得**把自动试玩写成真人试玩或体验分依据（retro R8 / R10）；体验分与 `user_verdict` 仍按 GTL §4.1/§4.3。
- **与 `web-game-playtest` skill 的关系**：skill 的 runner（[`SKILL.md`](../../.claude/skills/web-game-playtest/SKILL.md)，`scripts/playtest.mjs` + `report.json`）是 Web 端执行器之一；本协议统一字段、状态钩子命名与报告 schema。新写的 Web runner / 适配脚本以本协议为准；Godot 端用 SceneTree autoplay 输出同一 schema（见 §1.2）。**不强制替换**现有 `verify.cjs` / `autoplay_extraction.gd`：用适配层把结果映射成 `playtest_report.json`。

---

## 1. 三个约定（最小集）

### 1.1 步骤 DSL（`playtest.steps`）

文本文件，一行一步；空行和 `#` 开头的行忽略。语法：

```text
[<player>:] <cmd> [args...]
```

- `<player>` 可选，默认 `1`；只有 `--players N`（1–4）时才有 `2:`/`3:`/`4:`。
- 未知命令 / 解析失败 = 步骤失败（`verdict=fail`），不跳过。
- 单步超时 60 s；整份步骤 ≤ 200 步、总超时 10 min。

| 命令 | 形式 | Web（Playwright） | Godot（autoplay / SceneTree） |
| --- | --- | --- | --- |
| `wait` | `wait <ms>` · `wait selector=<css>` · `wait state=<path>` | `waitForTimeout` · `waitForSelector` · `waitForFunction`（读状态钩子，path 为真值即继续） | `await create_timer(ms/1000)` · 等待节点 · 每帧轮询同一 path |
| `press` | `press <Key>` | `keyboard.press` | `InputEventKey` down + up（`Input.parse_input_event` + `flush_buffered_events`） |
| `hold` | `hold <Key> [<ms>]`（默认 500） | `keyboard.down` → 等 ms → `keyboard.up` | down → await → up |
| `click` | `click x=<n> y=<n>` · `click selector=<css>` · `click text=<text>` | `mouse.click` · `locator.click` · `getByText().click` | 按 1280×720 基准坐标注入 `InputEventMouseButton` 或走 `demo_*` 输入 API |
| `type` | `type <text>`（可选 `selector=<css>`） | `keyboard.type` | 逐字符 `InputEventKey` |
| `expect` | `expect visible selector=<css>` · `expect focused selector=<css>` · `expect text selector=<css> equals\|contains "<s>"` · `expect state <path> <op> <value>` | `evaluate` 断言；失败记录 `actual` | `_check(...)` 等价断言 + `PLAYTEST_EXPECT` 行 |
| `snapshot` | `snapshot [<label>]` | 调状态钩子，写 `stateSnapshots[]` | 打印 `PLAYTEST_STATE {...}` |
| `shot` | `shot [<label>]` | `page.screenshot` → `screenshots[]` | 现有 `capture_*.gd` / viewport 截图 → `screenshots[]` |

- **state path**：点路径，如 `folded.windmill`、`hero.x`、`inventory.0.id`（数组用数字下标）。
- **比较符**：`==` `!=` `>` `>=` `<` `<=`；值按 JSON 字面量解析（数字 / 布尔 / 带引号字符串）。
- **跨玩家插值**：`{{<n>:<path>}}`，如 `2: type {{1:room_code}}`（把玩家 1 最近一次快照的值填进来）。
- **确定性优先**：能等 `wait state=` 就不 `wait <ms>`；有固定种子/确定性时钟的游戏先设种子（见 `web-papercraft-town` 的 `__papercraft.step(sec, fps)` 确定性推进）。

### 1.2 状态钩子（读状态，不改状态）

**Web：`window.__GAME_PLAYTEST__`**

```js
// 游戏 ready 后挂载；返回纯 JSON 可序列化对象（primitive / array / object，无 DOM、无函数、无密钥）
window.__GAME_PLAYTEST__ = () => ({
  ready: true,
  scene: "overview",
  folded: { windmill: false, bridge: false },
  hero: { x: 1.2, z: 3.4, moving: 0 },
});
```

- 约定：**只读 getter**（`expect` 不能借 hook 改写状态）；体积 < 4 KB；`ready: true` 表示可操作；**测试钩子不进 release build**（`web-game-playtest` 的既有要求）。
- 现有钩子用**适配层**包一层即可（不改游戏代码、不重写 `verify.cjs`）。例：`web-papercraft-town` 已有 `window.__papercraft.getState()`（`src/main.js`）：

```js
await page.evaluate(() => {
  window.__GAME_PLAYTEST__ = () => {
    const P = window.__papercraft; const s = P.getState();
    return { ready: !!P.ready, moodK: s.moodK, folded: s.folded, bridgeOpen: s.bridgeOpen,
             smokeOn: s.smokeOn, hero: s.hero, hot: s.hot };
  };
});
```

- runner 也可用 `--state-hook <js-expr>` 指向已有 getter（仅测试 harness 注入用）；新项目直接按 `window.__GAME_PLAYTEST__` 实现。

**Godot：`PLAYTEST_STATE` 单行 JSON（stdout）**

`tools/autoplay_extraction.gd` 这类 `extends SceneTree` 的自动演示脚本，在关键点打印（一行一个 JSON）：

```gdscript
func _snapshot(label: String) -> void:
    var st = main.demo_get_state()
    print("PLAYTEST_STATE " + JSON.stringify({
        "label": label, "player": 1,
        "state": {
            "mode": main.demo_get_mode(), "chests": rules.chests_searched,
            "inventory": inv.total_count(), "kills": main.kills, "credits": st.credits,
        }
    }))
```

- 断言行保持 `PASS/FAIL` + 末行 `EXTRACTION_AUTOPLAY_OK`；可在断言处另打 `PLAYTEST_EXPECT {"id":"e1","expr":"chests >= 1","pass":true,"actual":1}`。
- 适配层（wrapper）把 stdout 的 `PLAYTEST_STATE` / `PLAYTEST_EXPECT` / `*_AUTOPLAY_OK` + 日志里的 `SCRIPT ERROR`/`ERROR`/`Parse Error` 行汇总为同一份 `playtest_report.json`。
- **headless 可做状态断言；截图/性能仍需真实 GPU**（按 S5 既有口径）。

### 1.3 报告 schema：`playtest_report.json`

模板：[`PLAYTEST_REPORT.template.json`](../game-team/templates/PLAYTEST_REPORT.template.json)。最小实例：

```json
{
  "schema": 1,
  "protocol": "playtest-v1",
  "project": "web-papercraft-town",
  "version": "v0.1.0",
  "target": {
    "kind": "web",
    "url_or_path": "http://127.0.0.1:8791/",
    "viewport": [1280, 720],
    "headless": false,
    "stateHook": "window.__GAME_PLAYTEST__"
  },
  "startedAt": "2026-12-23T21:00:00+08:00",
  "durationMs": 18420,
  "players": [
    {"id": 1, "isolation": "browser-context", "profile": "playtest-p1"}
  ],
  "steps": [
    {"index": 0, "player": 1, "cmd": "wait", "args": "state=ready", "status": "pass", "durationMs": 3200},
    {"index": 1, "player": 1, "cmd": "expect", "args": "state folded.windmill == true", "status": "pass", "durationMs": 4}
  ],
  "expects": [
    {"id": "e1", "index": 1, "player": 1, "expr": "state folded.windmill == true", "status": "pass", "expected": true, "actual": true}
  ],
  "stateSnapshots": [
    {"label": "start", "atMs": 120, "player": 1, "state": {"ready": true, "folded": {"windmill": false}}},
    {"label": "end", "atMs": 17400, "player": 1, "state": {"ready": true, "folded": {"windmill": true}}}
  ],
  "screenshots": [
    {"label": "windmill_folded", "index": 2, "player": 1, "path": "shots/playtest_02_windmill_folded.png", "atMs": 5230}
  ],
  "consoleErrors": [],
  "pageErrors": [],
  "failedRequests": [],
  "video": null,
  "verdict": "pass",
  "failedStep": null,
  "limitations": "自动试玩只证明能跑/状态对/无报错，不证明好玩或质变，不等于真人试玩"
}
```

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `schema` / `protocol` | int / str | 固定 `1` / `"playtest-v1"` |
| `project` / `version` | str | 项目目录名 / GTL 版本（如 `v0.1.0`） |
| `target` | object | `kind ∈ web\|godot`、`url_or_path`（loopback URL 或项目路径）、`viewport`（`[w,h]`，默认 `[1280,720]`）、`headless`、`stateHook` |
| `startedAt` / `durationMs` | str / int | ISO 时间 / 总耗时（毫秒） |
| `players[]` | array | 每玩家 `{id, isolation, profile}`；**1 ≤ N ≤ 4**；Web 每人一个独立 `browser.newContext()`（独立 storage/cookies），Godot 每人独立进程 + 独立 save path；`isolation ∈ browser-context\|godot-process` |
| `steps[]` | array | `{index, player, cmd, args, status ∈ pass\|fail\|skip, durationMs, error?}`；与步骤文件同序 |
| `expects[]` | array | `{id, index, player, expr, status, expected, actual}`——每条 `expect` 的机读结果 |
| `stateSnapshots[]` | array | `{label, atMs, player, state}`；至少 `start` + `end`（以及每次 `expect state` 的现场值） |
| `screenshots[]` | array | `{label, index, player, path, atMs}`；`path` 相对报告所在目录；至少 1 张 |
| `consoleErrors[]` | array | `{level:"error", text, atMs}`；只收 `error` 级别（warn 另记可选字段，不进 verdict） |
| `pageErrors[]` | array | `{text, stack?, atMs}`；未捕获异常 |
| `failedRequests[]` | array | `{url, method, status, resourceType, atMs}`；HTTP ≥ 400、`requestfailed`、以及非 loopback 的外部请求（标 `external: true`） |
| `video` | object\|null | `--record` 时 `{path, player, format:"webm\|mp4", durationMs}`；默认 `null` |
| `verdict` | str | `pass` = 全步骤 pass 且全 `expect` pass 且 `consoleErrors`/`pageErrors`/`failedRequests` 均为 0 且截图 ≥1；`fail` = 步骤/断言失败；`error` = 启动/超时/崩溃等 setup 错误 |
| `failedStep` | int\|null | 首个失败步骤 index；无则 `null` |
| `limitations` | str | 固定写明「自动试玩只证明能跑/状态对/无报错，不证明好玩或质变，不等于真人试玩」 |

- 退出码（若封装成 runner，与 `web-game-playtest` 一致）：`0 = pass` / `1 = fail` / `2 = setup error`。

---

## 2. 用法约定（不新增依赖）

| 项 | 约定 |
| --- | --- |
| 文件位置 | 步骤 `<project>/docs/team/<ver>/playtest.steps`；报告 `<project>/docs/team/<ver>/playtest_report.json`；截图 `<project>/docs/team/<ver>/shots/playtest_*.png`；视频 `shots/playtest_*.webm\|mp4`（≤8 MB，别入超大文件） |
| Web 执行 | 复用 `web-game-playtest` skill 的 `scripts/playtest.mjs` 或项目自有 Playwright harness（如 `web-papercraft-town/tools/verify.cjs`）；Node 22+ + 本地已装 `playwright`；只接受 `--file <html>` 或 **loopback** `http(s)` URL；**不 `npm i` / 不 `npx playwright install`** |
| Godot 执行 | 复用 `tools/autoplay_extraction.gd` / `smoke_*.gd` 等 SceneTree 脚本；加 `PLAYTEST_STATE` 行；wrapper 汇总成报告；状态断言 headless 可跑，截图/性能真实 GPU |
| 多玩家 | `--players N`（**上限 4**）；Web 每玩家独立 `browser.newContext()`；Godot 每玩家独立进程 + 独立 `user://...player<N>.json`；步骤前缀 `2:` 指定玩家、`{{1:path}}` 插值 |
| 录像（可选） | `--record`：Web 录 WebM（每玩家一个）；Godot 用既有 `capture_*.gd` / ffmpeg 转 MP4；单文件 ≤8 MB、总 ≤15 MB；不作为 verdict 依据 |
| 保留 / 复跑 | 报告带 `startedAt`/`durationMs`/`viewport`/`stateHook`；复跑写在**新目录**，不覆盖旧证据（同一版用 `run-01`、`run-02`） |
| 谁跑 | S4 `game-engineer` 可自测跑；**S5 `game-qa-lead` 独立重跑**（实现者不自签）；S7 只读引用 |

---

## 3. 最小示例（模板示范——本次任务未实际运行）

### 3.1 Web · `web-papercraft-town`（复用现有 `__papercraft.getState()`）

现有工具：[`tools/verify.cjs`](../../web-papercraft-town/tools/verify.cjs)（headful 真实 GPU Playwright 自检，等 `window.__papercraft && window.__papercraft.ready`）、[`tools/capture_demo.cjs`](../../web-papercraft-town/tools/capture_demo.cjs)（GIF/MP4 录屏）。适配时把 `verify.cjs` 里的 D2 段断言映射成 `expect state ...` + `shot`，**不重写 verify**。

`docs/team/v0.1.0/playtest.steps`（示意；`click` 坐标取 `__papercraft.getState().hot.windmill` 的屏幕坐标）：

```text
# web-papercraft-town · v0.1.0 · 逐件开关（I01）示意
wait state=ready
snapshot start
expect state folded.windmill == false
click x=<hot.windmill.x> y=<hot.windmill.y>
wait 1200
expect state folded.windmill == true
shot windmill_folded
snapshot end
```

报告片段（`playtest_report.json`，字段按 §1.3；省略号仅为示意）：

```json
{
  "schema": 1, "protocol": "playtest-v1", "project": "web-papercraft-town", "version": "v0.1.0",
  "target": {"kind": "web", "url_or_path": "http://127.0.0.1:8791/", "viewport": [1280, 720], "headless": false, "stateHook": "window.__GAME_PLAYTEST__"},
  "startedAt": "2026-12-23T21:00:00+08:00", "durationMs": 9100,
  "players": [{"id": 1, "isolation": "browser-context", "profile": "playtest-p1"}],
  "steps": [
    {"index": 0, "player": 1, "cmd": "wait", "args": "state=ready", "status": "pass", "durationMs": 4100},
    {"index": 1, "player": 1, "cmd": "expect", "args": "state folded.windmill == false", "status": "pass", "durationMs": 3},
    {"index": 2, "player": 1, "cmd": "click", "args": "x=.. y=..", "status": "pass", "durationMs": 20},
    {"index": 3, "player": 1, "cmd": "wait", "args": "1200", "status": "pass", "durationMs": 1200},
    {"index": 4, "player": 1, "cmd": "expect", "args": "state folded.windmill == true", "status": "pass", "durationMs": 3},
    {"index": 5, "player": 1, "cmd": "shot", "args": "windmill_folded", "status": "pass", "durationMs": 80}
  ],
  "expects": [
    {"id": "e1", "index": 1, "player": 1, "expr": "state folded.windmill == false", "status": "pass", "expected": false, "actual": false},
    {"id": "e2", "index": 4, "player": 1, "expr": "state folded.windmill == true", "status": "pass", "expected": true, "actual": true}
  ],
  "stateSnapshots": [
    {"label": "start", "atMs": 120, "player": 1, "state": {"ready": true, "folded": {"windmill": false, "bridge": false, "houses": []}}},
    {"label": "end", "atMs": 8900, "player": 1, "state": {"ready": true, "folded": {"windmill": true, "bridge": false, "houses": []}}}
  ],
  "screenshots": [{"label": "windmill_folded", "index": 5, "player": 1, "path": "shots/playtest_05_windmill_folded.png", "atMs": 8850}],
  "consoleErrors": [], "pageErrors": [], "failedRequests": [],
  "video": null, "verdict": "pass", "failedStep": null,
  "limitations": "自动试玩只证明能跑/状态对/无报错，不证明好玩或质变，不等于真人试玩"
}
```

### 3.2 Godot · `godot-extraction-raid`（复用现有 `autoplay_extraction.gd`）

现有工具：[`tools/autoplay_extraction.gd`](../../godot-extraction-raid/tools/autoplay_extraction.gd) 已有 20+ 条 `_check(...)`（如 `main.demo_get_mode() == "raid"`、`inv.total_count() >= 2`、`rules.chests_searched == 1`、`main.kills >= 2`、`st.credits > 0`），末行 `EXTRACTION_AUTOPLAY_OK`。适配时在关键点加 `_snapshot("...")`（§1.2 的 `PLAYTEST_STATE` 行），把 `_check` 旁加 `PLAYTEST_EXPECT` 行，由 wrapper 汇总成同一份 `playtest_report.json`。

`docs/team/v0.1.0/playtest.steps`（语义与 autoplay 对齐的示意）：

```text
# godot-extraction-raid · v0.1.0 示意（Godot 端由 autoplay 脚本执行等价步骤）
wait state=mode == "base"
snapshot base
hold E 900
wait 600
expect state chests >= 1
expect state inventory >= 2
snapshot looted
shot looted
```

对应 `PLAYTEST_STATE` 行（stdout）：

```text
PLAYTEST_STATE {"label":"base","player":1,"state":{"mode":"base","chests":0,"inventory":0,"kills":0,"credits":640}}
PLAYTEST_STATE {"label":"looted","player":1,"state":{"mode":"raid","chests":1,"inventory":2,"kills":0,"credits":640}}
```

---

## 4. 限制与反模式（红队会查）

- **自动试玩 ≠ 好玩 / 质变**：只证明能跑、状态对、无报错、可复现；体验分/用户可感知 delta 是 S7，真人/用户裁定是 `user_verdict`（retro R8 / R10）。
- **别用 hook 改状态**：`expect` 只读；不得用 `evaluate` 直接写游戏状态凑断言通过。
- **别只断言已经为真的值**：先 `snapshot start` 记初值，再触发变化后断言（`web-game-playtest` 的「A test passes without moving」）。
- **别把测试钩子带进 release build**：`window.__GAME_PLAYTEST__` 只在测试 harness 注入或 dev 开关下挂载。
- **别把「步骤全过」写成「玩家想再玩」**：5 类模拟玩家仍标【模拟推断】；无真人时 `user_verdict: null`。
- **多玩家必须真隔离**：`--players` ≤ 4，每人独立 context/profile/save；不得共享 localStorage 冒充独立玩家。
- **错误不允许被静默吞掉**：`consoleErrors` / `pageErrors` / `failedRequests` 原样进报告；外部请求一律标 `external: true`（离线验证要求 0 外部请求）。

---

## 5. 变更记录

- **2026-12-23 v1 初版**（T-20261223-002）：借鉴 OhMyGame `omg play`（step DSL / `__OHMYGAME_PLAYTEST__` / `report.json` / `--players ≤4` / `--record`），适配 Web Playwright + Godot autoplay；配套模板 `PLAYTEST_STEPS.template.md`、`PLAYTEST_REPORT.template.json`、`PROJECT_CANVAS.template.md`；参考 [`docs/ohmygame-eval/README.md`](../ohmygame-eval/README.md) §2.6 / §4.2 / §4.4。
