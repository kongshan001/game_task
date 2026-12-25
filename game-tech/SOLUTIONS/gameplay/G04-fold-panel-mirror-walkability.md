# GT-G04 · 折页即路（FoldPanel）：180° 镜像落点 + 动态可行走面 + 站位拒折 + 2 折必要（BFS）

- 领域：gameplay · 解谜 / 可行走面拓扑
- 引擎/版本：three.js r180 · WebGL2（Chromium 1228 headful，Intel HD 6000）· 无构建单页
- 来源任务：T-20261224-017（S4 程序实现）· T-20261224-014（S3b 视觉层）· T-20261224-010（S2 规格）· T-20261223-006（v1.0.0 root）
- 状态：**已验证**（`s3a_accept.cjs` 45/45；`verify.cjs` 76/76）
- 适用：2D 俯视 / 3D 俯拍纸艺解谜：「折起一页 → 原址收走 + 折痕另一侧镜像铺出可走面」；一屏 2 页 + 1 目标，规则少、可逆、零惩罚。
- 不适用：需要多屏存档 / 双折痕页 / 折出高度 / 载人等第二机制（本条目只覆盖 1 页 1 折的换面+连通性）；非网格连续碰撞的大地图。

## 1. 问题

「折页 = 换一块可行走面」看起来只是动画；真正实现时要同时解决 4 件事，否则要么 2 折不必要（一条路直达）、要么折了掉洞、要么 BFS/真实步进互相打架：

1. **动态可行走面**：折起后原址不可走（洞）、落点可走（背面路），展开复原；过渡帧用最终态判定（避免瞬间掉水）；
2. **两块落点/原址重叠**：P1 落点与 P2 原址共面 → 优先级错就断连通；
3. **2 折必要**：只折任一页都到不了目标，且绕路也到不了（缺口/纸缝必须围住目标，目标到可走边 ≥ 判定半径）；
4. **站位拒折**：站在将被收走的原址上不能折；站在落点（桥面）上不能展。

## 2. 方案 / 公式 / 参数

1. **几何单一真源**（`layout.js`）：`PANELS = { p1:{dir:1,creaseX:3.2,w:4.4,z0:-1.4,z1:1.4}, p2:{dir:1,creaseX:7.6,w:1.0,z0:-3.6,z1:-0.8} }`；原址 = 折痕一侧、落点 = 镜像另一侧；`DOOR={x:8.5,z:-2.4,r:0.6}`；`GAP={x0:7.6,x1:9.25,z0:-3.8,z1:-0.6}`（不可走「纸缝」）。**视觉层读同一份 `getState().puzzle.geom`**，不另写常量。
2. **区间约定**：`inPanelOrig` **半开**（不含 `creaseX`）；`inPanelLand` **全含**（含 `creaseX`）。→ 折痕线那 1 列格点归落点，折起后落点才有出口；两块落点在共享边（x=7.6, z∈[-1.4,-0.8]）连通。
3. **`canStand(x,z,r)` 优先级**（谜题模式）：① 折起落点（任一 folded）→ 可走（覆盖溪流/纸缝；仍查障碍）→ ② 原址（展开可走 / 折起=洞不可走）→ ③ 纸缝 `GAP` → ④ 世界规则（溪流/障碍）。**落点先于原址**（桥页在洞之上；同时解开 P1 落点 vs P2 原址重叠的连通死锁）。
4. **纸缝围住目标**：`GAP` 覆盖 P2 落点 + 四周 0.2–0.65 宽环带；门到纸缝四边距离 ≥0.75 > 判定半径 0.6 → 未折 P2 时隔空贴近门不触发 solved。P2 落点 [7.6,8.6]×[-3.6,-0.8] 折起后覆盖纸缝西段、与 P1 桥共享边。
5. **折/展状态机**（`fold_panel.js`）：`folded` 触发即翻转（canStand 用最终态），`p` 由 `Spring(k=95,c=14)` 推进给视觉（0.1 s 采样 dur 0.3 s / maxP 1.03 / 飞行中帧 2）；`folds` 只计折（展不回退）；`solved` 在 `dist(hero,DOOR)<r` 时置位且重复进圈不重计。
6. **站位规则**：折 → hero 点在原址内则拒绝（返回 false + toast）；展 → hero 点在落点内则拒绝。`restartPuzzle()`（`R`）→ panels 全展、hero 回起点、simTime/黄昏/计数清零、`#firstHint` 恢复。
7. **旧物退役**：隐藏/退役的旧物用 `scene.remove(outer)`（不是 `visible=false`）→ 不挡射线首命中（见 GT 坑 §5-1）。
8. **判定用点不含半径**：`inPanelOrig/Land` 用点（hero 位置），障碍/溪流才加 `r`。开局可站点与「岸边窄条」选点先跑 BFS 再定数（见 `verify.cjs` P04/P10/P16/P17/P18）。

## 3. 参考实现

| 文件（相对路径） | 作用 |
| --- | --- |
| `../../../web-papercraft-town/src/layout.js` | PANELS/DOOR/GAP、inPanelOrig/Land、canStand 优先级、groundY（0.022/0.082） |
| `../../../web-papercraft-town/src/fold_panel.js` | 折页状态机 + Spring(95,14) + folds/solved/hintLevel |
| `../../../web-papercraft-town/src/main.js` | triggerFold/foldPanel/restartPuzzle/hintNext、折痕 hover 派生、proxy 热点、旧物退役、VIEWS.puzzle |
| `../../../web-papercraft-town/src/ground.js` | `drawPaperGap`：纸缝地面印刷（同纸底洞色板） |
| `../../../web-papercraft-town/tools/verify.cjs` | P01–P32 谜题断言（含 BFS / 拒折拒展 / 动画采样 / 提示三级 / 可逆） |
| `../../../web-papercraft-town/docs/team/v1.0.0/s3a_accept.cjs` | 45 项视觉/逻辑验收（V7/V11/V16/V17/V22/V28/V29/V33/V34…） |

## 4. 性能 / 证据

| 场景 | 分辨率/规模 | avg FPS | P95 | dc | 其他 | 来源 |
| --- | --- | ---: | ---: | ---: | --- | --- |
| 谜题机位（1280×720，低负载窗口） | 146 dc / 5,610 tris / 55 hinges | 52.1 | 33.2 ms | 146 | P50 16.9 / P99 50.1 ms；loadavg 3.43、blankRaf 60.0 fps | `web-papercraft-town/docs/perf.json` |
| 上一版 v0.1.0（overview 机位） | 230 dc / 12,430 tris | 57.4 | 21.6 ms | 230 | loadavg 2.86 | 同上 baseline |

- 验收：`node docs/team/v1.0.0/s3a_accept.cjs` → `S3A_V1_ACCEPT_OK 45/45`；`node tools/verify.cjs` → `VERIFY_OK · 76/76`（regression 38 / puzzle 33 / perf 5）。
- 关键实测：`P1 folded → canStand(5.2,0)=true / (1.0,0)=false`；BFS 初始/只 P1/只 P2 到门 false、P1+P2 true；折页 `dur 0.3 s / maxP 1.031 / mid 2`；P2 落点覆盖纸缝后 `canStand(8.2,-2.4)=true`。

## 5. 坑 / 限制（最重要）

1. **three Raycaster 不检查 `visible`**：隐藏旧物只 `visible=false` 仍会挡射线首命中（`hot.crease_p1` 的屏幕点命中 `bridge`）→ 用 `scene.remove(outer)` 或清 `userData.hotspot`。同理不可见 touch proxy 也是靠这个特性工作。
2. **原址/落点区间与优先级**：原址含 creaseX 会把落点的出口列吃掉；「原址先判」会让另一块折起后的洞压住前一块的桥 → BFS 不可达。必须「落点先判 + 原址半开」。
3. **纸缝围合**：门到可走边必须 > 判定半径（0.75 vs 0.6），否则没折 P2 也能「隔空触门」；围合环带 ≥0.2（0.1 格 BFS 至少 2 格）。
4. **站位拒折用点**：hero 半径 0.2 不参与 inPanelOrig；「安全站位」要留 ≥0.3 的余量（A3 用 (3.5,0) 而非 (3.2,0)）。
5. **滚轮缩放范围按当前机位基准**：谜题机位 dist 18（overview 35.2），旧的 `base.dist*0.5` 缩放下限 17.59 会把缩放夹死 → 按 `puzzleDist()` 取 [0.5×,1.55×]。
6. **`--use-angle=metal` 与 `--use-angle=gl` 不可混用测 FPS**：metal 在共享 GPU 重负载下 rAF 只 1.2–2.0 fps（gl 46 fps）→ 性能一律用 verify/perf_run 的 gl flags。
7. 视觉层（`puzzle_visual.js`，artist）只读 `getState().puzzle`；`puzzle.hover` 由「最后指针位置」派生、不凭 `pointerleave` 清（Playwright clip 截图会发合成 leave/move）。
8. 未做：多屏/存档/双折痕页/折出高度/载人；`?legacy=1` 旧沙盒对照未保留（v0.1 逐件开关/总闸/自动演示/旧拱桥在谜题模式退役）。

## 6. 复用 checklist

- [ ] 开工前读本条目，task JSON `tech_refs` 写 `GT-G04`。
- [ ] 先定几何（单真源）与区间约定，再用 BFS 验「必要折数」再写实现。
- [ ] 落点/原址/纸缝的优先级与半开约定逐条过；共享边用 0.1 格 BFS + 连续步进都验。
- [ ] 折页弹簧参数（k95/c14）按 0.1 s 采样复测 dur/maxP/mid。
- [ ] 旧物退役用 `scene.remove`；触摸命中带 ±22 px 走屏幕距离 fallback。
- [ ] 性能报 avg + P95 + dc + tris + loadavg，且后端/驱动与基线一致。

## 7. 许可 / 来源

- 代码/资产：原创（web-papercraft-town），无第三方素材；three.js r180（MIT，本地 vendor）。
- 参考只借抽象结构（Paper Trail / Carto / A Monster's Expedition 的「折叠改连通」概念，未复制素材/UI/关卡/文案）。
- 复用本条目时在目标项目 `CREDITS.md` 注明 `game-tech/GT-G04` 与来源任务 T-20261224-017。
