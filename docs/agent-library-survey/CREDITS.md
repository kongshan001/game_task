# CREDITS · 外部 Agent 库来源与许可

> 任务：T-20261219-005 · 访问日期：**2026-12-19（CST）**
> 用途：记录本调研（`docs/agent-library-survey/README.md`、`index.html`）以及后续 T-20261219-006 改写 `.claude/agents/*.md` 时参考/引用到的外部来源、commit SHA、版权与许可。
> 原则：**不整库 vendor；不复制 CC BY-NC-ND 内容；短引用逐条标注；若实质改写/引用外部段落，在文件尾加署名注释并在本文件登记。** 本目录只读了 `/tmp` 采样，未把任何外部文件复制进仓库。

---

## 1. 来源一览

| 仓库 | URL | 固定到 commit（main，2026-12-19） | License | 版权行 | 本仓库如何使用 |
| --- | --- | --- | --- | --- | --- |
| `msitarzewski/agency-agents` | <https://github.com/msitarzewski/agency-agents> | `dca2ec4dfad6`（2026-12-03，`Merge pull request #1345 …`） | MIT | `Copyright (c) 2025 AgentLand Contributors` | **主结构参考**：8 段 agent 模板 + 12 个角色文件的方法/条款（见 §3 短引用 + README §5/§7）；只读、中文重写 |
| `jnMetaCode/agency-agents-zh` | <https://github.com/jnMetaCode/agency-agents-zh> | `4a84e211b225`（2026-12-17，`docs: 更新 ModelGo 注册优惠文案`） | MIT | `Copyright (c) 2025 Michael Sitarzewski (original English version)` + `Copyright (c) 2026 jnMetaCode (Chinese translation and localization)` | **中文措辞参考**（术语对照：核心使命/关键规则/身份与记忆等）；不直接复制 |
| `wshobson/agents` | <https://github.com/wshobson/agents> | `ec7a90c03fcb`（2026-12-14） | MIT | `Copyright (c) 2024 Seth Hobson` | 少量模式参考：`plugins/ship-mate/agents/qa-tester.md`（边界 + acceptance criteria）、`plugins/agent-teams`（多维度评审去重/严重度校准）、`plugins/review-agent-governance`（人工审批思路） |
| `VoltAgent/awesome-claude-code-subagents` | <https://github.com/VoltAgent/awesome-claude-code-subagents> | `d58092ecba03`（2026-12-13） | MIT | `Copyright (c) 2025 VoltAgent` | 少量条款参考：`categories/09-meta-orchestration/agent-organizer.md`（只出计划不执行/不虚构运行时指标）；框架名词 |
| `hesreallyhim/awesome-claude-code` | <https://github.com/hesreallyhim/awesome-claude-code> | `5fa460c3fc44`（2026-12-19） | **CC BY-NC-ND 4.0** | `© 2026 hesreallyhim` | **未使用**（仅作索引入口提及 URL；不复制、不改写、不 vendor） |
| `gamedev-skills/awesome-gamedev-agent-skills`（已 vendor 到本仓库 `third_party/`） | <https://github.com/gamedev-skills/awesome-gamedev-agent-skills> | 本仓库固定 `c6ca6c41c839b68319ffc08430b99ab768debc32`（2026-11-12）；上游 main `47ad654288b1`（2026-12-18） | Apache-2.0 | 见 `third_party/awesome-gamedev-agent-skills/NOTICE` | **仓库既有资产**（79 skills / 激活 24 个）；本次未新增复制，只在方案中引用路径 |

> 注：`gamedev-skills/awesome-gamedev-agent-skills` 的 Apache-2.0 `LICENSE`/`NOTICE` 已在 `third_party/` 与 `.claude/skills/` 保留（见 `docs/workflows/game-dev-skill-router.md` §2）。

---

## 2. 本目录的引用类型声明

- **结构/方法借鉴（未复制原文）**：README 的模板骨架、角色映射、整合要点来自对外部文件结构和方法论的归纳，均为中文改写。
- **短引用（逐条列于 §3）**：每处 ≤ 2 行，标注 库 / 文件路径 / 版权 / 许可。
- **未复制**：外部 agent 的完整 prompt、代码示例、表格、长段落、`services:`/赞助链接、`hesreallyhim` 的任何内容。
- **未运行**：外部仓库的 `scripts/install.sh`、`convert.sh`、`npx skills add` 等；只用 GitHub API 读取原文。

---

## 3. 短引用清单（全部 MIT）

| # | 来源文件（库内路径） | 原句（短引用） | 版权 / 许可 |
| --- | --- | --- | --- |
| 1 | `agency-agents` `game-development/game-designer.md` | “Every economy variable (cost, reward, duration, cooldown) must have a rationale — no magic numbers” | © 2025 AgentLand Contributors · MIT |
| 2 | `agency-agents` `game-development/game-designer.md` | “Every system must answer: "What does the player feel? What decision are they making?"” | 同上 |
| 3 | `agency-agents` `game-development/godot/godot-gameplay-scripter.md` | “You enforce static typing, signal integrity, and clean scene composition — and you know exactly where GDScript 2.0 ends and C# must begin.” | 同上 |
| 4 | `agency-agents` `game-development/technical-artist.md` | “Every asset is reviewed in-engine under target lighting before approval — no approvals from DCC previews alone.” | 同上 |
| 5 | `agency-agents` `testing/testing-evidence-collector.md` | “Screenshots establish visual state; pair them with assertions, traces, or recorded outcomes to establish behavior” | 同上 |
| 6 | `agency-agents` `testing/testing-reality-checker.md` | “Treat "zero issues found" or perfect scores (A+, 98/100) from prior agents as a red flag, not a green light” | 同上 |
| 7 | `agency-agents` `design/design-ui-finish-gate-reviewer.md` | “Review the implemented screens, not only a design brief or component list” | 同上 |
| 8 | `agency-agents` `research/research-synthesist.md` | “A hundred citations pointing the same direction is still one piece of evidence if they all trace back to the same study” | 同上 |
| 9 | `agency-agents` `security/security-ai-generated-code-auditor.md` | “Assumes the assistant optimized for the demo, not production, and finds exactly where it cut the corner.” | 同上 |
| 10 | `agency-agents-zh` `game-development/game-designer.md` | “每个机制必须记录：目的、玩家体验目标、输入、输出、边界情况和失败状态” | © 2025 Michael Sitarzewski / © 2026 jnMetaCode · MIT |
| 11 | `agency-agents-zh` `game-development/game-designer.md` | “每个经济变量（成本、奖励、时长、冷却）都必须有依据——不允许拍脑袋的魔法数字” | 同上 |
| 12 | `wshobson/agents` `plugins/ship-mate/agents/qa-tester.md` | “You test against requirements — you do not modify production code.” | © 2024 Seth Hobson · MIT |
| 13 | `VoltAgent/awesome-claude-code-subagents` `categories/09-meta-orchestration/agent-organizer.md` | “You produce a plan document — you do not execute the work, spawn agents, or run a live runtime.” | © 2025 VoltAgent · MIT |

---

## 4. MIT License（标准许可文本，需随引用一并保留）

> 下列版权行替换为对应来源的版权行；许可正文相同（取自各仓库 `LICENSE`，2026-12-19 读取）。

```text
MIT License

Copyright (c) 2025 AgentLand Contributors
（或：Copyright (c) 2025 Michael Sitarzewski (original English version) + Copyright (c) 2026 jnMetaCode (Chinese translation and localization)）
（或：Copyright (c) 2024 Seth Hobson）
（或：Copyright (c) 2025 VoltAgent）

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 5. 给 T-20261219-006 的署名模板

**若某 agent 文件实质改写了某个外部文件的结构/段落**，在文件末尾加一行 HTML 注释（Markdown 不渲染、不影响 frontmatter）：

```markdown
<!-- 结构/方法参考：msitarzewski/agency-agents `game-development/godot/godot-gameplay-scripter.md`（MIT，© 2025 AgentLand Contributors，commit dca2ec4dfad6）；本文为中文改写并整合本仓库门禁，未逐字复制原文。 -->
```

若只是泛泛借鉴（没有对应到具体文件），在本文档登记即可；若逐字引用了短句，在句旁标 `（引自 <path>, MIT）` 并追加到 §3。

**T-006 完成后**：在 `CREDITS.md` 追加一节「T-20261219-006 落地记录」，逐条列出：agent 文件 → 参考的外部文件（路径 + commit + 版权行）→ 改写/引用类型（结构 / 方法 / 短引用）。

---

## 6. 不使用的许可提醒

- `hesreallyhim/awesome-claude-code`：**CC BY-NC-ND 4.0**——禁止商用、禁止派生（NoDerivatives）；本仓库不复制其任何文字/结构，只保留 URL。
- 外部 agent 文件中出现的第三方服务/赞助 URL（如 `services: uizze.com`、README 里的 sponsor 图/链接）：**不纳入**我们的 agent 或文档。
- 参考游戏/视频素材：按 `docs/workflows/game-replication-playbook.md` §1.1，参考帧只放 `/tmp`、不入库；本调研未下载任何游戏素材。

---

## 7. T-20261219-006 落地记录（2026-12-19）

> 任务：按 `docs/agent-library-survey/README.md` §6–§7 升级 `.claude/agents/` 的 7 个 `game-*` agent。**全部为中文改写/结构与方法借鉴**：未逐字复制外部 agent 的段落、代码示例或表格；每个 agent 文件尾已加 HTML 注释署名（见 §5 模板）；未引入 `services:`/赞助链接；未添加 `model:`；agent 名称与 `name:` 保持不变。

| 我们的 agent 文件（`.claude/agents/`） | 参考的外部来源（库内路径） | 使用方式 | 许可 / 版权行 |
| --- | --- | --- | --- |
| `game-designer.md` | `agency-agents` `game-development/game-designer.md`、`product/product-manager.md`；`agency-agents-zh` `game-development/game-designer.md`（中文术语措辞） | **结构/方法借鉴**：10 节骨架；Core Loop / Mechanic Spec / Onboarding Checklist / Economy Balance 模板；`[PLACEHOLDER]` 约定；Problem / Goals / Non-Goals；中文术语（核心使命/关键规则） | MIT · © 2025 AgentLand Contributors；© 2025 Michael Sitarzewski + © 2026 jnMetaCode（commit `dca2ec4dfad6` / `4a84e211b225`） |
| `game-engineer.md` | `agency-agents` `game-development/godot/godot-gameplay-scripter.md`、`game-development/godot/godot-shader-developer.md` | **方法借鉴**：静态类型/typed signal/组合优于继承/autoload/Resource/生命周期/safe node access；shader 规则改写为 **Godot 4.6 GL Compatibility**（不搬 Forward+ 示例，引用本仓库 `game-tech` R17） | MIT · © 2025 AgentLand Contributors（commit `dca2ec4dfad6`） |
| `game-qa-lead.md` | `agency-agents` `testing/testing-evidence-collector.md`、`testing/testing-reality-checker.md`；`wshobson/agents` `plugins/ship-mate/agents/qa-tester.md`；`VoltAgent` `categories/04-quality-security/ui-ux-tester.md` | **方法借鉴**：证据心态 + 自动红旗；默认 NEEDS WORK / 完美分是红旗；只测不改生产代码；受挫用户走查（单条） | MIT · © 2025 AgentLand Contributors；© 2024 Seth Hobson；© 2025 VoltAgent（commit `dca2ec4dfad6` / `ec7a90c03fcb` / `d58092ecba03`） |
| `game-art-director.md` | `agency-agents` `design/design-ui-finish-gate-reviewer.md`、`game-development/technical-artist.md` | **方法借鉴**：Design Contract；Evidence Before Opinion；Finish Gate `PASS / HOLD` 表；2D 版 Asset Budget Spec；保留本仓库 9 维 rubric / P0–P2 / 参数工具箱；去除外部 `services: uizze.com` | MIT · © 2025 AgentLand Contributors（commit `dca2ec4dfad6`） |
| `game-artist.md` | `agency-agents` `game-development/technical-artist.md`、`game-development/godot/godot-shader-developer.md`、`design/design-ui-designer.md` | **方法借鉴**：Asset Budget Spec（2D 版）/ Asset Handoff Protocol / VFX 审计；shader GL 规则；UI token 概念（主辅点缀色、字号阶梯、WCAG） | MIT · © 2025 AgentLand Contributors（commit `dca2ec4dfad6`） |
| `game-red-team.md` | `agency-agents` `testing/testing-reality-checker.md`、`testing/testing-evidence-collector.md`、`security/security-ai-generated-code-auditor.md`；`wshobson/agents` `plugins/agent-teams/agents/team-reviewer.md` | **立场/方法借鉴**：默认 NEEDS WORK、完美分/零问题=红旗、“假设实现者为演示抄近路”；read-only by default；同根因去重与严重度校准 | MIT · © 2025 AgentLand Contributors；© 2024 Seth Hobson（commit `dca2ec4dfad6` / `ec7a90c03fcb`） |
| `game-market-researcher.md` | `agency-agents` `product/product-trend-researcher.md`、`product/product-feedback-synthesizer.md`、`design/design-ux-researcher.md`、`research/research-synthesist.md`；`VoltAgent` `categories/10-research-analysis/market-researcher.md`、`competitive-analyst.md`（仅框架名词） | **结构/方法借鉴**：来源分级 + 同一来源去重 + 置信度；反馈综合（原话摘录 + 频次/严重度）；人设与 5 类模拟玩家协议；品类版图；删 SaaS 工具清单与不可验证指标；保留 GTL S1/S7/gate 契约 | MIT · © 2025 AgentLand Contributors；© 2025 VoltAgent（commit `dca2ec4dfad6` / `d58092ecba03`） |

### 7.1 未纳入的外部内容（边界声明）

- 未使用 `hesreallyhim/awesome-claude-code`（CC BY-NC-ND 4.0）任何内容；未使用外部 `services:`/sponsor 链接；未使用 `specialized/agents-orchestrator.md`、Unity/Unreal/Roblox/Blender 角色或 `product/product-manager.md` 全文（仅借用 Problem/Goals/Non-Goals 三段结构）。
- 未照搬外部英文示例/代码（如 C#、Forward+ `CompositorEffect`、HLSL/BC7/ASTC、Playwright/Laravel、`Query context manager`、`model: sonnet` 等）；全部改写为本仓库约定（Godot 4.6 · GL Compatibility、纯 GDScript、本地 probe、中文、证据三档 E0/E1/E2）。
- 外部方法术语（Design Contract、Finish Gate、Evidence Before Opinion、Core Loop、Mechanic Spec、Onboarding Checklist、Economy Balance、Asset Budget Spec、Asset Handoff Protocol、NEEDS WORK、PASS/HOLD）以中文改写方式引用并统一署名；未逐字引用超过短语级别。
- 上游固定 commit：`agency-agents` `dca2ec4dfad6`；`agency-agents-zh` `4a84e211b225`；`wshobson/agents` `ec7a90c03fcb`；`VoltAgent/awesome-claude-code-subagents` `d58092ecba03`（2026-12-19 读取；未来上游变化不自动同步，需人工复审，见 README §9 R9）。

### 7.2 落地核对

- 7 个 agent：`game-designer` / `game-engineer` / `game-qa-lead` / `game-art-director` / `game-artist` / `game-red-team` / `game-market-researcher`；文件名、`frontmatter.name`、`description` 触发语义、`tools` 均未变（dispatcher `claude -p --agent <name>` 兼容）。
- 每个文件均为 0–10 节模板（身份/使命/边界/上下文/规则/工作流/交付物/成功指标/沟通风格/自检交接）+ 中文 + 角色边界 + 证据与媒体 + 许可/IP + `tech_refs`/`asset_ids` 复用门禁 + 真机验证（真实 GPU/真实浏览器）+ `关键 skills / 工具：` result 末行。
- 文件尾 HTML 注释署名 7/7 存在；体积均 ≤ 10 KB（实测 6,817–9,684 B）；校验脚本结果见 `docs/task-plans/infra.md` T-20261219-006 记录。
