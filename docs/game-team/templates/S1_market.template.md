# S1 市场 / 品类调研模板（`game-market-researcher` · G1_market）

> 输出：`<project>/docs/team/<version>/S1_market.md` + `S1_market.json`

## 结论（3–5 条）
- 品类当前玩家在玩什么 / 为什么烦 / 我们的机会窗口。

## 品类版图（top 游戏）
| # | 游戏 | 玩法标签 | 平台 | 来源+日期 | 可抽象借鉴的结构（不复制素材/UI/商标） |
| --- | --- | --- | --- | --- | --- |

## 口碑 / 差评痛点（≥5 条，原话 + 来源 + 日期）
| # | 痛点 | 玩家原话摘录 | 来源 | 日期 | 对应玩家感知变化 |
| --- | --- | --- | --- | --- | --- |

## 机会清单（≥5 条）
| # | 映射痛点 | 机会方向（只给方向，不给最终机制） | 玩家感知变化 | 映射现有 seed / 新增 | 只借抽象结构说明 |
| --- | --- | --- | --- | --- | --- |

## 目标用户画像（2–3）
- 人设 / 场景 / 动机 / 核心诉求 / 阻碍。

## 下版 backlog 建议
- …

## 来源与边界
- 链接 + 访问日期；未复制竞品素材/角色/UI/商标。

```json
{
  "stage": "S1_market", "version": "v0.1.0", "task_id": "T-...", "generated_at": "...",
  "status": "pass",
  "gate": {"name": "G1_market", "pass": true,
           "checks": [{"id": "sources", "pass": true, "value": "pain=5/5 带来源+日期"},
                      {"id": "ip", "pass": true, "value": "only abstract structures"}],
           "notes": ""},
  "artifacts": ["<project>/docs/team/<version>/S1_market.md"],
  "top_games": [], "pain_points": [], "opportunities": [], "profile": [], "backlog_suggestions": []
}
```
