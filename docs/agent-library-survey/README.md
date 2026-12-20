# 外部开源 Agent 库调研 · 游戏团队 Agent 选型与整合方案

> **任务**：T-20261219-005（docs-research）· 2026-12-19
> **一句话**：**不自造轮子，也不整库照搬**——用 `msitarzewski/agency-agents`（MIT，283 个 agent）的「身份/使命/规则/工作流/交付物/成功指标/沟通风格」结构做外壳，挑 12 个与游戏团队最相关的外部 agent 做参考/改编，内核保留我们 22 条复刻沉淀（证据三档 E0/E1/E2、真实 GPU 截图、角色不越界、fail-closed、tech_refs/asset_ids、许可/IP、媒体与独立评审），把现有 6 个 `game-*` agent（及 T-004 并行落地的 `game-market-researcher`）统一升级为 10 节模板；按 `docs/workflows/game-team-loop.md` 的设计建设 `game-market-researcher`。
> **范围**：只调研 + 方案，**不改 `.claude/agents/`**（实现交 follow-up **T-20261219-006**）· 不整库 vendor · 不付费。
> **访问/抓取日期**：**2026-12-19（CST）**，全部数据来自 GitHub API（`gh api repos/...`）与内容 API 读取的原文；采样文件只落 `/tmp`，未入库。
> **标注约定**：【事实】= GitHub API / 原文 / 本仓库文件可复核；【推断】= 经验外推；【提案】= 本文建议，待 T-006 实测。
> **交互版**：[index.html](index.html)（单文件、0 外链、可筛选角色映射 / 勾选整改清单 / 主题切换）· 自检：[shots/verification.json](shots/verification.json) · 署名：[CREDITS.md](CREDITS.md)

---

## 效果展示

![交互页首屏：结论先行 + 关键数字（1440px）](shots/01-hero-1440.png)

![外部库速览：5 个库 + 1 个已 vendor 技能包（1440px）](shots/02-libraries-1440.png)

![角色映射表：筛选「采用并改编」（1440px）](shots/03-rolemap-1440.png)

![7 个 agent 的整合要点与整改自检（1440px）](shots/04-integrate-1440.png)

![风险与对策（1440px）](shots/05-risks-1440.png)

![交互演示 GIF](shots/demo.gif)

> 移动端 390px 自检无横向溢出：[shots/06-mobile-390.png](shots/06-mobile-390.png)；浅色主题：[shots/07-light-1440.png](shots/07-light-1440.png)；自检结果：[shots/verification.json](shots/verification.json)。

---

## 0. 结论先行（TL;DR）

1. **用户说的 “Agent C Agent” 锁定为 `msitarzewski/agency-agents`**（描述：*A complete AI agency at your fingertips*）【推断，但描述/星数/规模与用户描述一致】。核实：**176,871★ / 28,924 forks / 303 open issues / MIT（© 2025 AgentLand Contributors）/ 提交 `dca2ec4dfad6`（2026-12-03）**；仓库 `divisions.json` 18 个部门、**283 个 agent `.md`**（tree 330 个 `.md` 含 README/strategy/examples）；按部门分目录（`game-development/` 21、`engineering/` 66、`design/` 10、`testing/` 9、`product/` 6、`project-management/` 7、`security/` 12、`research/` 1……）。【事实，2026-12-19 API】
2. **中文版 `jnMetaCode/agency-agents-zh` 是社区翻译 + 原创版：不是 266 个，当前是 328 个**（README/AGENT-LIST：**261 翻译 + 67 中国原创**、22 个部门；MIT：© 2025 Michael Sitarzewski / © 2026 jnMetaCode；22,826★；提交 `4a84e211b225`，2026-12-17；上游基线 2026-10-20 `4e3ac3c`）。它的 frontmatter `name` 是中文（如 `name: 游戏设计师`）、多数无 `tools`、部分译文落后/精简（如 trend-researcher 5.3 KB vs 英文 10.5 KB）——**适合当中文措辞参考，不能直接当 Claude Code agent 用**（`--agent` 名称必须是 ASCII slug）。【事实】
3. **推荐选型 = 1 个主基座 + 12 个外部参考文件 + 0 个整库安装**：
   - **主基座**：`agency-agents` 的 8 段结构（Identity & Memory / Core Mission / Critical Rules / Technical Deliverables / Workflow Process / Communication Style / Success Metrics / Advanced Capabilities）——用它的**骨架**，不用它的**英文人设与 Web/SaaS 示例**。
   - **采用并改编（5 个，方法/结构主力）**：`game-development/godot/godot-gameplay-scripter.md`（15,724 B → `game-engineer`）、`game-development/technical-artist.md`（11,390 B → `game-artist`/`game-art-director`）、`testing/testing-evidence-collector.md`（8,910 B → `game-qa-lead`）、`testing/testing-reality-checker.md`（10,854 B → `game-qa-lead`/`game-red-team`）、`design/design-ui-finish-gate-reviewer.md`（8,988 B → `game-art-director`）。
   - **市场调研/用户研究（4 个，新角色 `game-market-researcher` 的参考）**：`product/product-trend-researcher.md`（10,493 B）、`product/product-feedback-synthesizer.md`（7,271 B）、`design/design-ux-researcher.md`（13,030 B）、`research/research-synthesist.md`（10,739 B）。
   - **参考结构/方法（3 个）**：`game-development/godot/godot-shader-developer.md`（13,493 B → `game-engineer`/`game-artist` 的 shader 规则）、`game-development/game-designer.md`（8,433 B → `game-designer` 模板 + 交付物骨架）、`security/security-ai-generated-code-auditor.md`（17,126 B → `game-red-team` 的「假设 AI 为演示走了捷径」立场）。
   - **明确不用**：`specialized/agents-orchestrator.md`（与我们的确定性 `task_dispatcher.py` + `game_team_loop.py` + 主 Agent 路由冲突）；Unity/Unreal/Roblox/Blender 角色；`product/product-manager.md`（22.7 KB，SaaS PRD 导向）；`marketing/*`、`sales/*`、`finance/*` 等与本团队无关的部门；`hesreallyhim/awesome-claude-code`（**CC BY-NC-ND 4.0**，只当索引链接，不复制）。
4. **我们 6 个 agent 的真实缺口**：`game-designer`（9,471 B）与 `game-art-director`（7,865 B）方法最厚；但 **`game-engineer`（2,082 B）、`game-qa-lead`（2,102 B）、`game-red-team`（2,150 B）三个文件还硬编码在旧项目《废墟花园》/`godot-garden/` 上**，既过时又违反「不绑定单一项目」；`game-artist`（3,079 B）缺交付物模板/技能复用；全部 6 个都缺外部那种「身份/使命/规则/工作流/交付物/成功指标/沟通风格」的统一骨架、缺 GTL 的 S-stage 产物与 gate json 契约、缺 `tech_refs`/`asset_ids` 复用声明、缺证据三档/性能口径/媒体交付的自检；**`game-market-researcher` 在调研开工时还不存在**（GTL T-003 已设计）——调研收尾时 T-20261219-004 已于 17:34 落地 `.claude/agents/game-market-researcher.md`（9,589 B，沿用旧 6 个的 §0–§5 风格，含 S1/S7 规格与 gate），尚未采用本报告的 10 节模板 → T-006 按 §7.7 统一升级。
5. **推荐模板（10 节，中文，4–8 KB/个，硬上限 10 KB）**：`frontmatter（name/description/tools，name=文件名 slug）` → `0 一句话身份` → `1 身份与记忆` → `2 核心使命` → `3 边界（做/不做/文件所有权/谁签字）` → `4 上下文与输入` → `5 核心规则（证据/许可/no-fabrication/fail-closed）` → `6 工作流` → `7 交付物标准（路径/模板/gate json/README 媒体）` → `8 成功指标` → `9 沟通风格（中文、结论先行、【事实/推断/提案】）` → `10 自检与交接（含 result 末行 关键 skills / 工具）`。长清单放共享文档（playbook / game-team-loop / game-tech / templates），agent 里只**引用路径**，不复制大段内容——避免上下文成本与维护漂移。
6. **不自造轮子的具体做法**：① 结构抄外部、内容用我们的；② `.claude/skills/` 已有 24 个激活技能（Godot 7 / three.js 3 / disciplines 8 / genres 3 / workflows 2 / router 1，来自已 vendor 的 79 个 Apache-2.0 技能）+ `game-tech/INDEX.md` 24 条方案 + `game-assets/MANIFEST.json`——agent 只写「先走 `gamedev-router` / 先查 `game-tech` / 先查 `game-assets`」，不再在 agent 里塞引擎教程；③ 只借「外部长板」（GDScript 类型/信号/组合、技术美术预算与交接、证据 QA 与 NEEDS WORK 立场、Finish Gate 的 Design Contract、研究综合的来源评估、市场/反馈/用户研究方法）；④ `wshobson/agents`、`VoltAgent/awesome-claude-code-subagents` 只作对照与少量模式参考（多维度评审去重、QA 边界、编排者的「只出计划不执行」诚实条款）。
7. **Agent 名冻结（硬约束）**：`game-designer` / `game-engineer` / `game-qa-lead` / `game-art-director` / `game-artist` / `game-red-team`，新增 `game-market-researcher`。`frontmatter.name` 必须与文件名 slug 一致（dispatcher 是 `claude -p --agent <task.agent>`）；**不要**把 `name` 改成 `Game Designer` 或中文，**不要**给 agent 加 `model:`（dispatcher 单独传 `--model deepseek-flash`），**不要**复制 `services`（外部赞助/第三方 URL，如 uizze.com）与 `emoji/color/vibe` 之外的装饰字段。
8. **许可**：`agency-agents`、`agency-agents-zh`、`wshobson/agents`（© 2024 Seth Hobson）、`VoltAgent/awesome-claude-code-subagents`（© 2025 VoltAgent）均 **MIT**；`hesreallyhim/awesome-claude-code` 是 **CC BY-NC-ND 4.0**（不复制）。做法：写 `docs/agent-library-survey/CREDITS.md` 记录 来源 URL / commit SHA / 版权行 / 访问日期 / 使用了什么；如果 T-006 的 agent 文件改写/引用了外部实质段落，在文件末尾加一行 HTML 注释署名 + MIT 来源；只在本文做**短引用**并逐条标注。
9. **风险一句话**：最大风险不是许可，而是**风格与证据口径漂移**（外部是「10 年老兵 / production-ready / A+ / 80% 准确率 / SaaS Web 示例」的语气，我们是「证据三档 / fail-closed / 真实 GPU / 不编造」的验收文化）与**体量膨胀**（外部单文件 7–35 KB；全部照搬会让 7 个 agent 膨胀到 100 KB+）。对策：4–8 KB 预算、删模板里的引擎/语言/营销噪音、保留我们的硬门禁、frontmatter 机器校验。
10. **下一步（T-20261219-006）**：按 §7 逐角色改写 6 个现有 agent + 在 T-004 已落地的 `game-market-researcher.md`（9,589 B）上按统一模板升级（保留其 S1/S7/gate 契约，勿重写两份）；加 `docs/agent-library-survey/CREDITS.md` 与文件尾署名；验证：frontmatter YAML 可解析、`name` 与文件名一致、7 个名称不变、`--agent` 名称在 task JSON 引用处无断链、文中相对路径链接存在、体积 ≤10 KB。

---

## 1. 口径与取证

| 项 | 内容 |
| --- | --- |
| 访问日期 | **2026-12-19（CST）**；star/fork/issue/commit 为当日 GitHub API 快照，会继续变动 |
| 方法 | `gh api repos/<owner>/<repo>` 取元数据；`git/trees/main?recursive=1` 取全量目录树统计；`contents/<path>` 取原文到 `/tmp` 采样；未 clone、未运行任何外部安装脚本 |
| 采样量 | 外部原文采样 23 个（agency-agents）+ 11 个（agency-agents-zh）+ 13 个（VoltAgent）+ 8 个（wshobson，含插件 README/SKILL）+ 官方文档（README / CONTRIBUTING / divisions.json / UPSTREAM / UPSTREAM-AUDIT / handoff-templates / runbook / claude-code integration） |
| 本仓库对照 | `.claude/agents/*.md`（开工时 6 个，26,749 B 合计；收尾时 T-004 另落地 `game-market-researcher.md` 9,589 B，不在本次修改范围）、`docs/workflows/game-replication-playbook.md`、`docs/workflows/game-team-loop.md`、`docs/experience/`（22 条既有 + 本任务 1 条）、`game-tech/INDEX.md`（24 条）、`docs/design/`、`docs/art-direction/art-agent-prompt-pack.md`、`docs/task-routing.md`、`third_party/awesome-gamedev-agent-skills/` |
| 标注 | 【事实】可复核；【推断】经验外推；【提案】待 T-006 实测；外部原文短引用均标注 MIT 版权与文件路径 |

**“Agent C Agent” 的识别**：用户原词 “Agent C Agent” 没有完全匹配的仓库名；按描述（“外部开源项目、成熟好用、有很多 agent 角色”）锁定为 **`msitarzewski/agency-agents`**（README 自称 “The Agency / AI Specialists”），并以 `jnMetaCode/agency-agents-zh` 为中文版对照。若用户原意是别的库，本方案的结构与选型方法仍适用。【推断】

---

## 2. 外部库速览（2026-12-19 API）

| 库 | ★ | Forks | Open issues | License / 版权行 | 规模与结构 | main 提交 | 结论 |
| --- | ---: | ---: | ---: | --- | --- | --- | --- |
| [`msitarzewski/agency-agents`](https://github.com/msitarzewski/agency-agents) | **176,871** | 28,924 | 303 | **MIT** · © 2025 AgentLand Contributors | API size 5.4 MB；384 blobs / 330 `.md`；**18 部门、283 个 agent**；`game-development/` 21 个（含 Godot 3、Unity 4、Unreal 4、Roblox 3、Blender 1、跨引擎 6）；`testing/` 9、`design/` 10、`product/` 6、`project-management/` 7、`security/` 12、`research/` 1 | `dca2ec4dfad6`（2026-12-03） | **主基座**：借结构与 12 个文件的方法 |
| [`jnMetaCode/agency-agents-zh`](https://github.com/jnMetaCode/agency-agents-zh) | **22,826** | 3,632 | 4 | **MIT** · © 2025 Michael Sitarzewski（英文原版）+ © 2026 jnMetaCode（中文翻译与本地化） | API size 7.9 MB；426 blobs / 380 `.md`；**328 个 agent** = 261 翻译 + 67 中国原创；22 部门（比上游多 `company/` 7、`hr/` 2、`legal/` 2、`supply-chain/` 5 等）；`game-development/` 21（与英文版同名同结构） | `4a84e211b225`（2026-12-17）；上游基线 2026-10-20 `4e3ac3c` | **中文措辞参考**：frontmatter 中文名/无 `tools`/译文偶有滞后，不能直接跑 `--agent` |
| [`wshobson/agents`](https://github.com/wshobson/agents) | **43,937** | 4,642 | 20 | **MIT** · © 2024 Seth Hobson | 7.1 MB；**94 plugins**（92 本地 + 2 外部）、**199 agents / 186 skills / 103 commands**；多 harness 生成器（Claude Code/Codex/Cursor/…） | `ec7a90c03fcb`（2026-12-14） | **对照/少量模式**：`ship-mate` QA 边界、`agent-teams` 多维度评审去重、`review-agent-governance` 人工审批；`game-development` 只有 Unity + 2 个 Godot skill（与我们有重叠） |
| [`VoltAgent/awesome-claude-code-subagents`](https://github.com/VoltAgent/awesome-claude-code-subagents) | **27,409** | 3,144 | 6 | **MIT** · © 2025 VoltAgent | 913 KB；README 称 161+ subagents / 10 类；目录实测 182 个 agent `.md`（`01-core-development` 14、`04-quality-security` 21、`07-specialized-domains` 19、`08-business-product` 22、`09-meta-orchestration` 13、`10-research-analysis` 12…） | `d58092ecba03`（2026-12-13） | **对照**：有 `game-developer`、`qa-expert`、`market-researcher`、`agent-organizer`，但模板化严重、常用 `Query context manager` 等本机不存在的假设、`model: sonnet/haiku` 与 dispatcher 冲突 → 只借个别条款 |
| [`hesreallyhim/awesome-claude-code`](https://github.com/hesreallyhim/awesome-claude-code) | **60,331** | 5,102 | 1,665 | **CC BY-NC-ND 4.0**（NOASSERTION）· © 2026 hesreallyhim | 37 MB；**是资源清单，不是 agent 库**（无 agent 定义文件） | `5fa460c3fc44`（2026-12-19） | **不用**：许可禁止派生/商用；最多当索引入口，不复制内容 |
| 本仓库已 vendor：[`third_party/awesome-gamedev-agent-skills`](../../third_party/awesome-gamedev-agent-skills/)（上游 `gamedev-skills/awesome-gamedev-agent-skills` 16,481★） | — | — | — | **Apache-2.0**（已保留 LICENSE/NOTICE）· 固定 commit `c6ca6c41c839`（2026-11-12） | 79 skills + router；本仓库激活 **24 个**到 `.claude/skills/`（router 1 + Godot 7 + three.js 3 + disciplines 8 + genres 3 + workflows 2） | 已 vendor | **已有资产，不重复**：agent 里只写「先走 `gamedev-router`」 |
| 邻近参考：[`Donchitos/Claude-Code-Game-Studios`](https://github.com/Donchitos/Claude-Code-Game-Studios) | 43,693 | — | — | **MIT** | 本项目 `docs/art-direction/art-agent-prompt-pack.md` §1 已引用其 `art-director/art-bible` 骨架 | `pushed_at` 2026-11-09 | 已在美术 prompt 包里借鉴过；本轮不新增依赖 |

### 2.1 `agency-agents` 的文件结构与门禁检查

- **部门**（`divisions.json`，18 个）与 agent 数：academic 6 · design 10 · engineering 66 · finance 5 · **game-development 21** · gis 13 · healthcare 3 · marketing 37 · paid-media 7 · product 6 · project-management 7 · research 1 · sales 9 · security 12 · spatial-computing 6 · specialized 59 · support 6 · testing 9 = **283**。【事实】
- **`game-development/` 21 个**：跨引擎 6（`game-designer.md` 8,433 B、`level-designer.md` 10,340 B、`technical-artist.md` 11,390 B、`game-audio-engineer.md` 12,298 B、`narrative-designer.md` 13,160 B、`economy-designer.md` 8,844 B）；`godot/` 3（`godot-gameplay-scripter.md` **15,724 B**、`godot-multiplayer-engineer.md` 14,221 B、`godot-shader-developer.md` 13,493 B）；`unity/` 4；`unreal-engine/` 4；`roblox-studio/` 3；`blender/` 1。【事实】
- **单文件结构**（CONTRIBUTING 模板 + 抽样一致）：`--- name/description/color/emoji/vibe（可选 services）---` → `# <Role> Agent Personality` → `## 🧠 Your Identity & Memory`（Role / Personality / Memory / Experience）→ `## 🎯 Your Core Mission` → `## 🚨 Critical Rules You Must Follow` → `## 📋 Your Technical Deliverables`（模板/代码示例）→ `## 🔄 Your Workflow Process`（Step 1..N）→ `## 💭 Your Communication Style` → `## 🎯 Your Success Metrics` → `## 🚀 Advanced Capabilities`。【事实】
- **配套资产**：`strategy/`（NEXUS 6 阶段 playbook、runbook：startup-mvp 等、`coordination/handoff-templates.md` 10,073 B）、`examples/`（8 个 agent 并行产出示例）、`scripts/`（`lint-agents.sh`、`convert.sh`、`install.sh`、`check-agent-originality.sh`）、`integrations/`（各工具转换输出，含 `claude-code/README.md` 仅 712 B：说「原生 `.md` + YAML 可直接放 `~/.claude/agents/`」）。【事实】
- **质量观察**：星数极高（176,871★、28,924 forks），但 303 open issues、社区贡献 283 个角色质量参差；单文件 5–35 KB；大量英文/US 市场/SaaS/Web 取向；少数文件在 frontmatter 里带 `services`（第三方/赞助链接，例如 `design-ui-finish-gate-reviewer.md` 带 `uizze.com`）→ **不采用 `services`**。【事实/推断】
- **短引用**（MIT，© 2025 AgentLand Contributors，`game-development/game-designer.md`）：
  - “Every economy variable (cost, reward, duration, cooldown) must have a rationale — no magic numbers”
  - “Every system must answer: "What does the player feel? What decision are they making?"”

### 2.2 `agency-agents-zh` 与英文版的关系

- README 自述：**328 个** = **261 英文版翻译 + 67 中国市场原创**，覆盖 22 部门，支持 20 种工具；`AGENT-LIST.md` 与目录计数一致（328）。目录树里还有 `assets/`（赞助图）、`evals/`、`scripts/` 等非 agent 文件（380 个 `.md`）。【事实】
- `UPSTREAM.md`：同步基线 2026-10-20 上游 `4e3ac3c`；`UPSTREAM-AUDIT.md` 自述**部分译文早于基线、本就落后于当时上游**，且历史规模从 277→283→328 增长（所以「266」是过时数字）。【事实】
- 抽样：`game-development/game-designer.md` 7,575 B（英文 8,433 B）、`godot/godot-gameplay-scripter.md` 14,596 B（英文 15,724 B）、`product/product-trend-researcher.md` 5,342 B（英文 10,493 B，明显精简）；frontmatter 为 `name: 游戏设计师 / description / emoji / color`，**无 `tools`**。【事实】
- **短引用**（MIT，© 2025 Michael Sitarzewski + © 2026 jnMetaCode，`game-development/game-designer.md`）：
  - “每个机制必须记录：目的、玩家体验目标、输入、输出、边界情况和失败状态”
  - “每个经济变量（成本、奖励、时长、冷却）都必须有依据——不允许拍脑袋的魔法数字”
- **判断**：中文版拿来对措辞（术语统一：GDD→游戏设计文档、playtest→试玩测试），**不作为结构或指令来源**；其 `name` 中文与缺 `tools` 直接放 `.claude/agents/` 会破坏 `--agent game-designer`。【事实】

### 2.3 `wshobson/agents`（插件包制，MIT）

- 94 plugins、199 agents / 186 skills / 103 commands；源文件在 `plugins/<plugin>/agents|skills|commands/`，再由 `tools/adapters/` 生成各 harness 文件；有 `evals/` 与 `scorecards/`（仓库还推广付费 “Verified” 产品，与代码无关）。【事实】
- 与本团队相关的插件：`game-development`（9 个文件：`agents/unity-developer.md` 10,342 B、`agents/minecraft-bukkit-pro.md`、`skills/godot-gdscript-patterns/SKILL.md` 2,157 B + refs、`skills/unity-ecs-patterns/`）——**只有 Unity 与两个 skill，没有 Godot agent**；`ui-design`（51 个文件，`agents/ui-designer.md` 6,302 B + 6 个 skill）；`agent-teams`（29 个文件，`agents/team-reviewer.md` 3,457 B、`skills/multi-reviewer-patterns/SKILL.md`：维度分配、finding 去重、严重度校准）；`ship-mate`（14 个文件，`agents/qa-tester.md` 5,732 B、`review.md` 6,469 B、`orchestrate.md`）；`performance-testing-review`（`agents/test-automator.md` 10,667 B）；`review-agent-governance`（AI 发 PR 评论前需人工审批 + 签名回执）；`startup-business-analyst`（`agents/startup-analyst.md` 11,136 B，TAM/SAM/SOM、竞争格局）。【事实】
- **短引用**（MIT，© 2024 Seth Hobson，`plugins/ship-mate/agents/qa-tester.md`）：“You test against requirements — you do not modify production code.”
- **判断**：`game-development` 主力是 Unity，与我们的 Godot 4.6 不匹配；`godot-gdscript-patterns` 与 `.claude/skills/godot-gdscript`（已 vendor）重叠。只借 `ship-mate` 的严格边界 + acceptance criteria 表、`agent-teams` 的去重/严重度校准、`review-agent-governance` 的「人工审批」思想。【事实/推断】

### 2.4 `VoltAgent/awesome-claude-code-subagents`（10 类 182 个，MIT）

- 结构：`categories/<NN-category>/<slug>.md`；frontmatter `name`（ASCII slug）、`description`（「Use this agent when…」）、`tools`、**`model: sonnet|haiku|inherit`**；正文常见 `When invoked: 1. Query context manager for…` + `## Communication Protocol` + `## Development Workflow`（约 5–7 KB 的固定模板）。【事实】
- 候选：`07-specialized-domains/game-developer.md`（6,431 B）、`04-quality-security/qa-expert.md`（6,689 B）、`04-quality-security/ui-ux-tester.md`（6,946 B）、`04-quality-security/performance-engineer.md`、`08-business-product/product-manager.md`（6,541 B）、`08-business-product/ux-researcher.md`（6,807 B）、`01-core-development/ui-designer.md`（5,048 B）、`09-meta-orchestration/agent-organizer.md`（5,631 B）/`multi-agent-coordinator.md`（5,457 B）/`workflow-orchestrator.md`（5,429 B）、`10-research-analysis/market-researcher.md`（6,758 B）/`competitive-analyst.md`（6,914 B）。【事实】
- **短引用**（MIT，© 2025 VoltAgent，`categories/09-meta-orchestration/agent-organizer.md`）：“You produce a plan document — you do not execute the work, spawn agents, or run a live runtime.”
- **判断**：模板化、偏 Web 全栈，且 **`Query context manager` 假设本机不存在、`model:` 字段与 dispatcher `--model` 可能冲突** → 不能直接拿；仅借 `agent-organizer` 的「只出计划不执行/不虚构运行时指标」的诚实条款、`ui-ux-tester` 的「扮演受挫用户走真实流程」、`market-researcher`/`competitive-analyst` 的框架名词。【事实/推断】

### 2.5 `hesreallyhim/awesome-claude-code`（清单，非 agent 库）

- 60,331★，但仓库是 `resources/` + 生成的 README 清单，**没有任何 agent 定义**；LICENSE 原文：**Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International**（© 2026 hesreallyhim）。→ **不复制、不改写、不 vendor**；最多贴 URL 作为索引。【事实】

### 2.6 已 vendor 的 `awesome-gamedev-agent-skills`（Apache-2.0）与 agent 的关系

- 已固定 commit `c6ca6c41c839b68319ffc08430b99ab768debc32`（2026-11-12）vendor 到 `third_party/`，79 skills + router，激活 24 个到 `.claude/skills/`（见 `docs/workflows/game-dev-skill-router.md`）。
- **skill ≠ agent**：skill 是「引擎/领域知识包」（GDScript、shader、相机、UI、game-feel、roguelike…），agent 是「角色 + 职责 + 门禁 + 交付物」。→ agent 文件只写「开工先跑 `gamedev-router` 选 2–3 个 skill」，**不在 agent 里复制 skill 内容**，也不重复引入 `wshobson` 的 `godot-gdscript-patterns`。【事实/提案】

---

## 3. 候选 Agent 采样（游戏团队相关）

> 字节数为 API 返回的 `size`；结构列为抽样看到的实际小节；「可直接拿来？」按「能否原样放进 `.claude/agents/` 被 `claude -p --agent <slug>` 调用」判断。

### 3.1 游戏策划 / 产品

| 文件（库内路径） | 字节 | 结构与亮点 | 合适中文？ | 可直接拿来？ | 建议动作 |
| --- | ---: | --- | --- | --- | --- |
| `agency-agents` `game-development/game-designer.md` | 8,433 | 8 段标准结构；Core Loop 文档（0–30s / 5–30min / 长期）、Economy Balance 表、Onboarding Checklist、Mechanic Spec（Purpose/Input/Output/Success/Failure/Edge/Tuning/Dependencies）；`[PLACEHOLDER]` 标未验证数值；「所有数值先是假设」 | 否（英文）；zh 版 7,575 B 可对措辞 | 否（name 空格、无 tools、英文） | **参考结构 + 改编**：把 8 段骨架与 Core Loop / Mechanic Spec / `[PLACEHOLDER]` 约定融进 `game-designer`，玩法创新主流程仍用我们的 |
| `agency-agents` `game-development/economy-designer.md` | 8,844 | 经济系统：货币规格、source/sink、曲线、模拟、伦理变现；有「Simulation Before Shipping」 | 否 | 否 | **按需参考**（经济/数值版块；不单独设角色） |
| `agency-agents` `game-development/level-designer.md` | 10,340 | 关卡布局、pacing chart、encounter list、blockout | 否 | 否 | **按需参考**（当前 2D demo 不需要独立关卡角色） |
| `agency-agents` `product/product-manager.md` | 22,687 | PRD / Opportunity Assessment / RICE / 路线图；偏 B2B SaaS；有 `tools:` 字段 | 否 | 否（22.7 KB 过大） | **不用**；只借 PRD 里的 `Problem / Goals / Non-Goals` 三段给 designer 的 brief |
| `agency-agents` `product/product-trend-researcher.md` | 10,493 | 市场情报：趋势识别、竞争情报、市场规模、消费者行为；成功指标里写「80% 准确率 / 15+ 来源」等**不可验证数字** | 否；zh 版 5,342 B 精简 | 否 | **采用并改编（给 `game-market-researcher`）**：结构保留，指标改写为「可复核来源/日期/证据等级」 |
| `agency-agents` `product/product-feedback-synthesizer.md` | 7,271 | 多渠道反馈收集 → 处理管线 → 综合 → 痛点优先级 | 否 | 否 | **参考**（差评痛点挖掘、定量优先级）；给 `game-market-researcher` |
| `agency-agents-zh` `game-development/game-designer.md` | 7,575 | 英文版的中文翻译（术语统一：「关键规则」「核心使命」「你的身份与记忆」） | 是 | 否（`name: 游戏设计师`、无 `tools`） | **中文措辞参考** |

### 3.2 全栈程序 / 技术美术

| 文件（库内路径） | 字节 | 结构与亮点 | 合适中文？ | 可直接拿来？ | 建议动作 |
| --- | ---: | --- | --- | --- | --- |
| `agency-agents` `game-development/godot/godot-gameplay-scripter.md` | **15,724** | Godot 4 专精：typed signal + 注释规范、Typed Array、静态类型、组合优于继承（composition-based player）、Autoload/EventBus 规则、Resource 数据、scene tree 生命周期、safe node access；含 GDScript 2.0 + C# 示例 | 否 | 否（name 空格/无 tools；C# 示例与我们不符） | **采用并改编（`game-engineer` 主要外部基础）**：保留信号/类型/组合/autoload/Resource 规则；删 C# 与不适用于 GL 的段落；补 Godot 4.6 GL Compatibility 与我们的版本坑 |
| `agency-agents` `game-development/godot/godot-shader-developer.md` | 13,493 | Godot shading language、VisualShader、CanvasItem/Spatial、renderer compatibility、性能标准、Post-process（`CompositorEffect` Forward+） | 否 | 否（含 Forward+ 专属示例） | **参考方法**：2D/3D shader 规范 + 性能审计清单 → `game-engineer` / `game-artist`；**注明 GL Compatibility 不适用 Forward+ CompositorEffect**（我们 R17 已给 fallback） |
| `agency-agents` `game-development/technical-artist.md` | 11,390 | 技术美术：Asset Budget Spec（LOD0–3、贴图分辨率、VFX 粒子上限）、Asset Handoff Protocol（in-engine 评审、UV/pivot 门禁）、VFX Performance Audit Checklist、纹理压缩表；偏 3D/Unity/HLSL | 否 | 否（BC7/ASTC/HLSL 不适用 2D Godot） | **采用并改编（`game-artist` + `game-art-director` 的预算/交接结构）**：借「预算表 + 交接协议 + VFX 审计」结构，数值改为 2D/draw call/纹理尺寸/粒子上限 |
| `agency-agents` `game-development/godot/godot-multiplayer-engineer.md` | 14,221 | 联机（MultiplayerAPI/ENet/WebRTC/authority） | 否 | 否 | **不用**（当前不做联机） |
| `wshobson` `plugins/game-development/agents/unity-developer.md` | 10,342 | Unity 6 LTS/URP/HDRP；`model: opus` | 否 | 否 | **不用**（引擎不匹配） |
| `wshobson` `plugins/game-development/skills/godot-gdscript-patterns/SKILL.md` | 2,157 | 小型 Godot 4 GDScript 模式 skill | 否 | 否 | **不用**（与 `.claude/skills/godot-gdscript` 重叠） |
| `VoltAgent` `categories/07-specialized-domains/game-developer.md` | 6,431 | 通用 game developer（引擎/渲染/联机/玩法）；固定模板 | 否 | 否（`Query context manager`、`model: sonnet`） | **不用**（泛） |

**短引用**（MIT，© 2025 AgentLand Contributors，`game-development/godot/godot-gameplay-scripter.md`）：“You enforce static typing, signal integrity, and clean scene composition — and you know exactly where GDScript 2.0 ends and C# must begin.”
**短引用**（MIT，同上，`game-development/technical-artist.md`）：“Every asset is reviewed in-engine under target lighting before approval — no approvals from DCC previews alone.”

### 3.3 QA / 测试

| 文件（库内路径） | 字节 | 结构与亮点 | 合适中文？ | 可直接拿来？ | 建议动作 |
| --- | ---: | --- | --- | --- | --- |
| `agency-agents` `testing/testing-evidence-collector.md` | **8,910** | 「Screenshots Don't Lie / Default to Finding Issues / Prove Everything」；Mandatory Process（先跑真实命令/截图 → 看证据 → 测交互）；「AUTOMATIC FAIL」触发器（零问题无范围、无 rubric 的分数、无图证据）；报告模板 | 否 | 否（Playwright/Laravel 示例需换） | **采用并改编（`game-qa-lead` 主要外部基础）**：保留证据心态 + 自动失败触发器 + 报告骨架；命令换成我们的 Godot probe/headless/真实 GPU 截图 |
| `agency-agents` `testing/testing-reality-checker.md` | **10,854** | 默认 **NEEDS WORK**；「完美分数是红旗不是绿灯」；交叉核对 QA 报告与真实文件/截图/JSON；三段 mandatory process | 否 | 否（Web 示例） | **采用并改编（`game-qa-lead` 的放行立场 + `game-red-team`）**：默认怀疑、完美分=红旗、交叉验证每个断言 |
| `agency-agents` `testing/testing-performance-benchmarker.md` | 13,674 | 性能基线 → 测试策略 → 瓶颈分析 → 报告模板（Core Web Vitals 偏 Web） | 否 | 否 | **参考**：报告骨架；性能口径以我们 playbook 为准（P95/P99/loadavg/fresh 进程/重场景最后跑） |
| `agency-agents` `testing/testing-test-automation-engineer.md` | 12,706 | Playwright/Cypress E2E、flake 消除、隔离数据、CI 分片、flake triage 表 | 否 | 否 | **参考**（仅用于 Web/交互 HTML 项目的 Playwright 自检；游戏不适用） |
| `VoltAgent` `categories/04-quality-security/qa-expert.md` | 6,689 | 固定模板 QA 策略；`Query context manager` | 否 | 否 | **不用** |
| `VoltAgent` `categories/04-quality-security/ui-ux-tester.md` | 6,946 | 「扮演受挫用户」穷举真实用户流程 + 结构化缺陷报告 + 视觉留白检查 | 否 | 否 | **参考**：「受挫用户」走查一条 → 给 `game-qa-lead` 的人工/交互走查 |
| `wshobson` `plugins/ship-mate/agents/qa-tester.md` | 5,732 | Strict Boundaries（不改生产代码）、Bug Severity、Acceptance Criteria 表、QA Report 模板 | 否 | 否 | **参考**：边界 + acceptance criteria 结果表 |
| `wshobson` `plugins/agent-teams/agents/team-reviewer.md` + `skills/multi-reviewer-patterns/SKILL.md` | 3,457 / 5,192 | 多维度评审（安全/性能/架构/测试/无障碍）、finding 去重规则、严重度校准 | 否 | 否 | **参考**：去重/严重度校准 → `game-red-team` 可选 |

**短引用**（MIT，© 2025 AgentLand Contributors，`testing/testing-evidence-collector.md`）：“Screenshots establish visual state; pair them with assertions, traces, or recorded outcomes to establish behavior”
**短引用**（同库，`testing/testing-reality-checker.md`）：“Treat "zero issues found" or perfect scores (A+, 98/100) from prior agents as a red flag, not a green light”

### 3.4 美术 / 设计 / 美术总监

| 文件（库内路径） | 字节 | 结构与亮点 | 合适中文？ | 可直接拿来？ | 建议动作 |
| --- | ---: | --- | --- | --- | --- |
| `agency-agents` `design/design-ui-finish-gate-reviewer.md` | **8,988** | **Design Contract**（用户/任务/最高频流程/领域对象/主动选择/禁止的通用默认）、**Evidence Before Opinion**、硬 Finish Gate：`PASS/HOLD` + `Evidence / Required before PASS / Keep / PASS criteria`；自带 `services: uizze.com`（**去掉**） | 否；zh 版 8,885 B | 否 | **采用并改编（`game-art-director` 的 S3a/S6）**：Design Contract → 美术 brief 的合同；Finish Gate → 复评 verdict 表（与我们的 rubric 并存） |
| `agency-agents` `design/design-ui-designer.md` | 13,436 | 设计系统：color/typography tokens、组件库、响应式、交付模板 | 否；zh 11,845 B | 否 | **参考**：token/层级/无障碍段 → `game-artist` 的 UI 交付；Web 组件示例不用 |
| `agency-agents` `design/design-ux-researcher.md` | 13,030 | 用户研究：研究计划、persona 模板、可用性测试协议、行为分析 | 否；zh 10,707 B | 否 | **参考（给 `game-market-researcher` / playtest）**：persona + 可用性测试协议 |
| `agency-agents` `design/design-visual-storyteller.md` / `design-whimsy-injector.md` | 7,416 / 16,427 | 视觉叙事 / 趣味注入 | 否 | 否 | **不用**（SaaS 营销页取向；游戏「feel」由我们的 game-feel skill + 美术 rubric 覆盖） |
| `VoltAgent` `categories/01-core-development/ui-designer.md` | 5,048 | 通用 UI 设计，模板化 | 否 | 否 | **不用** |
| `agency-agents` `game-development/technical-artist.md` | 11,390 | 见 §3.2 | 否 | 否 | **参考**：资产预算表 + 交接协议 → `game-art-director` 的验收口径 |

**短引用**（MIT，© 2025 AgentLand Contributors，`design/design-ui-finish-gate-reviewer.md`）：“Review the implemented screens, not only a design brief or component list”

### 3.5 市场调研 / 用户研究（新角色候选）

| 文件（库内路径） | 字节 | 结构与亮点 | 合适中文？ | 可直接拿来？ | 建议动作 |
| --- | ---: | --- | --- | --- | --- |
| `agency-agents` `product/product-trend-researcher.md` | **10,493** | Identity/Role、Core Capabilities、Specialized Skills、Decision Framework、Success Metrics、Research Methodologies（定量/定性）、Market Analysis Framework、Insight Delivery Formats、Technology Scouting | 否；zh 5,342 B | 否 | **采用并改编（`game-market-researcher` 主参考）**：保留研究框架；删 SEMrush/Ahrefs/专利等 SaaS 工具清单；成功指标改写为「来源+日期+可复核」 |
| `agency-agents` `product/product-feedback-synthesizer.md` | 7,271 | 反馈收集策略 → 处理管线 → 定性/定量综合 → 交付格式（executive dashboard / product report） | 否；zh 6,073 B | 否 | **参考**：差评痛点 Top N + 优先级 → `S1_market` / `S7_player_review` |
| `agency-agents` `design/design-ux-researcher.md` | 13,030 | persona 模板、可用性测试、用户旅程 | 否 | 否 | **参考**：目标用户画像（2–3 人设）与 5 人 playtest 协议 |
| `agency-agents` `research/research-synthesist.md` | **10,739** | 来源评估表、引用图谱、证据权重、置信度报告；「同一来源被引 100 次仍是一条证据」；系统检索方法 | 否；zh 10,111 B | 否 | **采用并改编（`game-market-researcher` 的证据方法）**：来源分级 + 同一来源去重 + 置信度 |
| `VoltAgent` `categories/10-research-analysis/market-researcher.md` | 6,758 | 市场分析/消费者行为/竞争格局/市场规模；固定模板 | 否 | 否 | **参考**（框架名词）；不直接采用 |
| `VoltAgent` `categories/10-research-analysis/competitive-analyst.md` | 6,914 | 竞品分析、定位、机会识别 | 否 | 否 | **参考** |
| `wshobson` `plugins/startup-business-analyst/agents/startup-analyst.md` | 11,136 | TAM/SAM/SOM、竞争格局、单位经济 | 否 | 否 | **参考**（仅在需要品类市场规模时） |

**短引用**（MIT，© 2025 AgentLand Contributors，`research/research-synthesist.md` 的 vibe）：“A hundred citations pointing the same direction is still one piece of evidence if they all trace back to the same study”

### 3.6 红队 / 安全 / 对抗审查

| 文件（库内路径） | 字节 | 结构与亮点 | 合适中文？ | 可直接拿来？ | 建议动作 |
| --- | ---: | --- | --- | --- | --- |
| `agency-agents` `testing/testing-reality-checker.md` | 10,854 | 见 §3.3：默认怀疑、完美分=红旗、交叉核对 | 否 | 否 | **采用并改编（`game-red-team` 的默认立场）** |
| `agency-agents` `testing/testing-evidence-collector.md` | 8,910 | AUTOMATIC FAIL 触发器 | 否 | 否 | **参考**：转化为红队「自动红旗」清单（声称零问题但无覆盖范围、分数无 rubric、截图早于代码等） |
| `agency-agents` `security/security-ai-generated-code-auditor.md` | 17,126 | 立场：**假设编码助手「为 demo 优化而非生产」**；Evidence Over Assertion；Read-Only by Default；scan → triage → fix → rescan；CWE 映射（Web 安全，游戏不直接适用） | 否；zh 16,835 B | 否 | **参考（立场 + 只读默认 + 证据优先）** → `game-red-team`；CWE/RLS/prompt-injection 内容不纳入 |
| `wshobson` `plugins/agent-teams/agents/team-reviewer.md` | 3,457 | 多维评审 + 严重度 + file:line 引用 | 否 | 否 | **参考**（去重/严重度校准） |
| `VoltAgent` `categories/04-quality-security/architect-reviewer.md` 等 | — | 架构评审、code reviewer | 否 | 否 | **不用**（Web/后端取向） |

**短引用**（MIT，© 2025 AgentLand Contributors，`security/security-ai-generated-code-auditor.md` 的 vibe）：“Assumes the assistant optimized for the demo, not production, and finds exactly where it cut the corner.”

### 3.7 项目管理 / 编排

| 文件（库内路径） | 字节 | 结构与亮点 | 建议动作 |
| --- | ---: | --- | --- |
| `agency-agents` `specialized/agents-orchestrator.md` | 15,725 | LLM 编排者：Phase 1–3 流水线、Dev↔QA loop、重试上限 | **不用**（与我们确定性 `task_dispatcher.py` + `game_team_loop.py` + 主 Agent 路由冲突；且它假设能 spawn agent） |
| `agency-agents` `project-management/project-management-project-shepherd.md` | 9,825 | 项目章程模板、stakeholder、风险登记 | **参考**（仅模板措辞） |
| `agency-agents` `project-management/project-management-studio-producer.md` | 10,905 | 多项目组合/资源分配 | **不用** |
| `agency-agents` `strategy/coordination/handoff-templates.md` | 10,073 | 标准 Handoff 文档（From/To/Phase/Task Ref/Context/Deliverable Request/Acceptance criteria/Evidence required） | **参考**：我们是 GTL §1.5 的 gate json 契约；可借它的字段清单完善「交接契约」 |
| `agency-agents` `strategy/runbooks/scenario-startup-mvp.md` | 5,631 | 18–22 agent、4–6 周 runbook | **参考**（结构）；内容不适用 |
| `VoltAgent` `categories/09-meta-orchestration/agent-organizer.md` / `multi-agent-coordinator.md` / `workflow-orchestrator.md` | 5,631 / 5,457 / 5,429 | 「只出计划不执行、不虚构运行时指标」的 Scope & honesty rules | **参考**：把「不虚构未观测指标」写进所有 agent 的核心规则 |

---

## 4. 我们 6 个 agent 的现状与缺口

### 4.1 现状速览（`.claude/agents/*.md`，2026-12-19）

| agent | 字节 | 现在的结构 | 优点（保留） | 缺口（要补） |
| --- | ---: | --- | --- | --- |
| `game-designer.md` | 9,471 | frontmatter + `0 上下文` / `1 玩法创新工作流`（1.1–1.6）/ `2 通用职责` / `3 评审 6 问` / `4 输出规范` / `5 自检` | 最深的方法论：体验支柱、核心动词、≥20 发散、五项评分门槛、Top 3 brief、taste 否决 ≥5、kill 条件、playtest、IP 边界、不自我批准 | 缺外部式 **Identity/Mission/Critical Rules/Deliverables/Success Metrics/Communication Style**；缺 GTL `S2_design.*` 与 gate json / 1 个主假设 / `visual_delta` / `tech_refs`；缺 `[PLACEHOLDER]` 约定；缺 `Context & Inputs`（必读文件清单）；缺 handoff；9.5 KB 偏长可压缩 |
| `game-engineer.md` | 2,082 | `产品上下文` + `你要做的事` + `输出规范` | 简短；给命令（headless/probe/screenshot）；不伪造测试结果 | **硬编码《废墟花园》/`godot-garden/`**（已过时、绑死单一项目）；无 Identity/Mission/Rules/Success Metrics；无 Godot 4 规范（静态类型/信号/组合/autoload/Resource）；无 `tech_refs`/G7 抽取；无 E0/E1/E2、无 P95/P99/loadavg；无 README/媒体/commit/sync；无 GTL `S4` 与 gate json；无文件所有权；无版本坑与许可 |
| `game-qa-lead.md` | 2,102 | `产品上下文` + `你要做的事` + `输出规范` | 证据意识（「不是看起来没问题」）；PASS/FAIL/BLOCKED；不改游戏逻辑；数值来自实际输出 | **硬编码《废墟花园》**；无 E0/E1/E2；无 fail-closed 门禁 G1–G5；无真实 GPU/同机位/性能口径；无「未覆盖范围」诚实条款；无报告模板；无 GTL `S5`/gate json；无 `关键 skills / 工具` 末行 |
| `game-art-director.md` | 7,865 | `0 边界` … `10 反模式`（输入清单/工作流/9 维 rubric/P0–P2/证据工具箱/参数工具箱/输出格式/研究规范/硬门槛） | 最完备：rubric 锚点、参数工具箱、P0–P2、verdict、硬门槛、anti-pattern、不复制参考、NOT ASSESSED | 缺外部式 **Identity/Mission/Communication Style/Success Metrics** 包装；缺 GTL `S3a`/`S6` 与 gate json；缺 **Design Contract / Finish Gate** 形态；缺 must-keep 逐视图检查；未明写「真实 GPU 截图」；缺 handoff |
| `game-artist.md` | 3,079 | `角色边界` / `输入` / `3D 资产管线` / `工作流` / `输出` | 边界清楚、Tripo key 规则、文件所有权、媒体 1–3 张、before/after | 缺 Identity/Mission/Rules/Success Metrics；缺交付物模板（色板/线/材质/预算表）；缺 `skills`/`tech_refs` 复用；缺经验教训（GL shader fallback、`sun_energy` 不传 bool、字体子集重建、VFX 尺寸）；缺自检 |
| `game-red-team.md` | 2,150 | `你要攻击的面`（6 项）+ `工作方式` + `输出规范` | 对抗立场；6 个攻击面实用；可复现 ≥3 条；写未覆盖范围；不改代码 | **硬编码《废墟花园》与旧路径**；无结构化模板/Identity；未写「在 QA 与美术签字之后」；缺 GTL 反刷分 7 项检查；缺严重度/证据/期望-实际/影响/最小修复的统一格式；缺真实命令 |
| `game-market-researcher` | 9,589（T-004 并行落地，17:34；**开工时不存在**） | `0 上下文` / `1 职责边界` / `2 模式 A S1 市场调研` / `3 模式 B S7 玩家体验复盘` / `4 文件所有权与交接` / `5 交付前自检`（沿旧 6 个风格，对齐 GTL §1.2） | 角色边界表、来源+日期要求、体验分 6 维、Δ≥+0.5、模拟玩家标【模拟】、gate json 都已写 | 未采用外部 10 节模板（无 Identity/Mission/Communication Style/Success Metrics）；缺市场研究方法（来源权重/反馈综合/画像协议）；未引用外部 `product-trend-researcher` / `research-synthesist` 方法；T-006 按 §7.7 升级 |

> 共性缺口：6 个文件都没有「身份/使命/规则/工作流/交付物/成功指标/沟通风格」的**统一骨架**；没有统一引用 `playbook` / `game-team-loop` / `game-tech/INDEX.md` / `game-assets/MANIFEST.json`；没有统一 `## 交接` 与 result 末行 `关键 skills / 工具：...` 的要求（目前只在 worker prompt 里）。【事实】

### 4.2 我们沉淀的经验清单（应写进 agent 的「我们的门禁」）

> 来源：`docs/workflows/game-replication-playbook.md`（下称 playbook）、`docs/workflows/game-team-loop.md`（GTL）、`docs/experience/`、`game-tech/INDEX.md`、`docs/art-direction/art-agent-prompt-pack.md`、`CLAUDE.md`、`docs/task-routing.md`、`docs/design/`。

| # | 经验 / 门禁 | 证据来源 | 写进哪些 agent |
| --- | --- | --- | --- |
| 1 | **三层证据 E0 逻辑 / E1 视觉 / E2 量化**：E0 = headless smoke 末行 OK + 0 ERROR；E1 = 目标尺寸截图/25%/剪影/GIF/MP4 + 同机位 before/after；E2 = 阈值+复现命令+原始 JSON；没有 E2 的视觉结论只是「观察」 | playbook §1.3、§3.3 | 全部（QA/AD/engineer 为主） |
| 2 | **真实 GPU / 真实浏览器截图，禁止 mockup**；截图必须晚于代码；不得拿 1080 放大图替代源尺寸 | playbook §3.4、red-team 攻击面 2、experience valley-life | AD / artist / QA / red-team |
| 3 | **README「效果展示」**：1–3 张关键截图 + 1 个 GIF（或视频链接）+ MP4 相对链接；worker 完成发 1–3 个代表附件；GIF ≤8MB | CLAUDE.md、playbook §3.4 / §7.7 | artist / engineer / QA |
| 4 | **一任务一角色、不越界、实现者不自审**：`game-artist` 不自签美术复评、`game-engineer` 不自签 QA；美术复评由 `game-art-director` 独立做；红队在 QA/AD 签字后 | CLAUDE.md、playbook §3.1–3.2 | 全部 |
| 5 | **文件所有权 + 交接契约**：视觉文件归 artist，玩法/性能/工具归 engineer；并行先声明；交接写 `<stage>.json`（`gate.pass`、`checks[]`、`artifacts[]`、`next`） | playbook §1.4、GTL §1.3/1.5 | 全部 |
| 6 | **fail-closed**：任一 P0 红即 REJECT，加权分不能抵消；外放 ≥7.0 且无 P0；`NOT ASSESSED` 不猜 | playbook §3.3、AD §9、experience 海洋 6.2/10 REJECT | AD / QA / red-team |
| 7 | **先查后做，不重复造轮子**：先查 `game-tech/INDEX.md` 选 `tech_refs`，先走 `gamedev-router` 选 2–3 个 skill；完成后按 G7 抽取新方案到 `game-tech/` | `agent-routing.md`、playbook §3.3 G7、`game-dev-skill-router.md` | designer / engineer / artist / AD / QA |
| 8 | **资产先查 `game-assets/MANIFEST.json`（`asset_ids`）**，用 `import_asset.py` 复制不移动；不随手从别的项目复制 | `agent-routing.md` 共享资产库规则、CLAUDE.md | artist / engineer |
| 9 | **许可/IP 边界**：参考帧只放 `/tmp`、不入库、不进构建/宣传；只借抽象结构，不复制角色/UI/素材/商标/数值表达；CC0 不含商标；非商用参考只做净室研究 | playbook §1.1、§1.7、经验 foliage/duelyst | designer / artist / AD / red-team |
| 10 | **【事实】【推断】【提案】三分 + 不编造数值**；不确定标「待实测/推断」；工具宣称要实测（「250+ → 实际 85/89」） | playbook §1.6、§0.1、experience rattle | 全部 |
| 11 | **性能口径**：报 P50/P95/P99 + dc + 负载；记录 `loadavg`；fresh 进程；重场景最后跑；固定逻辑步长；不拿截图里的 FPS 当性能；同场景差 15–50% | playbook §5、experience legionfall / cultivation / pixel-spring | engineer / QA / red-team |
| 12 | **Godot 4.6 GL Compatibility 默认**（Web/其他引擎需写例外）；版本坑：`Trail3D` 4.8+、`:=` 对 Variant 容器 Parse Error、GL SubViewport `hint_depth_texture` 可能恒 0、Forward+ `CompositorEffect` 不可用 → 自算光照 fallback（R17） | CLAUDE.md、playbook §0.1、game-tech §3、R17 | designer / engineer / artist |
| 13 | **失败可续跑**：result 写「最后状态/已落盘文件/可复现命令/残留/下一步」；**failed ≠ 无产物** | playbook §1.5 | 全部 |
| 14 | **GTL 版本化**：S1–S8、无用户可感知 delta 不算版本；体验分 6 维（乐趣 20/清晰 15/新鲜 20/深度 15/完成度 15/再玩 15）+ `Δ≥+0.5` 正反馈；streak≥2 → 红队 + 用户 pivot/iterate/stop；反刷分（rubric 冻结、append-only、单主假设） | GTL §0、§4；experience 2026-12-19-game-team-loop | 全部（market-researcher / red-team 为主） |
| 15 | **玩法创新流程**：2–3 体验支柱 + 1 核心动词 + 三层循环；≥20 发散（3 方法）；五项评分（novelty/depth/clarity/feasibility/audience）与门槛；top3 一页 brief + 可证伪假设 + kill；taste 否决 ≥5；playtest 5 人 ×2 轮 | `game-designer.md`、`gameplay-innovation` skill、`docs/design/` | designer |
| 16 | **美术**：目标尺寸优先（100%/25%/纯黑剪影，再看 4×）；9 维 rubric + 1–10 锚点；P0–P2 五段式（问题→证据→根因→改法参数→验收）；must-keep；before/after 同机位；WCAG（小字 ≥4.5、点击 ≥32px）；外部资产准入（轴心/线宽过滤/许可） | `game-art-director.md`、`art-agent-prompt-pack.md`、AD §6/§9 | AD / artist |
| 17 | **QA**：可复现命令 + 复现步骤 + 期望/实际 + 日志；PASS/FAIL/BLOCKED；写明未覆盖范围；QA 可加测试脚本但注明；独立小探针先于大 harness | `game-qa-lead.md`、experience cultivation-qa | QA / red-team |
| 18 | **来源对照文档强制**：每个复刻工程维护 `docs/复刻来源与效果对照.md`（来源/原效果/我们的实现/差异/边界） | playbook §1.7 | designer / AD |
| 19 | **经验沉淀**：每个任务写 `docs/experience/YYYY-MM-DD-*.md` 短条目；写回原项目 `docs/`（TECH/迭代记录/README）；不另起孤岛 | CLAUDE.md 规则 9、experience rattle/valley-life | 全部 |
| 20 | **Tripo / 3D 管线**：原创参考图 → Tripo 图生3D → Blender 清理/重拓扑/UV/绑骨/toon → GLB/VRM；`TRIPO_API_KEY` 只走 env / team secret，禁止入库/日志/截图；禁用参考游戏/IP 图作输入 | CLAUDE.md 规则 10、`game-artist.md` | artist |
| 21 | **具体事故教训**：夜景截图至少等 90 帧 @60；sun/spec uniform 传能量/夜因子不传 bool；新增中文文案要重跑字体子集；VFX 尺寸上限（1080 竖屏 0.5–0.8×）；对象池「当前活跃列表」不要复用「全量池」；截图时机要躲状态窗口 | experience valley-life / cultivation / pixel-spring | artist / engineer / QA |
| 22 | **交付链**：`commit_paths` 覆盖项目+计划+QA+媒体；`git_publisher` 本地 commit（`local_committed`）；result 末行 `关键 skills / 工具：...`；cc-connect 媒体 1–3 个；同步 `game_task` | CLAUDE.md、`task-routing.md`、playbook §7.7/7.8 | 全部 |

---

## 5. 推荐选型：角色映射表

> 动作定义：**采用并改编** = 作为该角色的主要外部结构/方法来源，中文重写并合并我们的门禁；**参考结构** = 借小节骨架/模板，不搬内容；**参考方法** = 借个别条款/立场；**不用** = 明确不拿。**所有外部文件都不原样复制**。

| 我们的角色（名称冻结） | 外部候选（文件路径 + 字节） | 一句话评价 | 建议动作 |
| --- | --- | --- | --- |
| **`game-designer`**（策划） | `agency-agents` `game-development/game-designer.md`（8,433 B）<br>`agency-agents-zh` `game-development/game-designer.md`（7,575 B）<br>`agency-agents` `game-development/economy-designer.md`（8,844 B）<br>`agency-agents` `product/product-manager.md`（22,687 B） | 8 段骨架 + Core Loop/Mechanic Spec/Onboarding/Economy 模板最接近；zh 版术语可用；economy 只按需；PM 太大且偏 SaaS | **参考结构 + 改编**（主：`game-designer.md`；zh 对术语；economy/PM 按需）<br>不用 PM 全文 |
| **`game-engineer`**（全栈程序） | `agency-agents` `game-development/godot/godot-gameplay-scripter.md`（**15,724 B**）<br>`agency-agents` `game-development/godot/godot-shader-developer.md`（13,493 B）<br>`wshobson` `plugins/game-development/skills/godot-gdscript-patterns/SKILL.md`（2,157 B）<br>`VoltAgent` `categories/07-specialized-domains/game-developer.md`（6,431 B） | Godot 4 类型/信号/组合/autoload/Resource 规则质量最高；shader 规则可借但示例是 Forward+；wshobson 的 skill 与已有 vendor 重叠；VoltAgent 太泛 | **采用并改编**（主：`godot-gameplay-scripter.md`；次：`godot-shader-developer.md` 规则）<br>不用 wshobson skill / VoltAgent |
| **`game-qa-lead`**（QA） | `agency-agents` `testing/testing-evidence-collector.md`（**8,910 B**）<br>`agency-agents` `testing/testing-reality-checker.md`（10,854 B）<br>`agency-agents` `testing/testing-performance-benchmarker.md`（13,674 B）<br>`wshobson` `plugins/ship-mate/agents/qa-tester.md`（5,732 B）<br>`VoltAgent` `categories/04-quality-security/ui-ux-tester.md`（6,946 B） | Evidence Collector 的证据心态 + 自动失败触发器最契合；Reality Checker 的默认怀疑可作放行立场；性能/验收表各借一段 | **采用并改编**（主：`evidence-collector.md`；次：`reality-checker.md` 立场 + `ship-mate` 边界/验收表）<br>参考：performance-benchmarker、ui-ux-tester（受挫用户走查） |
| **`game-art-director`**（美术总监） | `agency-agents` `design/design-ui-finish-gate-reviewer.md`（**8,988 B**）<br>`agency-agents` `design/design-ui-designer.md`（13,436 B）<br>`agency-agents` `game-development/technical-artist.md`（11,390 B）<br>`VoltAgent` `categories/01-core-development/ui-designer.md`（5,048 B） | Finish-Gate 的 Design Contract + PASS/HOLD + Evidence before Opinion 与我们的 rubric/P0 天然互补；UI designer 偏 Web；VoltAgent 太薄 | **采用并改编**（外部主：`design-ui-finish-gate-reviewer.md`，去掉 `services`）<br>参考：technical-artist 的预算表/交接协议<br>不用 VoltAgent |
| **`game-artist`**（美术/TA） | `agency-agents` `game-development/technical-artist.md`（**11,390 B**）<br>`agency-agents` `game-development/godot/godot-shader-developer.md`（13,493 B）<br>`agency-agents` `design/design-ui-designer.md`（13,436 B） | Technical Artist 的预算表/交接协议/VFX 审计骨架可用（数值改 2D/Godot）；shader 规则可借；UI Designer 借 token 段 | **采用并改编**（结构：`technical-artist.md` + `design-ui-designer.md` 的 token 段；方法：`godot-shader-developer.md` 规则；去 Unity/HLSL/BC7 示例） |
| **`game-red-team`**（红队） | `agency-agents` `testing/testing-reality-checker.md`（10,854 B）<br>`agency-agents` `testing/testing-evidence-collector.md`（8,910 B）<br>`agency-agents` `security/security-ai-generated-code-auditor.md`（17,126 B）<br>`wshobson` `plugins/agent-teams/agents/team-reviewer.md`（3,457 B）+ `multi-reviewer-patterns` | Reality Checker 的「默认 NEEDS WORK / 完美分=红旗」+ AI-code auditor 的「假设为 demo 抄近路」立场 → 红队心态；其他只借去重/严重度 | **采用并改编**（立场/结构：`reality-checker.md`；条款：`evidence-collector.md` 自动失败 + `security-ai-generated-code-auditor.md` 立场）<br>参考：team-reviewer 去重/严重度 |
| **`game-market-researcher`**（新，GTL T-004） | `agency-agents` `product/product-trend-researcher.md`（**10,493 B**）<br>`agency-agents` `product/product-feedback-synthesizer.md`（7,271 B）<br>`agency-agents` `design/design-ux-researcher.md`（13,030 B）<br>`agency-agents` `research/research-synthesist.md`（**10,739 B**）<br>`VoltAgent` `categories/10-research-analysis/market-researcher.md`（6,758 B）/ `competitive-analyst.md`（6,914 B） | 四个外部文件恰好拼出「品类趋势 + 差评痛点 + 用户画像/可用性 + 来源证据权重」；VoltAgent 提供框架名词；注意删 SaaS 工具清单与不可验证指标 | **采用并改编**（主：`product-trend-researcher.md` + `research-synthesist.md`；次：`product-feedback-synthesizer.md` + `design-ux-researcher.md`）<br>参考：VoltAgent market/competitive |
| **编排 / 项目管理**（不是独立 agent；`task_dispatcher.py` + `game_team_loop.py` + 主 Agent） | `agency-agents` `specialized/agents-orchestrator.md`（15,725 B）<br>`project-management/*`（7 个）<br>`strategy/coordination/handoff-templates.md`（10,073 B）<br>`VoltAgent` `09-meta-orchestration/*`（13 个） | LLM 编排者会与我们的确定性调度/路由冲突；handoff 模板字段可参考；VoltAgent 的「不虚构运行时指标」诚实条款可用 | **不用** LLM 编排者/PM 角色<br>**参考** handoff 字段与 honesty rules（写入 GTL §1.5 / 全部 agent 的规则） |
| **不用的部门/角色** | `marketing/*`、`sales/*`、`finance/*`、`paid-media/*`、`support/*`、`specialized/*`（除 orchestrator 参考）、`game-audio-engineer`、`narrative-designer`（按需）、Unity/Unreal/Roblox/Blender 角色、`hesreallyhim/awesome-claude-code` | 与当前游戏团队目标无关、引擎不匹配或许可不允许 | **不用** |

### 5.1 被拒候选与理由（避免 T-006 误拿）

| 候选 | 拒绝理由 |
| --- | --- |
| `agency-agents` `specialized/agents-orchestrator.md` | 它会「spawn/等待子 agent」并假设能自主跑流水线；我们的并行/门禁/状态机是 `task_dispatcher.py` + `game_team_loop.py` 的确定性职责，主 Agent 只路由 |
| `agency-agents` `product/product-manager.md`（22.7 KB） | 体量大、SaaS PRD/RICE 导向；只把 `Problem / Goals / Non-Goals` 借给 designer |
| `agency-agents` Unity / Unreal / Roblox / Blender 角色 | 引擎不匹配（我们默认 Godot 4.6 GL Compatibility） |
| `wshobson` `plugins/game-development/agents/unity-developer.md` | Unity 6 LTS/URP/HDRP；`model: opus` 与 dispatcher 冲突 |
| `VoltAgent` 绝大多数 | `Query context manager` 本机不存在；`model: sonnet/haiku`；固定模板；Web 全栈取向 |
| `hesreallyhim/awesome-claude-code` | CC BY-NC-ND 4.0；是清单不是 agent；不复制 |
| `agency-agents` 的 `services:` 字段、`marketing-*` sponsor 链接 | 第三方/赞助服务 URL，引入依赖与漂移 |

---

## 6. 推荐的「我们的 agent 文件模板」

### 6.1 frontmatter（Claude Code + dispatcher 兼容）

```yaml
---
name: game-xxx                       # 必须 = 文件名 slug（ASCII）；dispatcher: claude -p --agent <name>
description: 一句话中文：角色 + 主要职责 + 何时用（触发词）
tools: Read, Grep, Glob, Bash, Write   # 最小权限：按角色裁剪（见 §7 表）
---
```

- **不要** `model:`（dispatcher 单独传 `--model deepseek-flash`）；**不要** `services:`；`emoji/color/vibe` 可不加（若要加，仅装饰，不影响解析——但 `description` 含冒号要加引号或改写，避免 YAML 解析失败）。【提案】
- 现有 6 个 agent 的 `tools` 权限保持不变（T-006 只做最小扩展，如 `game-market-researcher` 用 `Read, Grep, Glob, WebSearch, WebFetch, Write`，与 GTL §1.2 一致）。

### 6.2 正文 10 节骨架（对齐外部 + 我们的门禁）

```markdown
# <角色中文名>（<English role>）

## 0. 一句话身份
<角色 + 立场，2 行；只写对工作有影响的"人设"，不写 10 年老兵式吹嘘>

## 1. 身份与记忆（Identity & Memory）
- 角色：…
- 性格/立场：…（例：默认怀疑、先看真实画面、证据优先）
- 记忆：本仓库哪些错题/经验你会主动调用（引用 docs/experience/ 与 game-tech/ 的路径，不复述内容）
- 经验边界：不假设固定项目/引擎/题材；来自 task JSON / context_paths

## 2. 核心使命（Core Mission）
- 3–5 条「做到什么算完成」

## 3. 边界：做 / 不做 / 文件所有权（我们专属）
- 做：…
- 不做：…（不写代码/不做独立评审/不签别人的字…）
- 文件所有权：R/W 哪些路径；并行先声明；只读哪些
- 独立性：谁签字；你不给自己签…

## 4. 上下文与输入（Context & Inputs）
- 先读（按任务裁剪）：`docs/workflows/game-replication-playbook.md`、`docs/workflows/game-team-loop.md`、
  `game-tech/INDEX.md`、`game-assets/MANIFEST.json`、`docs/design/…`、上一步 `<stage>.md/.json`
- 缺输入写 `NOT ASSESSED` 并列出缺什么；不靠猜

## 5. 核心规则（Critical Rules）
- 证据：E0/E1/E2…；真实 GPU 截图；不编造数值；【事实/推断/提案】
- 复用：先查 game-tech（tech_refs）/ game-assets（asset_ids）/ gamedev-router；不复用写理由
- 许可/IP：参考帧 /tmp；不复制角色/UI/素材/商标；外部资产先核许可
- fail-closed：P0 一票否决 / 阈值…
- 其他硬规则（角色相关）

## 6. 工作流（Workflow）
1. …（读输入 → 计划 3–6 步（每步验证）→ 执行 → 自测 → 交付）
2. 对应 GTL stage（如 S5_qa）与 gate json 字段

## 7. 交付物标准（Deliverables）
- 写入路径：`<proj>/docs/team/<ver>/S?_*.md/.json`（gate json 最小字段：…）
- 报告结构（结论 → 证据 → 问题/指标 → 风险 → 未覆盖/未解决）
- 媒体：1–3 张真实截图 + GIF/MP4（README「效果展示」相对路径；cc-connect 发 1–3 个）
- result 末行：`关键 skills / 工具：...`

## 8. 成功指标（Success Metrics）
- 可测：…（如 QA PASS 且 P0=0；P95 ≤33.3ms；每 P0 有 before/after + 参数 + 验收）

## 9. 沟通风格（Communication Style）
- 中文；结论先行；先列失败项/风险；【事实】【推断】【提案】；
- 不写"更好看/更精致"；每个判断带证据或参数；引用给来源+日期+许可

## 10. 自检清单与交接（Checklist & Handoff）
- [ ] …（6–10 条，对应本角色的门禁）
- 交接：下一棒是谁、交什么文件、哪些未解决项
```

**预算**：正文 **4–8 KB**（硬上限 10 KB）；模板/长清单放 `docs/templates/`、`game-tech/templates/`、playbook，agent 只写路径。外部的好句子可以**改写**进去，但不要整段复制代码/表格。

### 6.3 外部节 → 我们的节 映射

| 外部（agency-agents） | 我们的节 | 处理 |
| --- | --- | --- |
| `🧠 Your Identity & Memory` | `1 身份与记忆` | 保留 4 行（Role/Personality/Memory/Experience），删「你做过 RPG/平台跳跃」式泛经历 |
| `🎯 Your Core Mission` | `2 核心使命` | 改写为 3–5 条可验收产出 |
| `🚨 Critical Rules You Must Follow` | `5 核心规则` + `3 边界` | 外部的规则只留引擎/方法通则；我们的证据/许可/fail-closed/角色边界盖过它 |
| `📋 Your Technical Deliverables` | `7 交付物标准` | 借 Core Loop / Mechanic Spec / 预算表 / Handoff / 报告骨架；删大段示例代码 |
| `🔄 Your Workflow Process` | `6 工作流` | 结合 GTL S-stage 与我们的命令 |
| `💭 Your Communication Style` | `9 沟通风格` | 借「lead with player experience / document assumptions / quantify feel」写法 |
| `🎯 Your Success Metrics` | `8 成功指标` | 把外部不可验证指标（80% accuracy、A+）改成我们的硬阈值 |
| `🚀 Advanced Capabilities` | 不放或节选 1–2 条 | 先进但长的内容挪到 `docs/design/` / `game-tech/`，不放 agent |
| （外部没有） | `3 边界/文件所有权`、`4 上下文与输入`、`10 自检与交接` | **我们专属**：角色不越界、context_paths、handoff/gate json、result 末行 |

---

## 7. 每个 agent 的整合要点（T-20261219-006 执行清单）

> 每个角色：保留什么 / 从外部拿什么 / 补我们的什么 / 删什么 / 目标体积。**agent 名称、`description` 触发语义、`tools` 权限不变**（除新增角色）。

### 7.1 `game-designer`（目标 6–8 KB；保留 9,471 B 的核心方法论，压缩重复）

- **保留**：§1 玩法创新工作流（体验支柱/核心动词/三层循环；≥20 发散 3 方法；五项评分与门槛；top3 brief 字段；taste 否决 ≥5；playtest 5 人×2 轮；kill 条件；IP 边界；不自我批准）、评审 6 问、自检。
- **从外部拿**（`agency-agents` `game-development/game-designer.md`，8,433 B，MIT）：
  - 8 段骨架：加 `## 1 身份与记忆 / ## 2 核心使命 / ## 5 核心规则 / ## 7 交付物标准 / ## 8 成功指标 / ## 9 沟通风格`。
  - 交付物模板：**Core Loop 文档**（Moment-to-Moment 0–30 s / Session 5–30 min / Long-Term）、**Mechanic Spec**（Purpose / Player Fantasy / Input / Output / Success Condition / Failure State / Edge Cases / Tuning Levers / Dependencies）、**Onboarding Checklist**（30 秒内引入核心动词、首次成功必达、安全情境教新机制、首局结束留钩子）、**Economy Balance 表**（可选）。
  - 约定：`[PLACEHOLDER]` 标注未验证数值；「定义 broken 再开始 playtest」；沟通风格三句（lead with player experience / document assumptions / quantify feel）。
  - 来自 `product-manager.md`：brief 里加 `Problem / Goals / Non-Goals` 三段。
  - 中文术语从 `agency-agents-zh` `game-designer.md` 对齐（「核心使命」「关键规则」等）。
- **补我们的**：GTL `S2_design.md/.json` 契约（≥20 ideas、五项评分、**1 个主假设**、验收、kill、`visual_delta`、`tech_refs`）；输入清单（`game-team-loop.md`、`docs/design/gameplay-innovation-*.md`、taste 否决清单、上版 VERSION）；`game-tech/INDEX.md` 复用；`docs/复刻来源与效果对照.md` 要求；`【事实/推断/提案】`；`关键 skills / 工具` 末行；handoff 到 AD/engineer/QA。
- **删除/避免**：外部人设「you've shipped … across genres」、F2P whale/dolphin 变现段（不是我们当前范围）、`Advanced Capabilities` 全段。

### 7.2 `game-engineer`（目标 6–8 KB；当前 2,082 B，改动最大）

- **删除**：全部《废墟花园》/`godot-garden/` 项目硬编码（§产品上下文、`garden_*.gd`、`probe_patrol.gd` 等）；改为「项目路径/引擎版本/目标平台/命令来自 task JSON 与 `context_paths`」。
- **从外部拿**（主：`agency-agents` `game-development/godot/godot-gameplay-scripter.md` 15,724 B，MIT）：
  - 静态类型 GDScript（typed signals + 注释规范、Typed Array、显式类型——**结合我们的坑**：`:=` 对 Variant 容器会 Parse Error，先 `--headless --editor --quit`）；
  - 组合优于继承（composition-based player）、node composition、autoload 规则（只放跨场景事件；不滥用 `get_node("/root/...")`）、Resource-based data、scene tree 生命周期（`_ready`/`_exit_tree`）、safe node access（`is_instance_valid`/`has_method`）；
  - 信号命名与 EventBus 约定。
  - 次：`godot/godot-shader-developer.md` 的 **Renderer Compatibility / Performance Standards** 规则 → 改写为 Godot 4.6 **GL Compatibility** 版（不搬 `CompositorEffect` Forward+ 示例；引用我们 `game-tech` R17 的 GL 十层光照 fallback、`hint_depth_texture` 恒 0 坑）。
- **补我们的**：身份/使命/边界/文件所有权（视觉文件归 artist）；`E0/E1/E2`；自测命令模板（`godot --path <proj> --headless --quit-after 600`、smoke、真实 GPU probe）；性能口径（P50/P95/P99/dc/loadavg、fresh 进程、重场景最后跑、固定逻辑步长、UI/HUD off 对照）；`tech_refs` 先查 `game-tech/INDEX.md` + G7 抽取；`asset_ids`/`import_asset.py`；README 效果展示 + 媒体；commit_paths/sync；GTL `S4_engineer.md/.json`；`关键 skills / 工具`；`gamedev-router` 选 2–3 skill；版本表（`Trail3D` 4.8+、GL Compatibility 默认）。
- **删除/避免**：C# 整合段（我们纯 GDScript）；外部过细的示例代码块（改为引用 `.claude/skills/godot-gdscript`）。

### 7.3 `game-qa-lead`（目标 6–8 KB；当前 2,102 B）

- **删除**：《废墟花园》/`godot-garden/` 硬编码与旧路径；改为泛化命令模板（`<proj>` 由 task 指定）。
- **从外部拿**（主：`testing/testing-evidence-collector.md` 8,910 B；次：`testing/testing-reality-checker.md` 10,854 B；`wshobson` `ship-mate/agents/qa-tester.md` 5,732 B）：
  - 心态：「Screenshots don't lie / default to finding issues / prove everything」；**截图只证状态，行为要有断言/记录**；「零问题无范围、无 rubric 的分数、无图证据」= 自动红旗；
  - 流程：先跑真实命令/截图 → 看证据 → 交互/流程走查 → 报告；「reality check commands always run first」；
  - Reality Checker：**默认 NEEDS WORK**；完美分=红旗；逐条核对前一份报告与真实文件/输出/JSON；
  - Ship-mate：Strict Boundaries（只测不改生产代码）、Acceptance Criteria Results 表（逐条 PASS/FAIL）、Bug 严重度；
  - `ui-ux-tester.md`：「扮演受挫用户走真实流程」一条（用于人工/交互走查）。
- **补我们的**：**E0/E1/E2 三层证据定义**；门禁 G1–G5 与 fail-closed（P0 红 → 整体 REJECT）；真实 GPU 截图 + 同机位 before/after + 25%/剪影；性能口径（P95/P99/dc/loadavg/fresh/重场景最后/截图 FPS 不算数）；PASS/FAIL/BLOCKED + 复现步骤/期望-实际/日志片段；**未覆盖范围**必须写；QA 可加测试探针但注明；不改游戏逻辑；GTL `S5_qa.md/.json`（`gate.checks[]` 示例）；`tech_refs` 复用检查；README/效果展示/commit_paths 检查；`关键 skills / 工具`。
- **删除/避免**：Playwright/Laravel/`qa-playwright-capture.sh`/dark-mode accordion 等 Web 示例；`A+`/「luxury」措辞。

### 7.4 `game-art-director`（目标 7–9 KB；当前 7,865 B 已强，增量改）

- **保留**：§1–§10（9 维 rubric、锚点、P0–P2 五段式、证据工具箱、参数工具箱、输出格式、研究规范、硬门槛、反模式）。
- **从外部拿**（`design/design-ui-finish-gate-reviewer.md` 8,988 B，MIT；`game-development/technical-artist.md` 11,390 B）：
  - **Design Contract**（S3a 美术 brief 即合同）：产品/玩家、最高频流程、领域对象、**主动选择的视觉决策**（密度/层级/节奏/材质/交互）、**禁止的通用默认**、可观察的验收条件；
  - **Evidence Before Opinion**：不许无证据地说 "clean/premium/modern"；
  - **Finish Gate 表**（S6 复评）：`PASS / HOLD（REJECT）` + `Evidence / Required before PASS / Keep / PASS criteria`；
  - Technical Artist：Asset Budget Spec（改为 2D 版：贴图尺寸上限、draw call 预算、同屏 VFX 粒子上限、atlas 规则）；Asset Handoff Protocol（in-engine 评审、不改 DCC 预览签字）。
- **补我们的**：Identity/Mission/Critical Rules/Deliverables/Workflow/Communication Style/Success Metrics 外壳（压缩映射到现有 §0–§10）；明写**真实 GPU 截图**；**must-keep 逐视图**检查；「单一决策人」；GTL `S3a_art_brief.*` / `S6_art_review.*` + gate json（加权分、verdict、P0 数）；输入加 `game-team-loop.md`、`game-assets/MANIFEST.json`、`game-tech/INDEX.md`；`关键 skills / 工具` + handoff（→ artist / engineer；REJECT 回退仅到实现/美术）；保持只读（不改代码/资产）。
- **删除/避免**：`services: uizze.com`；Web/mobile 界面专用措辞（本轮是游戏美术评审，UI 段可保留但去掉 Web 组件化说法）。

### 7.5 `game-artist`（目标 5–7 KB；当前 3,079 B）

- **保留**：角色边界（不做玩法/不自评/不做 QA）、文件所有权、Tripo 3D 管线与 key 规则、真实 GPU 自检、before/after、媒体 1–3、输出。
- **从外部拿**（`technical-artist.md` 11,390 B；`godot-shader-developer.md`；`design-ui-designer.md`）：
  - **Asset Budget Spec**（2D 版：角色/道具/UI sprite 尺寸、atlas、draw call、VFX 同屏粒子上限、纹理最大边）；
  - **Asset Handoff Protocol**（资产在目标光照/目标尺寸下入引擎评审才算过；坏 UV/轴心/过滤在导入时拦住；不改别人的文件）；
  - **VFX Performance Audit Checklist**（同屏、叠加层、overdraw）；
  - **Shader 规则**（Godot shading language 2D CanvasItem / Spatial；mobile-safe 变体；性能审计）；
  - UI Designer 的 token 概念（主/辅/点缀色 + 字号阶梯 + 间距）+ 无障碍（对比度/点击区）。
- **补我们的**：10 节模板；`skills` 复用（`gamedev-router` → `create-game-assets` / `game-ui-ux` / `godot-shaders` 等）；`asset_ids`/`game-assets/MANIFEST.json`/`import_asset.py`；事故教训（GL shader fallback R17、`sun_energy` 不传 bool、夜景等 90 帧、字体子集重建、VFX 尺寸 0.5–0.8×、截图躲状态窗口）；`tech_refs`（R15/R16/R17…）；GTL `S3b_art.md/.json`；`关键 skills / 工具` + handoff（→ engineer / QA / AD）；许可（不复制参考素材；Tripo 输入原创）。
- **删除/避免**：Unity/HLSL/BC7/ASTC/LOD0–3 的硬性数值（改为「3D 项目按需」或挪到 `game-tech`）；`Advanced Capabilities` 长代码。

### 7.6 `game-red-team`（目标 4–6 KB；当前 2,150 B）

- **删除**：《废墟花园》/`godot-garden/`/`docs/agency/<cycle>/06-red-team.md` 硬编码路径；改为由 task 指定输出路径（默认 `<proj>/docs/team/<ver>/S0_red_team.md/.json`）。
- **从外部拿**（`testing/testing-reality-checker.md` 10,854 B；`security/security-ai-generated-code-auditor.md` 17,126 B；`testing/testing-evidence-collector.md`）：
  - 默认立场：**NEEDS WORK**；完美分/「零问题」= 红旗；交叉核对每个断言与真实文件/截图/JSON（不采信上一份报告）；
  - 「假设实现者/助手为演示优化、在生产（或外放）上抄了近路」；
  - **Read-only by default**；证据优先于断言；scan → triage → fix → rescan 的闭环意识；
  - 自动失败触发器（无覆盖范围、无 rubric 分数、截图早于代码…）。
  - 可选：team-reviewer 的严重度校准 / 同一 file:line 合并去重。
- **补我们的**：结构化 Identity/Mission/Rules/Workflow/Deliverables/Success Metrics/Communication Style；**时机：在 QA 与美术复评签字之后**；6 个攻击面（视觉/证据/性能/逻辑回归/许可/文档）保留并配上真实命令；**GTL 反刷分 7 项**（rubric 冻结、append-only、永远对比上一版、单主假设、无感知 delta 不算版本、改口径/换基线、重复计分）；每条问题统一格式（严重度 → 证据（命令/输出/截图）→ 期望 vs 实际 → 影响 → 最小修复建议）；至少复现 3 条、找不到写「未发现」+ 覆盖范围；不改代码/资产；`S0_red_team.md/.json`；`关键 skills / 工具`。
- **删除/避免**：CWE/Supabase RLS/prompt-injection 等 Web 安全内容（与游戏演示无关；若做 Web/联网功能再按需参考）。

### 7.7 `game-market-researcher`（新角色；目标 6–8 KB；与 T-20261219-004 对齐）

- **规格来源**：`docs/workflows/game-team-loop.md` §1.2（frontmatter、分工边界、输入/输出、`S1_market.*`、`S7_player_review.*`、不做什么、文件所有权、交接契约）。
- **从外部拿**：
  - `product/product-trend-researcher.md`（结构：Identity & Role / Core Capabilities / Decision Framework / Research Methodologies / Insight Delivery）→ 品类版图、top 游戏、趋势/机会评估；**删** SEMrush/Ahrefs/专利/投资等 SaaS 工具清单。
  - `research/research-synthesist.md`（来源评估表、引用溯源、证据权重、置信度）→ 每条痛点/机会必须带**来源 + URL + 日期**；同一来源多处转载只算 1 条证据（`A hundred citations …` 短引用精神）。
  - `product/product-feedback-synthesizer.md` → 差评痛点 Top N（原话摘录 + 来源 + 日期）+ 定量优先级。
  - `design/design-ux-researcher.md` → 2–3 人设 + 5 人 playtest/可用性协议（GTL S7 的 5 类模拟玩家明确标【模拟】）。
  - `VoltAgent` `market-researcher.md` / `competitive-analyst.md` → 框架名词（市场规模/竞争格局），不照搬。
- **补我们的**：GTL 体验分 6 维 + delta；`Δ≥+0.5` 正反馈判定；不伪造真人试玩/评论原话；只借抽象结构、不复制竞品素材/界面/文案/数值表达；不做设计规格、不做 QA/AD 放行；`tools: Read, Grep, Glob, WebSearch, WebFetch, Write`；交接（机会清单 → designer；体验分/backlog → 看板/下一版）；`关键 skills / 工具`。
- **依赖提示**：T-20261219-004 已于 2026-12-19 17:34 落地 `.claude/agents/game-market-researcher.md`（**9,589 B**，沿旧 6 个风格，S1/S7 规格与 gate 已对齐 GTL §1.2）。T-006 直接在该文件上按统一 10 节模板升级并合并本节外部方法（保留其 S1/S7 输出契约与 gate 字段），不要重写另一份；若文件不存在才按 GTL §1.2 + 本节新建。

### 7.8 全体通用（所有 7 个 agent 都加）

- 头部必读路径（按角色裁剪）：`docs/workflows/game-replication-playbook.md`、`docs/workflows/game-team-loop.md`、`game-tech/INDEX.md`、`game-assets/MANIFEST.json`、`docs/design/`、`docs/experience/` 相关条目。
- 规则：不编造 / 【事实】【推断】【提案】 / 不复制参考素材 / 参考帧 `/tmp` / `关键 skills / 工具：...` 末行 / 结果写回原项目 `docs/` / `commit_paths` 声明 / 失败续跑五段式。
- 交接：下一步是谁、交哪些文件、未解决项；gate json 最小字段。
- 文件底部署名（若改写/引用了外部段落）：`<!-- 结构参考：msitarzewski/agency-agents (MIT, © 2025 AgentLand Contributors) <path>；中文改写与整合，未逐字复制原文。 -->`；若没有实质引用则只在 CREDITS 致谢。

---

## 8. 许可与署名做法

### 8.1 来源与许可（2026-12-19 核对）

| 来源 | License | 版权行（原文） | 可用方式 | 义务 |
| --- | --- | --- | --- | --- |
| `msitarzewski/agency-agents` | MIT | `Copyright (c) 2025 AgentLand Contributors` | 借结构/方法；可短引用；可改编 | 若复制/改写实质部分：保留版权 + MIT 许可声明；CREDITS 记录 URL/commit/文件 |
| `jnMetaCode/agency-agents-zh` | MIT | `Copyright (c) 2025 Michael Sitarzewski (original English version)` + `Copyright (c) 2026 jnMetaCode (Chinese translation and localization)` | 中文措辞参考；短引用 | 同上（两份版权行都保留） |
| `wshobson/agents` | MIT | `Copyright (c) 2024 Seth Hobson` | 少量模式参考/短引用 | 同上 |
| `VoltAgent/awesome-claude-code-subagents` | MIT | `Copyright (c) 2025 VoltAgent` | 少量条款参考/短引用 | 同上 |
| `hesreallyhim/awesome-claude-code` | **CC BY-NC-ND 4.0** | `© 2026 hesreallyhim` | **不复制、不改写、不 vendor**；仅 URL 索引 | 无（不使用） |
| `awesome-gamedev-agent-skills`（已 vendor） | Apache-2.0 | 见 `third_party/.../NOTICE` | 已在库内（24 激活） | 已保留 LICENSE/NOTICE（见 `game-dev-skill-router.md`） |

### 8.2 本次做法（已执行）

- 本文只做**短引用**（每处 ≤2 行，逐条标注 库/路径/MIT 版权），未整段转录；外部文件只读入 `/tmp`，**未入库、未 vendor**。
- 新建 `docs/agent-library-survey/CREDITS.md`：列出来源 URL、commit SHA、访问日期、版权行、许可原文/链接、本文引用的短句清单、以及未来 T-006 若引用外部段落时的署名模板。
- T-006 建议：每个改写的 agent 文件末尾加一行 HTML 注释（来源 + MIT + 「中文改写」）；若某段几乎照搬外部措辞，则该段旁标 `[改编自 <path> (MIT)]`，并在 CREDITS 登记。

### 8.3 MIT 声明要点（CREDITS.md 需保留）

```text
MIT License — Copyright (c) 2025 AgentLand Contributors（msitarzewski/agency-agents）
Permission is hereby granted, free of charge, to any person obtaining a copy of this software ... subject to ... The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND ...
```

> 仅引用/借鉴结构且未复制原文时，法律上不触发 MIT 的「included in all copies」条款；但我们**仍主动署名**（CREDITS + 文件尾注释），并在 CREDITS 附完整 MIT 文本，避免争议。【提案】

---

## 9. 风险与对策

| # | 风险 | 具体表现 | 对策 |
| --- | --- | --- | --- |
| R1 | **体量 / 上下文成本** | 外部单文件 7–35 KB；283+328+199 个 agent；整库安装后每次 `--agent` 加载的定义变大；上下文与 token 成本上升 | 不整库安装；只改 7 个文件；每个 ≤8 KB（硬上限 10 KB）；长清单留共享文档；只引用路径；T-006 加体积检查 |
| R2 | **风格漂移** | 外部语气：「10+ years shipped…」「production-ready」「A+ / 98/100」「80% accuracy」，与我们的「证据三档 / fail-closed / 不编造」冲突 | 只保留 8 段骨架；身份/成功指标全部改写为可测阈值；保留红线：不写无证据断言；T-006 逐文件审查「删吹嘘句」 |
| R3 | **引擎/技术漂移** | 外部示例多为 Unity/Unreal/HLSL/BC7/ASTC/LOD0–3/Forward+ `CompositorEffect`/Playwright/Laravel/`Query context manager`/`model: sonnet`，与我们 **Godot 4.6 GL Compatibility + 纯 GDScript + 本地 probe** 冲突 | 删除或改写为 Godot 4.6 GL 版本；引用 `game-tech`（R15–R17 等）与 `.claude/skills/godot-*`；不引入 `model:`/`services:`/外部 MCP 假设 |
| R4 | **权限/越界漂移** | 外部 agent（UI designer / technical artist / orchestrator）会写代码/改文件/自主跑流水线；会破坏「一任务一角色、实现者不自审」 | 保留我们的 `tools` 最小权限；AD/QA/red-team 只读；编排留给 `task_dispatcher.py` + `game_team_loop.py`；不引入 LLM orchestrator |
| R5 | **中文适配** | `agency-agents-zh` 的 `name` 是中文、缺 `tools`、译文偶有滞后/精简；直接拿来会破坏 `--agent` | 中文版只作措辞参考；agent 文件由我们中文重写；`name` 必须 ASCII slug |
| R6 | **dispatcher 兼容** | `claude -p --agent <task.agent>`；若 `name` 改成 `Game Designer`/中文或 YAML 解析失败（description 含冒号未引号）→ 派发失败 | 名称冻结 7 个；frontmatter 校验（YAML 解析 + `name == filename stem` + `tools` 存在）；禁止 `model:`；T-006 加脚本校验 |
| R7 | **许可 / 第三方内容** | MIT 需保留版权+许可；`hesreallyhim` 是 CC BY-NC-ND；外部 `services:` 与赞助链接 | 不复制 CC BY-NC-ND；MIT 写 CREDITS + 文件尾署名 + 完整许可文本；删 `services:`/sponsor 链接 |
| R8 | **安全 / 不可信文本** | 第三方 agent 文本可能带外部 URL、`services`、脚本建议；其 `install.sh`/`npx` 未审计 | 只通过 API 读原文；不运行外部安装脚本；review 后改写；不加入外部 URL 触发动作 |
| R9 | **维护漂移 / 质量参差** | 上游更新快（agency-agents pushed 2026-12-03；303 open issues；28,924 forks）；`agency-agents-zh` 也有落后审计 | 记录 commit SHA（CREDITS）；不自动同步；需要时人工复审；只依赖少量文件 |
| R10 | **与现有 skills/tech 重叠** | `wshobson/godot-gdscript-patterns`、外部 Godot 教程 与 `.claude/skills/godot-*`、`game-tech` 重复 | agent 只写「先走 `gamedev-router` / 先查 `game-tech`」；不复制引擎教程；G7 抽取保持单一来源 |
| R11 | **与 GTL T-004 并发/依赖** | `game-market-researcher` 由 T-20261219-004 落地——调研收尾时已见 `.claude/agents/game-market-researcher.md`（9,589 B，17:34，旧结构）；T-006 若与 T-004 重叠可能互相覆盖 | T-006 依赖 T-004；开工先核对文件（存在则按 §7.7 升级并保留其 S1/S7/gate 契约；不存在则按 GTL §1.2 新建）；只改一份文件 |
| R12 | **过度设计 / 文件膨胀** | 10 节模板 + 所有经验都塞进去 → 每个 15 KB+、维护困难 | 每节 ≤8 行；重复内容只在一处（playbook/GTL）维护；agent 只引用；T-006 设 10 KB 上限与「删一个旧段才加一个新段」 |

---

## 10. 验证记录（本任务）

| 项 | 结果 |
| --- | --- |
| GitHub API 元数据 | 5 个库 + 2 个邻近库 star/fork/issues/license/created/pushed/commit 已取（§2，2026-12-19 CST） |
| 目录/数量 | `git/trees/main?recursive=1`：agency-agents 18 部门 283 agent；zh 22 部门 328（261+67）；wshobson 94 plugins / 199 agents / 186 skills / 103 commands；VoltAgent 182 agent `.md`（README 161+）；已用 `divisions.json` 交叉核对 283 |
| 原文采样 | `/tmp/aa_files/`（24 文件）、`/tmp/zh_files/`（11）、`/tmp/v_files/`（13）、`/tmp/w_files/`（8）；只读、未入库 |
| 本仓库现状 | 6 个 agent 字节数/结构逐读；收尾时发现 T-004 并行落地 `game-market-researcher.md`（9,589 B，17:34）已补读并纳入 §4.1/§7.7；playbook/GTL/game-tech/experience/design/task-routing/agent-routing/art prompt pack/skill router 已读 |
| 链接检查 | 本目录 README/HTML 的相对链接、`CREDITS.md`、截图与 `verification.json` 由脚本核验（见下） |
| 交互页自检 | `node docs/agent-library-survey/tools/verify_survey.js` → `shots/verification.json`：file:// 可开、0 console error/warning、0 page error、0 外部请求、1440 与 390 无横向溢出、筛选/自检/主题切换断言通过、截图 7 张 + `demo.gif` |
| 约束核对 | 未修改 `.claude/agents/`；未整库 vendor；未付费；短引用均标 MIT 版权与路径 |
| T-006 必做校验 | YAML 解析；`name == 文件名 stem`；7 个名称集合 = `{game-designer, game-engineer, game-qa-lead, game-art-director, game-artist, game-red-team, game-market-researcher}`；`tools` 字段存在；每个 ≤10 KB；相对路径链接存在；`CREDITS.md` 存在；无 `model:`/`services:` |

---

## 11. 来源（访问日期 2026-12-19 CST）

- `msitarzewski/agency-agents` — <https://github.com/msitarzewski/agency-agents>（commit `dca2ec4dfad6`）；关键文件：`README.md`、`CONTRIBUTING.md`、`LICENSE`、`divisions.json`、`game-development/game-designer.md`、`game-development/technical-artist.md`、`game-development/godot/godot-gameplay-scripter.md`、`game-development/godot/godot-shader-developer.md`、`testing/testing-evidence-collector.md`、`testing/testing-reality-checker.md`、`testing/testing-performance-benchmarker.md`、`design/design-ui-finish-gate-reviewer.md`、`design/design-ui-designer.md`、`design/design-ux-researcher.md`、`product/product-trend-researcher.md`、`product/product-feedback-synthesizer.md`、`product/product-manager.md`、`research/research-synthesist.md`、`security/security-ai-generated-code-auditor.md`、`specialized/agents-orchestrator.md`、`strategy/coordination/handoff-templates.md`、`strategy/runbooks/scenario-startup-mvp.md`、`integrations/claude-code/README.md`
- `jnMetaCode/agency-agents-zh` — <https://github.com/jnMetaCode/agency-agents-zh>（commit `4a84e211b225`）；`README.md`、`LICENSE`、`AGENT-LIST.md`、`CATALOG.md`、`UPSTREAM.md`、`UPSTREAM-AUDIT.md`、`game-development/game-designer.md` 等
- `wshobson/agents` — <https://github.com/wshobson/agents>（commit `ec7a90c03fcb`）；`README.md`、`LICENSE`、`plugins/game-development/`、`plugins/ship-mate/agents/qa-tester.md`、`plugins/agent-teams/agents/team-reviewer.md`、`plugins/agent-teams/skills/multi-reviewer-patterns/SKILL.md`、`plugins/ui-design/`、`plugins/review-agent-governance/README.md`、`plugins/startup-business-analyst/`
- `VoltAgent/awesome-claude-code-subagents` — <https://github.com/VoltAgent/awesome-claude-code-subagents>（commit `d58092ecba03`）；`README.md`、`LICENSE`、`categories/07-specialized-domains/game-developer.md`、`categories/04-quality-security/qa-expert.md`、`categories/08-business-product/ux-researcher.md`、`categories/09-meta-orchestration/agent-organizer.md`、`categories/10-research-analysis/market-researcher.md` 等
- `hesreallyhim/awesome-claude-code` — <https://github.com/hesreallyhim/awesome-claude-code>（commit `5fa460c3fc44`）；`LICENSE`、`README.md`
- `gamedev-skills/awesome-gamedev-agent-skills` — <https://github.com/gamedev-skills/awesome-gamedev-agent-skills>（本仓库 vendored commit `c6ca6c41c839`）；`docs/workflows/game-dev-skill-router.md`
- 本仓库内部：`docs/workflows/game-replication-playbook.md`、`docs/workflows/game-team-loop.md`、`docs/experience/*.md`、`game-tech/INDEX.md`、`docs/art-direction/art-agent-prompt-pack.md`、`docs/task-routing.md`、`docs/workflows/agent-routing.md`、`docs/design/`、`.claude/agents/*.md`、`CLAUDE.md`
- 短引用逐条见 `CREDITS.md`（MIT 版权行 + 文件路径 + 原句）。
