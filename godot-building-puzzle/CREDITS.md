# CREDITS · 《屿光拼筑 / ISLET LIGHT》

> 任务 `T-20261218-003` · 复刻自 B 站视频《Astra完成的3D建筑拼接游戏》（BV1SWY36wE5W）的**抽象玩法与视觉语言**。
> 本项目**未引入任何外部模型 / 贴图 / 字体文件 / 音频 / 运行时库**；`asset_ids = []`。

## 原创资产（全部由本仓库代码生成）

| 资产 | 文件 | 生成方式 | 许可 |
| --- | --- | --- | --- |
| 24 种积木 3D 模型（房屋 / 灯塔 / 栈桥 / 船 / 拱桥 / 摊位 / 长椅 / 树 / 灯柱 / 浮标 …） | `scripts/piece_factory.gd` | 纯 GDScript 程序化几何（`SurfaceTool` + 顶点色烘焙明暗），无贴图 | 项目原创 |
| 3 种石基（花台 / 灯座 / 石阶） | `scripts/piece_factory.gd`（`build_seed_mesh`） | 程序化几何 | 项目原创 |
| 顶点色网格构建器（盒 / 圆柱 / 球 / 圆角台 / 双坡屋顶 / 山墙） | `scripts/mesh_builder.gd` | 程序化 | 项目原创 |
| 8×8 棋盘 / 草地·水面 tile / 蓝图标记 / 光标 / ghost / 软影纹理 / MultiMesh 彩纸 | `scripts/board_view.gd` | 程序化几何 + 代码生成 64×64 径向纹理（`Image.create`） | 项目原创 |
| 13 条音效（点击 / 选块 / 旋转 / 吸附 / 完美归位 / 自由摆放 / 非法 / 撤销 / 重置 / 开始 / 完工 / 下一屿 / pop） | `scripts/sfx.gd` | 代码合成 `AudioStreamWAV`（16-bit / 22050 Hz / 单声道，正弦+噪声+音符序列） | 项目原创 |
| HUD / 标题 / 完工 / 暂停 / 图鉴 / 积木缩略图 | `scripts/hud.gd` | `Control._draw()` 自绘 | 项目原创 |
| 名称 / 文案 / 关卡名 / 唤醒语 / 操作说明 | `scripts/puzzle_sim.gd`、`scripts/hud.gd`、`README.md` | 原创中文文案 | 项目原创 |

## 字体

- 运行时用 Godot `SystemFont`（PingFang SC / Noto Sans SC / Songti SC 等）读取**系统字体**，仓库不打包字体文件、不再分发字体。
- 如需跨平台一致字形，可后续改用 `game-assets/fonts/` 的 OFL Noto 字体（本任务未复制）。

## 引擎 / 工具（非资产）

- Godot **4.6.stable**（MIT）· GL Compatibility · 1280×720。
- 验收工具：`ffmpeg` / `ffprobe`（MP4/GIF 编码）、`yt-dlp`（参考视频下载到 `/tmp`，研究用）、Python + Pillow（参考 contact sheet，仅本地）。
- 复用方案：`game-tech` [`GT-R17`](../game-tech/SOLUTIONS/rendering/R17-godot-gl-ten-layer-lighting-fallbacks.md)（GL Compatibility 无直射光 → unshaded / 顶点色烘焙明暗 / 自算贴地影）、[`GT-T01`](../game-tech/SOLUTIONS/tools/T01-skill-routing-task-delivery.md)（技能路由 / 任务交付门禁）。

## 参考与许可边界

- 参考视频：`https://www.bilibili.com/video/BV1SWY36wE5W`（UP 海岛Koronto）。仅用于**机制、节奏、配色关系**研究；视频与抽帧未入库（本地 `/tmp/building_puzzle_ref/`，已按要求只留结论）。
- 未复制：原游戏/视频的名称、品牌、logo、文案、世界名、模型、贴图、音频、UI 像素。
- 本项目名称《屿光拼筑 · ISLET LIGHT》、三座小屿（晨露花坊 / 潮汐灯塔 / 层叠山港）、全部中文文案与美术均为原创。
- 没有使用 CC0/第三方模型；`game-assets/MANIFEST.json` 中无引用（`asset_ids=[]`）。
