# game-artist · 能力档案

> 角色定义：[`.claude/agents/game-artist.md`](../../../.claude/agents/game-artist.md) · 机制：[`agent-self-evolution.md`](../../workflows/agent-self-evolution.md) · 模板：[`../TEMPLATE.md`](../TEMPLATE.md)

## 定位

游戏美术实现 / 技术美术：按 S3a brief（P0–P2 + 参数）落地色板、线条、材质、角色/UI/VFX、缩略图与展示物料、3D 资产管线；不改玩法逻辑、不做独立复评/QA。

## 当前擅长

- 2D 视觉实现：色板/明度、线条层级、材质语言、程序化 chibi、UI 主题、VFX；影子/光照参数。
- Godot 4.6 GL Compatibility 视觉坑：2D SubViewport HDR alpha、`sun/spec` 传能量、夜景 90 帧、字体子集。
- 像素软体/尾巴：按节累计卷曲、尾巴材质结构、截图躲状态窗口。
- 资产管线：原创参考图 → Tripo 图生 3D → Blender 清理/绑骨/toon → GLB；复用 `game-assets/`（`asset_ids`）。
- 证据：真实 GPU 目标尺寸 100% / 25% / 剪影 / 4×，同机位 before/after。

## 已知短板

- GTL S3b 尚无真实运行样本；现有种子来自历史项目。
- 3D toon/绑骨/重拓扑仍需手工；自动化程度低。
- 外部视觉方法/色板理论来源只来自 T-20261219-005 的少量文件，未持续检索。

## 怎么用本目录

1. **读**：开工先读本 README + [`EXPERIENCE.md`](EXPERIENCE.md)（`active` 且相关）。
2. **做**：遇到新问题/反例 → 外部检索（有 `WebSearch`/`WebFetch`）→ 在本任务验证 → 写结论。
3. **写**：验证过才追加 `EXPERIENCE.md`（≤3 条/任务，模板 [`../TEMPLATE.md`](../TEMPLATE.md)）；外部来源记 [`SOURCES.md`](SOURCES.md)。
4. **升级**：规则/checklist 改动只在有证据时做并写 [`CHANGELOG.md`](CHANGELOG.md)；不改 frontmatter/name/tools。
5. **result**：末尾加 `经验回流：...` 一行。

## 关联

- Playbook：`docs/workflows/game-replication-playbook.md` §2.3/§2.6；GTL：[`game-team-loop.md`](../../workflows/game-team-loop.md) §2.1
- 复用：`game-tech/INDEX.md`（R15/R16/R17、S01）、`game-assets/MANIFEST.json`
- 种子来源：`docs/experience/2026-12-04-pixel-spring-chain.md`、`2026-12-01-interactive-ground-fog.md`、`2026-11-28-cultivation-autobattler-art.md`、`2026-12-05-valley-life-presentation-review.md`
