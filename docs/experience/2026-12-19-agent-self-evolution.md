# 2026-12-19 · 角色自迭代机制（Self-Evolving Agents，T-20261219-007）

> 来源：用户 2026-12-19 飞书澄清——“游戏开发团队里，每个角色本身都应该可以持续迭代、持续吸收外部经验。开发过程中遇到问题→网上查资料→借鉴好方法→沉淀成自己的经验或提升自己的能力——要做成一个持续迭代的过程。”
> 产出：`docs/agent-knowledge/`（7 角色 × 4 文件 + README/TEMPLATE，24 条种子经验）、`.claude/agents/game-*.md` §11（7 个）、`docs/workflows/agent-self-evolution.md`、`docs/workflows/game-team-loop.md` §8.2、`tools/agent_evolve.py`；follow-up of T-20261219-004。

## 5 条可复用结论

1. **角色自迭代 = 三层，不是“再加一个大 prompt”**：① 任务内即时（开工读自己的 `README+EXPERIENCE` → 遇问题检索外部 → 本任务验证 → 写 ≤3 条经验）；② 周期 evolve（独立 infra 任务：读知识库 + 近期失败/反馈 + 版本 verdict → 外部检索 → 更新知识库/规则/checklist）；③ 能力升级（只有证据支持的 ≤2–3 条规则改动写 agent + `CHANGELOG`）。细节全在 `docs/agent-knowledge/`，agent 只加 §11 引用，`game-*.md` 控制在 8.0–10.7 KB（≤12 KB）。
2. **经验只认「来源 + 日期 + 证据」**：统一模板 `## E-YYYYMMDD-NNN · 标题` + 6 字段（场景/问题、做法、效果/证据、来源、适用范围/限制、状态 active/superseded）；`tools/agent_evolve.py --lint` 强制校验（ID 唯一/字段非空/来源须含 task id 或 URL+日期或仓库路径/链接/agent 体积与 §11）。0 条合法、每任务 ≤3 条——防止刷经验。
3. **冲突用 `superseded` 不删除**（append-only）；外部资料只借结构/参数，`SOURCES.md` 记 URL + 许可 + 访问日期；当前 24 条种子全部能追溯到 `docs/experience/`、`game-tech/`、`docs/design/` 或 task id（T-20261121-033、T-20261127-023、T-20261128-002/004/005、T-20261201-012、T-20261204-006、T-20261205-005、T-20261219-003/004/005 等）。
4. **3 个角色的 tools 没有 WebSearch/WebFetch**（engineer / qa-lead / red-team）且任务约束“frontmatter tools 不变” → §11 明确 fallback：`Bash` 只读 `curl` 公开官方文档（记 URL+日期+许可）或写 `SOURCES.md`「待检索」交 evolve / 有 web 工具的角色补查。不要为了自迭代擅自扩大权限。
5. **工具默认 dry-run、不阻塞 GTL**：`agent_evolve.py --status/--lint/--plan <role|due> [--enqueue]`；`--plan` 只打印 + 写 `/tmp/agent_evolve_*.json`，仅显式 `--enqueue` 才走 `task_dispatcher` 并往 `docs/task-plans/infra.md` 追加 `## T-...` 块；`--plan due` 按「≥7 天 或 ≥2 个已发布版本晚于知识库最近更新」到期，`--limit 1` 限流。未改 `game_team_loop.py`/`state.json`/`task_dispatcher.py`，未装 cron；evolve 任务 `category=infra`、无 `team` 字段 → GTL tick 自然隔离。

## 验证（可复核）

- `python3 tools/agent_evolve.py --lint` → 7 roles / 0 issues / 0 broken links；`--status` → 24 active / 0 superseded / 0 due。
- PyYAML 7/7 frontmatter 通过：`name==文件名`、description/tools 合法、无 `model:`/`services:`、0–11 节齐全、7/7 frontmatter 与 HEAD 完全一致（未改）；体积 8,190–10,932 B（≤12 KB）。
- `--plan game-engineer` dry-run → 生成一个 `T-YYYYMMDD-NNN` 的 evolve 任务 JSON（`category=infra`、`agent=game-engineer`、`context_paths=6`、含 `evolve` 字段与 4.2 KB prompt，带 5 条近期失败/5 条完成摘要/GTL 状态）。
- 隔离入队（`AE_ROOT`/`AE_TASKS_DIR`/`AE_ENQUEUE=file`）：pending JSON 正确、plan 块插在 `## 队列` 之前；`AE_TODAY=2026-12-30 --plan due --limit 1` → 选中 `game-market-researcher`（`age 11d >= 7d`）并只入队 1 个；真实今天无到期角色 → exit 0 无任务。
- `python3 -m py_compile tools/agent_evolve.py` 通过。

## 关联

- 机制：[`docs/workflows/agent-self-evolution.md`](../workflows/agent-self-evolution.md)
- 知识库：[`docs/agent-knowledge/README.md`](../agent-knowledge/README.md) · 模板：[`TEMPLATE.md`](../agent-knowledge/TEMPLATE.md)
- GTL 衔接：[`docs/workflows/game-team-loop.md`](../workflows/game-team-loop.md) §8.2
- 上游：[`docs/experience/2026-12-19-game-team-loop-impl.md`](2026-12-19-game-team-loop-impl.md)、[`2026-12-19-agent-library-survey.md`](2026-12-19-agent-library-survey.md)
