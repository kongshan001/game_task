# `<version>` · `<一句话变更>`

> 由 `tools/game_team_loop.py finalize --version <version>` 自动组装，写到 `docs/game-team/versions/<version>/VERSION.md`；
> 同时写 `metrics.json`（机读）、更新 `versions.json` / `versions.html` / `VERSIONS.md` / `backlog.md` / `state.json`。

- 日期：YYYY-MM-DD · 上一版：`<prev>` · 类型：`minor | major | major_failed | internal | baseline`
- 主假设：`<idea id>` `<one_line>`（N/D/C/F/A = 总分）
- 一句话变更（玩家语言）：`<one_line_change ≤40 字>`（不得写「重构/优化」）
- 用户可感知 delta：是/否 · 判定：`positive | flat | negative | pending_user | unverified | baseline`（effective_verdict；v2 下 user_verdict 是唯一 positive 出口）
- gates_pass / g9_ok / commit
- v2 major 追加：`track=major` · `boldness` · `loop_delta` · `G10_major_gate=PASS|FAIL` · `candidate_verdict`

## 效果对比（同机位 / 同场景）
| 之前（before_*.png） | 之后（after_*.png） |
| --- | --- |
| ![](shots/before_raid_1280x720.png) | ![](shots/after_raid_1280x720.png) |

- GIF：`shots/demo.gif`（≤8MB） · MP4：`shots/demo.mp4`

## 指标 before → after
| 指标 | 本版 | Δ | 来源 |
| --- | ---: | ---: | --- |
| 体验分（0–10） | | | S7_player_review.json |
| 六维 fun/clarity/novelty/depth/polish/replay | | | S7 |
| idea N/D/C/F/A | | | S2_design.json |
| FPS avg / P95 / dc max | | | S5_qa / perf |
| QA verdict / P0 / P1 / smoke | | | S5_qa.json |
| 美术复评（分 / verdict） | | | S6_art_review.json |
| 用户裁定 | | | user_verdict |

## 主要改动（按角色）
- 策划 / 美术 / 程序 / QA / 美术复评 / 玩家复盘

## 下一版假设
- v0.x+1.0：…

## 证据与链接
- QA / 美术复评 / 调研 / commit

`metrics.json` 最小字段（finalize 写出）：
`version, kind, date, one_line, perceivable_delta, verdict, effective_verdict, experience{total,dims,delta_vs_prev}, idea, perf, qa, art_review, media{before,after,gif,mp4}, next_hypothesis, user_verdict, commit, gates_pass, g9_ok, prev_version, links`
