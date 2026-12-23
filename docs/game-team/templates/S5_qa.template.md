# S5 QA 独立验收模板（`game-qa-lead` · G6_qa · fail-closed）

> 输出：`<project>/docs/team/<version>/S5_qa.md` + `S5_qa.json` + `shots/qa_*.png`；更新 `docs/verification.txt`。QA 不改游戏代码。

## 结论
- **PASS / REJECT**（列出阻塞项）；一句话理由。

## 环境与命令
- Godot 版本、项目路径、命令、loadavg、时间。

## 结果表（用例 / 阈值 / 实测 / 判定）
| 用例 | 阈值 | 实测 | 判定 |
| --- | --- | --- | --- |
| headless | 0 ERROR / 0 WARNING | … | PASS/FAIL |
| smoke | 旧检查全过 + 新逻辑 ≥20，failures=0 | … | … |
| autoplay / 核心循环 | 全过 / 无回归 | … | … |
| perf | avg ≥30 FPS、P95 ≤33.33ms、相对上版退化 ≤10% | … | … |
| 视觉改动核对 | `git diff --stat`（visual_delta=false 时不得触碰视觉文件） | … | … |
| 可玩性 checklist | 首操作 ≤60s；核心循环走通；无卡死；重开/存档正常 | … | … |
| P0 / P1 | P0=0；P1 不增 | … | … |

## bug 列表（含复现步骤）
- 严重度 / 期望 vs 实际 / 日志片段 / 修复建议。

## 10 秒盲测（GTL v2.0 §10.2/§10.6，major 必填；QA 执行并记录）
- 受试者 ≥5 名（其中 ≥2 名真人，可含用户）；看「上一版 10s 录屏 → 本版 10s 录屏」，回答「同一个游戏 / 续作 / 另一个游戏」。
- 记录 `blindtest`：`{"n": 5, "different": 3, "real_people": 2}`（different = 说「不一样 / 续作 / 另一个游戏」的人数；≥3/5 才过 G10）。
- 盲测口号/口径可写进 S5_qa.md；不伪造真人（无真人时 `real_people` 如实填 0 → G10 fail）。

```json
{
  "stage": "S5_qa", "version": "v0.1.0", "task_id": "T-...", "generated_at": "...",
  "status": "pass",
  "gate": {"name": "G6_qa", "pass": true,
           "checks": [{"id": "headless", "pass": true, "value": "0 ERROR / 0 WARNING"},
                      {"id": "smoke", "pass": true, "value": "checks=320 failures=0"},
                      {"id": "perf", "pass": true, "value": "avg 49.8 / P95 29.1ms / dc 236"},
                      {"id": "regression", "pass": true, "value": "none"}],
           "notes": ""},
  "artifacts": ["<project>/docs/team/<version>/S5_qa.md"],
  "qa": {"verdict": "PASS", "p0": 0, "p1": 1, "smoke_checks": 320},
  "blindtest": {"n": 5, "different": 3, "real_people": 2},
  "perf": {"fps_avg": 49.8, "p95_ms": 29.1, "dc_max": 236, "loadavg": "…"},
  "regression": true
}
```

> 判定为 REJECT 时：`status="fail"`、`gate.pass=false`、`qa.verdict="REJECT"`，并列出 P0/阻塞项（finalize 不发布）。
