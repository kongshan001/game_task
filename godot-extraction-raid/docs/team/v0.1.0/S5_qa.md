# S5 · QA 独立验收 — v0.1.0（B2 背包即护甲 · 第 1 次尝试）

> 任务：`T-20261220-001`（GTL `GTL-20261219-173826` · v0.1.0 · S5_qa · 第 1 次尝试）· 根任务 `T-20261219-008` · 父任务 `T-20261219-013`（S4 程序实现）
> 角色：`game-qa-lead` · 生成：2026-12-20 10:29 CST · 上游口径：`S2_design.md` §8（A1–A9 / K1–K7）、`S3a_art_brief.md` §4–§6（V1–V17）
> 被验构建：HEAD `c19139b`（T-20261219-013 S4 提交；工作区无代码改动）
> 环境：Godot 4.6.stable.official.89cea1439 · GL Compatibility · 1280×720 · 真实 GPU `Intel(R) HD Graphics 6000` · macOS 共享主机
> 只读声明：**未改游戏代码/资产/其他 stage `.json`/`docs/game-team/state.json`/`versions.*`/`docs/perf.json`**；新增 4 个 QA 探针（见 §13）与 `shots/qa_*.png`、`S5_qa*` 输出、`docs/verification.txt` 追加。

---

## 1. 结论（先读）

**判定：PASS**（`gate.name = G6_qa`，`gate.pass = true`，`status = pass`，`next = S6_art_review`）
**P0 = 0 · P1 = 0 · 无回归 · 0 console ERROR · P95 14.32ms ≤ 33.33ms · avg 96.29 FPS ≥ 30**

| 层 | 结论（全部为 QA 独立重跑，不是抄 S4 文件） |
| --- | --- |
| **E0 逻辑** | headless 600 帧 → exit 0 / 0 ERROR / 0 WARNING；smoke → **`EXTRACTION_SMOKE_OK checks=374 failures=0`**（旧 286 未删改 + 新 B2 88 ≥30；2 连跑一致）；autoplay → **`EXTRACTION_AUTOPLAY checks=24 failures=0` / `EXTRACTION_AUTOPLAY_OK`**（旧 20 + 4 挡弹）；**QA 独立探针 61/61**（`QA_B2_PROBE_OK`） |
| **E1 视觉** | QA 真实 GPU 自拍 5 张 1280×720（`shots/qa_01..05`）+ 25%/灰阶/剪影/4× 派生 → `QA_SHOTS_CHECK_OK checks=14 failures=0`；S4 `check_b2_visual.py` 重跑 **36/36**、S3b `check_s3b_visual.py` 重跑 **32/32**；10s GIF `demo_b2_s4.gif` 3.65MB ≤8MB |
| **E2 量化** | QA 独立 perf：**avg 96.29 FPS / P95 14.32ms / P99 15.37 / 1% low 61.16 / dc avg 198.5 max 232 / nodes 117**，loadavg `{ 2.51 5.32 4.46 }`；vs 基线 51.04 / 28.46 / 230 → **avg +88.7% / P95 −49.7% / dc +2**（退化 0%）。补充：B2 反馈激活 5s → avg 87.92 / P95 15.53ms / dc max 254 |
| **可玩性** | 首操作 901ms（headless 代理：启动→基地可点部署）+ 一次真实点击进行动；autoplay 24/24 走通核心循环；无卡死；重开/存档正常；**QA「受击无法归因」= 0**（11/11 事件三处一致） |
| **K 条件** | K1 代理=0；K2 代理：空包 10 发 90 伤害 vs L1 正 54 / 背 45（非空包最优）；K4/K7 未触发；**K3/K5/K6 = NOT ASSESSED（S7/S6）** |
| **留给下一棒** | A7（S6 加权≥7.0 且 P0=0）→ `S6_art_review`；A8（S7 可感知 / Δ≥+0.5）→ `S7_player_review`；README 效果展示仍是 S3b 摆拍（见 §9，非阻断） |

> 一句话：**E0/E1/E2 三层证据均为 QA 独立重跑通过；未发现 P0/P1；G6 fail-closed 门禁全绿 → 放行到 S6 独立美术复评。**

---

## 2. 环境与命令

**环境（实测）**：`2026-12-20 10:19 CST` · `godot 4.6.stable.official.89cea1439` · `git HEAD c19139b` · 磁盘 12Gi 可用；采样时 loadavg `{ 2.43 5.50 4.50 } → { 2.51 5.32 4.46 }`（主机共享，S4 实测时为 `{ 2.58 2.81 2.70 }`，第一次 headless 前曾见 `26.50` 的瞬时高峰 → **等负载回落后才做 perf**）。

| # | 命令（在仓库根目录） | 原始输出（`docs/team/v0.1.0/`） | 结果 |
| --- | --- | --- | --- |
| Q1 | `godot --headless --path godot-extraction-raid --quit-after 600` | `S5_qa_headless_output.txt` | exit 0；仅引擎 banner；ERROR/WARNING=0 |
| Q2 | `godot --headless --path godot-extraction-raid -s tools/smoke_extraction.gd`（×2） | `S5_qa_smoke_output.txt` / `S5_qa_smoke_run2_output.txt` | `EXTRACTION_SMOKE_OK checks=374 failures=0`（2 连跑） |
| Q3 | `godot --path godot-extraction-raid --resolution 1280x720 -s tools/autoplay_extraction.gd` | `S5_qa_autoplay_output.txt` | `EXTRACTION_AUTOPLAY checks=24 failures=0` / `EXTRACTION_AUTOPLAY_OK`；wall≈10s |
| Q4 | `godot --path godot-extraction-raid --resolution 1280x720 -s docs/team/v0.1.0/qa_perf.gd`（QA 独立探针，fresh 进程，vsync off） | `S5_qa_perf.json` / `S5_qa_perf_output.txt` | `QA_PERF_OK`（见 §3 A4） |
| Q5 | `godot --headless --path godot-extraction-raid -s docs/team/v0.1.0/qa_probe_b2.gd`（QA 独立探针） | `S5_qa_probe_b2_output.txt` | `QA_B2_PROBE_OK checks=61 failures=0` / `QA_ATTRIBUTION total=11 fail=0` |
| Q6 | `godot --path godot-extraction-raid --resolution 1280x720 -s docs/team/v0.1.0/qa_screenshot.gd` → `python3 godot-extraction-raid/docs/team/v0.1.0/qa_check_shots.py` | `S5_qa_shots_output.txt` / `S5_qa_visual_check_output.txt` | `QA_SHOTS_OK count=5` → `QA_SHOTS_CHECK_OK checks=14 failures=0` |
| Q7 | `python3 godot-extraction-raid/tools/check_b2_visual.py`；`python3 godot-extraction-raid/docs/team/v0.1.0/check_s3b_visual.py` | `S5_qa_recheck_b2_visual_output.txt` / `S5_qa_recheck_s3b_visual_output.txt` | `B2_VISUAL_OK checks=36 failures=0`；`S3B_VISUAL_OK checks=32 failures=0` |
| Q8 | `git diff c19139b^ c19139b -- godot-extraction-raid/tools/smoke_extraction.gd \| grep '^-'` | 本报告 §3 A9 | 删除行 0（旧 286 未改） |

**备注**：`tools/perf_extraction.gd` 会把结果写到 `docs/perf.json`（Engineer 文件），QA 按所有权不改它 → 用同协议 QA 探针写 `S5_qa_perf.json`；`docs/perf.json` 保持 S4 原样（V13 读取的仍是 S4 实测）。

---

## 3. 结果表（S2 验收 A1–A9 + G6 门禁）

| 项 | 阈值 / 期望 | 实测（QA 独立） | 证据 | 结论 |
| --- | --- | --- | --- | --- |
| **A1** smoke | `EXTRACTION_SMOKE_OK checks≥316 failures=0`；旧 286 全过；新断言 ≥30 | **`checks=374 failures=0`**；PASS 374 / FAIL 0；旧 286 = 374 − 新 B2 88；`git diff` 旧 smoke 删除行 **0**（仅新增 + 1 行场景 setup `demo_aim_at(−200,0)`，让「远程哨兵弹丸命中玩家」场景的来袭落背侧空半区→原伤害 9，语义不变）；2 连跑逐行 diff 仅 3 行计时文案（2 处 `build_ms` + 1 处暂停计时 0.19/0.20） | Q2 / §2 | ✅ |
| **A2** headless | 0 ERROR / 0 WARNING | exit 0；输出仅引擎 banner（78 B）；ERROR/WARNING grep=0 | Q1 | ✅ |
| **A3** autoplay | `EXTRACTION_AUTOPLAY_OK 20/20` + ≥1 步挡弹演示 | **24/24**：旧 20 全过 + 4 步 B2（挡下 / blocked+1 / hurt_flash=0+HP 不变 / toast mode=destroy）；wall≈10s；ERROR/WARNING=0 | Q3 | ✅ |
| **A4** perf | avg ≥30 且 ≥45.9；P95 ≤33.33 且 ≤31.3；dc max ≤280；退化 ≤10%；记 loadavg | **avg 96.29 / P95 14.32ms / P99 15.37 / 1% low 61.16 / dc avg 198.5 max 232 / nodes 117 / objects 615 / 964 帧 / loadavg `{ 2.51 5.32 4.46 }`**（vs 基线 51.04 / 28.46 / 230 → avg +88.7%、P95 −49.7%、dc +2、退化 0%） | `S5_qa_perf.json` | ✅ |
| **A4+** B2 反馈激活（QA 补充） | 同阈值（35 补充） | 5s / 4 轮 × 3 连发 = 12 发 12 挡：**avg 87.92 / P95 15.53ms / P99 16.89 / 1% low 53.29 / dc avg 222.4 max 254**（≤280）/ 440 帧 | 同上 `b2_active` | ✅ |
| **A5** 挡弹判定 | 正面/背侧各 ≥1；挡→HP 不变/耐久−1；耐久 0→损毁移除；半区全空→原伤害；近战不挡；三连发逐发重扫；新断言 ≥30 | QA 探针 61/61：正 `scope_mini(0,0) 2→1→0→移除`、`medgel×3→移除`、`signal_core×2→移除`，第 5 发未挡下 HP 91+invuln>0；背 `master_plate(2,3) 4→3→2→1→0`、`tape_reel(0,2)→移除`，第 6 发未挡下 HP 91；θ=90°→front、dot<0→back、旋转系；三连发逐发重扫 3 挡且 invuln=0；近战不挡（`enemy.gd:334` 直调 `take_damage`，smoke 实测 −14 HP86）；账本聚合 `[scope_mini×1 168, medgel×3 78, signal_core×2 464]`；新断言 88 ≥30 | Q5 / `S5_qa_smoke_output.txt` | ✅ |
| **A6** 受击可读 | 每次挡弹 1.5s 内高亮命中格；结算「挡下 N 发 / 损毁 M 件」；「受击无法归因」=0 | 挡弹后 0.3s toast+背包高亮仍在、~1.7s 消失；暂停（开包）期间计时仍走（0→0.31）；未挡下→hurt_flash>0 与挡弹 hurt_flash=0 可区分；**归因计数 11 事件（9 挡+2 未挡下）失败 0**；结算 `b2 == block_log == {blocked:3, destroyed:[scope_mini×1 168, medgel×3 78]}`；像素 Q1/Q4/Q5/Q12 全过 | Q5 / Q6 | ✅ |
| **A7** 视觉链 | S6 加权 ≥7.0 且 P0=0；有同机位 before/after + 10s GIF ≤8MB | **QA 侧就绪**：before_* 12 张（S3a）+ after_b2_* 14 张（S4）+ `demo_b2_s4.gif`（720×405/10fps/100 帧/10.0s/**3.65MB**）+ mp4（1280×720/30fps/300 帧/10.0s/0.74MB）+ QA 自拍 5 张；**S6 加权分与 P0 = NOT ASSESSED（下一 stage）** | ffprobe / shots | ⏳ S6 |
| **A8** S7 可感知 | perceivable_delta=true；体验分 Δ≥+0.5 | **NOT ASSESSED（下一 stage S7）** | — | ⏳ S7 |
| **A9** 无回归 | 旧核心循环全过；P0=0；P1 不增 | 旧 smoke 286 全过（未改断言）；旧 autoplay 20 全过；S3b 32/32、B2 36/36 重跑；存档 `to_dict()` 5 键 / `snapshot()` 4 字段不变；新一局账本清零；**P0=0、P1=0（基线 0/0，不增）** | §3 表 | ✅ |
| **G6** 门禁 | QA PASS + P0=0 + 无回归 + 0 console ERROR + P95≤33.33 + avg≥30 + 退化≤10% | 全部满足 | `S5_qa.json` | ✅ **PASS** |

### 3.1 性能对照（1280×720 · vsync off · fresh 进程 · 预热 2s + 10s 采样）

| 指标 | v0.0.0 基线 | S4 实测（T-013） | **QA 实测（T-001）** | 阈值 | 结论 |
| --- | ---: | ---: | ---: | --- | --- |
| avg FPS | 51.04 | 109.67 | **96.29** | ≥30 且 ≥45.94（基线×0.90） | ✅ |
| P95 ms | 28.46 | 13.12 | **14.32** | ≤33.33 且 ≤31.31（基线×1.10） | ✅ |
| P99 / 1% low | 36.82 / 25.93 | 14.02 / 67.89 | **15.37 / 61.16** | — | — |
| dc avg / max | 200.2 / 230 | 198.5 / 232 | **198.5 / 232** | ≤280 | ✅ |
| node_count | 117 | 117 | **117** | ≤117 | ✅ |
| loadavg | `{ 6.57 5.83 6.26 }` | `{ 2.58 2.81 2.70 }` | `{ 2.51 5.32 4.46 }` | 记录即可 | — |
| 相对基线 | — | +114.9% / −53.9% | **+88.7% / −49.7%** | 退化 ≤10% | ✅ 退化 0% |
| **B2 反馈激活 5s**（QA 补充） | — | （S4 未测） | **avg 87.92 / P95 15.53ms / P99 16.89 / dc max 254** | ≥30 / ≤33.33 | ✅ |

- 说明：QA 实测 96.29 比 S4 的 109.67 低 12.2%、P95 高 9.1%，与 loadavg（5.32 vs 2.58）上升一致（本机共享，同场景负载差 15–50% 为已知口径）；**两次都远高于阈值**，且「相对上一版（v0.0.0）」是大幅改善而非退化。
- B2 激活补充采样：标准 perf 场景 `demo_god=true`（与基线同场景）不会触发挡弹 → toast/高亮/碎裂/世界层 FX 成本在标准 perf 中不可见；QA 补测后 dc max 232→254（+22，仍 ≤280 预算）且 avg/P95 仍达标 → **反馈层不破性能预算**。
- 截图 FPS 不作为性能结论；正式值来自独立 fresh 进程探针。

---

## 4. 证据索引（E0 / E1 / E2）

### E0 逻辑（`docs/team/v0.1.0/`）
- `S5_qa_headless_output.txt` — Q1（exit 0，0 ERROR/0 WARNING）
- `S5_qa_smoke_output.txt` / `S5_qa_smoke_run2_output.txt` — Q2（374/374 ×2，逐行 diff 仅 3 行计时文案）
- `S5_qa_autoplay_output.txt` — Q3（24/24 + OK）
- `S5_qa_probe_b2_output.txt` — Q5（QA 独立探针 61/61；`QA_ATTRIBUTION total=11 fail=0`；`QA_FIRST_ACTION_MS=901`；`QA_K2_10SHOTS empty=90 l1_front=54 l1_back=45 full_24x1x1=0`）
- 既有（只读引用）：`S4_smoke_output.txt` / `S4_autoplay_output.txt` / `S4_headless_output.txt`

### E1 视觉（`docs/team/v0.1.0/shots/`）
| QA 自拍（真实 GPU SubViewport 1280×720，真实逻辑路径） | 测的什么 | 断言（`S5_qa_visual_check_output.txt`） |
| --- | --- | --- |
| `qa_01_block_hud_1280x720.png`（+`_25pct`/`_grayscale`/`_silhouette`） | 交火中挡弹：世界层「挡下」+ 弧 + HUD toast 迷你格 | Q1 (41,577) 3×3=(95,227,192) G=227 G−R=132；Q2 world MINT 394≥250；Q3 红边 CORAL=0；Q4 toast MINT 1427 |
| `qa_05_block_hud_after16_1280x720.png` | 1.6s 后 toast 消失 | Q5 (41,577) G−R=5 <40 |
| `qa_02_block_backpack_1280x720.png`（+`_4x`） | 背包命中态：3px MINT 边 / 命中格最亮 / 耐久点 / 半区 | Q6 顶边 (95,227,192)；Q7 连续 MINT 3px；Q8 命中格 G−R=52；Q9 其余占格 G−R=31 |
| `qa_03_destroy_backpack_1280x720.png` | 损毁碎裂 + 反馈行 | Q10 CORAL 1172≥400；Q11 反馈行 CORAL 652≥100 |
| `qa_04_result_success_ledger_1280x720.png`（+`_25pct`） | 结算「背包挡弹」账本 + 数值一致 | Q12 MINT 626/CORAL 256；Q13 `QA_RESULT_LOG == QA_RESULT_B2 == {blocked:3, destroyed:[scope_mini×1 168, medgel×3 78]}` |
- 重跑 S4 证据：`S5_qa_recheck_b2_visual_output.txt`（`B2_VISUAL_OK checks=36 failures=0`）、`S5_qa_recheck_s3b_visual_output.txt`（`S3B_VISUAL_OK checks=32 failures=0`）。
- 时间戳核对：代码最后修改 `player.gd 22:20:19` → `after_b2_*` 截图 `22:21:43–22:21:53`（晚于代码）→ QA `qa_*` 截图 `12-20 10:26`（晚于代码）；`demo_b2_s4.gif` 生成于 `22:20:02`（早 17s），该间隔内 `player.gd` 只做了 `Color("2b8f86")→Color(0.168627,0.560784,0.52549)` 等值改写（实测 RGB 均 43,143,134）→ 内容等价（见 §5 O3）。
- 媒体规格（ffprobe）：`demo_b2_s4.gif` 720×405 / 10/1 / 100 帧 / 10.0s / 3,645,971 B（3.65MB ≤8MB）；`demo_b2_s4.mp4` 1280×720 / 30/1 / 300 帧 / 10.0s / 741,328 B。
- 版本目录总体积：`shots/` ≈13–14 MB（≤15MB 预算，R6）。

### E2 量化
- `S5_qa_perf.json`（QA 独立 perf 原始 JSON：raid / base / b2_active / thresholds / checks）
- `S5_qa_perf_output.txt`（一行摘要）
- `docs/perf.json`（S4，未改；V13 引用）
- 阈值来源：S2 `A4`（avg ≥30 且 ≥45.9；P95 ≤33.33 且 ≤31.3；dc ≤280）＋ GTL G6（退化 ≤10%）。

---

## 5. Bug 列表

| 严重度 | 数量 | 说明 |
| --- | ---: | --- |
| P0 | **0** | — |
| P1 | **0** | — |
| P2 | **0** | 无阻断性 P2 |

**非缺陷观察 / 记录（不阻断，交下一棒）**

- **O1（交付链，交 S6/S8）**：`README.md`「效果展示」v0.1.0 段仍为 **S3b 纯视觉摆拍**（`after_s3b_*` + `demo.gif` 2.10MB），未替换/追加 S4 真实逻辑证据（`after_b2_*` + `demo_b2_s4.gif` 3.65MB）。README 不属 QA/S4 所有权（归 artist / S8 收口）→ S8 `finalize` 前应更新。链接存在性：README 内相对链接 0 缺失（QA 脚本核对）。
- **O2（上一棒文档）**：`S4_engineer.md/json` 写 smoke「2 连跑仅 build_ms 计时文案不同」；实测另有 1 行暂停计时文案（0.19 vs 0.20）不同——非断言差异，结论不变。
- **O3（时间戳）**：`demo_b2_s4.gif` 22:20:02 早于 `player.gd` 22:20:19；该改动为等值颜色字面量改写（已核 RGB 相等），GIF 内容不受影响；**after_b2_* 全部晚于代码**。
- **O4（性能余量）**：B2 反馈激活时 dc max 254（标准 232，+22；预算 280，余量 26）；avg 87.92 / P95 15.53ms 仍达标。若 v0.2 再加常驻 UI 需重测。
- **O5（旧 smoke 一行 setup）**：`远程哨兵弹丸命中玩家扣血` 场景加 `player.demo_aim_at(player.pos+(−200,0))`，使来袭落空背侧半区（初始凝胶在正面 (0,0)）→ 保持「未挡下→原伤害」语义；diff 0 删除行，286 条旧断言全在。QA 认可。
- **O6（口径差异，S4 已披露）**：S3a V16 写 before 近白像素=0，实测 before_04b 同区=8（本版 21≥20）；V17 改用 MINT 通道差均值比 0.225（整带亮度比 0.62 不可达 20–40%）→ 交 S6 按实测口径复核；P2 不阻断。
- **O7（给 S7 K5 的观察）**：信息性 10 发代理 `full_24x1x1=0` 伤害（24 个 1×1 物品各 1 耐久），但占满 24 格 = 放弃全部战利品价值；是否构成「单一最优解」需 S7 平衡 sim / 模拟玩家判定，QA 不下结论。
- **O8（文案口径，给 S6/S7）**：结算「损毁 M 件」的 M = `destroyed.size()`（按条目聚合，如「便携示波器 ×1 + 急救凝胶 ×3」显示「损毁 2 件」）——与 S3a V7 口径一致，但可能被读成 2 个实体；如需改为「2 种/4 件」属文案/视觉决策（不属 QA 改）。
- **O9（设计有意）**：`player.demo_god or player.invuln > 0`（含受击后 0.40s 无敌 / 冲刺无敌）期间弹丸被忽略且不耗耐久（保持旧行为）；`demo_b2_fire_at_player` 故意不过此闸门。已在 smoke/探针中按此验证。

---

## 6. 可玩性 checklist（首次游玩视角 · QA 可观测代理）

| 项 | 阈值 | QA 实测 | 结论 |
| --- | --- | --- | --- |
| 首操作 ≤60s | ≤60s | 进程启动 → 基地可交互（部署按钮 324×58 ≥32px）**901 ms**（headless 代理）；一次真实点击（`root.push_input`）→ 进入 raid（autoplay 与 QA probe 双证） | ✅（代理；真人为 v0.3） |
| 核心循环走通 | 部署→搜箱→交火→背包→撤离→结算→回基地 | autoplay 24/24：搜 2 箱→激活撤离→交火击破 2 敌→Tab 背包/暂停→B2 挡弹→站升降台 3s→结算成功→ESC 回基地→统计 runs/extractions=1 | ✅ |
| 无卡死 | 全程可推进 | autoplay 10s wall 完成；QA probe 开包暂停/关闭恢复；新一局状态清零；无卡死/异常 | ✅（脚本路径） |
| 重开 / 存档 | 存档可读、重开一致 | autoplay：存档可读 + 重开档回响点/器材柜一致；QA probe：`to_dict()` 5 键、`snapshot()` 4 字段、新一局账本清零 | ✅ |
| 受击可读 | 1.5s 内说出哪格中弹；无法归因=0 | 归因 11/11 可归因；toast+高亮 1.5s 窗口与到期；未挡下红边与挡弹可区分；结算账本一致 | ✅（代理） |
| 装包 <30s（K3） | <30s | **NOT ASSESSED**（需真人/S7 计时） | ⏳ S7 |
| 10 分钟可玩 | K4 | **NOT ASSESSED**（自动演示≈10s wall；单局 5 分钟设计） | ⏳ S7 |

---

## 7. 复用检查（tech_refs / asset_ids / 新做）

| 项 | 内容 |
| --- | --- |
| `tech_refs` | `GT-T01`（`game-tech/SOLUTIONS/tools/T01-skill-routing-task-delivery.md`：调度/README 媒体/QA 门禁流程）+ 项目 `TECH.md` §1/§4/§5/§6/§7/§8.3/§12/§17（逻辑/视图分离、玩家受击、3 敌人与三连发、物品表、6×4 背包、结算转移、工具链、SDF 潜行） |
| `game-tech` 扫描 | `game-tech/INDEX.md` 24 条（R01–R17 / G01–G03 / S01–S03 / T01）grep「背包/受击/护甲/armor」= 0 命中 → 无同类方案可复用，不重复造轮子 |
| `asset_ids` | `[]`（纯 GDScript 程序化矢量；`godot-extraction-raid/` 无 assets 目录；`game-assets/MANIFEST.json` 无 `used_by=godot-extraction-raid`） |
| 复用（未新造） | `inventory.gd` 6×4/占格/堆叠、`items.gd` 9 物品表、`enemy_bullet.gd` 步进弹丸、`enemy.gd` 三连发/近战、`player.gd` hurt/aim、`fx.gd` 池、`hit_feedback.gd`（S3b 纯视觉层原样调用）、`ui_theme.gd`/`item_art.gd`、smoke/autoplay/screenshot/perf 工具链形态 |
| 新做（本版） | `scripts/backpack_armor.gd`（120 行确定性判定）+ 8 个脚本接线（inventory/enemy_bullet/main/hud/backpack_panel/result_screen/player + S3b hit_feedback 调用）+ smoke 88 / autoplay 4 + 3 个 S4 工具 + QA 4 探针 |
| 许可 / IP | 原创程序化；无外部素材；`CREDITS.md` 未变；参考帧未入库 |

---

## 8. 未覆盖范围 / NOT ASSESSED（诚实声明）

1. **S6 独立美术复评**（加权 ≥7.0、P0=0、9 维 rubric、同机位 before/after 判定、v16/v17 口径）→ 下一 stage。
2. **S7 玩家体验复盘**（perceivable_delta、体验分 6 维与 Δ、5 类模拟玩家、H1–H4 模拟、K3/K5/K6 终判）→ 下一 stage。
3. **真人 playtest**（v0.3）：5 人 60s 可读性（K1 真人部分）、装包计时（K3）、首操作真人时间。
4. **1920×1080** 实机窗口（只验 1280×720；逻辑画布矢量缩放未实拍）；手柄 / 触屏 / 音频。
5. **长时间稳定性 / 内存泄漏**（仅 10s 标准采样 + 5s B2 激活采样，未做 10 分钟浸泡）。
6. **真弹丸三连发时序**（0.12s 间隔）在 QA 探针里是连续同步调用近似；真实弹丸路径由 S4 smoke §8（哨兵/守夜人三连发/猎犬近战）覆盖，QA 未重写该场景。
7. **K2 空包最优 / K5 单一最优解**：QA 只给 10 发确定性信息性代理（empty 90 vs L1 54/45 vs full24 0），终判归 S7 平衡 sim。
8. **上一版 `docs/perf.json`** 未被 QA 覆盖写（保持 S4 值）；QA 新数值在 `S5_qa_perf.json`。

---

## 9. README 媒体与 commit_paths 检查

| 项 | 结果 |
| --- | --- |
| README「效果展示」区存在 | ✅ 位于标题/简介之后、「跑起来」之前；但 v0.1.0 段仍是 **S3b 摆拍**（O1）→ 需 S6/S8 替换/追加真实逻辑产物（`after_b2_*`、`demo_b2_s4.gif`） |
| README 相对链接存在性 | ✅ 0 缺失（QA 脚本核对全部 `![]()` / `[]()` 相对路径） |
| GIF ≤8MB | ✅ `demo_b2_s4.gif` 3.65MB / 10.0s；`demo.gif`（S3b）2.10MB |
| MP4 相对链接 | ✅ `demo_b2_s4.mp4` 0.74MB（README 当前引的是 `demo_b2_s3b.mp4`，同 O1） |
| `commit_paths` 覆盖（本任务 T-20261220-001） | `godot-extraction-raid/docs/team/v0.1.0/`（含 S5_*、QA 探针、qa_*.png）+ `godot-extraction-raid/docs/verification.txt` + `docs/task-plans/game-team.md` → **QA 新增文件全部落在 commit_paths 内** |
| 未触碰他人文件 | `git status --short`：仅 `docs/game-team/state.json` 为 M（tick 10:18:13 入队写入，QA 未触碰）+ QA 新增未跟踪文件；`scripts/`、`tools/`、`docs/perf.json`、S4 产物无改动 |
| 媒体交付（飞书 `cc-connect send`） | 发 2–3 张代表性附件：`qa_01_block_hud_1280x720.png`、`qa_02_block_backpack_1280x720.png`、`qa_04_result_success_ledger_1280x720.png`（+ 既有 `demo_b2_s4.gif` 可作视频/动图附件） |

---

## 10. 自动红旗逐条排查

| 红旗 | 排查结果 |
| --- | --- |
| 零问题却无覆盖范围 | 已列 §8（NOT ASSESSED 8 项）；P0/P1=0 有 61 项探针 + 374 项 smoke + 24 项 autoplay + 14 项像素 + 36+32 项重跑支撑 |
| 分数无 rubric | 本 stage 不打美术分、不打体验分（交 S6/S7）；只有阈值化门禁 |
| 截图无时间 / 早于代码 | `after_b2_*` 22:21:43–53 > 代码 22:20:19；`qa_*` 12-20 10:26 > 代码；GIF 早 17s 已核为等值改写（O3） |
| 用「目测」代替测量 | 所有结论均有命令 + 原始输出；QA 自拍有 14 项像素断言 |
| 单次值当结论 | smoke 2 连跑逐行 diff；perf 与 S4 实测交叉对照并披露 loadavg 差异；autoplay 重跑 2 次（Q3 + 计时复跑）结果一致 |
| 把通过项抵消失败项 | 无失败项被抵消；A7/A8 明确标 ⏳ 不写成通过 |
| 用实现者自评当验收 | 全部为 QA 独立命令/探针重跑（S4 文件仅作只读交叉核对） |
| 旧测试被删改以「通过」 | `git diff` 旧 smoke 删除行 = 0；唯一新增 setup 行语义已复核（O5） |

---

## 11. Gate JSON（`S5_qa.json` 摘要）

```json
{
  "stage": "S5_qa", "version": "v0.1.0", "task_id": "T-20261220-001",
  "generated_at": "2026-12-20T10:29:00", "status": "pass",
  "gate": {"name": "G6_qa", "pass": true, "checks": ["15 项，见 S5_qa.json"], "notes": "…"},
  "qa": {"verdict": "PASS", "p0": 0, "p1": 0, "p2": 0, "smoke_checks": 374},
  "perf": {"fps_avg": 96.29, "p95_ms": 14.32, "dc_max": 232, "loadavg": "{ 2.51 5.32 4.46 }"},
  "regression": {"verdict": "pass", "p0": 0, "p1": 0, "old_smoke_checks": 286},
  "next": "S6_art_review"
}
```

- `gate.pass = true` 与 `qa.verdict = PASS` 一致；`status = pass`。
- 若后续 tick 发现字段缺失即为失败口径：本文件由 `python3 -c "import json;json.load(...)"` 验证可解析，字段按 `game-team-loop.md` §1.5 最小字段 + 任务 prompt 要求的 `qa{}` / `perf{}` / `regression{}`。

---

## 12. 相对父任务（T-20261219-013 · S4_engineer）新增

- 首次做 **QA 独立** E0/E1/E2 重跑（不是引用 S4 自测）：headless/smoke×2/autoplay/perf/视觉/像素断言全部由 QA 自己的命令产出。
- 新增 4 个 QA 探针（均在 `docs/team/v0.1.0/`，在 commit_paths 内）：`qa_probe_b2.gd`（61 checks + 归因计数 + 首操作代理 + K2 代理）、`qa_perf.gd`（独立 perf → `S5_qa_perf.json`，含 **B2 反馈激活 5s 补充采样**）、`qa_screenshot.gd`（5 张真实 GPU 自拍）、`qa_check_shots.py`（14 项像素断言 + 25%/灰阶/剪影/4× 派生）。
- 首次给出「受击无法归因」量化 = 0（11 事件）与 K2 信息性代理；首次披露 B2 反馈激活的 dc +22（232→254）且仍达标。
- 核出 3 处上一棒文档/时间戳细节（O2/O3/O6）与 1 项交付链待办（O1 README 摆拍 → S8）。
- 更新 `docs/verification.txt`（追加 T-20261220-001 段）。
- 未改：任何 `scripts/`、`tools/`、`docs/perf.json`、S4 产物、`state.json`、`versions.*`。

---

## 13. 新增 QA 探针说明（只读调用公开 demo API；不改游戏代码）

| 文件 | 用途 | 运行方式 |
| --- | --- | --- |
| `docs/team/v0.1.0/qa_probe_b2.gd` | 纯逻辑 + 整场景（main.tscn）+ 归因 + 存档 schema + 暂停语义 + 新局清零 | `godot --headless --path godot-extraction-raid -s docs/team/v0.1.0/qa_probe_b2.gd` |
| `docs/team/v0.1.0/qa_perf.gd` | 同 `perf_extraction.gd` 协议 + B2 激活 5s 段；写 `S5_qa_perf.json` | `godot --path godot-extraction-raid --resolution 1280x720 -s docs/team/v0.1.0/qa_perf.gd` |
| `docs/team/v0.1.0/qa_screenshot.gd` | 真实 GPU SubViewport 1280×720 → `shots/qa_*.png`（5 张） | `godot --path godot-extraction-raid --resolution 1280x720 -s docs/team/v0.1.0/qa_screenshot.gd` |
| `docs/team/v0.1.0/qa_check_shots.py` | `qa_*.png` 像素断言 14 项 + 派生 25%/灰阶/剪影/4× | `python3 godot-extraction-raid/docs/team/v0.1.0/qa_check_shots.py` |

---

## 14. 自检清单

- [x] 未改游戏逻辑/资产/其他 stage `.json`/`state.json`/`versions.*`；新增 4 个探针已注明。
- [x] E0/E1/E2 齐全；截图晚于代码（GIF 17s 差异已核等价）；真实 GPU；同机位 before/after 由 S6 复评。
- [x] 自动红旗逐条排查（§10）；未覆盖范围已写（§8）。
- [x] P0=0；P1=0（不增）；P95 14.32ms ≤33.33；avg 96.29 ≥30；退化 0%；dc 232 ≤280；loadavg 已记。
- [x] 回归通过（旧 286 + 旧 20 + S3b 32 + B2 36）；旧断言 0 删除行。
- [x] `tech_refs`/`asset_ids` 已查；`S5_qa.md/.json` gate 完整；未改 `state.json`/`versions.*`/别的 stage；README 媒体与 commit_paths 已查（§9）。
- [x] result 末尾有 `关键 skills / 工具：` 行 + `经验回流：` 行。
- 交接：**PASS** → `game-art-director`（S6_art_review）→ `game-market-researcher`（S7_player_review）。
