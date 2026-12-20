# game-artist · 经验条目（EXPERIENCE）

> 模板见 [`../TEMPLATE.md`](../TEMPLATE.md)；状态 `active` / `superseded`；每任务新增 ≤3 条，必须有来源 + 证据。
> 当前：4 条（active 4 / superseded 0）· 最近更新 2026-12-19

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
