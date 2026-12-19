# 屿光拼筑 · ISLET LIGHT

> 任务 `T-20261218-003` · 复刻 B 站视频《Astra完成的3D建筑拼接游戏》（`BV1SWY36wE5W`，142 s）里展示的 **cozy 3D 建筑拼接 / 微缩棋盘拼图** 核心玩法。
> **原创名称 / 原创程序化 3D 美术 / 原创中文文案 / 代码合成音效**（不复制视频里的素材、品牌与文案）。
> Godot **4.6** · GL Compatibility · **1280×720** · 24 种原创积木 + 3 座小屿（8 / 9 / 12 块）· 零外部模型/贴图/字体/音频/运行时库（`asset_ids=[]`）。
> 性能（1280×720 · Intel HD 6000 · GL，SubViewport，vsync off）：title 123.0 / play_start 96.7 / snap_preview 104.2 / mid_build 97.0 / complete 125.5 / level3_harbor 95.5 FPS，P95 11.81–15.23 ms，dc 42–75，tris ≤ 30.7k（`docs/perf.json`）。

## 效果展示

![拼筑中 · 进度 4/8 + 锚点吸附提示](docs/shots/06_progress_snap.png)

![完工 · 晨露花坊（1100 分 / 8 回合 / 完美无瑕）](docs/shots/07_complete.png)

![第 3 屿 · 层叠山港（12 块：彩色屋舍 + 拱桥 + 栈桥 + 路灯）](docs/shots/10_level3_harbor.png)

![13.8 秒实机 autoplay 演示 GIF](media/building-puzzle-demo.gif)

- 完整演示视频：[`media/building-puzzle-demo.mp4`](media/building-puzzle-demo.mp4)（1280×720 · **13.8 s** · 30 fps · 3.3 MB；30 fps 实机录制，第 1 屿 8 块全解 → 完工 → 第 2 屿水面）
- GIF：`media/building-puzzle-demo.gif`（800px / 10 fps / 112 色 / 3.9 MB ≤ 8 MB）
- 全部 14 张 1280×720 真实 GPU 截图（`docs/shots/`）：
  `01_title` 标题 · `02_play_start` 选中主屋 + 锚点错朝向 · `03_snap_exact` 旋转后完美预览 · `04_place_exact` 放置中（落位 + 落尘 + `+100`）·
  `05_invalid_preview` 非法预览（红 ghost）· `05b_invalid_feedback` 非法 toast · `06_progress_snap` 进度 4/8 + 吸附提示 · `07_complete` 完工结算 ·
  `08_level2_water` 第 2 屿水面初始 · `09_level2_snap` 水面吸附预览 · `10_level3_harbor` 第 3 屿山港 · `11_help` 操作说明 · `12_pause` 暂停 · `13_worlds` 小屿图鉴
- 参考拆解：`docs/参考拆解.md`（参考帧只在本地 `/tmp/building_puzzle_ref/`，不入库）
- 来源与效果对照：`docs/复刻来源与效果对照.md` · 技术细节：`docs/TECH.md` · 迭代：`docs/迭代记录.md` · 许可：`CREDITS.md`

## 运行

```bash
# 首次检出（生成 .godot 导入缓存）
godot --headless --path godot-building-puzzle --editor --quit
# 游玩（1280×720 窗口）
godot --path godot-building-puzzle --resolution 1280x720
# 自动演示（bot 完整解完第 1 屿 → 展示第 2 屿，约 13.8 s）
godot --path godot-building-puzzle --resolution 1280x720 -- --autoplay
```

### 怎么玩（3 座小屿）

把左下角**当前积木**放到蓝图位置上：光标靠近蓝图锚点会自动**吸附**（琥珀色 = 朝向不对 → 按 Q/E 旋转；金色 = 完美对接；薄荷色 = 合法自由摆放；红色 = 非法）。
每座小屿的全部蓝图积木**完美归位**即完工。

| 操作 | 按键 / 鼠标 |
| --- | --- |
| 移动光标 | 鼠标移动（射线落到棋盘）或 `W A S D` / 方向键（屏幕相对） |
| 放置当前积木 | 鼠标左键 / `空格` / `Enter` |
| 旋转 90° | `Q` 逆时针 · `E` 顺时针（吸附时看左下角「还差 N 步朝向」） |
| 换积木 | `Tab` / `Shift+Tab`（自动跳过已放块；放完自动选下一块） |
| 撤销 / 重置本屿 | `Z` / `R` |
| 切屿（已解锁） | `1` `2` `3` 或「关卡图鉴」 |
| 环绕镜头 / 缩放 / 平移 / 复位 | 右键拖拽 / 滚轮 / 中键或 `Shift+右键` 拖拽 / `F` |
| 操作说明 / 暂停 / 静音 | `H` / `Esc` / `M` |
| UI 按钮 | 左下积木卡、右下 `撤销 Z` `重置 R`、中下 `视角复位 F` `操作说明` `关卡图鉴`；标题/完工卡按钮可点 |

**拼筑规则（全部在 `scripts/puzzle_sim.gd`，457 项 smoke 覆盖）**

1. **地形**：积木只能放在对应地形（陆地 / 水面），不能与已放积木或石基重叠。
2. **连接**：除浮标外都要挨着已有积木或石基；**栈桥**要一头接岸；**灯塔**要贴岸；**拱桥**（2×1 跨水）两端都要接岸或石台。
3. **吸附 / 朝向**：光标在蓝图目标格 1 格晕圈内自动吸到蓝图原点；吸附后还差朝向时先提示「还差 N 步朝向（Q / E 旋转）」，转对即 **完美归位**。
4. **计分**：完美归位 **+100** 并计入完成度（`matched / slots`）；位置合法但不在蓝图 = **自由摆放 +25**（不计完成度，可按 `Z` 撤销重放）；全部蓝图归位 = 完工 **+200**；零自由摆放且零撤销 **再 +100**（完美无瑕）。`回合` = 放置次数（越少越漂亮）。
5. **完工**：全部蓝图槽位完美归位 → 完工卡（得分 / 回合 / 用时 / 评价）→ 解锁下一屿 → 可「下一屿 / 再拼一次 / 回到图鉴」。

**三座小屿**

| # | 名称 | 地形 | 积木 | 石基 | 完美满分 | 说明 |
| --- | --- | --- | ---: | --- | ---: | --- |
| 01 | 晨露花坊 | 全陆地 | 8 | 旧花台石基 (2,2) | 1100 | 花坊主屋 + 侧屋 + 长椅 + 花棚 + 花牌 + 推车 + 陶盆 + 小树 |
| 02 | 潮汐灯塔 | 陆地 + 水面 | 9 | 旧灯座石基 (2,2) | 1200 | 潮汐灯塔（贴岸）+ 守塔小屋 + 栈桥（接岸）+ 小帆船 + 浮标 + 灯柱 + 木箱 + 礁石 + 晒网架 |
| 03 | 层叠山港 | 水湾 + 拱桥 | 12 | 旧石阶台基 (0,1) | 1500 | 4 栋彩色屋舍 + 花棚 + 小树 + 石拱桥（两端接岸）+ 灯柱 + 木栈桥 + 双帆小船 + 小划艇 + 浮标 |

## 验收 / 复现

```bash
bash godot-building-puzzle/tools/verify.sh                                  # 全链路 → docs/verify_summary.txt → ALL_PASS
godot --headless --path godot-building-puzzle --quit-after 600              # headless 600 帧 0 ERROR
godot --headless --path godot-building-puzzle -s tools/smoke_building_puzzle.gd
#  → BUILDING_PUZZLE_SMOKE_OK checks=457 failures=0
godot --path godot-building-puzzle --resolution 1280x720 -s tools/perf_building_puzzle.gd        # → docs/perf.json
godot --path godot-building-puzzle --resolution 1280x720 --fixed-fps 60 -s tools/screenshot_building_puzzle.gd
#  → BUILDING_PUZZLE_SHOTS_OK count=14
godot --path godot-building-puzzle --resolution 1280x720 --fixed-fps 30 --quit-after 480 -- --autoplay   # 13.79 s
bash godot-building-puzzle/tools/build_media.sh                             # → media/*.mp4 + *.gif
```

| 验收项 | 结果（实测） |
| --- | --- |
| import (`--headless --editor --quit`) | 0 ERROR |
| headless 600 帧 | 0 ERROR |
| smoke | `BUILDING_PUZZLE_SMOKE_OK checks=457 failures=0` |
| real GPU autoplay | `[auto] finished t=13.79 score=0 level=1`；第 1 屿 `complete level=0 score=1100 turns=8 perfect=true`；0 ERROR |
| 截图 | `BUILDING_PUZZLE_SHOTS_OK count=14`（1280×720，Intel(R) HD Graphics 6000） |
| 媒体 | MP4 13.8 s / 3.3 MB / 1280×720 30fps；GIF 3.9 MB |
| perf | `docs/perf.json`（6 用例；每轮 loadavg 与多次采样窗口均记录） |

## 技术要点（详见 `docs/TECH.md`）

- **逻辑 / 视图分离**：`puzzle_sim.gd`（`RefCounted`，无节点/无渲染）被 smoke、bot、截图、perf 共用；事件队列驱动视图/音效/反馈。
- **光照**：本机 GL Compatibility 直射光/实时阴影不可靠 → 按 **GT-R17** fallback：全部 `unshaded` + 顶点色烘焙明暗 + 代码生成径向软影；无 Light3D / WorldEnvironment。
- **原创程序化 3D**：`mesh_builder.gd`（盒/圆柱/球/圆角台/双坡屋顶/山墙）+ `piece_factory.gd`（24 积木 + 3 石基）；每个积木 1 个 `ArrayMesh`（1 draw call），缓存复用；棋盘整块 1 个 mesh；彩纸 4 层 `MultiMesh` × 24。
- **交互**：3D 光标（框 + 朝向箭头）+ ghost 四色状态 + 蓝图标记 + 金色选中框；射线 → 平面 → `world_to_cell`；`rot ∈ 0..3` 与 `rotation.y = -rot·π/2` 一致（smoke 校验）。
- **相机**：球坐标轨道，右键拖拽 / 滚轮 / 中键·Shift+右键 / F 复位；标题与完工自动缓慢环绕；trauma² 震屏。
- **音效**：13 条代码合成 `AudioStreamWAV`（16-bit / 22050 Hz）。

## 项目结构

```text
godot-building-puzzle/
├─ project.godot · scenes/main.tscn
├─ scripts/   puzzle_sim.gd · piece_factory.gd · mesh_builder.gd · board_view.gd · hud.gd · sfx.gd · main.gd
├─ tools/     smoke_building_puzzle.gd · autoplay_bot.gd · screenshot_building_puzzle.gd · perf_building_puzzle.gd
│             build_media.sh · verify.sh
├─ docs/      参考拆解.md · 复刻来源与效果对照.md · TECH.md · 迭代记录.md · perf.json · verify_summary.txt · shots/*.png
├─ media/     building-puzzle-demo.mp4 · building-puzzle-demo.gif
└─ README.md · CREDITS.md
```

## 原创与许可

- 全部 3D 几何 / 棋盘 / 标记 / 软影 / 彩纸 / HUD / 文案 / 名称均为本项目原创（代码生成）；音效为代码合成；仓库不含任何参考视频帧或第三方素材。
- 参考视频只用于机制与视觉语言研究（抽帧只在 `/tmp/building_puzzle_ref/`，不入库）；未复制其品牌、名称、文案、模型、贴图、音频。
- 字体走系统 `SystemFont`（不打包字体文件）；Godot 4.6 MIT。详见 `CREDITS.md`。

## 已知限制

- 参考是 8 个世界 / 约 10×10 棋盘【推断】；本复刻是 3 座递进小屿 / 8×8 棋盘。
- 未做：参考的「唤醒换装」动画（屋顶换条纹棚）、独立 Preview 预览模式、BGM / 音量 / 画质档位、鼠标拖拽 ghost（改为光标 + Q/E 旋转）。
- 共享主机验收时其它 worker 的 Playwright/ffmpeg 与系统 Spotlight 让 loadavg 在 11–23 波动；`perf.json` 记录每轮 loadavg 与全部采样尝试，性能结论以低负载窗口为准。
- 单 worker 完成（未做独立美术/QA 复评签字）；所有参数与证据在 `docs/` 内可复核。
