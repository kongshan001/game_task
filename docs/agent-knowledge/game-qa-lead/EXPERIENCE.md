# game-qa-lead · 经验条目（EXPERIENCE）

> 模板见 [`../TEMPLATE.md`](../TEMPLATE.md)；状态 `active` / `superseded`；每任务新增 ≤3 条，必须有来源 + 证据。
> 当前：3 条（active 3 / superseded 0）· 最近更新 2026-12-19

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
