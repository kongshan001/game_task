# GTL 复盘 · 目录

| 文件 | 说明 |
| --- | --- |
| [`2026-12-20-user-critique.md`](2026-12-20-user-critique.md) | **主报告**（T-20261220-012 红队独立审计）：结论 → 逐 Agent 审计 → 交叉核对 → 反刷分 7 项 → 根因 → GTL v2.0 条款草案 → 6 个质变方向 brief → 证据 → 未覆盖 |
| [`2026-12-20-user-critique.json`](2026-12-20-user-critique.json) | 机读摘要（数字 / 审计 / 根因 / 提案 / brief） |
| [`2026-12-20-user-critique.html`](2026-12-20-user-critique.html) | 单文件交互版（6 个 tab，0 外链，file:// 可开） |
| [`shots/`](shots/) | 截图 + `retro_html_verify.json`（Playwright：0 console error / 0 page error / 0 外链 / 1440·390 无横向溢出） |

## 效果展示

![结论 Hero · 判词与一页数字](shots/01-hero-1440.png)

![逐 Agent 审计表](shots/02-audit-1440.png)

![GTL v2.0 质变迭代模型条款草案](shots/03-model-1440.png)

更多：`shots/04-brief-1440.png`（质变方向 brief）。
自检：`NODE_PATH=/Users/ks_128/node_modules node ...` → `shots/retro_html_verify.json` → `pass: true`。
