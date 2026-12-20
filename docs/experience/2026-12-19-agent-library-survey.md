# 2026-12-19 · 外部 Agent 库调研：借 structure、不借噪音、保留门禁（T-20261219-005）

> 来源：用户反馈「别从零自己造 Agent（低效率），看外部成熟开源 Agent 拿来用 + 把复刻经验整合进现有 Agent」。
> 产出：`docs/agent-library-survey/README.md`、`CREDITS.md`、交互版 `index.html` + `shots/`（7 图 + `demo.gif` + `verification.json`）；**只出方案，未改 `.claude/agents/`**（落地见 T-20261219-006）。

## 6 条可复用结论

1. **“Agent C Agent” = `msitarzewski/agency-agents`（MIT，© 2025 AgentLand Contributors）**：176,871★ / 28,924 forks / 303 open issues / 18 部门 / **283 个 agent `.md`**（commit `dca2ec4dfad6`，2026-12-03）；`game-development/` 21 个（Godot 3、Unity 4、Unreal 4、Roblox 3、Blender 1、跨引擎 6）。文件结构 = frontmatter（name/description/color/emoji/vibe）+ Identity & Memory / Core Mission / Critical Rules / Technical Deliverables / Workflow Process / Communication Style / Success Metrics / Advanced Capabilities。**只借骨架 + 12 个文件的方法，不整库安装、不复制原文**。
2. **中文版 `jnMetaCode/agency-agents-zh` 当前是 328 个（不是 266）**：261 翻译 + 67 中国原创、22 部门，MIT（© 2025 Michael Sitarzewski + © 2026 jnMetaCode），commit `4a84e211b225`；上游基线 2026-10-20 `4e3ac3c`，`UPSTREAM-AUDIT.md` 自认部分译文落后。frontmatter `name` 是中文（`游戏设计师`）、多数无 `tools` → **只能当措辞参考**，直接放 `.claude/agents/` 会破坏 `claude -p --agent game-designer`。
3. **选型（采用并改编 5 + 市场调研 4 + 参考 3）**：`godot-gameplay-scripter.md`（15,724 B → game-engineer）、`technical-artist.md`（11,390 B → game-artist/AD）、`testing-evidence-collector.md`（8,910 B）+ `testing-reality-checker.md`（10,854 B → game-qa-lead/game-red-team）、`design-ui-finish-gate-reviewer.md`（8,988 B → game-art-director）；`product-trend-researcher.md`（10,493 B）+ `product-feedback-synthesizer.md` + `design-ux-researcher.md` + `research-synthesist.md`（10,739 B → 新角色 `game-market-researcher`）；参考 `godot-shader-developer.md`、`game-designer.md`、`security-ai-generated-code-auditor.md`。**不用** LLM 编排者（与我们 `task_dispatcher.py` + `game_team_loop.py` 冲突）、Unity/Unreal/Roblox、SaaS PM（22.7 KB）、`hesreallyhim/awesome-claude-code`（**CC BY-NC-ND 4.0**，只贴 URL）。
4. **我们 6 个 agent 的真实缺口**：`game-engineer`（2,082 B）/ `game-qa-lead`（2,102 B）/ `game-red-team`（2,150 B）还硬编码在旧项目《废墟花园》/`godot-garden/`；全部 6 个缺统一「身份/使命/规则/工作流/交付物/成功指标/沟通风格」骨架、缺 GTL `S1–S8` 产物与 gate json、缺 `tech_refs`/`asset_ids`、缺证据三档与性能口径自检；`game-market-researcher` 开工时不存在——调研收尾时 T-004 已并行落地 `.claude/agents/game-market-researcher.md`（9,589 B，17:34，沿旧 6 个 §0–§5 风格，S1/S7/gate 契约已对齐 GTL），T-006 在其上按 10 节模板升级。
5. **推荐 10 节中文模板（4–8 KB/个，硬上限 10 KB）**：`frontmatter(name/description/tools)` → 0 一句话身份 → 1 身份与记忆 → 2 核心使命 → 3 边界（做/不做/文件所有权/谁签字）→ 4 上下文与输入 → 5 核心规则（E0/E1/E2、真实 GPU、不编造、许可/IP、fail-closed）→ 6 工作流 → 7 交付物标准（路径/模板/gate json/README 媒体）→ 8 成功指标 → 9 沟通风格（中文、结论先行、【事实/推断/提案】）→ 10 自检与交接（含 `关键 skills / 工具` 末行）。长清单留共享文档，agent 只引用路径；不复制引擎教程（已有 24 个激活 skill + `game-tech` 24 条）。
6. **硬约束与风险**：**agent 名冻结**（6 个 + `game-market-researcher`），`frontmatter.name` 必须 = 文件名 slug；不要 `model:`（dispatcher 单独传 `--model deepseek-flash`）、不要 `services:`/赞助链接；风险最大不是许可而是**风格/引擎/证据口径漂移**（外部是「10 年老兵 / production-ready / A+ / 80% accuracy / Unity/HLSL/Playwright/Laravel」）与**体量膨胀** → 删噪音、保留门禁、10 KB 上限、T-006 加 YAML/名称/链接/体积校验；MIT 署名写 `CREDITS.md` + 文件尾 HTML 注释。

## 验证（可复核）

- GitHub API 2026-12-19 元数据 + `git/trees` 统计 + `divisions.json` 交叉核对（283）；zh 328 与 `AGENT-LIST.md`/目录一致（261+67）；采样 24+11+13+8 文件只落 `/tmp`。
- 交互页 Playwright 自检：`docs/agent-library-survey/shots/verification.json`（file://、0 console error/warning、0 page error、0 外部请求、1440/390 无横向溢出、筛选/清单/主题断言通过；7 截图 + `demo.gif`）。
- 未改 `.claude/agents/`；未整库 vendor；未付费；短引用逐条在 `CREDITS.md` §3。

## 关联

- 主文档：`docs/agent-library-survey/README.md` · 署名：`docs/agent-library-survey/CREDITS.md` · 交互版：`docs/agent-library-survey/index.html`
- 落地：`docs/task-plans/infra.md` **T-20261219-006**（升级 `.claude/agents/*.md`）；依赖 T-004（新 agent `game-market-researcher`）
- 上游依据：`docs/workflows/game-replication-playbook.md`、`docs/workflows/game-team-loop.md`、`docs/workflows/game-dev-skill-router.md`、`game-tech/INDEX.md`
