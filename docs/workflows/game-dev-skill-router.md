# 游戏开发技能路由（gamedev-router）

> 版本：2026-12-20（v3.0.1 刷新）· 任务：T-20261220-010（follow-up of T-20261129-006）· 角色：infra worker
> 前一版：2026-11-29 · T-20261129-006 · game-engineer（v2.0.0，79 skills）
>
> 一句话：**vendor 全量 82 个技能，项目只激活 27 个；worker 开工先走 `gamedev-router`，读 2–3 个 `SKILL.md`，再写代码。**
> 这是“技能路由”，不是飞书消息路由；消息 → worker 仍由 `team-task-routing` / `docs/workflows/agent-routing.md` 负责。

![Router overview](../shots/gamedev-skill-router-hero.png)

## 0. 结论先行

| 项 | 结果 |
|---|---|
| 上游 | `gamedev-skills/awesome-gamedev-agent-skills`，固定 commit `4a1a306d4edd3b7668012d3f5a2849246ed5be10`（2026-12-20；release **v3.0.1** 2026-12-14） |
| 许可证 | Apache-2.0；保留 `LICENSE` / `NOTICE`；激活副本增加署名与项目注记 |
| Vendor | `third_party/awesome-gamedev-agent-skills/`，82 skills + router + 必要 docs + 3 份 evals；去掉 `.git`、`docs/assets`、上游站点/测试脚本 |
| 激活 | 27 个：router 1 + Godot 7 + three.js 3 + web playtest 1 + disciplines 9 + genres 3 + workflows 3 |
| 未激活 | 56 个，留在 vendor；不加载、不假装可用 |
| v3.0 新增 | 3 个 skill：`game-loop`（workflow）、`game-visuals`（discipline）、`web-game-playtest`（web-engines）——全部激活 |
| 盲测（v2.0） | 2026-11-29 3/3 完成：Godot platformer 20/20；caustics 1 shader 编译通过；three.js GLB+OrbitControls 0 console error（v3.0 未重跑这 3 个探针，见 §8） |
| 上游 eval（v3.0） | 离线校验通过：`validate-skills.py --strict` → 83 skill 文件全过；`run-trigger-evals.py --check` → 410 evals OK（82 skills）；在线 LLM 选择器 eval 未跑（需判官/模型会话） |
| 版本 | 本仓库 Godot **4.6**（上游基线 **4.8**）；three.js 本地 vendor **r180**（上游基线 r187） |
| 安全 | 激活子集无强制外联/密钥采集/`sudo`/`curl | sh`；未运行上游安装脚本、`npx`、`pip` |

**已知限制**：路由使用的是上游 router 的确定性表（v3.0.1 为「先读意图 → 选最小集」的重写版），不是嵌套
`claude -p` 的 LLM 黑盒；caustics 只做了 headless 编译检查，未做真实 GPU 目检；three.js 用 r180 本地
vendor，不是 r187；v3.0 新增的 3 个 active skill 仅做了文本/安全审阅，尚未在本仓库真实任务里跑过。

## 1. 为什么 vendor + 子集，而不是全量安装

- **可复现**：固定 commit，不依赖 `npx skills add` 的实时网络和版本漂移。
- **可控**：只把项目实际用的 27 个放进 `.claude/skills/`；其余 56 个在 vendor 里可查、可按需激活。
- **不污染**：不全局安装、不改用户级 skills、不激活 Unity/Unreal/Roblox 等不用的引擎。
- **可审计**：技能文本、许可证、NOTICE、版本差异都进仓库；review 时有据可查。

## 2. 来源与许可证

| 项 | 值 |
|---|---|
| URL | https://github.com/gamedev-skills/awesome-gamedev-agent-skills |
| Commit | `4a1a306d4edd3b7668012d3f5a2849246ed5be10` |
| Commit date | 2026-12-20（`commits[0]` 2026-12-20T09:30:58Z） |
| Release | v3.0.1（2026-12-14）· v3.0.0 "Game Loop"（2026-12-14）· v2.0.0（2026-11-11，上次 pin 的版本线） |
| Vendor date | 2026-12-20（上次 2026-11-29 @ `c6ca6c41…`，79 skills） |
| Stars / License | ~16.7k（2026-12-20 查）· Apache License 2.0（`LICENSE`） |
| Attribution | `NOTICE`（上游版权 + 商标说明） |
| Upstream baseline | Godot 4.8 / three.js r187 / Unity 6.7 LTS（6.3 仍支持）/ Unreal 5.9 / Phaser 4.3 / Ebitengine v2.10.7（`docs/VERSION-SUPPORT.md`，verified 2026-12-16） |

Vendor 保留：`LICENSE`、`NOTICE`、`README.md`、`router/`、`skills/`（82 个）、
`docs/VERSION-SUPPORT.md`、`docs/COMPATIBILITY.md`、`docs/INSTALLATION.md`、`docs/SKILL-FORMAT.md`、
`evals/RESULTS.md`、`evals/README.md`、`evals/GAME-LOOP.md`（v3.0 新增）。

Vendor 去掉：`.git/`、`.gitignore`、`docs/assets/`（5.4 MB 站点图片）、顶层 `scripts/`、`tests/`、
`templates/`、`.github/`、`.claude-plugin/`、`CHANGELOG.md`、`CONTRIBUTING.md`、`evals/triggers.json`。
`SOURCE.md` 记录完整清单和审计说明。

激活副本的署名：每个 `.claude/skills/<name>/SKILL.md` frontmatter 后有一行 HTML 注释（commit `4a1a306d`）；
`.claude/skills/NOTICE`、`LICENSE-Apache-2.0`、`ACTIVATION-NOTES.md` 记录来源、修改和激活范围。

## 3. 目录

```text
third_party/awesome-gamedev-agent-skills/   # 上游全量（固定 commit 4a1a306d）
├── SOURCE.md                               # URL / commit / 日期 / 许可证 / 删减 / 审计
├── LICENSE, NOTICE
├── router/                                 # 上游 router（v3.0.1 重写：意图优先 + All skills 名单）
├── skills/                                 # 82 个 SKILL.md + references/scripts/assets
├── docs/                                   # 版本/兼容/安装/格式（无大媒体）
└── evals/                                  # RESULTS.md + README.md + GAME-LOOP.md

.claude/skills/
├── gamedev-router/                         # 项目本地 router（改名+项目激活门禁+版本门禁+快速路由卡）
├── godot-*/                                # 7 个 Godot 4.6 技能（Project note 标 4.7+/4.8 不可用）
├── threejs-*/                              # 3 个 three.js 技能（r180 Project note）
├── web-game-playtest/                      # 1 个浏览器试玩（v3.0 新）
├── create-game-assets/ game-visuals/ ...   # 9 个 disciplines（含 v3.0 新 game-visuals）
├── platformer/ tower-defense/ roguelike/   # 3 个 genres
├── game-loop/ prototype-fast/ game-docs/   # 3 个 workflows（含 v3.0 新 game-loop）
├── NOTICE, LICENSE-Apache-2.0, ACTIVATION-NOTES.md
└── team-task-routing/ gameplay-innovation/ blender-anime-character/   # 原有非上游技能
```

## 4. 激活清单（27）

### 4.1 Active

| 组 | 技能 |
|---|---|
| Router | `gamedev-router` |
| Godot 4.6（7） | `godot-gdscript`, `godot-nodes-scenes`, `godot-2d-movement`, `godot-3d-essentials`, `godot-shaders`, `godot-ui-control`, `godot-gdscript-headless-testing` |
| three.js（3） | `threejs-scene-setup`, `threejs-gltf-loading`, `threejs-materials-lighting` |
| Web playtest（1，新） | `web-game-playtest` |
| Disciplines（9） | `create-game-assets`, `game-visuals`（新）, `game-feel`, `game-ui-ux`, `performance-optimization`, `shader-programming`, `camera-systems`, `save-systems`, `input-systems` |
| Genres（3） | `platformer`, `tower-defense`, `roguelike` |
| Workflows（3） | `game-loop`（新）, `prototype-fast`, `game-docs` |

### 4.2 Vendor-only（56）

| 组 | 数量 | 例子 |
|---|---:|---|
| Unity | 9 | `unity-csharp-scripting`, `unity-input-system`, `unity-physics` … |
| Unreal | 6 | `unreal-blueprints`, `unreal-cpp-gameplay`, `unreal-niagara` … |
| Godot 未激活 | 9 | `godot-animation`, `godot-audio`, `godot-physics`, `godot-tilemap`, `godot-export` … |
| 其他引擎 | 12 | Bevy, Defold, LÖVE, pygame, Roblox（8） |
| Ebitengine | 1 | `ebitengine-game` |
| Web 未激活 | 3 | `phaser-core`, `phaser-arcade-physics`, `pixijs-rendering` |
| Disciplines 未激活 | 7 | `game-ai`, `procedural-gen`, `level-design`, `dialogue-systems`, `audio-design`, `physics-tuning`, `ai-behavior-trees-utility-ai` |
| Genres 未激活 | 6 | `rpg`, `fps-shooter`, `card-game`, `puzzle`, `visual-novel`, `survival-crafting` |
| Workflows 未激活 | 3 | `game-jam`, `steam-publish`, `itch-publish` |

**规则**：未激活技能不是“不能用”，而是“不能假装已经加载”。需要时按 §7 激活，不要直接让 agent
读 vendor 文件后当 active 用。

## 5. 路由规则（worker 内）

### 5.1 固定顺序

1. **识别引擎与版本**：`project.godot` → Godot；`package.json` dep `three` / 本地 `three.module.js` → three.js；
   其他引擎 → 明确说“未激活”，不要加载 Unity/Unreal 技能。现有项目保留原版本；新建无引擎偏好默认 Godot 4.6。
2. **先读请求意图**（v3.0.1 router 重写：「Make me a game」→ `game-loop`；「把这个场景弄湿/闪一点」→ `game-visuals`；
   「试玩我的浏览器游戏」→ `web-game-playtest`；单点修复 → 直接找最近专家；一次性验证机制 → `prototype-fast`）。
3. **分类任务**：引擎技能 + discipline(s) + 最多一个 genre + workflow（仅在需要时）。
4. **选最小集**：核心 2–3 个 active skill；测试/CI 子任务可额外读 `godot-gdscript-headless-testing`；
   打开前用一句短话告诉用户你选了哪些 skill（v3.0.1 router 要求）。
5. **读文件**：只读选中的 `SKILL.md`；`references/` 按需读，不批量。
6. **再写代码**：先按技能里的检查清单实现，再跑 headless/浏览器验证。
7. **记录**：result 的“关键 skills / 工具”写实际读过的 active skill；没读就写“未调用 Skill”，不要编造。

### 5.2 项目快速路由卡

| 请求信号 | 选择 |
|---|---|
| 整局游戏 / "make me a game" / 反复「构建→试玩→打磨」pass | `game-loop`（+ 引擎技能；+ `game-visuals` 定观感） |
| 观感 / 灯光 / "闪一点" / 湿路面 / 电影感 / GI / 雨夜 | `game-visuals`（+ `godot-shaders` / `godot-3d-essentials` / `threejs-materials-lighting` 给 API） |
| 浏览器试玩 / Playwright 回放 / 点击·计分·重开验收 | `web-game-playtest`（+ `threejs-scene-setup` 提供 test hooks） |
| 2D platformer / 跳跃 / 土狼 / 缓冲 | `godot-2d-movement` + `platformer` + `game-feel` |
| 2D top-down / CharacterBody2D / 斜坡 | `godot-2d-movement`（+ `input-systems`） |
| 3D 场景 / 相机 / 灯光 / 环境 | `godot-3d-essentials`（+ `camera-systems`） |
| `.gdshader` / 编译错误 / 效果数学 | `godot-shaders` + `shader-programming` |
| HUD / 菜单 / Control 布局 | `godot-ui-control` + `game-ui-ux` |
| headless 测试 / CI | `godot-gdscript-headless-testing`（+ `godot-gdscript`） |
| three.js 场景 / OrbitControls | `threejs-scene-setup`（+ `threejs-materials-lighting`） |
| GLB / glTF / 动画 | `threejs-gltf-loading` + `threejs-scene-setup` |
| 资产族 / 精灵 / tileset / 矢量·程序化 art | `create-game-assets`（+ 引擎导入技能） |
| 存档 / 槽位 | `save-systems` |
| 掉帧 / 卡顿 / "保住观感，别卡" | `performance-optimization`（+ `game-visuals` 保住观感） |
| 塔防 / roguelike | 对应 genre + 引擎；AI/程序生成/关卡类技能未激活，按 §7 处理 |
| 一次性机制原型 / 竖切 pitch | `prototype-fast` |
| GDD / 设计文档 | `game-docs` |

### 5.3 不做什么

- 不一次性读 82 个技能；不把 vendor 全量复制进 `.claude/skills`。
- 不让 `gamedev-router` 替代 `team-task-routing`：前者在 worker 内选技能，后者在飞书入口分派任务。
- 不让 `game-loop` 替代 GTL：`game-loop` 是**单 agent** 的提示→可玩→试玩 pass 循环；团队阶段 S1–S8 仍由
  `docs/workflows/game-team-loop.md` 的状态机与 7 角色负责（对照见 §15.3）。
- 不因为 router 提到某个技能就自动加载 Unity/Unreal/其他引擎技能。
- 不运行技能里的安装/下载命令（见 §10）。

## 6. 版本核对（Godot 4.6 vs 上游 4.8；three.js r180 vs r187）

> 2026-12-20 刷新后：上游基线从 Godot 4.7.2 升到 **4.8 stable**（`docs/VERSION-SUPPORT.md` verified 2026-12-16）。
> 本仓库仍是 **Godot 4.6** 与 **three.js r180**；下表 2026-11-29 的 4.6 实测结论继续有效，并新增 4.7/4.8 差异标注。

**4.7/4.8 新增、本仓库 4.6 不可用或不适用的 API/默认值**（上游 skill 文本里有，直接照抄会错）：

| 项 | 引入版本 | 4.6 处理 |
|---|---|---|
| `CollisionShape2D/Polygon2D.one_way_collision_direction` | 4.7 | 用 `one_way_collision` + 旋转 shape 或代码处理 |
| `AreaLight3D`（含专用 MeshLibrary 编辑器） | 4.7 | 用 `OmniLight3D` / `SpotLight3D` / `DirectionalLight3D` |
| `Control.offset_transform_*`、`VirtualJoystick` | 4.7 | 按 4.6 anchor/offset API；触摸用 `TouchScreenButton` 或自绘 |
| `texture_blit` shader 类型（`DrawableTexture2D`） | 4.7 | 不可用；`compositor` 深度解析说明（4.8）不适用 |
| `Node3D._enter_world/_exit_world` 移除 | 4.8 | 4.6 无此变更；用 `_notification` 写法也可 |
| 新项目默认 multi-bounce AO；Balloon focus 导航；`Alt+Enter` 全屏；未聚焦手柄默认忽略 | 4.8 | 4.6 默认不同，不要按 4.8 默认排障 |
| three.js `DRACO_GLTF_CONFIG`（r185+）、`--instance`（r187 CLI） | r185/r187 | 本地 r180 无；显式 `setDecoderPath()`；CLI 标志先 `--help` 核对 |

### 6.1 Godot 4.6 实测

用本地 `godot --version` = `4.6.stable.official.89cea1439`，通过 `ClassDB` / `ProjectSettings` 实测：

| API / 设置 | 4.6 状态 | 结论 |
|---|---|---|
| `AreaLight3D` | `false` | **不可直接用**；用 `OmniLight3D` / `SpotLight3D` / `DirectionalLight3D` |
| `CollisionShape2D.one_way_collision_direction` | `false` | **不可直接用**；用 `one_way_collision` + 旋转 shape，或代码处理 |
| `CollisionPolygon2D.one_way_collision_direction` | `false` | 同上 |
| `VirtualJoystick`（4.7 新节点） | `false` | **不可直接用**；用 `TouchScreenButton` 或自绘 |
| `Control.offset_transform_scale` 等（4.7 新属性） | `false` | **不可直接用**；按 4.6 的 anchor/offset API |
| `CharacterBody2D.get_gravity()` | `true` | 可用（4.3+） |
| `Environment.TONE_MAPPER_AGX` | `true` | 可用（4.4+） |
| `physics/common/physics_interpolation` | `true` | 可用 |
| `SceneTree.scene_changed` | `true` | 可用（4.5+） |
| `SceneTree.change_scene_to_node()` | `true` | 可用（4.6+） |
| `Shader.get_shader_uniform_list()` | `true` | 可用于 headless 编译检查 |
| `@abstract` / typed dictionary | 可用（4.5/4.4+） | 但仅当项目确认 4.6 支持 |

**需要按 4.6 核对、不能照抄 4.7 示例的**：

- `godot-3d-essentials` 的 `AreaLight3D` 段、`references/scene-and-environment.md` 中 `AreaLight3D` 行；
- `godot-2d-movement` 的 `one_way_collision_direction` 段；
- `godot-ui-control` 的 `offset_transform_*` / `VirtualJoystick` 段；
- `godot-shaders` 中任何“4.7 render mode/built-in”的具体条目（本项目的 caustics 已实测，不代表全部）；
- 4.7 编辑器专属的 MeshLibrary 工作流不是 API，但 4.6 编辑器菜单可能不同。

### 6.2 three.js r180 实测（本地 vendor）

| 项 | r180 | 上游 r187 说明 | 结论 |
|---|---|---|---|
| `THREE.Timer` | 存在，`connect(document)` 可用 | r183+ 推荐替代 `Clock` | 本仓库可用 `Timer` |
| `DRACO_GLTF_CONFIG` | 不存在 | r185+ | **不可直接用**；显式 `setDecoderPath()` |
| `KTX2Loader` 默认 decoder | 旧行为 | r185+ 默认 bundled | 需显式路径 |
| `PCFSoftShadowMap` | 旧语义 | r182 起 `PCFShadowMap` 已 soft | r180 阴影软硬需实测 |
| `RoomEnvironment` 位置 | 旧路径 | r183 调整 | 不从 r187 示例直接抄 |
| PMREM / 环境贴图 | 旧实现 | r187 重构 | 不从 r187 示例直接抄 |
| `renderer.setAnimationLoop` | 可用 | 可用 | 本仓库可用 |
| `GLTFLoader` / `OrbitControls` | 本地 vendor r180 addons | r187 | 版本必须与 `three.module.js` 匹配 |

本仓库的 three.js 探针使用 **r180** 本地 vendor；不要把它当成 r187 的验证结果。

## 7. 如何按需激活更多技能

1. 从 `third_party/awesome-gamedev-agent-skills/skills/<category>/<name>/` 复制整个目录到
   `.claude/skills/<name>/`（保留 `references/`、`scripts/`、`assets/`）。
2. 在 `SKILL.md` frontmatter 后加一行来源注释（commit `4a1a306d` + Apache-2.0 + `../NOTICE`）。
3. 按本文 §6 做版本核对；在 `SKILL.md` 里加项目注记，禁止直接照抄不兼容 API。
4. 更新 `.claude/skills/ACTIVATION-NOTES.md`、`docs/workflows/game-dev-skill-router.md` 的 active/inactive 表。
5. 跑该技能自带的最小验证（headless / 浏览器 / 编译器），把命令和结果写进项目文档。
6. 不要一次激活多个引擎；一次只加当前项目要用的。

## 8. 盲测记录（3 个真实 prompt）

> 本节是 **2026-11-29（v2.0.0，79 skills / 24 active）** 的历史记录，未在 v3.0.1 上重跑。
> 2026-12-20 刷新时只跑了上游离线校验与离线 eval 数据检查（见 §15.4），未重跑下面 3 个探针；
> 结论（20/20、1 shader 编译、three.js 0 console error）对应旧 pin 与旧 `.claude/skills` 副本。

### 8.1 方法

- 使用上游 router 的**确定性引擎识别 + 任务分类表**（`router/SKILL.md` §1–§3）选择技能，不是 LLM 黑盒。
- 实际读取选中的 `SKILL.md`，记录文件、代码、测试输出。
- 没有嵌套 `claude -p` 会话；因此“模型是否真的按 router 读取”无法从外部观测，本文只记录确定性表和产物。
- 不伪造：未跑的验证写“未跑”；失败保留日志。

### 8.2 Prompt 1 — Godot 2D 角色二段跳 + 土狼时间 + 跳跃缓冲

| 项 | 内容 |
|---|---|
| 引擎识别 | `project.godot` → Godot；`config/features` / `godot --version` = 4.6 |
| 分类 | 2D movement + platformer genre + game-feel |
| 选中（3） | `godot-2d-movement`, `platformer`, `game-feel` |
| 验证附加 | `godot-gdscript-headless-testing`（测试子任务；不算实现集） |
| 读取 | `.claude/skills/godot-2d-movement/SKILL.md`、`.claude/skills/platformer/SKILL.md`、`.claude/skills/game-feel/SKILL.md` |
| 产物 | `agent-probes/gamedev-skill-router/platformer-2d/player.gd`、`player.tscn`、`camera_shake.gd`、`main.gd`、`tests/test_feel.gd` |
| QA | `godot --headless --path ... --script res://tests/test_feel.gd` → **20 passed, 0 failed**（exit 0） |
| 场景 smoke | `godot --headless --path ... --quit-after 180 res://main.tscn` → exit 0，`SCRIPT ERROR/ERROR/SHADER ERROR` 均无 |
| 关键参数 | 60 Hz；coyote 0.10 s（6 ticks）；jump buffer 0.12 s（7 ticks）；2 jumps；jump cut 0.45；rise 1150 / fall 1900 px/s²；camera trauma² shake |

### 8.3 Prompt 2 — Godot 池底焦散 shader

| 项 | 内容 |
|---|---|
| 引擎识别 | Godot 4.6（`project.godot`） |
| 分类 | shader syntax/pipeline + 效果数学（Voronoi F1/F2） |
| 选中（2） | `godot-shaders`, `shader-programming` |
| 读取 | `.claude/skills/godot-shaders/SKILL.md`、`.claude/skills/shader-programming/SKILL.md` |
| 产物 | `agent-probes/gamedev-skill-router/pool-caustics/pool_caustics.gdshader`、`main.tscn`、`tests/compile_shaders.gd` |
| QA | `godot --headless --path ... --script res://tests/compile_shaders.gd` → `Compiled 1 shaders, 0 failed`；日志无 `SHADER ERROR` |
| 负向对照 | 临时放入 `COLOR = vec4(undefined_symbol, 1.0);` 的坏 shader，日志出现 `SHADER ERROR: Unknown identifier`，删除后恢复 0 错误 |
| 注意 | 编译 runner 的 exit code 只覆盖资源加载失败；**必须 grep `SHADER ERROR`**，不能只看 exit 0 |
| 未做 | 真实 GPU 目检（headless dummy renderer 只验证编译/内置符号） |

### 8.4 Prompt 3 — three.js 加载 GLB + OrbitControls

| 项 | 内容 |
|---|---|
| 引擎识别 | 本地 three.js vendor（`three.module.js`，r180） |
| 分类 | scene setup + glTF loading |
| 选中（2） | `threejs-scene-setup`, `threejs-gltf-loading` |
| 读取 | `.claude/skills/threejs-scene-setup/SKILL.md`、`.claude/skills/threejs-gltf-loading/SKILL.md` |
| 产物 | `agent-probes/gamedev-skill-router/threejs-glb-orbit/index.html`、`main.js`、`smoke.mjs`、`assets/probe-cube.glb`、`vendor/`（r180 + matching addons） |
| QA | 本地 HTTP + Playwright `chromium`：`meshes=1`, `clips=0`, `drawCalls=2`, `triangles=76`, `canvas=960×540`, `threeRevision=180`, **`errors=[]`**, exit 0 |
| 截图 | `agent-probes/.../docs/smoke-threejs.png`；副本 `docs/shots/gamedev-skill-router-threejs.png` |
| 未做 | Draco/Meshopt/KTX2 压缩模型、动画混合、r187 专有行为 |

## 9. 与 `team-task-routing` 的分工

| 层 | 负责 | 不负责 |
|---|---|---|
| `team-task-routing`（主 Agent / 飞书） | 解析消息、分类、建单、写 task JSON、enqueue、结果/媒体/Git 规则 | 不选具体游戏技能，不写游戏代码 |
| `gamedev-router`（worker 内） | 识别引擎/任务、选 2–3 个 active skill、读 `SKILL.md`、按技能检查清单实现 | 不派任务、不改角色分工、不替代 QA |
| `game-qa-lead` | 独立验收、回归、证据、放行/打回 | 不选实现技能、不改代码 |
| `game-art-director` | 美术 brief/复评 | 不改代码/资产 |

worker 开工顺序：**读任务 → `gamedev-router` → 选 2–3 active → 读技能 → 实现 → QA**。
`result` 的“关键 skills / 工具”只写实际读过的 active skill 和实际用的工具。

## 10. 安全审阅

| 检查 | 结果 |
|---|---|
| 激活子集 `sudo` / `curl | sh` / `wget | sh` / `rm -rf /` | 无（v3.0 新增 3 个 skill 已审阅） |
| 激活子集密钥采集 | 无；`save-systems`/`threejs` 等只讲代码模式 |
| 可选安装命令 | `threejs-*` 提到 `npm i` / `npx`；`create-game-assets` 提到 `uv run` / venv 跑可选脚本；`web-game-playtest` 需要 Node 22+ 本地 `playwright`；**项目不自动执行**，需要人工批准 |
| v3.0 新脚本 `game-loop/scripts/game_loop.py` | 仅 stdlib（argparse/hashlib/json/pathlib…）；本地 journal + 单文件快照；**不联网、不跑模型、不调子进程**；只新建文件不覆盖（SHA-256 校验）；需 Python 3.10+；只在可信游戏目录运行 |
| v3.0 新脚本 `web-game-playtest/scripts/playtest.mjs` | Playwright 回放；只接受本地 `--file <html>` 或 `http(s)` **loopback** URL（无凭据）；输出到**新**目录（`plan.json`/`report.json`/PNG/WebM）；不执行 plan 里的 JS、不启动 server；未安装/未运行 |
| v3.0 新 skill `game-visuals` | 纯文本 + `references/{looks,renderers}.md`，无脚本 |
| 非激活 vendor 文本 | 有 Unity/Unreal/Ebitengine/itch/steam 的安装/发布命令；**未激活、未执行**，仅作文档保留 |
| 第三方安装脚本 | 未运行；上游顶层 `scripts/`（validator/eval runner/`game-starter` 插件）未 vendor |
| `npx` | 未盲跑；three.js addons 按 r180 版本从 jsDelivr 下载后本地 vendor（MIT，见 `LICENSE-three.txt`）；未跑 `npx skills add` |

> 未来激活 `threejs-gltf-loading` / `itch-publish` / `steam-publish` / `web-game-playtest` 等技能时，先人工审阅其中的
> CLI/CI 命令；不要因为技能文本写了就自动执行。

## 11. 复现命令

```bash
# 1) Godot platformer feel
godot --headless --path agent-probes/gamedev-skill-router/platformer-2d --script res://tests/test_feel.gd
godot --headless --path agent-probes/gamedev-skill-router/platformer-2d --quit-after 180 res://main.tscn

# 2) Godot caustics shader
godot --headless --path agent-probes/gamedev-skill-router/pool-caustics --script res://tests/compile_shaders.gd
grep -nE "SHADER ERROR|Shader compilation failed" /tmp/caustics_test.log

# 3) three.js GLB + OrbitControls
cd agent-probes/gamedev-skill-router/threejs-glb-orbit
python3 -m http.server 8765 --bind 127.0.0.1 &
node smoke.mjs http://127.0.0.1:8765/
kill %1

# 4) 版本审计（4.6）
godot --headless --path /tmp/godot46-audit --script res://audit.gd
```

## 12. 附件与效果展示

| 图 | 说明 |
|---|---|
| ![hero](../shots/gamedev-skill-router-hero.png) | 79 → 24 → 2–3 的总体流程 |
| ![active](../shots/gamedev-skill-router-active.png) | active 24 / vendor-only 56 分组 |
| ![blindtest](../shots/gamedev-skill-router-blindtest.png) | 3 个盲测与证据 |
| ![threejs](../shots/gamedev-skill-router-threejs.png) | three.js r180 真实运行截图（GLB cube + OrbitControls） |
| ![demo](../shots/gamedev-skill-router-demo.gif) | 三张概览图的 GIF |

## 13. 已知风险 / 未覆盖

1. **router 不是可执行程序**：上游只提供文本规则；本文用确定性表人工路由。若要严格验证“LLM 是否按 router 加载”，需要带 `.claude/skills` 的嵌套 `claude -p` 会话并抓取工具调用；本次未做。
2. **Godot 4.7/4.8-only API**：已实测屏蔽/标注 4.6 不可用项（AreaLight3D、one_way_collision_direction、VirtualJoystick/offset_transform；4.8 新增 `texture_blit` 4.7+ 与 4.8 默认值变化见 §6）。其他 4.7/4.8 细节未逐条核对；使用前查 4.6 文档。
3. **three.js r180 不是 r187**：本地 vendor 较旧；DRACO_GLTF_CONFIG、RoomEnvironment、PMREM、PCFSoftShadowMap、`--instance` 等 r182+ 行为未验证。需要 r187 时先升级 vendor 并重跑探针。
4. **无真实 GPU 的 caustics 目检**：headless 只证明编译通过；手机/桌面观感需在目标机上截图确认。
5. **未全量测试 56 个 vendor-only 技能**：它们保留文本，不代表已验证；激活前必须按 §7 做版本/安全检查。
6. **`create-game-assets` 的可选脚本未安装/未跑**：只使用其 brief/manifest/QA 规则；不运行 `pip install` / `uv run`。
7. **`docs/workflows/game-replication-playbook.html` 未同步新增技能路由段**（本次只改 md，避免大改生成物）；以 md 为准。
8. **v3.0 三个新 active skill 未经本仓库实跑**：`game-loop` / `game-visuals` / `web-game-playtest` 只做了文本与安全审阅、离线校验；`game_loop.py` 与 `playtest.mjs` 未在本仓库执行；`web-game-playtest` 需要 Node 22+ 本地 Playwright（本机有 Playwright MCP，但其 node 版本未验证）。
9. **v2.0 盲测未在 v3.0.1 重跑**：§8 的三组数字属于 2026-11-29 的 79-skill 版本；刷新后 `.claude/skills` 的 SKILL.md 正文来自上游 v3.0.1（+ Project note），`agent-probes/` 未重跑。
10. **上游 router 正文里的 `skills/...` 路径指 vendor 树**：本地 `gamedev-router` 顶部有 Read path 说明（`.claude/skills/<name>/SKILL.md`）。

## 14. 相关文件

- `.claude/skills/gamedev-router/SKILL.md`
- `.claude/skills/ACTIVATION-NOTES.md`
- `.claude/skills/NOTICE` / `LICENSE-Apache-2.0`
- `third_party/awesome-gamedev-agent-skills/SOURCE.md`
- `.claude/skills/team-task-routing/SKILL.md`
- `docs/workflows/agent-routing.md`
- `docs/workflows/game-replication-playbook.md`
- `docs/experience/2026-12-20-gamedev-skills-v3.md`
- `agent-probes/gamedev-skill-router/README.md` / `ROUTING.md`
- `tools/sync_game_task.py`（include `third_party/`）

## 15. v3.0.1 升级记录（2026-12-20 · T-20261220-010）

### 15.1 上游核实（2026-12-20 查 GitHub API / raw / 浅克隆）

| 项 | 旧 pin（2026-11-29） | 新 pin（2026-12-20） |
|---|---|---|
| skills | 79 | **82**（+3，无删除） |
| 版本 / commit | 无 release tag · `c6ca6c41c839`（2026-11-12） | **v3.0.1**（2026-12-14）· `4a1a306d4edd`（2026-12-20） |
| 新 skills | — | `game-loop`（workflows）、`game-visuals`（disciplines）、`web-game-playtest`（web-engines） |
| router | 长版（引擎指纹 + 分类 + §1–§7 算法） | 重写为「意图优先 → 选最小集 + All skills 名单」（149 行），`references/routing-table.md` / `engine-detection.md` 更新 |
| 基线 | Godot 4.7.2 / Unity 6.3 / Unreal 5.8 | Godot 4.8 / Unity 6.7 LTS（6.3 仍支持）/ Unreal 5.9（`docs/VERSION-SUPPORT.md` 2026-12-16） |
| evals | RESULTS.md + README.md | 新增 `evals/GAME-LOOP.md`：410 请求、3 个选择器、precision **96.85%**、recall **99.21%**（自述为 batched description tests，非 held-out） |
| star | — | ~16,711（2026-12-20 API） |

**v3.0 对既有 active skills 的主要改动**（已同步进 `.claude/skills/`，Project note 重贴）：
`game-feel`（v3.0 重写：先试无特效交互；hit-stop 改模拟时间要测输入/计时器；Godot 相机保留 offset/scale/冲击前速度）、
`performance-optimization`（真实基线、干活 vs 等待、一次只测一个解释、"keep the look" 对比、新增 `assets/frame_stats.gd`）、
`godot-gdscript-headless-testing`（CI `pipefail` + grep `SCRIPT ERROR:`/`ERROR:`/`Parse Error:` + `Results: [1-9]… passed, 0 failed`；`call(t)` 出错返回默认值）、
`godot-ui-control`（`override.cfg` 测超宽、焦点 `gui_get_focus_owner()`）、`godot-shaders`（4.8 depth 备注）、`godot-3d-essentials`（4.8 `_enter_world`/multi-bounce AO）、`godot-2d-movement`（`MOTION_MODE_FLOATING` 细节）、
`platformer`（第一关教学段：可达落点/安全返回/先测实际跳跃距离）、`create-game-assets`（按介质缩放流程、矢量/程序化 art、PEP 723/uv）、
`game-ui-ux`（安全区空矩形重试/旋转）、`threejs-gltf-loading`（`--instance false`、`--join false --prune false`、meshopt 子节点）、`threejs-scene-setup`（context loss 恢复）、`threejs-materials-lighting`（test build 探针）、`prototype-fast`（vertical slice、provisional）。

### 15.2 新增 3 个 skill 与我们怎么用

| Skill | 是什么 | 我们用它做什么 | 本地 note |
|---|---|---|---|
| `game-loop`（workflow） | 一句话 → 选引擎 → 可玩构建 → 用每次试玩决定下一轮改动；effort 预设 Quick Play 3 / Arcade 8 / Overdrive 16 / Insane 32 / Ultra 无上限；`references/{playtesting,direction,checkpoints,ultra}.md`；`scripts/game_loop.py` journal + 单文件快照 | 在 GTL 的 S4/S3b 任务里作为「单 agent 试玩 pass 循环」；S7 复盘用其 `playtesting.md` 探针（见各角色 EXPERIENCE） | 顶部 Project note：团队阶段仍走 GTL，`game_loop.py` 需 Python 3.10+ |
| `game-visuals`（discipline） | 日常语言（"闪一点"/"湿路面"/"电影感"/GI/光追）→ 灯光/材质/粒子/渲染选择；原话→效果→看什么表；4 条 Gotcha | S3a brief 与 S6 复评的「原话→可测视觉目标」表；同路线 with/without 验收 | 顶部 Project note：Godot 4.6 GL 用 R17 fallback |
| `web-game-playtest`（web-engines） | 用真实输入（键/点/触/拖/重载）回放浏览器游戏，产出 plan/截图/可选视频/错误/`report.json`；`scripts/playtest.mjs` | S5 浏览器可玩性验收（web-papercraft-town 等）；before→input→after 三态 + 失败/替代路径 + 同 tab 重开 | 顶部 Project note：Node 22+ + 本地 Playwright；只接受 `--file` 或 loopback URL；不 `npm i` |

### 15.3 Game Loop vs 我们的 GTL（可互补点）

| 维度 | 上游 Game Loop（单 agent） | 我们 GTL（团队、版本化） |
|---|---|---|
| 触发 | "make me a game" / 反复 polish | cron tick + `state.json` 状态机，S1–S8 9 个 stage |
| 角色 | 1 个 coding agent 兼设计/美术/程序/试玩 | 7 个角色 agent（researcher/designer/art-director/artist/engineer/qa/red-team）+ 主 Agent 路由 |
| 预算 | effort 预设 pass 数（3/8/16/32/无上限）+ 时间/费用上限 | 日 12 任务 / 日 1 版 / 周 5 版 / active_hours / 连续 3 失败暂停 |
| 试玩 | agent 自己「像新手一样玩」；`web-game-playtest` 回放；journal 计 pass、快照单文件 | S5 QA 独立验收（E0/E1/E2）+ S6 独立美术复评 + S7 体验分 Δ，**实现者不得自评** |
| 版本 | journal 记 best build / rejected / 剩余预算；`finish` 五项检查 | `v0.x.y` 版本 + 看板 + 体验分 Δ≥+0.5 + 连续 2 版无改进 → 红队 + 用户 pivot/iterate/stop |
| 互补点 | ① `playtesting.md` 的新手探针/awkward second round/按类型探针表 → 直接补 S5/S7 证据；② "Find the part worth playing twice" 与 `direction.md` 原话表 → S2 brief；③ `checkpoints.md` journal（pass 计数/截止/快照/`--web-report` 校验）→ S4/S3b 内部迭代；④ `web-game-playtest` → S5 浏览器证据；⑤ `game-visuals` 原话表与 4 条 Gotcha → S3a/S6 | 我们的强项：**独立角色评审/反刷分/版本化看板/预算 guard/止损**，Game Loop 没有 |
| 不采用 | 不让 Game Loop 替换 GTL 状态机；不把 agent 自评当 QA/美术签字；Ultra 无上限 pass 不进入 GTL 预算 | — |

### 15.4 本轮验证（详见 result）

- `find third_party/awesome-gamedev-agent-skills/skills -name SKILL.md | wc -l` = **82**；`router/SKILL.md` 1 个。
- 上游离线校验（在 `/tmp/agwas-upstream` 克隆上跑）：`python3 scripts/validate-skills.py --strict` → `Validated 83 skill file(s)… All checks passed.`；`python3 scripts/run-trigger-evals.py --check` → `triggers.json: 410 evals OK (256 should, 94 near-miss, 37 combo, 23 none) for 82 skills.`
- 在线 LLM 选择器 eval / `tests/web` Playwright 套件 / `tests/` unittest **未跑**（上游 `scripts/`、`tests/`、`triggers.json` 未 vendor，且需要模型判官或 `npm ci`）。
- `.claude/skills`：27 个 active 上游技能 + 3 个本地自有技能；`name` 与目录一致；26 个上游副本均带 `4a1a306d` 署名注释，14 个带 Project note（11 个版本敏感 + 3 个新增）。
- 7 个 agent：frontmatter 未改（`name == 文件名`）、§4 增加「技能路由」块、体积 8,752–11,413 B（≤12,288 B）；`python3 tools/agent_evolve.py --lint` → `7 roles / 0 issues / 0 broken links`。
- 7 个知识库：各新增 ≥1 条 v3.0 经验（合计 +11 条：MR +1 / designer +1 / AD +1 / artist +1 / engineer +3 / QA +3 / red-team +2），SOURCES +17 行，CHANGELOG 各 1 节。
