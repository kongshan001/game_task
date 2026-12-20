# S3b 美术实现模板（`game-artist` · G4_art_impl）

> 输出：视觉代码/资产改动 + `<project>/docs/team/<version>/shots/{before_*.png,after_*.png,demo.gif}` + `S3b_art.md` + `S3b_art.json`

## 结论
- 按 S3a brief 完成了哪些 P0/P1（逐条）。

## P0 逐条 before / after
| # | brief P0 | 改动文件/参数 | before 证据 | after 证据 | 自测 |
| --- | --- | --- | --- | --- | --- |

## 媒体清单（版本内唯一文件名，不覆盖旧版本；GIF ≤8MB）
- before / after 截图（同机位、同场景）；demo.gif；说明。

## 未做 / 残留
- …

```json
{
  "stage": "S3b_art", "version": "v0.1.0", "task_id": "T-...", "generated_at": "...",
  "status": "pass",
  "gate": {"name": "G4_art_impl", "pass": true,
           "checks": [{"id": "p0_selftest", "pass": true, "value": "all P0 before/after verified"},
                      {"id": "no_gameplay_change", "pass": true, "value": "git diff only visual files"}],
           "notes": ""},
  "artifacts": ["<project>/docs/team/<version>/S3b_art.md"]
}
```
