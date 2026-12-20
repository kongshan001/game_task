# game-art-director · 经验条目（EXPERIENCE）

> 模板见 [`../TEMPLATE.md`](../TEMPLATE.md)；状态 `active` / `superseded`；每任务新增 ≤3 条，必须有来源 + 证据。
> 当前：3 条（active 3 / superseded 0）· 最近更新 2026-12-19

## E-20261205-001 · 夜景截图可能只是黄昏：等够光照过渡（≥90 帧 @60）

- 场景/问题：审核“夜景/河灯会”交付时，截图标为夜但实际是黄昏，导致漏判时段没交付。
- 做法：光照过渡需 ≥1.2 s；夜景截图至少等 90 帧 @60；shot list 必须包含真实夜/河灯会；核对截图时间/帧数并确保晚于代码。
- 效果/证据：`godot-valley-life` 中 `debug_end_dusk()` 后只等 12 帧（0.2 s）→ 公开 07/09 标“夜”实为黄昏；真实夜地面 L*0.8、夜河 L*89.7、天空 L*40.4、河面 0 盏灯；外放复评 4.2/10 REJECT。
- 来源：T-20261205-005 / `docs/experience/2026-12-05-valley-life-presentation-review.md`；`godot-valley-life/docs/art-review/养成版视觉终审与整改brief.md`
- 适用范围/限制：所有光照/昼夜/天气过渡截图；不同帧率按 ≥1.2 s 折算。
- 状态：active

## E-20261205-002 · UI「黑框+小字」先用覆盖率量化，再谈对比度

- 场景/问题：评审“UI 挤/黑框难看”只谈对比度会跑偏——对比度其实已过 AA。
- 做法：先量常驻面板覆盖率（`ui_coverage`），再量字号/按钮尺寸/alpha；对比度单独报；结论落到可改参数（面板数、透明度、正文 px、按钮 px）。
- 效果/证据：玩法 41.8% / 烹饪 53.9% / 夜 59.0% 覆盖率；奶油字/黑面板对比 14.6:1 已过 AA；问题实为六个常驻面板、0.90 alpha、12–15 px 正文、28 px 按钮 → UI 重做（顶 2 纸片 + 底木条 + 世界气泡，正文 16 px，玩法 ≤18%）。
- 来源：T-20261205-005 / `docs/experience/2026-12-05-valley-life-presentation-review.md`；`godot-valley-life/docs/art-review/metrics.json`
- 适用范围/限制：2D/3D 游戏 HUD 评审；覆盖率阈值按目标尺寸/项目定，不跨项目照搬。
- 状态：active

## E-20261128-001 · fail-closed：资产预览≠运行证据，P0 未修不签样

- 场景/问题：静态美术预览/截图过关，但运行时 VFX 池冻结、遮挡/可读性崩坏。
- 做法：资产审查与运行审查分开，只认真实运行时截图/抽帧；25% 测试用真实背景；量化优先（L*/IoU/WCAG/bbox/alpha）；任一 P0 红 → REJECT，通过项不抵消失败项；外放门槛 ≥7.0 且无 P0。
- 效果/证据：T-20261128-005《拾烬行》独立复评发现 `after_title_enter_vfx_active=0`、抽帧同一星爆 2.5s→11.5s 不消失 → 6.8/10 REJECT（静态美术预览过关）；另 T-20261127-022 6.4/10 REJECT、T-20261126-012 6.2/10 REJECT。
- 来源：T-20261128-005 / `docs/experience/2026-11-28-cultivation-art-review.md`；`docs/workflows/game-replication-playbook.md` §2.6/§3.3
- 适用范围/限制：S6 独立复评/美术 brief 验收；内部 demo 可带 CONCERNS（仍不得有 P0）。
- 状态：active
