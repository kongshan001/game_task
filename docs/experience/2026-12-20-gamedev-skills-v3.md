# 2026-12-20 · 把 awesome-gamedev-agent-skills v3.0.1（82 skills + Game Loop）喂给 7 个游戏团队 agent（T-20261220-010）

> 背景：用户分享今日头条视频《给 AI 装上 82 个游戏开发技能！》（`https://m.toutiao.com/video/7721305933011255848/`，2026-12-20），要求“我们的游戏开发团队 Agent 吃一下这一个经验”。我们 2026-11-29（T-20261129-006）已 vendor 旧版 79 skills 并激活 24 个；上游现在 v3.0.1（2026-12-14，commit `4a1a306d`，2026-12-20 查，Apache-2.0，~16.7k star）。

## 核实到的 v3.0 差异

- **+3 skills（79 → 82，无删除）**：`game-loop`（workflows；一句话→可玩→试玩 pass；Quick Play 3 / Arcade 8 / Overdrive 16 / Insane 32 / Ultra；`scripts/game_loop.py` journal）、`game-visuals`（disciplines；日常语言→灯光/材质/粒子选择，4 条 Gotcha）、`web-game-playtest`（web-engines；Playwright 回放 + report/截图，`scripts/playtest.mjs`，Node 22+）。
- **router 重写**：旧版长算法（引擎指纹→分类→§1–§7）改为「先读意图 → 选最小集 + All skills 名单」；`references/routing-table.md` / `engine-detection.md` 更新。
- **基线**：Godot 4.8 / Unity 6.7 LTS / Unreal 5.9 / three.js r187（`docs/VERSION-SUPPORT.md` 2026-12-16）；本仓库仍是 Godot 4.6 / three.js r180。
- **active skills 文本大量更新**：`game-feel`（v3.0 重写）、`performance-optimization`（+`assets/frame_stats.gd`）、`godot-gdscript-headless-testing`（CI `pipefail`+grep+非零断言）、`godot-ui-control`（`override.cfg`）、`platformer`（第一关教学段）、`create-game-assets`（PEP 723/uv、矢量/程序化）、`threejs-gltf-loading`（`--instance false`）等。
- **新增评估**：`evals/GAME-LOOP.md` — 410 请求、precision 96.85% / recall 99.21%；自述为 batched description tests（非 held-out）。

## 我们做了什么

1. **vendor 更新**：`third_party/awesome-gamedev-agent-skills/` rsync 到 `4a1a306d`（82 SKILL.md；保留 `LICENSE`/`NOTICE`；新增 `evals/GAME-LOOP.md`；排除 `docs/assets`、`scripts/`、`tests/`、`templates/`、`triggers.json` 等）；`SOURCE.md` 记录新 pin、差异与安全审阅。
2. **激活子集 24 → 27**：3 个新 skill 全激活（`game-loop`/`game-visuals`/`web-game-playtest`）；23 个旧 active 从新 vendor 重同步并重贴署名 + Project note（Godot 4.6 / three.js r180 版本门禁）；`gamedev-router` 用 v3.0.1 router 正文重建 + 项目激活门禁/快速路由卡/GTL 说明；`references/` 同步。
3. **7 个 agent 喂经验**：每个 `.claude/agents/game-*.md` §4 加「技能路由」块（本角色常用 active skill + 版本门禁）；`docs/agent-knowledge/<role>/` 各加 v3.0 经验（共 +11 条）、SOURCES 行（+17）、CHANGELOG 节；`docs/workflows/game-dev-skill-router.md` §0–§15 更新（含 Game Loop vs GTL 对照）。

## 可复用结论

1. **外部 skill 库升级要“重新激活”而不是只更新 vendor**：active 副本带项目注记（4.6/r180 门禁），必须整目录重拷 + 重新注入注释；被上游删改的版本限制（如 4.7-only API）要在 Project note 里改为“上游 4.8，本仓库 4.6”。
2. **Game Loop 与 GTL 是互补而非替代**：Game Loop = 单 agent 的「构建→试玩→改进 pass」循环（effort 预算 + journal + 快照）；GTL = 7 角色独立评审 + 版本化看板 + 反刷分 + 止损。可借的是 `playtesting.md` 的新手探针/awkward second round/按类型探针表、`direction.md` 原话→实验表、`game-visuals` 原话→效果表与 4 条 Gotcha、`checkpoints.md` 的 pass 计数/`--web-report` 校验；不要借“agent 自评当 QA”或 Ultra 无上限。
3. **离线可验证的部分先跑**：上游 `scripts/` 未 vendor，但 `/tmp` 浅克隆即可跑 `validate-skills.py --strict`（83 files passed）与 `run-trigger-evals.py --check`（410 evals OK）；在线 LLM 选择器 eval 与 `tests/web` 需要判官/`npm ci`，如实写“未跑”。
4. **headless CI 的通用坑**（来自 `godot-gdscript-headless-testing` v3.0）：exit 0 不等于通过——`pipefail` + grep `SCRIPT ERROR:`/`ERROR:`/`Parse Error:` + 断言 `Results: [1-9]… passed, 0 failed`，防 0 断言假通过；与我们 2026-11-29「必须 grep SHADER ERROR」同向。

## 验证

- `find third_party/awesome-gamedev-agent-skills/skills -name SKILL.md | wc -l` → **82**（+ router 1 = 83）。
- 上游离线校验（`/tmp` 克隆）：`validate-skills.py --strict` → 83 files All checks passed；`run-trigger-evals.py --check` → 410 evals OK for 82 skills。
- 7 agent：frontmatter 不变、`name==文件名`、8,752–11,413 B ≤ 12,288 B；`python3 tools/agent_evolve.py --lint` → `7 roles / 0 issues / 0 broken links`（67 active 经验）。
- `.claude/skills`：27 active 上游技能 name==目录，26 个带署名注释，11 个带 Project note；`check_godot_project.py` 在 platformer 探针 → 0 errors/0 warnings。
- 未跑：v2.0 的 3 个盲测探针未在 v3.0.1 重跑；`game_loop.py` / `playtest.mjs` 未在本仓库执行；在线 LLM eval 未跑。
