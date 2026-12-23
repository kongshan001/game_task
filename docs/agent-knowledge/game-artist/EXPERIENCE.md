# game-artist · 经验条目（EXPERIENCE）

> 模板见 [`../TEMPLATE.md`](../TEMPLATE.md)；状态 `active` / `superseded`；每任务新增 ≤3 条，必须有来源 + 证据。
> 当前：12 条（active 12 / superseded 0）· 最近更新 2026-12-23

## E-20261204-001 · 像素弹簧链：卷曲按节累计 + 尾巴不能只画胶囊

- 场景/问题：2D 像素尾巴用 `curl*u`（u=i/(n−1)）画成光滑胡萝卜；只画变半径胶囊缺材质读出；截图时机跨过状态窗口。
- 做法：`target_i = base + curl*i + wave` 按节累计卷曲；尾巴结构 = 关节椭圆 + 外缘毛簇 + 深色环纹 + 小奶油尾尖；对照模式把静态角色缓存成 640×360 离屏图；截图躲状态窗口（前层 0.7 Hz 仅 0.7 s → 降频 0.2 Hz；攻击等 t≥0.55）。
- 效果/证据：web-pixel-breath 45/45 检查、0 console error；待机 59.6 FPS / P95 18.5ms（loadavg 28.9）、对照 60.0 FPS / P95 18.5ms（ops ~3964 → ~2195）；9 张 1280×720 + 10.2s MP4 + 2.31MB GIF；GT-R15。
- 来源：T-20261204-006 / `docs/experience/2026-12-04-pixel-spring-chain.md`；`game-tech/SOLUTIONS/rendering/R15-realtime-pixel-spring-chain.md`
- 适用范围/限制：像素/2D 软体与尾巴；参数按角色比例调整，不照搬像素数。
- 状态：active

## E-20261201-001 · GL Compatibility 2D SubViewport alpha 只有 2 bit → 开 `use_hdr_2d`

- 场景/问题：在 GL Compatibility 把透射率 T 存进 2D SubViewport 的 alpha，得到规则网点/棋盘。
- 做法：非 HDR 2D SubViewport 是 RGB10_A2（alpha 2 bit 带抖动）→ 设 `SubViewport.use_hdr_2d = true`（RGBA16F）；全屏 raymarch 用半分辨率 RT；乒乓每帧只让目标 `UPDATE_ONCE`、读另一张（1 帧延迟）；半分辨率别逐像素 jitter（固定半步 + 密度场噪声）。
- 效果/证据：0.7 读回 0.667，改后 0.7 → 0.698、正弦平滑；640×360/18 步 46.1 FPS（vs 全分辨率 1280×720/16 步 34.5，共享负载 load≈3）；111 checks `GROUND_FOG_SMOKE_OK`。
- 来源：T-20261201-012 / `docs/experience/2026-12-01-interactive-ground-fog.md`
- 适用范围/限制：Godot 4.6 GL Compatibility 的 2D SubViewport / 全屏后处理；额外开销 640×360 可忽略但需实测。
- 状态：active

## E-20261128-001 · Godot UI 属性顺序 + chibi 描边两条硬坑

- 场景/问题：1080 竖屏 UI `TextureRect` 整体溢出；卡面圆形头像区域全黑；程序化 chibi 读成贴纸。
- 做法：`TextureRect` 先设 `expand_mode=IGNORE_SIZE`、`stretch_mode=STRETCH_SCALE`、`custom_minimum_size=0`，**再**设 `size`；头像框先画框后画头像（或框透明中心）；chibi 用统一墨色外描边 + 内缩 3px 底部琥珀光，rim 不贴轮廓。
- 效果/证据：`ART_ASSETS_OK checks=120`；真实 GPU 1080/720/2340/25% 截图 + 5MB/8s GIF；T-20261128-002 交付 3 chibi（512×8 帧）/4 蚀灵/Boss/UI kit/8 组 VFX。
- 来源：T-20261128-002 / `docs/experience/2026-11-28-cultivation-autobattler-art.md`
- 适用范围/限制：Godot 4.6 UI 与程序化 2D 美术；3D 资产按 GT-S01 管线。
- 状态：active

## E-20261205-001 · sun/spec uniform 传能量/夜因子，不传 bool

- 场景/问题：水 shader 太阳高光只接 `sun_on`（夜间仍 true）与 `sun_color`，没乘 `sun_energy`，在 night_camp 机位出现 L*89.7 的整片白河。
- 做法：凡是 sun/spec 类 uniform，传能量/夜因子而不是 bool；夜景截图至少等 90 帧 @60；新增中文文案要重跑字体子集。
- 效果/证据：godot-valley-life 外放复评暴露 07/09 标“夜”实为黄昏（只等 12 帧/0.2 s）+ 夜河 L*89.7 → 4.2/10 REJECT；修复方向写入美术 brief。
- 来源：T-20261205-005 / `docs/experience/2026-12-05-valley-life-presentation-review.md`
- 适用范围/限制：昼夜/光照类 shader；已写入 agent §5 事故教训。
- 状态：active

## E-20261219-011 · 3px 命中边框内缩 1.5px 描边 + 1px 分隔线 y+0.5 像素对齐

- 场景/问题：S3b B2 背包命中态按 brief 直接对 `rect` 描 3px polyline，覆盖 y∈[172.5,175.5) → V3 采样行 y=175 只有半覆盖（G≈130 < 180）；1px 分隔线画在 y=319 被分到 318/319 两行（行 319 亮度≈24），且既有格子边框 AA 会渗到 y=316 行（37.3）→ V5「y=319 比 y=316 亮 ≥8」不过。
- 做法：外框用 `rect.grow(-width*0.5)` 再描 width（内缩 1.5 描 3px → 实占 y=174/175/176 三行全满）；1px 线端点 y+0.5 像素对齐（实占行 319）；验收用「x=353 连续 MINT 行数 == 3」+ 行均值差，而不是只看采样点均值。
- 效果/证据：`S3B_VISUAL_OK checks=32 failures=0`：顶边 (350..356,174..176) 均值 (95,227,192)、连续 MINT 行=3；行 319 亮度 59.6 vs 行 316 37.3（+22.4≥8）；`godot-extraction-raid/docs/team/v0.1.0/S3b_check_output.txt`。
- 来源：T-20261219-012 / `godot-extraction-raid/docs/team/v0.1.0/S3b_art.md` §5 / `godot-extraction-raid/scripts/hit_feedback.gd`
- 适用范围/限制：Godot `draw_polyline` / `draw_line` 居中描边且验收按像素行采样时；其他引擎线宽/对齐口径不同需重测。
- 状态：active

## E-20261219-012 · 同 CanvasItem 多层叠加按验收采样点定层序：耐久 pips 画在命中框之后

- 场景/问题：背包命中态 3px 外框的左下切角斜线正好穿过 (290,234)（耐久 pip0 中心）；pips 先画、命中框后画 → 该像素 CORAL 被混成 (182,162,139)，V4「(290,234) CORAL R≥200」失败（(296,234) 也被染成 MINT 混色）。
- 做法：同一 CanvasItem 内按验收采样点定层序——占用/选中 → 命中高亮 → 耐久 pips → 碎片/反馈行；把层序写进绘制模块注释，验收脚本对每个采样点逐像素断言（不只目测）。
- 效果/证据：(290,234)=(255,107,94) CORAL、(296,234)=(59,58,94)≈`#3b3a5e`、full 图两点 (242,234,216)=`#f2ead8`；V4 3/3 + V12 通过。
- 来源：T-20261219-012 / `godot-extraction-raid/docs/team/v0.1.0/S3b_art.md` §5 / `scripts/hit_feedback.gd`
- 适用范围/限制：2D 程序化 UI 叠加层；采样点落在描边路径上时必须核对绘制先后。
- 状态：active

## E-20261219-013 · S3b 纯视觉摆拍：RefCounted 绘制模块 + CanvasLayer 叠加层 + 固定机位 demo_*

- 场景/问题：GTL 把美术（S3b）与程序接线（S4）拆成两棒，S3b 不能改 `hud.gd`/`backpack_panel.gd`/`result_screen.gd`，却要产出可评审的 `after_s3b_*` 与 GIF。
- 做法：新增 RefCounted 全静态绘制模块 `scripts/hit_feedback.gd`；摆拍脚本用既有 `main.demo_*` 复刻 before 机位（同 `demo_stage_combat`/背包/撤离/结算流程），在 `CanvasLayer(layer=11)` 的 Node2D 里调用同一批 `draw_*` + 往 `main.fx` 池加世界层；需要改字/移位时叠加层用同底色遮罩重画并在 handoff 列出 S4 要改的宿主坐标；GIF 用 `--fixed-fps 30` 自驱 300 帧时间轴 → ffmpeg `fps=10,scale=720,palettegen 128`。
- 效果/证据：8 张 1280×720 真 GPU 图 + `demo.gif` 2.10MB（720×405/10fps/10s）；同机位 diff：HUD 5 面板 max 0.19/255、结算账本带外 0.16/0.11；smoke `286/286 failures=0`（0 改逻辑）；`EXTRACTION_B2_PREVIEW_OK count=8`、`S3B_VISUAL_OK checks=32 failures=0`。
- 来源：T-20261219-012 / `godot-extraction-raid/scripts/preview_b2_visual.gd` / `godot-extraction-raid/docs/team/v0.1.0/S3b_art.md` §3/§7
- 适用范围/限制：Godot 4.6 SubViewport 真 GPU 截图与 GTL 拆棒分工；预览遮罩只是摆拍手段，最终仍以 S4 真实逻辑 `after_b2_*` 为准。
- 状态：active

## E-20261220-007 · 低帧率 GPU 环境下验收态显隐用同步 inline style，不靠 CSS transition

- 场景/问题：web-papercraft-town 在本机 Intel HD 6000 + 并行负载下 rAF 实测 1.55 fps（3 帧/1.935 s）；`body.hinted #firstHint{opacity:0;transition:.3s}` 加类 3.9 s 后 `getComputedStyle().opacity` 仍为 1（帧间 transition 不推进，`setTimeout` 也被长渲染饿死）→ V7（restart 后立即断言 opacity ≥0.9）/V8/V20 会随机 FAIL。
- 做法：显隐由纯视觉模块同步写 `el.style.opacity`（0/1）+ 保留 `body.hinted`/`body.view-close` 类作钩子；动画态（hover 折痕/提亮）用 rAF 内**真实 dt**（不 clamp 到 0.1）步进，低帧率下 1 帧到位；对 `window.__papercraft.{restart,triggerSpot,setView}` 只读包装，调用原函数后同步采样一次状态（不改玩法）。
- 效果/证据：probe2：reset 后立即 op 1；`triggerSpot+step(0.9)` 后 op 0；restart 后立即 op 1；`setView('bridge')` 后 `.intro` op 0 / overview 1；`s3b_check.cjs` B13/B14 通过。
- 来源：T-20261220-009 / `web-papercraft-town/docs/team/v0.1.0/S3b_art.md` §2.1/§5-① / `src/fold_hint.js`
- 适用范围/限制：验收在低帧率 GPU 上跑 opacity/显示类断言时；正常 60 fps 环境可把 transition 加回，不影响阈值。
- 状态：active

## E-20261220-008 · hover 提示的 bbox 裁图均值阈值要按对象覆盖率标定；newly_dark 受自身墙脚遮挡

- 场景/问题：V4 要求 bbox+14 裁图 `dL_mean∈[1.5,10]`、`newly_dark≥60`；只做材质 color×1.24 时 windmill clip 均值仅 0.65（对象只占 clip ~12–16% 像素）；house 折痕沿 w×d 底部矩形画且遮挡含贴地墙脚 → house1 53 / house3 43 < 60。
- 做法：倍率扫参（仅提亮 k=1.5/1.8/2.1/2.4 → 1.43/2.01/2.47/2.84）选 `HL_K=(1.9,1.87,1.79)`（暖偏置不改色相）；遮挡只计 `hit.y>0.22`（墙脚不遮自身折痕底线）；小屋足迹外扩 0.15（折边留白）；移开恢复用原始 r/g/b 精确回写（diff 0.00）。
- 效果/证据：7 件 `dL_mean` 2.05–6.31、`changed_pct` 16.2–46.8%、`newly_dark` 82–332、恢复 0.00（`S3b_art.md` §2.3–2.4）。
- 来源：T-20261220-009 / `web-papercraft-town/docs/team/v0.1.0/S3b_art.md` §2.3/§2.4 / `src/fold_hint.js`
- 适用范围/限制：three.js Lambert + ACES 后处理、验收按「目标 bbox+pad 裁图均值」计分时；换光照/后处理须重标。
- 状态：active

## E-20261220-009 · 屏幕空间定宽贴地折痕：2D 覆盖 canvas + 遮挡投影缓存（优于 LineSegments）

- 场景/问题：WebGL `LineSegments` 线宽恒 1px，做不了「2.5px 墨 + 4.5px 奶油衬边 + dash 7/6px」；直接叠 2D 线又会画到地标身上。
- 做法：独立 `#foldCue` 2D canvas（z-index 2、pointer-events none）；沿世界足迹每 0.08 单位采样，Raycaster 对全部铰链 content 判遮挡（`hit.y>0.22`），连续可见段投影成屏幕折线并按 cam pose 缓存；奶油粗线在下、墨虚线在上同 dash 相位；只对 hover 目标算一次（windmill 80 采样 ≈10–15 ms）。
- 效果/证据：windmill/bridge/house 折痕只出现在地面可见侧、屋顶/塔遮挡处自动断开（`shots/after_overview_1440x900.png`、`after_windmill_view_1440x900.png`；diff 表 §2.4）。
- 来源：T-20261220-009 / `web-papercraft-town/docs/team/v0.1.0/S3b_art.md` §1.3 / `src/fold_hint.js`
- 适用范围/限制：three.js 场景上叠屏幕空间描边（贴地折痕/选框/足迹提示）；镜头移动时才重算，静态机位零开销。
- 状态：active

## E-20261220-010 · 「加特效」前先做减法：game-visuals 4 条红旗 + 低特效/静音仍可读（v3.0）

- 场景/问题：画面不够好看时第一反应是加粒子/bloom/发光，结果主次被淹没、低配掉帧，或把减动效/静音一开提示就没了。
- 做法：按 `game-visuals` 4 条 Gotcha 设计实现：① 效果让一切更吵 → 先让背景更暗更静，最亮 accent 只留少数处，再考虑粒子数/bloom；② 只在屏幕空间成立的效果镜头一转就穿帮 → 用 probe/平面反射或受支持 fallback；③ 昂贵但显慢 → 同设备比帧时间，先降 overdraw/特效分辨率/更新频率；④ 低特效/静音后线索消失 → 保留稳定形状/声音/动作线索，避免快速高对比闪烁，遵守 reduce-motion。另：`create-game-assets` v3.0 矢量/Canvas/程序化 art 可把色板/形状规则/来源留源码，动画元素命中区全程稳定（旋转地标会改 SVG bounds）；`game-feel` v3.0 hit-stop 改模拟时间要测输入与计时器，视觉变化放碰撞体之外。
- 效果/证据：T-20261220-010 读上游 v3.0.1 `game-visuals/SKILL.md`（Gotchas/Verify）、`create-game-assets/SKILL.md`、`game-feel/SKILL.md`（Changed 2026-12-14）；本地 active `.claude/skills/{game-visuals,create-game-assets,game-feel}/`。
- 来源：T-20261220-010；https://github.com/gamedev-skills/awesome-gamedev-agent-skills（commit `4a1a306d`，v3.0.1，访问日期 2026-12-20，Apache-2.0）；`docs/workflows/game-dev-skill-router.md`
- 适用范围/限制：S3b 光照/VFX/材质/UI 反馈实现；Godot 4.6 GL Compatibility 用 R17 fallback 并真实 GPU 截图；不改变「真实 GPU + 目标尺寸 + before/after」验收。
- 状态：active

## E-20261223-001 · 新增/更新关键资产在「项目画布」资产表加一行（路径 + 来源/许可 + 用在哪）；素材 provider 走 BYOK 记账

- 场景/问题：S3b 产出多张 after 图 / GIF / 3D / 音频后，下游（QA/AD/README/版本卡）要重复找路径；素材生成用了哪个 provider/许可常只留在 result 文本里。
- 做法：每产出一个关键资产，在 `docs/PROJECT_CANVAS.md`「资产」表加一行（类型 / 相对路径 / 来源·许可〔原创 / CC0 / provider 名〕 / 用在哪），模板 `docs/game-team/templates/PROJECT_CANVAS.template.md`；图片/视频/3D/音频都登记，未做的写 `—`；素材生成 provider 只记 provider 名与产出（密钥不写），可对照 OhMyGame 内置媒体 provider（Seedream/Seedance/Seed Audio/Tripo/Meshy/ElevenLabs 等，BYOK）确认同类能力是否已有。
- 效果/证据：模板已落地；OhMyGame 内置 12 个媒体插件、实测 49 个可配 key provider（`docs/ohmygame-eval/README.md` §2.5 / §3.2 第 15 项）。
- 来源：T-20261223-002；`docs/game-team/templates/PROJECT_CANVAS.template.md`；https://github.com/WhiteTowerAI/ohmygame（访问日期 2026-12-23，Apache-2.0）
- 适用范围/限制：画布不替代 README「效果展示」/ `CREDITS.md` / 来源对照；不因 OhMyGame 市场同名 Skill 就下载使用；不新增依赖/不付费。
- 状态：active
