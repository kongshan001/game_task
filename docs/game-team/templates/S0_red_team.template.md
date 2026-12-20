# S0 红队止损审计模板（`game-red-team` · G0_red_team）

> 触发：连续 `no_improve_threshold`（默认 2）版 `effective_verdict != positive`。
> 输出：`<project>/docs/team/<last_version>/S0_red_team.md` + `S0_red_team.json`。只读审计，不改代码/资产/评分。

## 结论
- 可复现问题数 / 是否有刷分或证据不实；建议：**pivot / iterate / stop**（附理由）。

## 7 项抽查（逐条：通过 / 质疑 + 证据）
| # | 检查 | 结论 | 证据 |
| --- | --- | --- | --- |
| a | 是否改过 rubric / 权重 / 对比基线 | | |
| b | 体验分证据与实物是否一致 | | |
| c | 是否把 P2/P1 说成 P0 或用旧截图 | | |
| d | 是否把工程重构包装成玩家可感知 delta | | |
| e | 是否重复计同一改进 | | |
| f | 是否重提已否决方案（taste-rejections.md） | | |
| g | 性能/回归是否被隐藏 | | |

## 问题清单（P0/P1/P2 → 证据 → 影响 → 最小修复）
- …

## 未覆盖范围
- …

```json
{
  "stage": "S0_red_team", "version": "v0.1.0", "task_id": "T-...", "generated_at": "...",
  "status": "pass",
  "gate": {"name": "G0_red_team", "pass": true,
           "checks": [{"id": "audit_7", "pass": true, "value": "7/7 checked"},
                      {"id": "reproduced_issues", "pass": true, "value": "3"}],
           "notes": ""},
  "artifacts": ["<project>/docs/team/<last_version>/S0_red_team.md"],
  "recommendation": "pivot|iterate|stop",
  "reasons": []
}
```
