# `<项目名>` · 项目画布（统一画布索引）

> 一页串起：**设计文档 · 图 · 视频 · 3D · 音频 · 代码 · 链接 · 版本**。
> 用法：复制到 `<project>/docs/PROJECT_CANVAS.md`，把 `<...>` 换成**相对路径/真实链接**；没有的项写 `—`，不建空文件。
> 借鉴 OhMyGame「统一画布」的索引思想（节点互引：设计文档 → 图/视频/3D/音频 → 代码 → 版本；参考 [`docs/ohmygame-eval/README.md`](../../ohmygame-eval/README.md) §2.2 / §4.2），**不引入 React Flow / `.ohmygame/` 数据**，只是轻量 Markdown 索引；不替代 `README.md`「效果展示」与 `VERSION.md`。
> 配套：试玩协议 [`playtest-protocol.md`](../../workflows/playtest-protocol.md) · 阶段模板 [`README.md`](README.md)

## 0. 一句话

- 是什么 / 给谁玩 / 核心动词：`<...>`
- 当前版本：`<v0.1.0>` · 状态：`进行中 | paused | 已归档` · 引擎：`Godot 4.6 GL Compatibility | Three.js（例外）`
- 主设计文档：`<docs/design/...>` · 来源对照：`<docs/复刻来源与效果对照.md>`（复刻项目）

## 1. 设计文档（文档节点）

| 节点 | 文件 | 备注 |
| --- | --- | --- |
| 主设计文档 | `<docs/design/game-design.md>` | 一页玩法/循环/目标 |
| 美术方向 | `<docs/art-direction.md>` | 色板/字体/镜头 |
| 技术方案 | `<docs/TECH.md>` | 架构/性能/依赖 |

## 2. 资产（图 / 视频 / 3D / 音频）

| 类型 | 文件（相对路径） | 来源 / 许可 | 用在哪 |
| --- | --- | --- | --- |
| 图（关键截图） | `<shots/hero.png>` | 原创 / CC0 / `<provider>` | README 效果展示 |
| 图（before/after） | `<docs/team/v0.1.0/shots/before_*.png>` · `after_*.png` | 原创 | VERSION 效果对比 |
| 视频（GIF / MP4） | `<shots/demo.gif>` · `<shots/demo.mp4>` | 原创 | README / 飞书附件 |
| 试玩录像（可选） | `<docs/team/v0.1.0/shots/playtest.webm>` | 自动试玩 `--record` | S5 证据 |
| 3D 模型 | `<assets/model.glb>` | 原创 / Tripo（BYOK） | 场景/角色 |
| 音频 | `<assets/sfx.wav>` | 原创 / 程序化 / `<provider>` | 反馈/氛围 |

> 素材生成 provider 只记「用了什么 key / 产出什么」，**不写密钥**；外部素材须有许可与来源（`CREDITS.md` / `复刻来源与效果对照.md`）。

## 3. 代码与工具

| 类别 | 路径 | 说明 |
| --- | --- | --- |
| 运行时代码 | `<src/>` 或 `<scripts/>` | 玩法/渲染 |
| 测试 / 证据工具 | `<tools/verify.cjs>` 或 `<tools/smoke_extraction.gd>` | 自检/回归 |
| 试玩步骤 / 报告 | `<docs/team/<ver>/playtest.steps>` · `playtest_report.json` | playtest-v1 |

## 4. 版本与证据

| 版本 | 版本卡 | QA / 试玩报告 | 备注 |
| --- | --- | --- | --- |
| `<v0.1.0>` | `<docs/game-team/versions/v0.1.0/VERSION.md>` | `<docs/team/v0.1.0/S5_qa.md>` · `<playtest_report.json>` | verdict / user_verdict |

## 5. 外部链接

| 名称 | URL | 用途 |
| --- | --- | --- |
| `<参考/来源>` | `<https://...>` | 调研来源 / 参考（只借抽象结构，不复制素材） |
| `<发布/演示>` | `<...>` | 仅用户点头后填（不擅自 public 发布） |

## 6. 节点关系（一行链，可读）

`S1_market → S2_design → S3a_art_brief → S3b after_*.png → S4 code → S5 S5_qa.md + playtest_report.json → S6 art_review → S7 player_review → VERSION v0.1.0`

> 规则：新增关键资产/文档/版本时**在同一页加一行**（相对路径）；历史版本只追加不删；未做的格子留 `—`。
