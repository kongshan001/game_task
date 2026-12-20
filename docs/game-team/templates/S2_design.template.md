# S2 策划案模板（`game-designer` · G2_design）

> 输出：`<project>/docs/team/<version>/S2_design.md` + `S2_design.json`；append 更新 `docs/game-team/taste-rejections.md`

## 结论
- 本版唯一主假设（单变量）：id / 一句话 / 玩家放弃什么。
- 五项评分（N/D/C/F/A，1–5）：… = 总分。若来自用户 `iterate` 决策：写明与上一版主假设的差异。

## 体验支柱（2–3 条，可用来拒绝方案）
- 优先 ___，不做 ___。

## 核心循环
- 30 秒 / 5 分钟 / 30 分钟；核心动词；删故事测试。

## 发散（≥20 个一句话方案，≥10 个本版新产，≥3 种方法）
| # | 方案（一句话） | 新动词/约束 | 玩家放弃什么 | 方法 | 评分 N/D/C/F/A |
| --- | --- | --- | --- | --- | --- |

## 本版主假设与验收
- 主假设：…
- 可证伪 H1–H4（带阈值）：…
- `acceptance[]`（可量化、可复现命令）：…
- `kill_criteria[]`：…
- `visual_delta`：true / false（false = 纯逻辑版，美术 S3a/S3b/S6 走跳过 waiver；QA 会核对未改视觉文件）
- `tech_refs` / `asset_ids`：复用了什么；新做的是什么
- `file_ownership`：视觉文件归 artist，玩法/性能/工具归 engineer

```json
{
  "stage": "S2_design", "version": "v0.1.0", "task_id": "T-...", "generated_at": "...",
  "status": "pass",
  "gate": {"name": "G2_design", "pass": true,
           "checks": [{"id": "ideas", "pass": true, "value": "20 (new>=10)"},
                      {"id": "single_hypothesis", "pass": true, "value": "1"},
                      {"id": "acceptance", "pass": true, "value": "quantified"},
                      {"id": "kill", "pass": true, "value": "present"}],
           "notes": ""},
  "artifacts": ["<project>/docs/team/<version>/S2_design.md"],
  "ideas_count": 20,
  "idea": {"id": "B2", "novelty": 5, "depth": 4, "clarity": 3, "feasibility": 3, "audience": 4, "total": 19},
  "main_hypothesis": {"id": "B2", "one_line": "…", "acceptance": [], "kill_criteria": []},
  "acceptance": [], "kill_criteria": [],
  "visual_delta": true, "tech_refs": [], "file_ownership": {}
}
```
