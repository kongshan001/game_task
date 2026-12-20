# S4 程序实现模板（`game-engineer` · G5_engineer）

> 输出：代码/工具改动 + `<project>/docs/team/<version>/S4_engineer.md` + `S4_engineer.json`；更新 `docs/TECH.md`、`docs/迭代记录.md`、`docs/perf.json`

## 结论
- 本版主假设如何落地（对应 S2 acceptance 逐条）；未做/偏差。

## 改动清单
- 文件 / 系统 / 参数；`git diff --stat` 摘要；复用了哪些 tech_refs/asset_ids、新做了什么。

## 自测证据（命令 + 末行输出）
| 检查 | 命令 | 结果 |
| --- | --- | --- |
| headless | `godot --path <proj> --headless --quit-after 600` | 0 ERROR / 0 WARNING |
| smoke | `…smoke_*.gd` | `*_SMOKE_OK checks=N failures=0`（旧检查全过 + 新逻辑 ≥20） |
| perf | `…perf_*.gd` | avg ≥30 / P95 ≤33.33ms / 相对上版退化 ≤10%（loadavg） |
| 固定种子可复现 | … | … |

```json
{
  "stage": "S4_engineer", "version": "v0.1.0", "task_id": "T-...", "generated_at": "...",
  "status": "pass",
  "gate": {"name": "G5_engineer", "pass": true,
           "checks": [{"id": "headless", "pass": true, "value": "0 ERROR / 0 WARNING"},
                      {"id": "smoke", "pass": true, "value": "checks=316 failures=0"},
                      {"id": "perf", "pass": true, "value": "avg 49.8 / P95 29.1ms"}],
           "notes": ""},
  "artifacts": ["<project>/docs/team/<version>/S4_engineer.md"]
}
```
