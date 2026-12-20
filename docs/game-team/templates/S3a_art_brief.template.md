# S3a 美术 brief 模板（`game-art-director` · G3_art_brief）

> 输出：`<project>/docs/team/<version>/S3a_art_brief.md` + `S3a_art_brief.json`

## 结论
- 本版视觉目标（一句话）；与上版风格延续；目标显示尺寸（如 1280×720）。

## P0（必须修，每项 = 指标 + 阈值 + 复现命令）
| # | 问题（证据：截图/坐标/像素） | 指标 | 阈值 | 复现命令/机位 | 验收 |
| --- | --- | --- | --- | --- | --- |

## P1 / P2（可选改进）
- …

## 评分维度与权重（S6 复评沿用）
- 可读性 / 层次 / 一致性 / 反馈 / 完成度 + 权重；外放线 ≥7.0 且无 P0。

## 禁止事项
- 不改玩法逻辑；不复制竞品素材/UI/商标；禁止「更精致/更好看」类无验收描述。

```json
{
  "stage": "S3a_art_brief", "version": "v0.1.0", "task_id": "T-...", "generated_at": "...",
  "status": "pass",
  "gate": {"name": "G3_art_brief", "pass": true,
           "checks": [{"id": "p0_measurable", "pass": true, "value": "2/2 P0 have metric+threshold+cmd"}],
           "notes": ""},
  "artifacts": ["<project>/docs/team/<version>/S3a_art_brief.md"],
  "p0": []
}
```
