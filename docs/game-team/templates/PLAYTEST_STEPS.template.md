# 试玩步骤模板（`playtest.steps` · playtest-v1）

> 协议：[`docs/workflows/playtest-protocol.md`](../../workflows/playtest-protocol.md) · 报告模板：[`PLAYTEST_REPORT.template.json`](PLAYTEST_REPORT.template.json)
> 用法：复制下面代码块到 `<project>/docs/team/<version>/playtest.steps`，替换 `<...>` 占位符与坐标；
> Web 由 Playwright harness / `web-game-playtest` runner 执行，Godot 由 autoplay 脚本执行等价步骤并由 wrapper 汇总。
> **自动试玩只证明能跑/状态对/无报错，不证明好玩/质变。**

```text
# <project> · <version> · playtest.steps（playtest-v1）
# 语法：[<player>:] <cmd> [args...]  · 空行与 # 注释忽略 · 默认 player 1 · --players 1..4

# 0) 等待可操作 + 记初值（先记 start，再断言变化）
wait state=ready
snapshot start

# 1) 断言初值（不要只断言已经为真的值）
expect state <path.a> == <value>
expect visible selector=<#hud>

# 2) 真实输入（按键盘 / 按住 / 点击 / 输入）
press <Enter>
hold <ArrowRight> <800>
click selector=<#start>
click x=<640> y=<360>
click text=<Join>
type <hello>

# 3) 等状态变化后断言（优先 wait state，其次 wait <ms>）
wait state=<path.b> == <true>
expect state <path.b> == <true>
expect text selector=<#score> contains "<1>"
snapshot <after_input>
shot <after_input>

# 4) 多玩家（可选，--players N ≤ 4；每玩家独立 context/profile）
# 2: click text=<Join>
# 2: type {{1:room_code}}
# 1: expect state players == <2>

# 5) 记末值
snapshot end
```

## 命令速查（playtest-v1）

| 命令 | 形式 | 说明 |
| --- | --- | --- |
| `wait` | `wait <ms>` · `wait selector=<css>` · `wait state=<path>` | 等时间 / 等元素 / 等状态为真 |
| `press` | `press <Key>` | 按下并松开 |
| `hold` | `hold <Key> [<ms>]` | 按住 ms（默认 500） |
| `click` | `click x=<n> y=<n>` · `click selector=<css>` · `click text=<text>` | 真实点击（1280×720 基准坐标） |
| `type` | `type <text>`（可选 `selector=<css>`） | 逐字符输入 |
| `expect` | `expect visible selector=<css>` · `expect focused selector=<css>` · `expect text selector=<css> equals\|contains "<s>"` · `expect state <path> <op> <value>` | 断言；失败 = `verdict: fail` 并记 `failedStep` |
| `snapshot` | `snapshot [<label>]` | 写 `stateSnapshots[]`（至少 start + end） |
| `shot` | `shot [<label>]` | 截图写 `screenshots[]`（至少 1 张） |

- 比较符：`==` `!=` `>` `>=` `<` `<=`；值按 JSON 字面量解析。
- 跨玩家插值：`{{<player>:<path>}}`。
- 限制：单步超时 60 s；≤ 200 步；总超时 10 min；未知命令 = 失败。
