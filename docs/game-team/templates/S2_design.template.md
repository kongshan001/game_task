# S2 策划案模板（`game-designer` · G2_design）

> 输出：`<project>/docs/team/<version>/S2_design.md` + `S2_design.json`；append 更新 `docs/game-team/taste-rejections.md`
> **GTL v2.0（§10.3/§10.6）必填**：`bold_bet`（不看 feasibility 的大胆提案）+ `boldness`（1–5，「如果做成，玩家会不会说『完全不一样』」；
> 权重 ≥25%、feasibility 权重压到 ≤10%）+ `loop_delta`（「上一版核心动词 → 本版核心动词」或「核心循环新增的一环」，非空）；
> major track 另须 `direction_delta`（或说明沿用上部视觉语言的理由）。fast-track L1 要求 boldness ≥4。缺 → G10 直接 fail。

## 结论
- 本版主假设：id / 一句话 / 玩家放弃什么。
- 本版 track（minor 打磨 | major 质变）+ 为什么是它：minor 只允许既有核心循环/动词/美术方向内；major 必须改 ≥1 项
  （核心动词 / 核心循环的一环 / 美术方向 / 世界）。
- `loop_delta`：上一版核心动词 → 本版核心动词（或核心循环新增的一环）。
- 五项评分（N/D/C/F/A，1–5）+ **boldness（1–5）** = 总分。若来自用户 `iterate` 决策：写明与上一版主假设的差异。

## bold_bet（不看 feasibility 的大胆提案，major 必填）
- 一句话：如果做成，玩家会不会说「完全不一样」？
- `boldness`（1–5）：…；`loop_delta`：…；为什么不是伪质变：…
- `direction_delta`（major）：视觉/世界方向变化，或明确写「沿用上部视觉语言，理由是…」。

## 体验支柱（2–3 条，可用来拒绝方案）
- 优先 ___，不做 ___。

## 核心循环
- 30 秒 / 5 分钟 / 30 分钟；核心动词；删故事测试。

## 发散（≥20 个一句话方案，≥10 个本版新产，≥3 种方法）
| # | 方案（一句话） | 新动词/约束 | 玩家放弃什么 | 方法 | 评分 N/D/C/F/A | boldness |
| --- | --- | --- | --- | --- | --- | --- |

## 本版主假设与验收
- 主假设：…
- 可证伪 H1–H4（带阈值）：…
- `acceptance[]`（可量化、可复现命令）：…
- `kill_criteria[]`：…
- `visual_delta`：true / false（false = 纯逻辑版，美术 S3a/S3b/S6 走跳过 waiver；QA 会核对未改视觉文件）
- `tech_refs` / `asset_ids`：复用了什么；新做的是什么
- `file_ownership`：视觉文件归 artist，玩法/性能/工具归 engineer
- major：`boldness` ≥4；`bold_bet` + `loop_delta` + `direction_delta`（S2.5 红队会独立攻击，gate 不过打回 S2）

```json
{
  "stage": "S2_design", "version": "v0.1.0", "task_id": "T-...", "generated_at": "...",
  "status": "pass",
  "gate": {"name": "G2_design", "pass": true,
           "checks": [{"id": "ideas", "pass": true, "value": "20 (new>=10)"},
                      {"id": "single_hypothesis", "pass": true, "value": "1"},
                      {"id": "boldness", "pass": true, "value": "5 (>=4 for major)"},
                      {"id": "loop_delta", "pass": true, "value": "非空"},
                      {"id": "acceptance", "pass": true, "value": "quantified"},
                      {"id": "kill", "pass": true, "value": "present"}],
           "notes": ""},
  "artifacts": ["<project>/docs/team/<version>/S2_design.md"],
  "ideas_count": 20,
  "idea": {"id": "W1", "novelty": 5, "depth": 4, "clarity": 4, "feasibility": 3, "audience": 4,
           "boldness": 5, "total": 20},
  "bold_bet": {"id": "W1", "one_line": "…", "boldness": 5,
               "loop_delta": "核心动词：折叠开关 → 折出通路"},
  "boldness": 5,
  "loop_delta": "核心动词：折叠开关 → 折出通路",
  "direction_delta": "…（major：视觉/世界方向变化，或沿用理由）",
  "main_hypothesis": {"id": "W1", "one_line": "…", "acceptance": [], "kill_criteria": []},
  "acceptance": [], "kill_criteria": [],
  "visual_delta": true, "tech_refs": [], "file_ownership": {}
}
```
