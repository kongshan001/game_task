# Python 正式决定把实验性 JIT 移出主分支：视频拆解 + 一手核实

> **一句话结论**：2026-12-15，Python Steering Council（SC）宣布**开始把实验性 JIT 从 CPython `main` 分支移除**；直接原因是 6 月 5 日 SC 给出的「6 个月内交出一份可被接受的标准轨道 PEP」期限已到，而唯一草案 **PEP 836 已在 10 月 19 日被作者撤回**。截至 **2026-12-22**，移除**仍在进行中**：CI 里的 JIT 与 Tier 2 uop 优化器已删（后者单 PR −18,308 行），但 `Python/jit.c`、`Tools/jit/` 等 copy-and-patch 后端**还在 `main` 上**。这不是「Python 永远不要 JIT」：SC 明确说仍对未来 JIT 开放，但要以独立 fork/分支养大、再走 PEP 回来。**对绝大多数用户零影响**——JIT 从 3.13 起一直是实验性、默认关闭、从未允许生产使用；本仓库本机是 Python 3.13.2，没有 `sys._jit`、也没有任何 `PYTHON_JIT` 用点，**工具链与 worker 性能不受影响**。
>
> **来源视频**：B 站 [BV15vUVzqE6x](https://www.bilibili.com/video/BV15vUVzqE6x)（《Python正式决定将JIT移出主分支》），UP 主 **码农高天**（mid 245645656），时长 **514.4 s（8:34）**，2026-12-19 18:00（CST）发布。抓取快照（2026-12-22 12:08 CST）：76,734 播放 / 2,132 赞 / 436 评论 / 680 收藏 / 407 投币（会变动，仅作上下文）。视频无章节、无 CC 字幕。
> **取证方式**：yt-dlp 元数据 + 720p MP4 → ffmpeg 1 fps 抽帧 **514 帧**（全帧 + 底部 30% 字幕带）→ macOS Vision OCR（`zh-Hans` + `en-US`，.accurate）→ 关键画面目视复核（SC 公告、2020 邮件、PEP 836 页面、SC 9 月反馈截图）。口播时间码误差约 **±1 s**。参考帧 / OCR / 视频只存本地 `/tmp/py_jit_ref/`，**未入库**。
> **核实范围**：python/cpython GitHub API（issue、PR、commit、文件树、main HEAD）、peps.python.org / python/peps 原文、discuss.python.org 帖子 JSON、docs.python.org 3.13–3.16 What's New、python.org 发布 API、LWN / InfoWorld / Ken Jin 博客等。所有链接访问日期均为 **2026-12-22**（CST），另有注明除外。
> **标注约定**（三档 + 存疑）：
> - **【已核实】**＝直读一手页面 / API / 官方发布说明，附链接与访问日期；
> - **【视频说法】**＝视频口播或画面（短引用 + 时间码）；若与一手来源有偏差，标「需校正」；
> - **【推断】**＝本文分析、映射或建议，不是事实；
> - **【存疑】**＝仅在视频出现或未找到独立来源，不编造。
> **交互版**：[index.html](index.html)（单文件、无外部 CDN；时间线筛选、copy-and-patch 模拟、收益口径切换、自查清单、深/浅色主题）。

---

## 效果展示

![交互页首屏：结论 + 事件速览（1440px）](shots/01-hero-1440.png)

![事件时间线：可按「治理 / 技术 / 移除 / 资金」筛选（1440px）](shots/02-timeline-1440.png)

![技术解释：CPython JIT 管线与 copy-and-patch 模拟（1440px）](shots/03-tech-1440.png)

![为什么被移出：五方视角 + SC 对 PEP 836 的 10 点关切（1440px）](shots/04-why-1440.png)

![实测收益：3.15 各机器 JIT 加速与「2–9%」口径澄清（1440px）](shots/05-speed-1440.png)

![移出进度：PR 追踪 + 对 3.13–3.16 用户的影响（1440px）](shots/06-removal-1440.png)

![交互演示 GIF](shots/demo.gif)

> 移动端 390px 已自检：无横向溢出（见 [shots/08-mobile-390.png](shots/08-mobile-390.png)）；浅色主题见 [shots/09-light-hero-1440.png](shots/09-light-hero-1440.png)；其他：我们影响与自查清单 [shots/07-us-1440.png](shots/07-us-1440.png)；Playwright 自检结果见 [shots/verification.json](shots/verification.json)。

---

## 0. 结论先行

1. **发生了什么**：2026-06-05 SC 暂停 `main` 上新的 JIT 开发，要求 6 个月内拿出一份 **Standards Track PEP**，把 JIT 作为「受支持、非实验性特性」的保证、维护承诺、对发行版/下游的影响讲清楚；否则必须从 `main` 移除。[【已核实】SC 公告](https://discuss.python.org/t/an-announcement-from-the-steering-council-regarding-the-jit-project/107638)
2. **为什么是现在**：唯一草案 **PEP 836《JIT Go Brrr: The Path to a Supported JIT Compiler for CPython》**（Savannah Ostrowski、Ken Jin、Brandt Bucher；2026-07-02 创建、07-03 发帖）在 **2026-10-19 被作者撤回**——SC 提了 10 类问题，作者表示「没有个人精力/带宽（personal bandwidth）继续推进当前版本」。撤回后到 12 月 5 日期限没有替代 PEP，SC 于 **2026-12-15** 宣布开始移除。[【已核实】PEP 836](https://peps.python.org/pep-0836/) · [撤回帖 /57](https://discuss.python.org/t/pep-836-jit-go-brrr-the-path-to-a-supported-jit-compiler-for-cpython/108010/57) · [SC 移除公告 /45](https://discuss.python.org/t/an-announcement-from-the-steering-council-regarding-the-jit-project/107638/45)
3. **「移出主分支」的确切含义**：**分 PR 从 `main` 删除实现**（不是移到官方新仓库），保留仍服务其他部分的基础设施（如 bytecode DSL、可能保留的 Tier 2 解释器/`sys._jit` 等，待 PEP 853 决定）；未来 JIT 要从**独立 fork/分支**做起、再走 PEP 回 `main`。**不是永久判死刑**。[【已核实】SC 6/5 & 12/15 公告](https://discuss.python.org/t/an-announcement-from-the-steering-council-regarding-the-jit-project/107638/45) · [issue #163777](https://github.com/python/cpython/issues/163777)
4. **截至 2026-12-22 还没删完**：issue #163777 已挂 4 个 PR——CI 移除（#163778，12-15 合并，−218 行）、uop 优化器及代码生成器移除（#163843，12-18 合并，**+586 / −18,308 行**，32 文件）；缓存清理（#163808）与仅优化 trace 用到的 uop 移除（#164068，**+9,530 / −15,781 行**）仍 **open**。`main` HEAD `f2467428`（12-21）上 `Python/jit.c`（25.7 KB）、`Tools/jit/`、`Python/optimizer.c` 仍存在。[【已核实】GitHub API](https://github.com/python/cpython/issues/163777)
5. **JIT 是什么方案**：3.13 起是 **tracing JIT + Tier 2 优化器 + copy-and-patch 后端**。copy-and-patch 在构建期用 LLVM 把每个微操作（uop）预编译成带「孔洞」的机器码模板（stencil），运行时把模板**复制**成直线代码并**回填**常量/地址；不依赖运行时 LLVM，模板与解释器共用 bytecode DSL 自动生成（PEP 744 称初始实现约 900 行构建期 Python + 500 行运行时 C）。[【已核实】PEP 744](https://peps.python.org/pep-0744/)
6. **实测收益：两代没动静，3.15 才见效**：
   - 3.13 / 3.14：JIT「从比解释器慢到大致持平」；流传的「2–9% 更快」其实是**对比 Tier 2 解释器**，不是对比真正的 CPython 解释器。[【已核实】Ken Jin 2025-07-05](https://fidget-spinner.github.io/posts/jit-reflections.html) · [3.14 What's New](https://docs.python.org/3.14/whatsnew/3.14.html#binary-releases-for-the-experimental-just-in-time-compiler)（官方口径：−10% ~ +20%）
   - 3.15（2026-10-09 发布）：JIT 大改（LLVM 21、新 tracing 前端、基础寄存器分配、GDB/backtrace 栈回溯）后，**x86-64 Linux geomean +7–8%，AArch64 macOS +11–12%**；跨测量平台 **约 +4–12%**（PEP 836 附录 4 台机器：+4.7% ~ +12.6%）；单基准范围约 −15% ~ >+100%。[【已核实】3.15 What's New](https://docs.python.org/3.15/whatsnew/3.15.html#upgraded-experimental-jit-compiler) · [PEP 836 附录](https://peps.python.org/pep-0836/#average-jit-speedup-by-machine-calculated-from-2026-06-16-to-2026-06-27)
   - 视频说 3.15「大概不到 10%」**大致对但不精确**（x86-64 Linux/Windows 在 10% 以内，AArch64 macOS 到 11–12%）。[【视频说法·需校正】03:32–03:37]
7. **为什么被移出（四层原因叠加）**：① **性能 ROI 不划算**——碰的是 CPython 最核心的 bytecode 运行层，3.13/3.14 几乎没有净收益，3.15 才 4–12%，而 PEP 836 自己定的门槛是 3.17 前达到 20%，且是对着 free-threaded 版本；② **工程与工具链复杂度高**——tracing 运行时需要很多「非常规技巧」，调试器/profiler/栈回溯/安全审查/LLVM 版本绑定/发行版打包都未解决，3.14 的 free-threaded 构建当时还不能跑 JIT；③ **人少且资金断了**——微软 2025-05 取消 Faster CPython 资助并裁掉团队大部分人，之后靠少量全职 + 社区志愿者，PEP 836 三位作者表示无力继续；④ **流程债**——JIT 2024 年直接落 `main` 时只有 Informational 的 PEP 744，多年重构仍无长期维护/兼容承诺；SC 承认自己此前「没有按如此复杂度变更应有的流程严格把关」。[【已核实】SC 6/5、PEP 836、Ken Jin 博客、Faster CPython 帖](https://discuss.python.org/t/community-stewardship-of-faster-cpython/92153)
8. **对用户的影响**：**几乎为零**。JIT 从未默认开启、从未允许生产使用（PEP 744 原文：实验期可能随时坏掉或被移除且不另行通知）；3.13 需要自行 `--enable-experimental-jit` 构建；3.14/3.15 官方 Windows/macOS 安装包只是「编进去但默认关闭」，要 `PYTHON_JIT=1` 才开。3.13/3.14/3.15 维护分支里的 JIT 代码保留；3.16 开发版从 3.16.0a4 起安装包不再带 JIT；3.16.0 final 按 PEP 826 排期是 **2027-10-05**。[【已核实】PEP 744 / 3.13–3.15 What's New / PEP 826 / issue #163777 评论]
9. **后续替代**：CPython 把性能主线押在 **3.11 起的 specializing adaptive interpreter**（3.14 已比 3.10 快约 20–40%）、**free-threading**（PEP 703 → 3.14 起受支持，PEP 779）与持续的解释器常规优化上；外部则有 **Meta CinderX**（MIT，扩展形态的 JIT，支持 Python 3.14.5–3.15）、PyPy、Numba、PyTorch.compile。新的 **PEP 853「An API for JIT compilers in CPython」**（Draft，2026-12-07 创建，Arm + Meta 作者）正想把 JIT 接口标准化，让外部 JIT 更容易接入。[【已核实】PEP 779 / PEP 853 / CinderX README](https://peps.python.org/pep-0853/)
10. **对我们**：本机 `python3` 是 **3.13.2**（无 `sys._jit`），仓库 `tools/` 与 `.claude/` 无 `PYTHON_JIT` / `experimental-jit` 用点；我们的 worker 瓶颈是 LLM API 延迟、子进程与网络，不是 CPython 循环，**无需任何迁移**。真正值得抄走的是 7 条项目教训：**基准必须带口径、实验必须带退出条件、优化要打在瓶颈上、别把关键子系统押在单人或单笔资金上、能拆能退、流程要早介入、事后要写复盘**。详见 §6。

---

## 1. 视频拆解

### 1.1 基本信息（yt-dlp / B 站 API 元数据）

| 项 | 内容 | 来源 |
| --- | --- | --- |
| 标题 | 《Python正式决定将JIT移出主分支》 | B 站 `BV15vUVzqE6x`（yt-dlp） |
| UP 主 | 码农高天（mid 245645656） | 同上 |
| 时长 | **514.4 s（8:34）**（B 站 API 写 515 s） | yt-dlp / ffprobe |
| 发布 | 2026-12-19 18:00:00 CST（`timestamp=1797674400`） | yt-dlp |
| 简介 | 「JIT从3.13版本作为实验性特性第一次出现，到正式结束自己在Python中的使命，中间究竟经历了什么？」 | B 站简介 |
| 抓取快照 | 76,734 播放 / 2,132 赞 / 436 评论 / 680 收藏 / 407 投币 / 206 分享 / 35 弹幕（2026-12-22 12:08 CST） | B 站 `x/web-interface/view` |
| 字幕 | 无 CC 字幕（yt-dlp `subtitles: []`）；烧录字幕 OCR，误差 ±1 s | 本地取证 |
| 本地参考 | 视频、514 帧全帧/字幕带、OCR TSV、关键帧：`/tmp/py_jit_ref/`（**未入库**） | — |

### 1.2 视频时间线摘要（8:34，短引 + 时间码）

| 时间码 | 段落 | 内容摘要 | 标注 |
| --- | --- | --- | --- |
| 00:00–00:56 | 开场 | 今年 core dev sprint 的 SC Q&A 第一个问题「So what's with JIT」→ 会心一笑、无人回答，有人说「we still have time」；6 月 SC 公告要求 6 个月内写正式 PEP，否则从 `main` 移除所有 JIT 相关代码；期限已到、没有 PEP 被接受，「棺材板最后一个钉子」。 | 【视频说法】轶事；SC 公告与 PEP 状态【已核实】 |
| 01:00–02:28 | 起源 | 6 年前 2020-10-20 Mark Shannon 在 python-dev 发邮件「Speeding up CPython」；提议「给我 200 万，还你一个 5 倍速的 Python」；Guido 牵线，微软赞助 Faster CPython 小队，Guido 也加入微软；Mark 是 tech lead，Eric Snow 做 subinterpreter/GIL，Brandt Bucher 是 JIT 带头人。 | 【视频说法】核心事实【已核实】；「牵线」「tech lead」为转述 |
| 02:28–03:04 | JIT 的吸引力 | V8 靠 JIT 把 JavaScript 做快，PyPy 靠 JIT 在不少 benchmark 上压过 CPython；所以 CPython 做 JIT 很自然；3.13 首次实验性出现、反而略慢，大家觉得是起步阶段。 | 【视频说法】；3.13 偏慢【已核实】 |
| 03:04–03:55 | 投入与回报 | Ken Jin、Savannah 等大量投入；JIT 架构屡次变化，解释器核心「改得面目全非」，几个月不看就看不懂；3.13→3.14 两年基本无性能增强，3.15 才有稳定可观测提升「大概不到 10%」；代价是解释器复杂度与可读性，碰的是 bytecode 运行层；这是 SC 叫停的重要原因。 | 【视频说法】；3.13/3.14 无净收益、3.15 +4–12%【已核实】；「<10%」需校正 |
| 03:55–05:31 | 为什么 V8 行、Python 不行 | 作者个人观点：V8 背后是 Google 的人力物力；Python 曾经只有 Brandt 一个全职，微软去年 layoff 后一个全职都没有；更核心的是 CPython 不只是语言，还要支持全部 C API 与扩展、debugger/profiler/traceback/code object 等 devtools；Python 太动态，对象回收可能触发 `__del__`（arbitrary code execution），不能随意改回收时机。 | 【视频说法·观点】；资金/裁员、C API、工具链约束【已核实】；难度分析【推断】 |
| 05:33–06:34 | 流程与 PEP | SC 受不了：开发多年、解释器代码换了几茬、连个 PEP 都没有，直接在 `main` 上开干；SC 诉求：正式 PEP 说清维护、兼容、目标与 timeline、与现有 JIT 工具共存；随后有 PEP 836（页面：Created 02-Jul-2026、Post-History 03-Jul-2026、Resolution 19-Oct-2026、Python 3.16）；SC 9 月给出反馈大表；10 月 PEP 撤回，作者称个人精力不允许做这么大的项目。 | 【视频说法】；日期与撤回【已核实】；「SC 大表」见 §4.1 |
| 06:42–07:36 | 人力与生态观点 | Savannah 现在是 SC 成员、FastAPI Labs 重要员工；Brandt 在 OpenAI；Ken Jin 一边读书一边给 OpenAI 做合同工——都很忙；有人说「官僚主义/形式主义杀了 JIT」，作者不认同：影响力这么大的开源社区流程很重要；对比 free-threading 蒸蒸日上，背后有 Meta 大量影响力；也许哪天某个大公司决定搞 JIT，Python 就又有了。 | 【视频说法】；Savannah/Brandt 现职【已核实】；Ken Jin 合同工【存疑】；「流程重要」「Meta 影响」【视频观点】 |
| 07:47–08:29 | 补充：CinderX | Meta 以前维护 CPython fork「Cinder」给 Instagram 用，后因维护 fork 太费劲改成 Python 扩展「CinderX」，核心功能就是 JIT，甚至可以在 Python 里直接调函数自动 JIT；CinderX 让上游 JIT 价值更低；「从某种程度上，或许是 Meta 杀死了 JIT」。 | 【视频说法】；CinderX 仓库/`cinderx.jit.auto()`【已核实】；「Meta 杀死 JIT」【视频观点】 |

> 说明：以上短引来自烧录字幕 OCR，按上下文校正了少量错字（如 `JT/川T`→`JIT`、`车线`→`牵线`、`芾头`→`带头`）；不逐字转录整片。关键画面（00:25–00:30 SC 公告、01:10 Mark 邮件、06:18 PEP 836 页面、06:25 SC 反馈）已目视复核。

### 1.3 视频论点 vs 一手来源：速查表

| 视频说法 | 时间码 | 一手核实结果 | 结论 |
| --- | --- | --- | --- |
| 6 月 SC 要求 6 个月内出正式 PEP，否则从 main 移除 JIT | 00:24–00:42 | SC 2026-06-05 公告原文：「setting a window of six months… If no such PEP is accepted within that window, the JIT code must be removed from the main branch and development must be continued outside the main Python repository」 | ✅【已核实】 |
| 期限已到、没有 PEP 被接受、JIT 被移出 | 00:47–00:55 | 期限 12-05（SC 说可灵活），PEP 836 于 10-19 撤回；SC 12-15 宣布「begin removing」；issue #163777 与 PR 进行中，**尚未删完** | ⚠️【已核实·需精确】「开始移除」而非「已删完」 |
| 2020-10-20 Mark Shannon 邮件；$2M、5 倍速 | 01:04–01:30 | python-dev 邮件时间戳 Oct. 20, 2020 12:53 p.m.；`faster-cpython/funding.md`：「something like $2M will be required」；`plan.md`：5 年四阶段、每阶段 ~50% | ✅【已核实】 |
| Guido 牵线、微软赞助、Guido 加入微软 | 01:33–01:50 | Guido 2020 年底加入微软；2021-05 Language Summit 宣布微软资助的小团队，成员含 Guido、Mark Shannon、Eric Snow；LWN 2021-06-01 报道 | ✅【已核实】（「牵线」为叙事说法） |
| 3.13 JIT 比普通解释器略慢 | 02:46–02:56 | Ken Jin 2025-07：「3.13's JIT ranges from slower to the interpreter to roughly equivalent」；3.13 What's New：性能提升「modest」 | ✅【已核实】 |
| 3.13→3.14 两年基本没性能增强 | 03:25–03:31 | PEP 836：「tracing…yielded no speedups initially in 3.13 and 3.14」；Ken Jin：3.14 JIT 几乎没有新的主要优化器特性，用现代编译器时经常比解释器慢 | ✅【已核实】 |
| 3.15 稳定可观测提升「大概不到 10%」 | 03:32–03:37 | 3.15 What's New：x86-64 Linux geomean +7–8%，AArch64 macOS +11–12%；PEP 836 跨平台 4–12%（4 机器 4.7%–12.6%） | ⚠️【视频说法·需校正】x86-64/Windows 成立；macOS 到 11–12% |
| 解释器核心被大改、复杂度和可读性牺牲 | 03:17–03:43 | PEP 836 Learnings：tracing 在 CPython 需要「非传统技巧」、与解释器交互难教难分析，建议换 method-based 前端 | ✅【已核实】（定性） |
| 微软去年 layoff faster CPython team，之后没有全职 | 04:23–04:26 | Ken Jin 2025-05-16：「Microsoft's support for Faster CPython was canceled yesterday… majority of the team that was laid off」；之后社区志愿维护，3.15 有大量社区贡献者 | ✅【已核实】（「一个全职都没有」为约数，未逐一核实） |
| CPython 受 C API、devtools、动态语义掣肘 | 04:40–05:25 | PEP 744 / PEP 836 / SC 反馈均列工具链、C API、调试/栈回溯、安全、平台兼容为难点；LWN 2021 也强调「不破坏 C API」 | ✅【已核实】（论证框架）；具体 `__del__` 例子为【视频观点】 |
| PEP 836 于 10 月撤回，作者精力不足 | 06:17–06:34 | 作者 Savannah 10-19 发帖：「we don't feel we have the personal bandwidth to carry the current version forward」；PEP 状态 Withdrawn，Resolution 19-Oct-2026 | ✅【已核实】 |
| Savannah 是 SC 成员 + FastAPI Labs；Brandt 在 OpenAI | 06:46–06:52 | GitHub 资料：Savannah「Python Steering Council, 3.16 & 3.17 Release Manager. Works at @fastapilabs」；Brandt company `@openai` | ✅【已核实】 |
| Ken Jin 一边读书一边给 OpenAI 做合同工 | 06:53–06:56 | 未找到独立来源；Ken Jin 博客自述「busier with school work」 | 【存疑·仅视频说法】 |
| free-threading 蒸蒸日上靠 Meta 影响力 | 07:17–07:36 | PEP 703 作者 Sam Gross 在 Meta；3.14 What's New 致谢多人「some employed by Meta」；Meta 是主要工程资源方之一 | ✅【部分核实】定性为【视频观点】 |
| CinderX 是 Meta 的扩展，核心是 JIT，可自动 JIT | 07:47–08:18 | 仓库 README：Python extension，active at Meta（Instagram Django），features 含 JIT；`cinderx.jit.auto()` 自动编译热点函数；要求 Python ≥3.14.5,<3.16；MIT | ✅【已核实】 |
| 「或许是 Meta 杀死了 JIT」 | 08:21–08:24 | 无因果证据；CinderX 是外部替代之一，但 SC/资金/复杂度才是直接原因 | 【视频观点】/【推断】 |

---

## 2. 事件时间线（2020-10 → 2026-12-22）

| 日期 | 事件 | 类型 | 来源 |
| --- | --- | --- | --- |
| 2020-10-19/20 | Mark Shannon 建 `markshannon/faster-cpython`，次日在 python-dev 发《Speeding up CPython》：四阶段 5×、约 **$2M**、按阶段付款；建议 PSF 协调 | 技术/资金 | [邮件](https://mail.python.org/archives/list/python-dev@python.org/thread/RDXLCH22T2EZDRCBM6ZYYIUTBWQVVVWH/) · [funding.md](https://github.com/markshannon/faster-cpython/blob/master/funding.md) |
| 2020 年底–2021-05 | Guido 加入微软并选择做 CPython 提速；2021-05 Language Summit 公开微软资助的 Faster CPython 团队（Guido、Mark Shannon、Eric Snow 等），目标 3.11 翻倍、长期 5× | 资金/团队 | [LWN 2021-06-01](https://lwn.net/Articles/857754/) |
| 2023-10-24 | PEP 703（可选 GIL / free-threading）被 SC 接受 | 技术 | [PEP 703](https://peps.python.org/pep-0703/) |
| 2023-12-25 | Brandt Bucher 开 issue #113464《JIT Compilation》与 PR #113465《A copy-and-patch JIT compiler》 | 技术 | [issue #113464](https://github.com/python/cpython/issues/113464) · [PR #113465](https://github.com/python/cpython/pull/113465) |
| 2024-01-28/29 | PR #113465 合入 `main`（`f6d9e5926b` / `a16a9f978f`「Add a JIT backend for tier 2」） | 技术 | GitHub commit |
| 2024-04-11 | PEP 744《JIT Compilation》创建：Informational，说明 copy-and-patch、平台、内存、安全、实验期可随时移除 | 治理 | [PEP 744](https://peps.python.org/pep-0744/) |
| 2024-10-07 | **Python 3.13.0** 发布：实验性 JIT，默认不构建/关闭，性能「modest」 | 发布 | [3.13 What's New](https://docs.python.org/3.13/whatsnew/3.13.html#an-experimental-just-in-time-jit-compiler) · python.org API |
| 2025-05-15/16 | 微软取消对 Faster CPython 的资助，大部分团队成员被裁；社区讨论「Community Stewardship of Faster CPython」 | 资金 | [discuss 92153](https://discuss.python.org/t/community-stewardship-of-faster-cpython/92153) |
| 2025-06-16 | PEP 779 被接受：free-threaded Python 进入「受支持（但仍可选）」阶段，3.14 起生效 | 技术 | [PEP 779](https://peps.python.org/pep-0779/) |
| 2025-07-05 | Ken Jin 复盘：3.13 JIT 慢到持平；「2–9%」是 vs Tier 2 解释器的误读；3.14 用现代编译器时 JIT 常慢于解释器 | 技术 | [Ken Jin 博客](https://fidget-spinner.github.io/posts/jit-reflections.html) |
| 2025-10-07 | **Python 3.14.0** 发布：官方 macOS/Windows 安装包含 JIT 但默认关闭（`PYTHON_JIT=1` 开启）；典型性能 −10% ~ +20%；free-threaded 构建不支持 JIT；原生调试器无法 unwind JIT 帧 | 发布 | [3.14 What's New](https://docs.python.org/3.14/whatsnew/3.14.html#binary-releases-for-the-experimental-just-in-time-compiler) |
| 2026-03-17 | Ken Jin：3.15 alpha JIT 初步回到正轨——macOS AArch64 +11–12%（vs tail-calling 解释器），x86-64 Linux +5–6%（vs 标准解释器） | 技术 | [Ken Jin 博客](https://fidget-spinner.github.io/posts/jit-on-track.html) |
| **2026-06-05** | **SC 公告**（Pablo Galindo Salgado 发帖）：暂停 `main` 上新的 JIT 开发；要求 Standards Track PEP 说明维护、兼容、指标、生态、架构稳定性；**6 个月窗口，否则从 main 移除** | 治理 | [discuss 107638](https://discuss.python.org/t/an-announcement-from-the-steering-council-regarding-the-jit-project/107638) |
| 2026-07-02/03 | PEP 836《JIT Go Brrr》创建并发帖（Savannah Ostrowski、Ken Jin、Brandt Bucher）：2.5 年路线，3.16 换 method-based 前端 + 支持 free-threading；3.17b1 前 JIT+FT 比 FT 解释器 geomean **≥20%**；中途下轨不低于 5% | 治理 | [PEP 836](https://peps.python.org/pep-0836/) · [讨论帖](https://discuss.python.org/t/pep-836-jit-go-brrr-the-path-to-a-supported-jit-compiler-for-cpython/108010) |
| 2026-09-21 | SC 公开对 PEP 836 第一稿的反馈（Thomas Wouters 代发，排除 PEP 作者 Savannah）：10 类关切（见 §4.1） | 治理 | [讨论帖 /53](https://discuss.python.org/t/pep-836-jit-go-brrr-the-path-to-a-supported-jit-compiler-for-cpython/108010/53) |
| 2026-10-09 | **Python 3.15.0** 发布：JIT 大改后首次有可复现收益（x86-64 Linux +7–8%，AArch64 macOS +11–12%） | 发布 | [3.15 What's New](https://docs.python.org/3.15/whatsnew/3.15.html#upgraded-experimental-jit-compiler) · [PEP 790](https://peps.python.org/pep-0790/) |
| **2026-10-19** | **PEP 836 撤回**（Savannah 发帖：个人带宽不足；仍相信 technical direction；参考实现将公开）；10-20 PEP 仓库提交 `Mark PEP 836 as withdrawn` | 治理 | [讨论帖 /57](https://discuss.python.org/t/pep-836-jit-go-brrr-the-path-to-a-supported-jit-compiler-for-cpython/108010/57) · [openai-oss-forks 分支](https://github.com/openai-oss-forks/cpython/tree/public/pep-836) |
| 2026-10-26/27 | LWN / InfoWorld 报道「Python's experimental JIT to be removed」 | 媒体 | [LWN](https://lwn.net/Articles/1102102/) · [InfoWorld](https://www.infoworld.com/article/4241003/python-jettisons-the-native-jit-at-least-for-now.html) |
| 2026-12-05 | SC 6 个月窗口的名义截止日（SC 说可灵活、非官僚死线；vstinner 帖总结「unless someone else writes a second JIT PEP…」） | 治理 | [讨论帖 /38–39](https://discuss.python.org/t/an-announcement-from-the-steering-council-regarding-the-jit-project/107638/45) |
| 2026-12-07 | PEP 853《An API for JIT compilers in CPython》创建（Draft）：Mark Shannon（Arm）、Kevin Newton（Meta）、Dino Viehland（Meta）、Diego Russo（Arm）；12-16 发帖 | 技术/后续 | [PEP 853](https://peps.python.org/pep-0853/) |
| **2026-12-15** | Python 3.16.0a3 发布；**SC 公告开始移除 JIT 实现**（Donghee Na 代 SC 发帖）：保留服务其他部分的基础设施；未来 JIT 走「独立 fork/分支 + PEP」；同日 hugovk 开 issue #163777；PR #163778（移除 CI 中 JIT）当天合并 | 治理/移除 | [讨论帖 /45](https://discuss.python.org/t/an-announcement-from-the-steering-council-regarding-the-jit-project/107638/45) · [issue #163777](https://github.com/python/cpython/issues/163777) · [PR #163778](https://github.com/python/cpython/pull/163778) |
| 2026-12-16 | PR #163808（清缓存）与 #163843（删 uop 优化器）开出；PEP 853 发帖；Mark Shannon 提议 Tier 2 解释器留到 PEP 853 有结论；ned-deily：3.16.0a4 起 macOS 安装包不再带 `--enable-experimental-jit=yes-off` | 移除 | issue #163777 评论 · [PEP 853 帖](https://discuss.python.org/t/110671) |
| 2026-12-18 | PR #163843 合并：删除 Tier 2 uop 优化器、代码生成器、统计与 `PYTHON_UOPS_OPTIMIZE`（+586 / −18,308，32 文件） | 移除 | [PR #163843](https://github.com/python/cpython/pull/163843) |
| 2026-12-19 | 视频发布；PR #164068 开出（删仅优化 trace 用到的 uop，+9,530 / −15,781，12 文件，**open**） | 移除/视频 | [PR #164068](https://github.com/python/cpython/pull/164068) · B 站元数据 |
| 2026-12-21/22 | `main` HEAD `f2467428`：`Python/jit.c`、`Tools/jit/`、`Python/optimizer.c` 仍在；#163808、#164068 仍未合并；3.16.0a4 排期 2027-01-12，3.16.0 final 排期 2027-10-05 | 快照 | GitHub API（2026-12-22）· [PEP 826](https://peps.python.org/pep-0826/) |

---

## 3. 技术解释（小白也能懂）

### 3.1 什么是 JIT

把 Python 代码跑起来，CPython 的传统做法是：**源码 → 字节码（bytecode）→ 解释器一条一条执行**。解释器像一个照着菜谱逐步操作的厨师：每做一步都要「看一眼指令 → 分派 → 执行」，灵活但每一步都有开销。

**JIT（Just-In-Time，即时编译）** 是：程序运行时发现某段代码是「热」的（反复执行），就把它直接翻译成机器码（CPU 能直接跑的原生指令）。像发现你天天做同一道菜，于是把整套动作录成一条流水线。好处是省掉逐条分派和重复判断；代价是**编译要花时间、要占内存、还要对语言语义有十足把握**。

CPython 在 3.11 先走了半步：**specializing adaptive interpreter（PEP 659）**——不生成机器码，而是根据运行时看到的类型，把字节码指令**原地改写成更专用的版本**（比如把通用的 `+` 改写成「两个整数相加」的专用指令）。这已经带来显著提速，还能给下一步优化收集类型信息；但它的优化只发生在**单条字节码**内部。[【已核实】PEP 744 Motivation]

### 3.2 CPython 的 JIT 管线（3.13–3.15）

```
Python 源码
   │ compile
   ▼
Tier 1：specializing adaptive 字节码（3.11+）
   │ 热点代码触发；把执行路径记录成 trace（3.15 重写 tracing 前端）
   ▼
Tier 2：uop（micro-ops）序列 → 优化器（类型特化、消除冗余等）
   │ copy-and-patch 后端
   ▼
机器码模板（stencil）复制 + 回填常量/地址 → 原生机器码执行
```

- **3.12**：引入 bytecode DSL（`Python/bytecodes.c`），解释器指令改写为更小的微操作（uop），为后续自动生成 JIT 中间表示铺路。
- **3.13**：落地 trace 录制 + Tier 2 优化器 + **copy-and-patch** 后端（PEP 744）。
- **3.14**：扩展类型分析与字节码重构，优化器没有大的新特性（Ken Jin 语）。
- **3.15**：重写 tracing 前端、LLVM 21、基础寄存器分配、更多优化、GDB/`backtrace()` 栈回溯，才首次拿到 4–12% 的 geomean 收益。[【已核实】PEP 836 §Current State · [3.15 What's New](https://docs.python.org/3.15/whatsnew/3.15.html#upgraded-experimental-jit-compiler)]

### 3.3 copy-and-patch 原理

copy-and-patch 最早由 Xu & Kjolstad（2021）提出，核心是**把「编译」拆成构建期和运行期两半**：

1. **构建期**：LLVM 把每个 uop 的 C 模板（`Tools/jit/template.c`）编译成一小段机器码模板（stencil）。模板里留了「孔」——常量、跳转地址、缓存变量位置等占位。
2. **运行期**：JIT 不调用 LLVM，只做两件事——把一连串 stencil **复制（copy）** 到可执行内存里拼成直线代码，再把「孔」**回填（patch）** 上这次运行的真实常量和地址。
3. **为什么适合 CPython**：模板由同一份 bytecode DSL 自动生成，维护者改字节码定义，后端自动跟上；运行时不需要 LLVM；3.13 初始实现约 **900 行构建期 Python + 500 行运行时 C**，构建时只多 3–60 秒、运行时零 LLVM 依赖。[【已核实】PEP 744 Rationale / Dependencies]

**它的取舍**：编译快、好维护、跨平台模板化；但峰值优化能力不如 V8 那种多年打磨的多层优化 JIT，而且模板本身会占内存（PEP 744 称官方 benchmark 上约多 **10–20%** 内存）、依赖构建期 LLVM 版本（3.15 起绑定 LLVM 21，成为发行版打包痛点）、机器码帧此前无法被原生调试器 unwind（3.15 才补上 GDB/`backtrace()`）。[【已核实】PEP 744 Memory/Dependencies · PEP 836 Learnings]

### 3.4 为什么 Python 难做 JIT

| 难点 | 通俗解释 | 一手依据 |
| --- | --- | --- |
| **动态语义 + 任意代码执行** | 属性/全局变量随时可变；对象销毁可能触发 `__del__`，里面什么都能干，所以不能随便改对象回收时机或省略副作用 | 【视频说法】04:57–05:25；PEP 744/836 对语义可观测性的讨论【已核实】 |
| **不只是语言，还有 C API/ABI** | NumPy 等 C 扩展直接依赖对象布局、引用计数、`PyObject*` 约定；优化不能破坏它们 | 【已核实】LWN 2021「without breaking the C API」；PEP 836 维护/兼容章节 |
| **调试/性能工具链** | `pdb`、profiler、`sys.settrace`、traceback、`code` 对象要照常工作；原生 gdb/perf 还要能穿过 JIT 帧看栈 | 【已核实】PEP 744 Debugging；3.14 What's New 明说原生调试器不能 unwind JIT 帧；3.15 才支持 GDB/backtrace |
| **trace 运行时复杂度** | 3.15 能提速靠的是更复杂的 tracing 运行时和对解释器的修改；PEP 836 作者承认用了很多「非常规技巧」、难教难分析，建议换 method-based 前端 | 【已核实】PEP 836 Learnings |
| **free-threading 兼容** | 无 GIL 构建需要额外的线程安全设计；3.14 明说 free-threaded 构建不支持 JIT；PEP 836 把 JIT+FT 当 3.17 前的主目标，没走到 | 【已核实】3.14 What's New；PEP 836 |
| **平台与打包** | x86-64/AArch64、Linux/macOS/Windows、32 位；发行版不想为一个 Python 版本长期背某个精确 LLVM 版本 | 【已核实】PEP 744 Support；PEP 836 Distribution |
| **长期维护与安全** | 核心子系统要有多个长期维护者、安全审查、清晰的语义保证；这些正是 SC 6 月要求 PEP 回答的 | 【已核实】SC 6/5 公告 |

### 3.5 实测收益与成本：一表看清

| 版本 | JIT 形态 | 怎么开 | 实测/官方口径 | 内存/工具链代价 | 结论 |
| --- | --- | --- | --- | --- | --- |
| 3.13（2024-10-07） | trace + Tier 2 优化器 + copy-and-patch | 需自行 `--enable-experimental-jit` 构建 | What's New：性能提升「modest」；Ken Jin：**从慢于解释器到大致持平**；流传的「2–9%」是 **vs Tier 2 解释器**，不是 vs CPython 解释器 | 官方 benchmark 多约 **10–20%** 内存；构建期依赖 LLVM；原生调试器不能 unwind JIT 帧 | 实验品，无净收益 |
| 3.14（2025-10-07） | 优化器扩展类型分析，无重大新特性 | 官方 Windows/macOS 安装包「编进去但默认关闭」，`PYTHON_JIT=1` 开 | 官方：**−10% ~ +20%** 视负载；Ken Jin：用 Clang 20 等现代编译器时 JIT 常慢于解释器 | free-threaded 构建**不支持** JIT | 仍然实验性，收益不稳定 |
| 3.15（2026-10-09） | LLVM 21、新 tracing 前端、基础寄存器分配、GDB/backtrace | 同上（官方安装包内置默认关，`PYTHON_JIT=1`） | 官方：x86-64 Linux geomean **+7–8%**；AArch64 macOS **+11–12%**（vs tail-calling 解释器）；单基准约 −15% ~ >+100%（忽略 `unpack_sequence`）。PEP 836 附录（6/16–6/27，2 周）：M3 Pro macOS **+12.6%**、AmpereOne Linux aarch64 **+7.3%**、i5-8400 Linux x86-64 **+6.9%**、Ryzen 5 3600X Windows **+4.7%** | 构建期 LLVM 版本绑定更痛；内存比 3.14 改善（PEP 836 未给具体数） | 第一次有可复现收益，但离 20% 目标仍远 |
| 3.16（开发中，final 排期 2027-10-05） | 开始移除 | — | — | 3.16.0a4 起 macOS 安装包不再带 JIT；Windows 安装包待 release-tools PR | 无 JIT；解释器与 free-threading 继续演进 |

> 参考坐标：**即使没有 JIT**，3.11 的 specializing adaptive interpreter 等优化已让 **3.14 比 3.10 快约 20–40%**（Ken Jin 2025-05 帖；3.11 当时目标约 +25%）。JIT 的边际收益要与这条已经存在的曲线比。[【已核实】[discuss 92153](https://discuss.python.org/t/community-stewardship-of-faster-cpython/92153)]

---

## 4. 为什么被移出：多方观点

### 4.1 SC 的官方理由

**6 月 5 日公告**（[原文](https://discuss.python.org/t/an-announcement-from-the-steering-council-regarding-the-jit-project/107638)）：
- JIT 已在 `main` 多年、经历多次重构（re-architectures），现在是重新评估其「非正式身份」的时候；
- 当初合入时只是实验，唯一相关 PEP 744 是 **Informational**，明确留下的问题（长期维护者、安全审查、调试/外部工具、运行时保证、对发行版的影响）一直没解决；
- SC 自我批评：「collectively we… have not been as strict about following the process as a change of this complexity and reach deserves」；
- 要求 Standards Track PEP 回答 5 类问题：**维护计划、与现有 CPython 特性/工具（free-threading、profiler、debugger）的兼容、清晰可量化的成功指标与时间表、与其他 JIT（CinderX/Numba/PyTorch）的关系、当前架构是否稳定**；
- 6 个月窗口；不通过则从 `main` 移除、在外部继续。

**9 月 21 日对 PEP 836 第一稿的反馈**（[原文 /53](https://discuss.python.org/t/pep-836-jit-go-brrr-the-path-to-a-supported-jit-compiler-for-cpython/108010/53)）列出 10 类关切（视频 06:25 画面即此表）：
1. **性能数字**：只有一个单值/范围，没区分平台、编译器、构建模式、应用负载；要找真实项目测；
2. **内存影响**：描述模糊且乐观，缺保护和测量；
3. **设计内聚与领域知识共享**：设计集中在小圈子，缺乏独立代码审查；
4. **平台对等**：不要绑定单一平台、用一个平台的退步换另一个平台的提速；
5. **平台支持**：不能只靠 PEP 11 的支持矩阵做下限；
6. **用户可观测差异 / 语义差异**：PEP 过于乐观，很多用户/包依赖解释器的细节特性；
7. **内省工具**：PEP 对工具适配工作量过于乐观；JIT 团队应负责找到解决办法；
8. **兼容性评审太晚**：草案把大范围兼容评审放在 2.5 年计划的后半年，SC 要它尽快持续进行；
9. **未来 PEP**：即便 JIT 仍是实验性，改 C API/库/构建要求也需额外讨论与批准；
10. **安全**：PEP 严重欠缺，需安全审查并与 PSRT 明确立场。

**12 月 15 日移除公告**（[原文 /45](https://discuss.python.org/t/an-announcement-from-the-steering-council-regarding-the-jit-project/107638/45)）：
> 「It has now been six months… we believe it is now time to begin removing the JIT implementation from the main branch. This decision does not mean that CPython will no longer consider adopting a JIT. We remain open to a JIT, but would like future proposals to come through a PEP informed by work developed in a separate fork or branch as an independent project.」
> 同时保留服务 CPython 其他部分的组件（例如 Tier 1 使用的 bytecode DSL）。

### 4.2 PEP 836 作者/团队自述（最诚实的失败复盘）

PEP 836 的 **Learnings** 一节（[原文](https://peps.python.org/pep-0836/#learnings)）几乎就是官方复盘：
- **「tracing 起步容易，但中期不便宜」**：「the simple implementation of tracing in CPython yielded no speedups initially in 3.13 and 3.14. Only when we shifted to a more complex tracing runtime and modified the interpreter did we experience performance gains.」
- **tracing 运行时依赖很多非常规技巧**，trace graph 与生命周期管理复杂；难教、难分析、难上手；
- **对真实大型工作负载是否有益没有把握**：主要靠 pyperformance 评测；
- **分发故事没写好**：发行版头疼的不是 LLVM 本身，而是绑定**某一个精确 LLVM 版本**；
- **作者选择的出路**：换 **method-based 前端**（PEP 836 附带的 PoC 在 `openai-oss-forks/cpython` 的 `public/pep-836` 分支；作者称开发约两个月，GIL 构建上比 JIT off 快 5–6%，已接近 3.15 tracing 三年打磨出的 7–8%）；同时把 free-threaded 支持列为最高优先。
- 撤回原因（Savannah 10-19）：「The Steering Council rightly sets a high bar for a proposal of this scope, and we don't feel we have the personal bandwidth to carry the current version forward.」仍相信技术方向，会把参考实现公开。[【已核实】PEP 836 · [讨论帖 /57](https://discuss.python.org/t/pep-836-jit-go-brrr-the-path-to-a-supported-jit-compiler-for-cpython/108010/57) · [分支](https://github.com/openai-oss-forks/cpython/tree/public/pep-836)]

### 4.3 资金与维护者：真正的硬约束

- Mark Shannon 2020 方案就写明「$2M、按交付付款、靠核心开发者业余时间不够」——他一开始就知道这是钱和人的问题。[【已核实】funding.md]
- 微软 2021-05 以 3 人小团队起步，后来 JIT 主要靠 **Brandt Bucher（机器码生成）**、**Ken Jin（优化器）**、**Savannah Ostrowski（机器码生成/可复现 stencil）** 等少量核心 + 志愿者；Ken Jin 说「曾经有几个月 optimizer 基本只有 Brandt 一个人」。[【已核实】Ken Jin 博客]
- **2025-05-15 微软取消 Faster CPython 资助、裁掉大部分人**（Mark Shannon、Eric Snow、Irit Katriel 等据报道；Ken Jin 帖与讨论帖）。此后 JIT 主要靠志愿者与个人时间；3.15 社区贡献明显扩大，但仍缺长期全职。[【已核实】[discuss 92153](https://discuss.python.org/t/community-stewardship-of-faster-cpython/92153) · Ken Jin 博客]
- 到 2026 年，Savannah 已是 SC 成员 + 3.16/3.17 Release Manager + FastAPI Labs 员工；Brandt 在 OpenAI；Ken Jin 上学 + 志愿；视频称其「个人精力不允许做这么大的项目」，与 Savannah 的撤回声明一致。[【已核实】GitHub 资料 / 撤回帖；Ken Jin 具体兼职情况【存疑】]

### 4.4 社区争论：是「流程杀了 JIT」吗？

- 视频作者明确**不认同**「官僚主义/形式主义杀死 JIT」：「对于一个影响力这么大的开源社区来说，流程是非常重要的，不能什么东西都野蛮发展」（07:03–07:10）。[【视频观点】]
- 论坛上确实有人质疑 SC「用流程当借口」、造成团队 burnout、要求写 post-mortem；核心开发者 Łukasz Langa 反驳「阴谋论」；Brett Cannon 解释：真正在推 JIT 的人基本都是 PEP 作者/贡献者，冻结 + 高门槛让继续推进不现实。[【已核实】[PEP 836 讨论帖 /67–71](https://discuss.python.org/t/pep-836-jit-go-brrr-the-path-to-a-supported-jit-compiler-for-cpython/108010/57)]
- **事实层面**：SC 6 月确实同时做了两件事——「暂停新功能开发」与「6 个月不通过就移除」；PEP 836 作者认为在冻结状态下继续写一个如此宏大的承诺不现实。两边都有道理：**流程要求是对的，时间窗口与冻结方式也可以更渐进**。[【推断】]

### 4.5 视频作者的观点（供参考）

- V8 背后是 Google 巨大的人力物力；Python 这边全职投入太少（尤其微软 layoff 后）；
- CPython 的包袱（C API、扩展、devtools、动态语义）让它不能像 V8 那样放开优化；
- free-threading 有 Meta 大量投入所以「蒸蒸日上」；「也许哪天某个大公司决定把 Python 搞上 JIT，Python 就有 JIT 了」；
- CinderX 已把 JIT 做成扩展，降低了上游 JIT 的必要性；「或许是 Meta 杀死了 JIT」。
- 以上除资金/裁员/CinderX 事实外，均为**个人观点**。[【视频说法·观点】]

### 4.6 综合判断（【推断】）

不是因为某一个「坏人」或单一 bug，而是**四条曲线同时到拐点**：
1. **收益曲线**：3.13/3.14 零收益、3.15 才 4–12%，而 3.17 前要到 20%；
2. **成本曲线**：tracing 复杂度、解释器侵入性、工具链/FT/打包/安全债继续上升；
3. **人力曲线**：微软退出后没有足够全职维护者，PEP 作者个人带宽见底；
4. **治理曲线**：Informational PEP 744 撑不起一个永久核心子系统；SC 必须要么建立长期契约，要么止损。
PEP 836 的 method-JIT PoC（2 个月 5–6%）说明**技术方向未必死了，死的是「在当前主分支、当前人力下继续养 tracing JIT」这个组合**。SC 把未来留给「独立 fork/分支 + PEP 853 接口」。

---

## 5. 「移出主分支」到底意味着什么 & 后续

### 5.1 确切说法（避免误读）

| 问题 | 答案 | 依据 |
| --- | --- | --- |
| 是删除代码，还是移到独立仓库？ | **从 `main` 分 PR 删除实现**；没有宣布官方搬迁仓库或保留分支 | SC 6/5：「JIT code must be removed from the main branch」；12/15：「begin removing the JIT implementation」；issue #163777 |
| 所有 JIT 相关代码都删吗？ | 不是「一刀切」：保留服务其他部分的基础设施（如 Tier 1 也用 bytecode DSL）；Mark Shannon 提议 Tier 2 解释器/`sys._jit`/`dis(show_jit=…)`/栈回溯留到 **PEP 853** 有结论 | 12/15 SC 公告；issue #163777 评论（2026-12-16） |
| 以后还会有 JIT 吗？ | **开放**，但未来提案要基于「独立 fork/分支」养出的工作、再走 PEP 回 `main` | 12/15 SC 公告原文 |
| 那 3.13–3.15 里的 JIT 会被删吗？ | 稳定分支里的实验 JIT 代码保留；不再有新特性/优化，是否接受 bugfix 社区有分歧（3.14/3.15 属实验构建） | vstinner 11-12 帖；issue 评论 /46–50 |
| 视频标题「正式决定将 JIT 移出主分支」准确吗？ | 决定与方向准确；「棺材板钉死」是修辞——**代码尚未删完**，且 SC 未永久关门 | GitHub 现场（§5.2） |

### 5.2 截至 2026-12-22 的移除进度（GitHub 现场）

| 项 | 状态 | 数字 / 证据 |
| --- | --- | --- |
| 跟踪 issue | **open** | [#163777](https://github.com/python/cpython/issues/163777)「Remove the JIT implementation from the `main` branch」，hugovk 2026-12-15 21:19 UTC 开 |
| #163778 Remove the JIT from CI | **merged** 2026-12-15 22:16 UTC | +0 / −218，4 文件 |
| #163843 Remove the uop optimizer and its code generator | **merged** 2026-12-18 14:11 UTC（`8a77f5ab`） | **+586 / −18,308，32 文件**；含 `PYTHON_UOPS_OPTIMIZE`、优化器统计；Tier 2 解释器与 copy-and-patch 后端暂未动 |
| #163808 Remove unused function/type version lookup caches | **open**（12-16 开） | +2 / −181，6 文件 |
| #164068 Remove uops used only in optimized traces | **open**（12-19 开） | **+9,530 / −15,781，12 文件** |
| `main` 上的 copy-and-patch 后端 | **还在** | HEAD `f2467428`（2026-12-21 23:30 UTC）：`Python/jit.c` 25,671 B、`Tools/jit/` 14 个文件（含 `template.c`/`_stencils.py` 等）、`Python/optimizer.c`、`Include/internal/pycore_jit.h` 均存在（API 200） |
| 3.16 安装包 | 下一 alpha 起去掉 JIT 构建选项 | ned-deily（issue 评论 12-16）：3.16.0a4 起 python.org macOS 安装包不再带 `--enable-experimental-jit=yes-off`；Windows 待 [release-tools #486/#488](https://github.com/python/release-tools/pull/486) 合并 |
| 排期 | 3.16.0a4 = 2027-01-12；3.16.0 final = 2027-10-05 | [PEP 826](https://peps.python.org/pep-0826/) |

> 结论：把「移出」理解为**一个已启动、分阶段合并、尚未完成的删除工作**，而不是「12-15 当天 JIT 就消失了」。[【已核实】GitHub API，访问 2026-12-22]

### 5.3 对 3.13–3.16 用户与下游的影响

| 对象 | 影响 | 行动 |
| --- | --- | --- |
| 普通 Python 用户（3.13–3.15） | **无影响**。JIT 从未默认开启、从未允许生产；3.13 默认不构建；3.14/3.15 官方包默认关闭 | 什么都不用做；不要在生产开 `PYTHON_JIT=1` |
| 开启过 `PYTHON_JIT=1` 的用户 | 3.15 下可能拿到 4–12% geomean（视平台/负载），单基准可能退化；3.16 起无此开关 | 如真依赖这 5–10%，留在 3.15 分支或评估 CinderX/PyPy/算法优化 |
| 扩展/库作者 | JIT 不暴露公开 API/ABI；移除也不改稳定 ABI（除内部私有符号） | 无专门改动；别依赖 `sys._jit` 等私有接口 |
| 发行版/打包者 | 3.16 不再需要为 JIT 准备精确版本 LLVM 工具链；包更简单 | 可移除 JIT 构建选项/依赖 |
| 调试/性能工具作者 | 长期看更简单（少一类 JIT 帧栈回溯/内省兼容问题）；短期内 Tier 2/`sys._jit` 去留看 PEP 853 | 关注 PEP 853 |
| 3.16 尝鲜者 | 3.16.0a1–a3 还带 JIT；a4 起安装包不再编入；开发期 main 仍在删代码，内部符号可能变动 | 不要基于 `main` 写内部依赖 |

### 5.4 后续去向与替代

- **PEP 853《An API for JIT compilers in CPython》**（Draft，2026-12-07 创建，Mark Shannon / Kevin Newton / Dino Viehland / Diego Russo，Arm + Meta）：给 JIT 提供稳定的「热代码触发、挂接机器码、执行权切换、对象变更通知」API，支持 function-based 与 tracing JIT，未注册 JIT 时零运行时成本；不改变语言语义。**不是 JIT 本体**，而是让外部 JIT（CinderX 等）更容易接入。[【已核实】[PEP 853](https://peps.python.org/pep-0853/)]
- **PEP 836 参考实现**：`openai-oss-forks/cpython` 分支 `public/pep-836`，最后提交 2026-10-19「Reference implementation for PEP 836」；作者称 method-JIT PoC 约 2 个月、GIL 构建 +5–6%。目前没有官方宣布它会成为 CPython 内置 JIT。[【已核实】分支存在；未来采用【推断】]
- **specializing adaptive interpreter**：3.11 起的 CPython 默认性能主线，仍在演进；3.15 的常规优化同样作用于无 JIT 构建。
- **free-threading**：PEP 703（3.13 实验）→ PEP 779（3.14 起受支持但仍可选）→ 3.15/3.16 继续推进；这是当前更明确的性能/并发投入方向。[【已核实】PEP 703/779]
- **外部/领域 JIT**：Meta **CinderX**（MIT，生产用于 Instagram Django，外部仍实验；Python ≥3.14.5,<3.16；`pip install cinderx` + `cinderx.jit.auto()`）、**PyPy**（通用 tracing JIT 实现 Python）、**Numba**、**PyTorch.compile**（数值/ML 领域）。[【已核实】[CinderX README](https://github.com/facebookincubator/cinderx)]
- **是否还会回来**：SC 措辞留门；PEP 853 与 PEP 836 参考实现都在；但需要新的维护者组合、资金/公司投入与能过 SC 的 PEP。[【推断】]

---

## 6. 对我们的意义

### 6.1 对我们的 Python 工具链 / worker 性能有没有影响？

**结论：没有影响，不需要迁移。** 依据（2026-12-22 实测/检索）：

- 本机 `python3 --version` = **Python 3.13.2**（`/Library/Frameworks/Python.framework/Versions/3.13/bin/python3`），`hasattr(sys, '_jit')` 为 **False**；未构建/未启用 JIT。
- 仓库 `tools/`（如 `task_dispatcher.py`、`git_publisher.py`）与 `.claude/` 中**没有** `PYTHON_JIT`、`--enable-experimental-jit` 等用点；工具都是短生命周期的调度/文件/HTTP/子进程脚本。
- worker 的墙钟时间主要花在 **LLM API 往返、Claude Code 子进程启动、Git/网络/文件 IO**，不是 CPython 字节码循环。即使哪天有 7–12% 的解释器循环提速，对多秒到多分钟的 worker 是噪声。[【推断】]
- 我们也没有 Python 3.16 依赖；3.16.0 final 排期 2027-10-05，届时再评估升级即可。[【已核实】PEP 826]

**行动建议（按优先级）**：
1. **不动**：不设置 `PYTHON_JIT=1`，不在 task/工具里依赖 `sys._jit`/`dis(show_jit=…)` 等私有接口；3.13.2 继续用。
2. **记录口径**：以后任何「Python 工具快了 X%」的结论，写清 Python 版本/构建选项/硬件/负载；别把不同基线混在一起（3.13 的「2–9%」就是前车之鉴）。
3. **真有 CPU 热点再优化**：先 profile；优先算法/数据结构、批处理、缓存、并发子进程；不够再考虑 C/Rust 扩展、uv、或对特定数值负载用 Numba/PyTorch.compile；不要为 5% 的通用解释器收益引入实验构建。
4. **升级 3.16 时**：只关注依赖兼容与 free-threading 构建是否对 C 扩展更友好，不必担心 JIT 消失。
5. **关注但别押注**：PEP 853、CinderX、method-JIT 参考实现可作技术观察对象；不要在任务/游戏中依赖实验 JIT。

### 6.2 可借鉴的 7 条教训

| # | 教训 | 这次的具体证据 | 落到我们的做法（【推断】） |
| --- | --- | --- | --- |
| 1 | **基准必须带基线、口径、范围** | 「3.13 JIT 快 2–9%」实际是 vs Tier 2 解释器；真实是慢到持平。3.15 官方 7–8%（x86-64 Linux）/11–12%（AArch64 macOS），跨度 −15% ~ >+100% | 性能任务（Godot/渲染/工具）写清硬件、版本、配置、基线与 geomean+范围；保留可复跑的命令与数据 |
| 2 | **优化要打在瓶颈上** | CPython 在解释器核心砸了 3 年换来 4–12%；同期 specializing interpreter 等常规优化已让 3.14 比 3.10 快 20–40% | 先 profile/计时；我们 worker 的瓶颈是模型延迟/轮次，不是 Python 循环；少一轮 LLM 往返 > 5% 解释器提速 |
| 3 | **实验不能无限期占着主干** | JIT 2024 落 `main` 时只有 Informational PEP；多年重构仍无长期维护/兼容承诺，最后被迫整体撤出 | 新 agent/skill/子系统/玩法进主线前写清：owner、目标指标、验收、**kill/exit criteria**、回滚方案；到期复盘 |
| 4 | **流程要早介入，但时间窗要可执行** | SC 6 个月窗口 + 冻结新开发，作者称无带宽继续；社区有人批「流程杀人」，也有人支持 SC 守门 | 对「可能改核心接口」的任务早做设计评审与兼容检查；避免长期冻结；给明确决策点，别拖到最后一刻 |
| 5 | **别把关键子系统押在单人或单笔资金上** | 曾主要靠 Brandt 一位全职 + 少数核心；微软 2025 裁撤后靠志愿者；PEP 836 三位作者体力见底 | 关键路径要 bus-factor ≥2；上下文写进 docs/experience；任务可被另一个 worker 接手复现 |
| 6 | **为「可撤退」而设计** | bytecode DSL/uop 保留服务 Tier 1；SC 保留 PEP 853 接口；参考实现放独立 fork 可继续；CinderX 以扩展形态存在 | 模块边界清晰；核心功能不要和实验特性硬耦合；失败项目也沉淀可复用资产与复盘 |
| 7 | **区分「技术可行」与「组织可持续」** | method-JIT PoC 2 个月做到 5–6%，但 funding、维护者、兼容评审、安全审查、发行版打包才是杀死 PEP 836 的组合因素 | 评估新方案不只看 demo 速度；把维护成本、依赖、跨角色验收、长期 owner 计入投入产出 |

### 6.3 给后续任务的可执行检查清单

- [ ] 任务描述里有没有**可量化验收**（相对基线、硬件/版本、数据来源）？
- [ ] 有没有**退出/止损条件**（例如「两代版本无净收益即重新评估」「一周内无显著提升就停」）？
- [ ] 新接口/新子系统是否已有**至少两个可接手的人/agent** 与文档？
- [ ] 是否定义了**保留/迁移/回滚**边界（哪些组件对其它部分有独立价值）？
- [ ] 是否区分了**实验特性 vs 受支持特性**，并在文档里向使用者说清可随时变更？
- [ ] 结束时是否写了**复盘**（有效/无效/为什么/下一步），即使结果是终止？

---

## 7. 证据、存疑与已知限制

### 7.1 与视频的偏差 / 需校正点

1. **日期措辞**：视频开头说「前两天 deadline 到了」；实际 6 个月名义截止日是 **2026-12-05**，SC 的「开始移除」公告是 **2026-12-15**（视频发布 12-19，即 3–4 天前）。两者都指向「期限已到、没有 PEP」，不影响结论，但精确时间线以 SC 帖为准。[【视频说法·需精确】]
2. **3.15 收益「大概不到 10%」**：官方 x86-64 Linux 为 7–8%，AArch64 macOS 为 11–12%；PEP 836 附录四台机器为 4.7%–12.6%。视频说法在 x86-64/Windows 语境下成立，但作为全局概括不精确。[【视频说法·需校正】]
3. **「从 3.13 到 3.14 两年的时间」**：3.13 发布 2024-10，3.14 发布 2025-10；若按开发周期（含 3.13 开发）约两年。核心事实「3.13/3.14 无净收益」已由 PEP 836 与 Ken Jin 证实。[【已核实】]
4. **「移出＝棺材板钉死」**：SC 决定移除且正在删，但截至 12-22 后端尚未删完；SC 明确对未来 JIT 开放。视频修辞不等于已完成事实。[【视频说法·需精确】]
5. **「Ken Jin 一边读书一边给 OpenAI 做合同工」**：未找到独立来源；GitHub 资料未显示；Ken Jin 博客只说自己「busier with school work」。标【存疑·仅视频说法】。
6. **「Mark Shannon 是 tech lead / Guido 牵线」**：LWN 2021、Faster CPython 帖与 Ken Jin 博客能支持团队构成与资助关系；「牵线」细节与「tech lead」头衔属转述，未逐字核实。
7. **「一个全职都没有了」**：微软 2025-05 裁撤团队大部分人已核实；Brandt 当时是否仍在微软、之后何时去 OpenAI，未逐日核实；GitHub 资料显示现为 OpenAI。
8. **「SC 9 月回复」**：精确日期 2026-09-21（讨论帖 /53）；视频说 9 月正确。
9. **「PEP 836 被撤回」**：10-19 作者发帖撤回、10-20 PEP 仓库提交 Withdrawn；准确。

### 7.2 数据缺口 / 存疑

- **3.15 的内存开销**：PEP 744 给的是 3.13 官方 benchmark 的 +10–20%；PEP 836 只说「3.15 生成代码的内存足迹比 3.14 降低」，未给具体数字；我们未找到 3.15 内存的公开定测。
- **3.13 的「2–9%」原始出处**：Ken Jin 博客指出该数字被误读为 vs CPython 解释器，实际 vs Tier 2 解释器；我们未逐篇追原始媒体文章，但 PEP 836 与 3.15 What's New 的官方数字足以说明口径。
- **3.15 在真实大型项目上的收益**：PEP 836 明说「没有 strong pulse」，主要依据 pyperformance；不要外推为生产负载普遍提速。
- **移除完成时间**：issue #163777 在 2026-12-22 仍 open；具体剩余 PR 数量与合并时间未知。
- **未来 JIT 是否会回来**：SC 开放但无时间表，PEP 853 仍是 Draft；标【推断】。

### 7.3 取证限制

- B 站无 CC 字幕；口播来自烧录字幕 OCR（1 fps，514 帧，±1 s），按上下文校正了个别错字；少量句子可能受 OCR 误差影响，已在正文用短引并对照一手来源。
- 视频为 UP 主个人讲解，作者自称「我不是这方面的专家，只是分享个人观点」；本文把其事实、观点、推测全部分开标注。
- 个人在职信息以 GitHub 公开资料与公开页面为准（访问 2026-12-22），可能变化。
- 参考视频、帧、OCR、完整转录只在 `/tmp/py_jit_ref/`，未入库；本文只使用短引用。

---

## 8. 来源清单（访问日期均为 2026-12-22，CST，另有注明除外）

### 一手：SC 公告、PEP、讨论帖

1. SC《An announcement from the Steering Council regarding the JIT project》2026-06-05 — <https://discuss.python.org/t/an-announcement-from-the-steering-council-regarding-the-jit-project/107638>
2. SC 移除公告（post 45，Donghee Na 代发）2026-12-15 — <https://discuss.python.org/t/an-announcement-from-the-steering-council-regarding-the-jit-project/107638/45>
3. PEP 744《JIT Compilation》（Informational, Draft；Created 11-Apr-2024）— <https://peps.python.org/pep-0744/> · 源文件 <https://github.com/python/peps/blob/main/peps/pep-0744.rst>
4. PEP 836《JIT Go Brrr: The Path to a Supported JIT Compiler for CPython》（Withdrawn；Created 02-Jul-2026；Resolution 19-Oct-2026）— <https://peps.python.org/pep-0836/> · 源文件 <https://github.com/python/peps/blob/main/peps/pep-0836.rst>
5. PEP 836 讨论帖（SC 反馈 /53，2026-09-21；撤回 /57，2026-10-19；后续 /67–71）— <https://discuss.python.org/t/pep-836-jit-go-brrr-the-path-to-a-supported-jit-compiler-for-cpython/108010>
6. PEP 853《An API for JIT compilers in CPython》（Draft；Created 07-Dec-2026）— <https://peps.python.org/pep-0853/> · 讨论帖 <https://discuss.python.org/t/110671>
7. PEP 703《Making the Global Interpreter Lock Optional in CPython》（Final，2023-10-24）— <https://peps.python.org/pep-0703/>
8. PEP 779《Criteria for supported status for free-threaded Python》（Final，2025-06-16）— <https://peps.python.org/pep-0779/>
9. PEP 826《Python 3.16 Release Schedule》— <https://peps.python.org/pep-0826/>；PEP 790《Python 3.15 Release Schedule》— <https://peps.python.org/pep-0790/>
10. PEP 836 参考实现分支 — <https://github.com/openai-oss-forks/cpython/tree/public/pep-836>（最后提交 2026-10-19）

### 一手：GitHub issue / PR / commit / 文件

11. issue #163777「Remove the JIT implementation from the `main` branch」（open）— <https://github.com/python/cpython/issues/163777>
12. PR #163778「Remove the JIT from CI」（merged 2026-12-15）— <https://github.com/python/cpython/pull/163778>
13. PR #163843「Remove the uop optimizer and its code generator」（merged 2026-12-18，+586/−18,308，32 files，merge commit `8a77f5ab`）— <https://github.com/python/cpython/pull/163843>
14. PR #163808「Remove the unused function and type version lookup caches」（open）— <https://github.com/python/cpython/pull/163808>
15. PR #164068「Remove uops used only in optimized traces」（open，+9,530/−15,781，12 files）— <https://github.com/python/cpython/pull/164068>
16. 原始 JIT issue #113464 / PR #113465「A copy-and-patch JIT compiler」（2023-12-25 开，2024-01-28/29 落地）— <https://github.com/python/cpython/issues/113464> · <https://github.com/python/cpython/pull/113465>
17. GitHub API 快照（main HEAD `f2467428637c869940075bb53ea5dd8bfba5683b`，2026-12-21 23:30 UTC；`Python/jit.c`、`Tools/jit/`、`Python/optimizer.c` 存在）— api.github.com（2026-12-22 查）

### 一手：官方文档与发布信息

18. What's New in Python 3.13 — Experimental JIT compiler — <https://docs.python.org/3.13/whatsnew/3.13.html#an-experimental-just-in-time-jit-compiler>
19. What's New in Python 3.14 — Binary releases for the experimental JIT compiler — <https://docs.python.org/3.14/whatsnew/3.14.html#binary-releases-for-the-experimental-just-in-time-compiler>
20. What's New in Python 3.15 — Upgraded experimental JIT compiler — <https://docs.python.org/3.15/whatsnew/3.15.html#upgraded-experimental-jit-compiler>
21. What's New in Python 3.16（3.16.0a3 文档，尚无 JIT 条目）— <https://docs.python.org/3.16/whatsnew/3.16.html>
22. python.org 发布 API（3.13.0 / 3.14.0 / 3.15.0 / 3.16.0a1–a3 日期）— <https://www.python.org/api/v2/downloads/release/?is_published=true>

### 一手：历史邮件、团队与替代方案

23. Mark Shannon《Speeding up CPython》python-dev，2020-10-20 12:53 — <https://mail.python.org/archives/list/python-dev@python.org/thread/RDXLCH22T2EZDRCBM6ZYYIUTBWQVVVWH/>
24. `markshannon/faster-cpython` README / plan / funding — <https://github.com/markshannon/faster-cpython>
25. discuss《Community Stewardship of Faster CPython》2025-05-16（微软取消资助与 layoff）— <https://discuss.python.org/t/community-stewardship-of-faster-cpython/92153>
26. CinderX 仓库（Meta；MIT；要求 Python ≥3.14.5,<3.16）— <https://github.com/facebookincubator/cinderx>
27. GitHub 资料：Savannah Ostrowski（SC / FastAPI Labs / 3.16 & 3.17 RM）— <https://github.com/savannahostrowski> · Brandt Bucher（OpenAI）— <https://github.com/brandtbucher> · SC 提名帖 — <https://discuss.python.org/t/steering-council-nomination-savannah-ostrowski-2027-term/110223>

### 分析/媒体/博客（二手或当事人复盘）

28. Ken Jin《Reflections on 2 years of CPython's JIT Compiler—The good, the bad, the ugly》2025-07-05 — <https://fidget-spinner.github.io/posts/jit-reflections.html>
29. Ken Jin《Python 3.15's JIT is now back on track》2026-03-17 — <https://fidget-spinner.github.io/posts/jit-on-track.html>
30. LWN《Making CPython faster》2021-06-01 — <https://lwn.net/Articles/857754/>
31. LWN《Python's experimental JIT to be removed》2026-10-26 — <https://lwn.net/Articles/1102102/>
32. InfoWorld《Python jettisons the native JIT, at least for now》2026-10-27 — <https://www.infoworld.com/article/4241003/python-jettisons-the-native-jit-at-least-for-now.html>
33. 视频：B 站《Python正式决定将JIT移出主分支》码农高天，BV15vUVzqE6x，2026-12-19 18:00 CST — <https://www.bilibili.com/video/BV15vUVzqE6x>

### 本文新增产物

- `docs/pyjit-removal/README.md`（本文）、`docs/pyjit-removal/index.html`（交互页）、`docs/pyjit-removal/shots/`（截图 + GIF + verification.json）
- `docs/experience/2026-12-22-python-jit-removal.md`（短经验）
- 本地未入库取证：`/tmp/py_jit_ref/`（视频、514 帧、OCR、关键帧、一手页面抓取）
- 复用：交互页沿用 `docs/ai-builders-2027/index.html` 与 `docs/ai-daily/2026-12-19-ep614.html` 的设计系统与自检口径；无新增外部依赖。
