# 《Anthropic 开源 Rattle：AI 代码能数学证明吗？》拆解与核实

> **一句话结论**：Rattle 是 Anthropic 于 2026-12-17 开源的**研究预览**（Apache-2.0，单个 commit，**不维护、不接收贡献、未安全审计**）——一门 Rust 风格 + 依赖类型的语言，目标是把「程序满足契约」的数学证明一路做到 x86-64 Linux 机器码字节。**在官方自己列出的信任基座成立的前提下**，它保证已验证程序在任意输入与任意线程调度下无未定义行为、满足 `main` 契约（`main` 为 total 时终止）；但它**不保证**时间/内存/侧信道，证明止步于 x86/Linux **形式模型**（测试过≠证明），前端（源码→MIR）、AnTT 内核与 elaborator、Rust/Bazel/musl 工具链仍须被信任，栈溢出即可「立即满足任何契约」。**「10× 调试构建 / <100ms 增量编译 / O3 对标 LLVM」是官方目标或官方口径，仓库里没有可复现的对比数据；唯一带数字的性能 demo 是 zlib 解压（官方初步 benchmark，约 1.5× libdeflate，仅指两个优化版、仅解压、AMD Zen 5 暖进程）。** 对「AI 代码能数学证明吗」的回答：**能证明「实现符合契约」，不能证明「契约符合你的意图」，更不能证明「没有证明的 AI 代码」**——它把信任从「读完每一行实现」转移到「审契约 + 审信任基座」；值得关注与借鉴，但远不是今天能上生产的东西。
>
> **来源**：GitHub [`anthropics/rattle`](https://github.com/anthropics/rattle)（commit `3237c14`，`Initial release`，2026-12-17 18:59:25 UTC）；B 站视频《Anthropic 开源 Rattle：AI 代码能数学证明吗？》[`BV18yUVz8E1z`](https://www.bilibili.com/video/BV18yUVz8E1z)（UP `_旅程_`，70.8 s，2026-12-19 13:05:37 CST 发布，简介自述「含 AI 生成内容」）。**访问/抓取日期：2026-12-19（CST）**，仓库浅克隆于 `/tmp/rattle_repo`（只读、未入库）。
> **取证方式**：B 站无 CC 字幕（`x/player/v2` 的 `subtitles: []`）→ 720p 视频 2 fps 抽帧（142 帧）+ 画面烧录字幕 macOS Vision OCR；文字帧逐张人工核对（11,119★、10×、<100ms 等关键数字以原帧为准）；官方资料读自浅克隆的 README / THREAT_MODEL / THREAT_MODEL_DETAILS / 各子目录 README / soundness-record / skills / benchmark 表，并用 GitHub API 取 repo 元数据、languages、releases、tags、issues。
> **标注约定**：【官方事实】= 仓库文本/API/数据可直接核对；【官方目标·未验证】= 官方明说是目标或口径、无独立复现数据；【官方初步 benchmark】= 官方给出的初步测量（有表格，未独立复现）；【视频说法】= 视频口播/画面（附时间码）；【第三方】= 第三方报道/博客（非官方）；【推断】= 本文分析；【未确认】= 说不清或没展示。
> **边界**：短引用 + 时间码，不整段转录、不复制视频画面；视频参考帧 / OCR / 视频只在本机 `/tmp/rattle_ref/`，**未入库**；不把官方自报当独立验证；不编造。
> **交互版**：[index.html](index.html)（单文件、无外部 CDN；可点「验证链」4 步、玩「保证 / 不保证」判定器、筛「数字口径表」、勾选「可借鉴清单」自检）。

---

## 效果展示

![交互页首屏：结论 + 关键数字 + 37 小时速览（1440px）](shots/01-hero-1440.png)

![端到端验证链 4 步与信任边界（1440px）](shots/02-pipeline-1440.png)

![保证什么 / 不保证什么：互动判定器（1440px）](shots/03-guarantees-1440.png)

![Demo 与数字口径表：官方口径 vs 视频说法 vs 已核实（1440px，筛选「未验证」）](shots/04-claims-1440.png)

![对我们的意义：可借鉴清单 L1–L8 自检（1440px）](shots/05-actions-1440.png)

![交互演示 GIF](shots/demo.gif)

> 移动端 390px 已自检：无横向溢出（截图见 [shots/06-mobile-390.png](shots/06-mobile-390.png)）；浅色主题截图见 [shots/07-light-hero-1440.png](shots/07-light-hero-1440.png)；自检结果见 [shots/verification.json](shots/verification.json)。

---

## 0. 结论先行（TL;DR）

1. **Rattle 是什么**：Anthropic 2026-12-17 开源的 **Rust 风格 + 依赖类型**语言（Apache-2.0，研究预览、单 commit、不维护、不收贡献、未审计），仓库三大件：`rattle/`（语言/编译器/标准库/示例）、`antt/`（契约与证明用的证明助手 AnTT）、`x86-model/`（x86 处理器与 Linux 进程的形式模型，Lean + AnTT 双版）；另附两个给 AI 模型用的 Agent Skill（`skills/rattle`、`skills/antt`）。官方定位一句话：**「当 LLM 写掉大部分代码时，形式化验证是让软件正确且安全的关键技术」**（README）。【官方事实】
2. **多大程度可信**：**有条件的保证**。官方 THREAT_MODEL 写明：信任基座成立时，每个已验证可执行文件「任意输入、任意线程调度下无未定义行为；满足 `main` 契约（契约说不 panic 就不 panic）；`main` 为 total 时终止（无线程饥饿 + Linux 响应调用）」；同时明确「仍可能因栈/堆/线程资源耗尽中止——**栈溢出立即满足任何契约**」。**不保证时间、内存占用、侧信道**；**没有证明的构建零保证**（连 safe code 都能破坏内存）；**未安全审计**，官方原话「请勿用于部署或验证不可信/恶意代码」。【官方事实】
3. **能证明什么 / 不能证明什么**：能证明的是「**MIR 及以下的实现**满足写在 AnTT 里的契约，并保持语义到 x86-64 字节」；不能证明的是「**契约本身是不是你想要的**」（THREAT_MODEL：契约可以「看起来说了很多其实没说」；第三方已在「验证过的 parser」找到 3 个「符合规格但违背意图」的 bug）、「源码→MIR 的前端没 bug」（前端可信，且官方承认会**静默 miscompile** 个别程序）、「AnTT 内核/elaborator/缓存没 bug」（新代码、没人逐行读过，缓存是自认最弱环节）、「x86/Linux 模型等于真实机器」（测试过，不是证明）、「FFI 调用的行为」（外来函数契约当**公理**，一个假公理让全部保证失效）。【官方事实 + 第三方】
4. **数字口径**：视频说的「11,119★ / 约 37 小时 / 591 forks / 70 issues」与仓库 `created_at`（→ 37 小时 27 分）及我们 16:52–17:00 CST 的 API 快照（13,643→13,723★、797→805 forks、118 open issues）一致；「10× debug 构建 / <100ms 增量编译」README 原文是 **aims for**（目标，仓库无 benchmark 表）；「O3 对标 LLVM O3」是 README 的官方说法、仓库无对比数据；zlib「约 1.5× libdeflate」是**官方初步 benchmark**，仓库表格里对应 AMD EPYC 9R45 暖进程、held-out 42 文件、**仅解压**、两个优化版 1.51×/1.56×（lean-zip 移植版 0.85×；fresh 进程 1.28–1.31×）；Mathlib「23 万+ 定理」= 230,940 个中 **除 88 个外全部**；GRH 是把 **Levent Alpöge 与 Claude 的 Lean 证明**（Lean 文本由 Claude 写）翻译成 1.4 GB AnTT 证明项并检查，**不是新数学、未同行评审**。【官方事实 / 官方初步 benchmark】
5. **值不值得关注 & 对我们**：**值得关注与借鉴，不值得现在押注或上生产**——自举 4–6 小时 / 12 核 / 32 GiB，仅 x86-64 Linux 无 glibc，无包管理、0 release、语言功能不全。可借鉴的不是 Rattle 本身，而是它的工程习惯：**契约先行（requires/ensures 式验收）、独立 oracle 对拍、把假设/公理显式打印、AI 红队审计制度化、每份交付写「保证/不保证/信任基座」、口径分清「目标 vs 实测」、给 AI 的 skill 里写死反作弊条款（不许靠改契约/改验收标准过关）**——详见 §7。

---

## 1. 基本信息与链接

| 项 | 内容 | 来源 |
| --- | --- | --- |
| 仓库 | `anthropics/rattle` · <https://github.com/anthropics/rattle> | GitHub API，2026-12-19 16:52–17:00 CST 快照 |
| 创建 / 最后推送 | `created_at` 2026-12-17 15:10:54 UTC（= 23:10:54 CST）· `pushed_at` 2026-12-17 18:59:46 UTC | GitHub API |
| 提交 | **仅 1 个 commit**：`3237c1496bb7566637d2bacf51c67d8c984d4e56` `Initial release`（Sujay Jayakar，2026-12-17 10:59:25 −0800）；仅 `main` 分支；**0 release / 0 tag** | `git log` / API `/releases` `/tags` |
| 许可 | **Apache-2.0**（Copyright 2026 Anthropic PBC；各子目录 `NOTICE`/license 另有说明的除外；`antt/LICENSE`、`antt/mathlib/LICENSE` 同为 Apache-2.0） | `LICENSE` / `NOTICE` / API |
| 可见状态 | Research preview · Not maintained · Not accepting contributions · Not security audited（README 首行 + WARNING 框） | `README.md` L3–L6 |
| Stars / Forks / Open issues | 我们 16:52→16:59 CST 快照：**13,643 → 13,723★**、797→805 forks、**118 open issues**、120 watchers（仍在变动）；视频 12/19 12:38 CST 画面快照：**11,119★ / 591 forks / 70 issues**；第三方 12/18 报道：3,379★ / 123 forks | GitHub API；视频帧；temperature2.com |
| 仓库体量 | API `size` 151,161 KB；浅克隆 966 MB（`.git` 171 MB）；**57,870 个文件**：`.rt` 7,643、`.antt` 40,533、`.lean` 643、`.rs` 2,037；`antt/mathlib` 387 MB、`rattle/compiler` 189 MB、`antt/crates` 53 MB、`rattle/library` 35 MB | 本地浅克隆统计 |
| 语言构成 | Rust 53.7 MB、Lean 3.86 MB、Python 1.40 MB、Starlark 1.07 MB、Shell 0.73 MB、Agda 0.31 MB、C 0.13 MB … | GitHub API `/languages` |
| 作者团队 | Sujay Jayakar（commit 作者；X @sujayakar314）、Rohan Yadav、Benjamin Driscoll（斯坦福博士生） | gihyo.jp 2026-12-19；HN 帖；【第三方】 |
| 仓库布局 | `rattle/`（语言、编译器、程序逻辑、标准库、示例：`exprc` 验证编译器、`zlib`、`ray_tracer`、`chunks`、`rounding`）、`antt/`（AnTT 证明助手 + `mathlib/` Mathlib 与 GRH 翻译）、`x86-model/`（x86 与 Linux 形式模型 + `x86-examples`）、`skills/`（`rattle`、`antt` 两个 Agent Skill） | 仓库目录 + `README.md` |
| 视频 | 《Anthropic 开源 Rattle：AI 代码能数学证明吗？》，B 站 `BV18yUVz8E1z`，UP `_旅程_`（uid 510807244），**70.8 s**，2026-12-19 13:05:37 CST 发布；抓取时 84 播放 / 1 赞 / 1 评论（会变）；简介 6 个章节（00:00 / 00:12 / 00:28 / 00:34 / 00:46 / 00:59）；简介自述「本片含 AI 生成内容」 | yt-dlp 元数据，2026-12-19 16:52 CST |
| 视频字幕 | B 站 `x/player/v2` 返回 `subtitles: []`（无 CC 字幕）→ 2 fps 烧录字幕 OCR（142 帧） | 本地取证，`/tmp/rattle_ref/` |
| 第三方热度 | HN：「Anthropic's Rattle Language」2026-12-18 16:15 UTC，**647 分 / 381 评论**；「Three bugs in Anthropic's verified Rattle parser」2026-12-18 23:17 UTC，**458 分 / 107 评论**（Algolia 快照 2026-12-19） | HN Algolia API |
| 官方文档入口 | [README](https://github.com/anthropics/rattle/blob/main/README.md) · [THREAT_MODEL](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md) · [THREAT_MODEL_DETAILS](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL_DETAILS.md) · [rattle/README.md](https://github.com/anthropics/rattle/blob/main/rattle/README.md) · [antt/README.md](https://github.com/anthropics/rattle/blob/main/antt/README.md) · [antt/mathlib/README.md](https://github.com/anthropics/rattle/blob/main/antt/mathlib/README.md) · [skills/](https://github.com/anthropics/rattle/tree/main/skills) | 2026-12-19 访问 |

### 1.1 时间线（2026-12，CST）

| 时间（CST） | 事件 | 来源 |
| --- | --- | --- |
| 12-17 23:10 | 仓库创建（`created_at` 15:10:54 UTC） | GitHub API |
| 12-18 02:59 | `Initial release` 推送（`pushed_at` 18:59:46 UTC） | GitHub API / `git log` |
| 12-18 某时 | 第三方报道 3,379★ / 123 forks | temperature2.com（【第三方】，时点未给） |
| 12-18 08:15 UTC | HN 主帖「Anthropic's Rattle Language」发出（最终 647 分 / 381 评论） | HN Algolia |
| 12-18 15:17 UTC | HN「Three bugs in Anthropic's verified Rattle parser」发出（458 分 / 107 评论） | HN Algolia |
| 12-19 12:38 | 视频数据快照：11,119★ / 591 forks / 70 issues，开源约 37 小时 | 视频帧 004/013 |
| 12-19 13:05 | 视频发布 | yt-dlp `timestamp=1797656737` |
| 12-19 16:52–17:00 | 我们的 API 快照：13,643 → 13,723★ / 797→805 forks / 118 open issues | GitHub API |

> 校验「约 37 小时」：`created_at` 2026-12-17 23:10:54 CST → 12-19 12:38 CST = **37 小时 27 分**，与视频画面「开源约 37 小时」吻合。【已核实】

---

## 2. 视频拆解（71 s，按时间码）

> 视频是**幻灯片 + 烧录字幕 + 配音**的信息流（非实操录屏），信息全部来自 `github.com/anthropics/rattle` 的 README 与 THREAT_MODEL（片尾标注「来源：README / THREAT_MODEL / GitHub API · 数据截至 2026-12-19 12:38 CST」）。我们逐帧 OCR + 人工核对：**它引用的数字和口径与仓库一致**，且主动区分了「官方目标 / 官方口径 / 需独立复现」。下面是时间码 + 画面内容摘要（时间码按 2 fps 帧号换算，误差 ±0.5 s）。

| 时间码 | 章节（简介） | 画面与字幕关键内容 | 类型 |
| --- | --- | --- | --- |
| 00:00–00:11 | 00 开场：开源约 37 小时 GitHub 破 1.1 万星 | 标题 **Rattle** + 标签「Anthropic 开源 / Apache 2.0 / 研究预览·非生产」；右上角星数动画 8,165 → 10,860 → **11,119★**，「GitHub stars · 开源约 37 小时 · 591 forks · 70 open issues · 12/19 12:38 CST」；**端到端验证链 4 步**依次点亮：① SOURCE Rust 风格源码（requires / ensures 契约）→ ② PROOF MIR + 证明义务（AnTT 证明助手）→ ③ BACKEND 验证后端（证明保持程序语义）→ ④ BYTES x86-64 字节（Linux 用户态，验到机器码）；字幕：「用 AI 写代码的你，看 Rattle：开源一天多 GitHub 破 1.1 万星。」「它像 Rust，却多了一身数学证明：代码对不对，一路验到 x86 机器码字节。」 | 【视频说法】数字与仓库/API 一致 |
| 00:12–00:27 | 01 为什么 + 官方目标 | 标题「让 AI 写代码，先让机器证明它没写错」；左卡「ANTHROPIC 的判断：当大模型写掉大部分代码，**形式化验证**才是正确与安全的底牌；让高性能通用程序在很小信任基座上获得强正确性保证」；右列「官方目标（Anthropic 口径，需独立复现）」三行：**10×** debug 构建（目标：比 Rust 快 10 倍）、**<100ms** 增量编译（从编辑到二进制的目标）、**O3** 全验证后端（对标 LLVM O3 · 官方口径）；脚注：「注意：10x / <100ms 是官方目标，O3 对标是官方说法；均非独立复现；Rattle 自举仍依赖 AnTT 与 Rust 工具链。」字幕：「Anthropic 说：当大模型写掉大部分代码，形式化验证才是正确与安全的底牌。」「官方目标：debug 构建比 Rust 快 10 倍，增量编译不到 100 毫秒。」「官方还称：有全验证的 O3 后端，对标 LLVM O3；注意，这是官方口径。」 | 【视频说法】与 README 一致，标注谨慎 |
| 00:28–00:33 | 02 Demo：不是 PPT | 标题「不是 PPT：编译器、zlib、光线追踪都验证了」；四卡：① **验证编译器** `expr→x86`（小表达式语言编到 x86 可执行文件；定理是一句话——Linux 跑出的字节打印解释器返回值）② **验证 zlib** `≈1.5×`（解压初步对标 libdeflate；三个实现满足同一份 500 行规格，连内联 AVX-512 汇编也证明）③ **验证光线追踪** `物理→SIMD`（从实数物理证明到浮点、SIMD 与线程；百万级形体初步对标行业光追）④ **AnTT × 数学** `23 万+ 定理`（Mathlib 23 万定理翻译检查；Levent 广义黎曼猜想 Lean 证明 → 1.4GB AnTT 证明项（未同行评审））；脚注「zlib / 光追为官方初步 benchmark；"黎曼证明"指广义黎曼猜想的 Lean 证明，尚未同行评审」。字幕：「Demo：验证编译器、zlib 解压、光线追踪；Levent 的黎曼证明也翻译检查。」 | 【视频说法】与仓库一致；细节见 §4 |
| 00:34–00:45 | 03 官方红线与信任边界 | 标题「先别吹"AI 代码绝对安全"：官方泼了 4 盆冷水」；黑卡「RESEARCH PREVIEW · 官方 WARNING：**别上生产**——01 研究预览 · 02 不维护·不接收贡献 · 03 未安全审计 · 04 别用于部署 / 不可信或恶意代码」；右卡「信任边界 · Threat Model：谁还必须被信任——01 AnTT 内核 + elaborator（新代码，没人逐行读过）仍可信；02 Rattle 前端→MIR（可能默默误解你的源码）仍可信；03 x86 / Linux 模型（测试过，不等于证明）**仅模型**；04 Rust / Bazel / musl 工具链与构建依赖 仍可信」；脚注「只验证 x86-64 Linux 用户态单进程，FFI 契约当作公理，已知漏洞清单在仓库」。字幕：「但官方警报很直白：研究预览、不维护、未安全审计、别用于生产。」「信任边界：AnTT 未全面审计，证明止步 x86/Linux 模型，前端仍可信。」 | 【视频说法】与 THREAT_MODEL 一致 |
| 00:46–00:58 | 04 保证什么，不保证什么 | 标题「它能证明"没写错"，还证明不了"够快够省够安全"」；左列「信任基座成立时，它保证」：01 任意输入·任意线程调度 → 无未定义行为；02 满足 `main` 的契约（契约声明不 panic 时，不会 panic）；03 若 `main` 是 total 则终止（无饥饿 + Linux 响应调用）；红条「仍可能因栈/堆/线程资源耗尽而中止」。右列「它不保证」：✗ 时间·内存占用·侧信道（明确不保证）；✗ 恶意构建文件/伪造缓存（不防）；✗ 没有证明就构建的程序（零保证）；✗ 仅 x86-64 Linux·无 glibc（单用户态进程·无包管理）。脚注「FFI 契约按公理处理，一个假公理可让全部保证失效」。字幕：「它保证所有输入与线程调度下无未定义行为、满足 main 契约，但资源耗尽仍可能崩。」「不保证时间、内存、侧信道；仅支持 x86-64 Linux，没有包管理，非生产工具。」 | 【视频说法】与 THREAT_MODEL 基本逐条对应 |
| 00:59–01:10 | 05 总结 · 速读卡 | 标题「Rattle 值不值得跟？一张表看清」：是什么 = Rust 风格依赖类型语言·证明到 x86 字节·Apache 2.0（研究预览）；已有什么 = 验证编译器 / zlib / 光追·23 万+ Mathlib 定理（Demo）；能保证 = 基座成立时任意输入无 UB + 满足 main 契约（有条件）；别忽略 = 时间/内存/侧信道不保·未审计·仅 x86-64 Linux·非生产（官方红线）。互动句「你会把 AI 写的代码交给数学证明吗？评论区选：会 / 不会」；片尾「关注我，为你带来更多的 AI 资讯」「来源：README / THREAT_MODEL / GitHub API · 数据截至 2026-12-19 12:38 CST」。字幕：「先收藏这张 Rattle 速读卡；你会把 AI 写的代码交给数学证明吗？」「评论区告诉我，点赞关注，关注我，为你带来更多的 AI 资讯。」 | 【视频说法】+ 互动引流 |

**对视频本身的评价**（【推断】）：71 秒做「一图流」快讯，信息密度高、口径克制（主动标「官方目标/官方口径/需独立复现/未同行评审」）；不足是没有回答标题的问题（只抛出「你会把 AI 写的代码交给数学证明吗？」），也没提构建成本（自举 4–6 小时）、第三方已找到的 3 个 parser bug、以及「栈溢出立即满足任何契约」。本文 §5–§7 补上这些。

---

## 3. 技术原理（以官方文档为准）

### 3.1 语言特性（Rattle：Rust 方言 + 依赖类型契约）

- **Rust 风格**：README 说 Rattle 的「syntax, type system, MIR, and standard library all follow Rust」，borrow checker 跟随 **Polonius**；支持 `Vec`、`Box`、`Option`、`Result`、泛型单态化（可选）、线程、SIMD、pinning、async、宏，以及一个 **Rust dialect**（可从普通 Rust 起步、不写契约就拿到内存安全证明）。`unsafe` 块也要验证，因此「无 foreign code 的已验证程序无未定义行为」。【官方事实】
- **契约**：函数用 `requires` / `ensures` 标注前置/后置条件，契约用 **AnTT**（依赖类型论）写。README 示例：`Vec::at` 不带边界检查，因为「每个调用方都证明 index 在界内」。`#[total]` 表示已证明终止且不 panic。契约还能描述系统调用、是否可能 panic、是否可能不终止（每项各有机制，尚未统一为 effect system）。【官方事实】
- **依赖类型**：契约可以直接引用值（如 `length self.now`、`index < length ...`）；AnTT 支持 index types、higher inductive types、univalence、可选的 LEM 等经典公理。**但注意：Rattle 的 surface language 目前没有定义语义**（README：「Because the surface language does not currently have defined semantics, the frontend's compilation of Rattle source to MIR is trusted.」）。【官方事实】
- **缺什么**（GUIDE「What is missing」）：没有 `static mut`、`union`、`repr(packed)`、`repr(C)` enums、`asm!`、`core::arch`、`include_bytes!`；没有 proc macro、build script、**包管理器**；标准库缺较罕见方法与启动进程的能力，`os::linux` 缺 `mmap`/`io_uring`；多数标准库模块**没有功能契约**（只有安全契约）；FFI 程序需 `proved = False`。【官方事实】
- **平台**：仅 **x86-64 Linux，无 glibc**，单用户态进程（README `Open questions`：「We currently only support x86-64 Linux with no glibc」「a single userspace Linux process」；Bazel monorepo，无 registry）。【官方事实】

### 3.2 验证与编译管线（对应视频「端到端验证链 4 步」）

```
 Rattle 源码 (.rt)            MIR + 证明义务              验证后端                    x86-64 字节
 requires/ensures 契约  ──▶  AnTT 检查 / tactic /   ──▶  证明保持程序语义  ──▶  x86-64 Linux 用户态
 (AnTT 写)                   手写证明 (proofs/)          (自托管、O3)              （在 x86/Linux 模型上）
```

1. **契约 → 证明义务**：编译器把每个函数的契约提升为关于 **MIR** 的证明义务；borrow checker 与 proof generator **不被信任**（AnTT 检查其输出）；例行目标由 borrow checker 顺带解决，其余交给默认 tactic 或手写证明（`proofs/*.antt`）。
2. **验证后端（MIR → 可执行文件）**：后端定理证明语义保持；**证明止步于「x86/Linux 的形式模型」**（模型用 Lean 与 AnTT 各写一份，指令语义来自 Intel/AMD 手册 + 实验数据综合，内存模型是 x86-TSO；官方强调「测试过，不是证明与真机一致」）。
3. **自举（bootstrap）**：Rattle 编译器用 Rattle 写 → 先用 **AnTT** 跑一个「用 AnTT 写的参考前端 + 简单验证后端」的小编译器，编译出真编译器 → 自举多次，最后两个 O3 构建**逐字节一致**；最终 `rattle` 可执行文件本身**未被验证**（静态链接了未验证的 AnTT 和 musl），后端证明另用 AnTT 单独重检（`bootstrap/recheck`）。
4. **模型规模验证（Demo）**：x86 形式模型上可跑真实软件——`x86-examples` 列为：Linux 7.0 从 reset 启动到 shell（4 核，5,200 万步，约 9 分钟）、KVM 里再启动 Linux、Doom 70 帧、GCC 编译并运行光追、OpenJDK（带 JIT）、nginx TLS、CPython+NumPy、Lean 自己在模型上检查关于模型的证明（7.2 亿步，约 50 分钟）——官方注明「**跑起来说明模型能执行它，不说明程序正确**」。【官方事实】

### 3.3 信任基座（TCB）——官方 THREAT_MODEL「What is trusted」

| # | 必须信任的东西 | 官方说明（要点） |
| --- | --- | --- |
| 1 | **AnTT** 内核、elaborator、缓存、与它的接口 | 「Its kernel and elaborator are new, and **no person has read the kernel line by line**.」AnTT 自评**缓存是最弱环节**（历史上过半「接受假命题」来自缓存） |
| 2 | **Rattle 前端**（源码 → MIR / 契约读取） | 证明是关于 MIR 的；前端 bug ⇒ 验的是错的程序或错的语句；官方承认前端「best effort」且**静默 miscompile 个别程序** |
| 3 | **定义** | MIR 语义、程序逻辑定义、定理陈述（含后端 refinement 定理）、标准库契约（它们才排除堆溢出/use-after-free/double-free） |
| 4 | **机器模型**（x86 + Linux） | Lean 版被测试（常在模拟处理器上）但**未证明与真机一致**；假设无 CPU/内核 bug、无 debugger、`/proc` 不被改、fd 0/1/2 打开、信号与 seccomp 符合预期等；模型已知漏掉一些罕见执行 |
| 5 | **driver** | 调用 AnTT、按结论写可执行文件的代码 |
| 6 | **`rattle` 可执行文件** | 后端源码被验证，但可执行文件没有：还须信任 bootstrap、静态链接的 AnTT 和 musl |
| 7 | **构建** | Bazel、构建规则、缓存与 SHA-256；预检证明的生成者 |
| — | **FFI（外来代码）** | 每个外来函数契约变成一条**公理**，**一条假公理作废全部保证（含内存安全）**；验证程序会把公理打印到 `NAME.verdict.axioms` |
| — | **证明里的公理** | crate 可选加入 LEM、选择公理等；官方「预期一致但未证明」；Rattle 自己的 logic/stdlib/compiler 不启用 |

**官方已承认的坑（THREAT_MODEL「Known holes」摘要）**：陈旧 AnTT 缓存（曾接受假命题，甚至被用来手工验证假契约）；AnTT 自定义公理的含义可能随库顺序变化；构建中保存文件；**误导性契约**（「契约可以看起来说了很多，其实没有」）；未链接库的未证模块。AnTT 的 `soundness-record.md` 还列出新内核 5 次 wrong yes（含 4 次闭证明 ⊥，均已修）、cache 21 次接受假命题、elaborator 多次接受假命题等，并写明「**没人逐行读过，第二程序不校验文本含义，未经过数月使用**」；测试细节（THREAT_MODEL_DETAILS「How it has been tested」）：AI agents 在 2026-12 读了几乎整棵树（**不含 AnTT 与 x86 模型**），在无 foreign code 时**未发现 verified backend 的 miscompile**，但找出前端约 40 个 bug、FFI 约 10 个、契约误导 12+ 种（部分未修）；同一页说「**Every search has found something, so expect more.**」【官方事实】

### 3.4 为什么 Rattle 特别注意「为 AI 而设」

- 顶层 README：设计目标是「scale to large codebases and **with increasing model intelligence, where smarter models can assist with mechanizing the proofs** for increasingly complex implementations」——明确把「模型帮忙写证明」写进设计前提。
- `antt/README.md`：「AnTT is designed for large-scale verification projects **consisting primarily of agent-authored code**」——因此 solver 选「更可预测」的算法（宁可让用户多写注解）、按声明并行 + 缓存、默认 opaque。
- 仓库直接发布**两个 Agent Skill**（`skills/rattle/SKILL.md`、`skills/antt/SKILL.md`，Agent Skills 格式），教 AI 模型怎么写/证 Rattle 与 AnTT；其中写了反作弊规则（见 §7 L7）。
- GRH 的 Lean 文本是 **Claude 写的**（`antt/mathlib/NOTICE.md` 引 grh-lean 的 credit：「The proof is Levent Alpöge's, with Claude.」「The Lean text in this repository was written by Claude (AI).」）；AnTT 的新内核/elaborator 是 **AI agents 在 2026-12 写的**（soundness-record 自述），并靠 AI 红队反复攻击。**换句话说：Rattle 自己就是一次「AI 写代码 + AI 写证明 + 机器检查」的大规模实操。**【官方事实】

---

## 4. Demo 与数字口径表

> 口径：**视频怎么说**（含时间码）／**官方 README 或仓库原文/数据**／**独立核实或旁证**／**判定**。所有 URL 见 §9。

| # | 项目 | 视频怎么说（时间码） | 官方 README / 仓库数据 | 独立核实 / 旁证 | 判定 |
| --- | --- | --- | --- | --- | --- |
| 1 | 开源时间 + 星数 | 「开源约 37 小时 · **11,119★** · 591 forks · 70 open issues · 12/19 12:38 CST」（00:00–00:11 画面） | `created_at` 2026-12-17 15:10:54 UTC → 到 12-19 12:38 CST = **37h27m** | 我们 API 快照（12-19 16:52→16:59 CST）：13,643→13,723★、797→805 forks、118 issues；第三方 12-18 报道 3,379★/123 forks | **一致**（历史时点快照无法独立回放；趋势与量级吻合）【官方 API】 |
| 2 | debug 构建快 10× / 增量编译 <100ms | 「官方目标：debug 构建比 Rust 快 10 倍，增量编译不到 100 毫秒」+ 画面标「官方目标，需独立复现」（00:12–00:27） | README：「Rattle **aims for** 10x faster debug builds than Rust and fast incremental builds, with less than 100ms from an edit to a binary in incremental mode.」 | 仓库**无 benchmark 表/对比数据**；未见第三方复现 | 【官方目标·未验证】 |
| 3 | 全验证 O3 后端对标 LLVM O3 | 「全验证后端 对标 LLVM O3·官方口径」（00:22–00:27） | README：「It has a fully verified, self-hosted O3 backend that is competitive with LLVM O3.」 | 仓库无 clang/LLVM 对比数据；未见独立复现 | 【官方目标·未验证】 |
| 4 | 验证编译器（exprc） | 「小表达式语言编到 x86 可执行文件；定理是一句话——Linux 跑出的字节打印解释器返回值」（00:28–00:33） | `rattle/examples/exprc`：spec = 解释器，`compile` 契约 `ensures { Prints result (twin.interpret expr) }`，`#![total]`（终止、不 panic） | 仓库可读；定理与 Lean 版 `x86-demo` 对应 | 【官方事实（演示）】 |
| 5 | 验证 zlib ≈1.5× libdeflate | 「解压初步对标 libdeflate；三个实现满足同一份 500 行规格，连内联 AVX-512 汇编也证明」（00:28–00:33） | README：「decompresses whole files about **1.5x as fast as libdeflate** … (preliminary benchmark)」；`examples/zlib/benchmark/README.md`：held-out 42 公开文件、AMD EPYC 9R45（Zen 5）、**解码速度 / libdeflate** = lean-zip 移植版 **0.85**、faster **1.51**、assembly **1.56**；fresh 进程 0.84 / 1.28 / 1.31；Intel Xeon 6975P-C 0.82 / 1.41 / 1.45；仅解压、不支持流式与预设字典 | gihyo.jp 转官方数字：1,880 vs 1,179 MiB/s（≈1.59×）；**无独立复现** | 【官方初步 benchmark·仓库可查表】注意分母只对两个优化版、暖进程、AMD Zen 5 |
| 6 | 验证光线追踪 | 「从实数物理证明到浮点、SIMD 与线程；百万级形体初步对标行业光追」（00:28–00:33） | `examples/ray_tracer`：规格=渲染方程（实数）、两条定理（规格收敛到渲染方程；实现 refine 规格）；大场景（百万级球/盒）耗时 **0.9×–1.0×** Embree（AVX-512），小场景 1.2×–1.6×；官方注明「preliminary；用较早版本编译器测的；benchmark 不在本仓库」 | 无独立复现；**数据不在仓库** | 【官方初步 benchmark·未独立复现】 |
| 7 | Mathlib 23 万+ 定理 | 「Mathlib 23 万定理翻译检查」（00:28–00:33；01:00 速读卡） | README：「over 230,000 theorems, translated and checked」；`antt/mathlib/README.md`：「all but 88 of the **230,940** theorems outside of its tactics and deprecated names」；冷启动 16 核约 6 分钟（preliminary） | 仓库可读 | 【官方事实】 |
| 8 | Levent 的 GRH 证明 → 1.4GB 证明项 | 「Levent 广义黎曼猜想 Lean 证明 → 1.4GB AnTT 证明项（未同行评审）」（00:28–00:33） | README：「an existing Lean proof of the Generalized Riemann Hypothesis, **based on Levent Alpöge's proof with Claude**, and translated into **1.4 GB of AnTT proof terms** and checked … **not been peer-reviewed yet**」；`antt/mathlib/README.md`：「**None of this is new mathematics**」；对象是 Dirichlet L-functions；依赖 ~50 行陈述 + AnTT 双内核（其一经 Aeneas 验证、证明未发表）+ 两条公理（LEM + 选择函数）+ 脚本；16 核约 10 分钟、26 GiB 内存、9 GB 磁盘，另需约 1 小时构建 Lean 证明 | 无同行评审；第三方亦指出是「翻译检查」而非独立确认数学 | 【官方事实（翻译+检查，不是新数学）】 |
| 9 | 四条红线 | 「研究预览 / 不维护·不接收贡献 / 未安全审计 / 别用于部署·不可信或恶意代码」（00:34–00:40） | README L3–L6 原话：「Research preview. Not maintained and not accepting contributions.」「Rattle is not security audited, so it should not be used for deployment or verification of untrusted or malicious code.」 | 一致 | 【官方事实】 |
| 10 | 信任边界 4 项 | 「AnTT 内核 + elaborator 新代码，没人逐行读过 / 前端→MIR 可能默默误解源码 / x86·Linux 模型只算模型 / Rust·Bazel·musl 仍可信」（00:40–00:45） | THREAT_MODEL「What is trusted」逐条对应（见 §3.3） | 一致 | 【官方事实】 |
| 11 | 保证 3 条 + 资源耗尽 | 「任意输入·任意线程调度无 UB / 满足 main 契约（不 panic）/ main total 则终止；仍可能因栈堆线程资源耗尽而中止」（00:46–00:51） | THREAT_MODEL：「Assuming that the trusted base is correct, every run of a verified executable: Has no undefined behavior, for any input and any thread schedule. Meets `main`'s contract, including never panicking if the contract says so. Terminates if `main` is total, no thread is starved, and Linux answers the runtime's calls.」+「backend's theorem allows a stack overflow at any call … **immediately satisfies any contract**」 | 一致（视频未引「栈溢出」原话） | 【官方事实】 |
| 12 | 不保证 4 条 + FFI 公理 | 「时间·内存·侧信道 / 恶意构建文件·伪造缓存 / 没证明就构建的程序 / 仅 x86-64 Linux 无 glibc 无包管理；FFI 契约按公理，一个假公理可让全部保证失效」（00:52–00:58） | THREAT_MODEL：「We make no claims about time, memory usage or side channels」「We don't defend against hostile source code, dependencies or build files」「makes no guarantees for a program that's built without proofs」「only support x86-64 Linux with no glibc」「no package registry」「one false axiom voids every guarantee, including memory safety」 | 一致 | 【官方事实】 |
| 13 | 构建/使用成本（视频未提） | — | `rattle/README.md`：x86-64 Linux + AVX2、16 GiB 内存、约 10 GB 磁盘；**自举 4–6 小时**（12 核、32 GiB 内存）；从已有编译器重建约 45 分钟；测试约 90 + 45 分钟、100 GB 磁盘；AnTT 构建约 15 分钟/9 GiB；Mathlib 冷检查约 6 分钟/16 核 | — | 【官方事实】 |
| 14 | 第三方找 bug | — | — | Modestas Valauskas《Three bugs in Anthropic's verified Rattle parser》（2026-12-19；HN 458 分）：3 个「parser 符合规格但规格不合意图」的反例（`#[allow(...)]` 后跟 char 字面量被误拒；名为 `spec` 的 supertrait 被误拒；`impl Copy` 返回类型后接 `for "x86-64-v3"` 子句被误拒）；作者结论：「形式验证证明 parser 做了规格说的事，不能证明规格说了作者想说的」 | 【第三方】未独立复现其复现，但三例均附最小代码与对照 |

**视频未提但对「AI 代码能数学证明吗」最关键的 3 个事实**：
- **栈溢出立即满足任何契约**（THREAT_MODEL 原话）——「无 UB + 满足契约」不等于「程序会正常跑完」；仍需实际运行才知道它是否推进。【官方事实】
- **前端可信且会静默 miscompile**（THREAT_MODEL「Known bugs in the front end」）——你读的源码和验证的 MIR 可能不是一回事。【官方事实】
- **AnTT 的新内核/elaborator 由 AI agents 在 2026-12-写就、无人类逐行读过、5 次 wrong yes（含闭证明 ⊥）修复记录、cache 被自认最弱**——信任基座本身没有被形式化验证到顶。【官方事实】

---

## 5. 官方红线与边界（照单抓药）

**官方红线（逐字意译，来自 README 顶部 WARNING + 首行）**
1. **Research preview**：研究预览，**不维护**，**不接受贡献**；
2. **未安全审计**：`not security audited`；
3. **别用于部署或验证不可信/恶意代码**：`should not be used for deployment or verification of untrusted or malicious code`；
4. THREAT_MODEL：「不要用于生产用例」「没有证明的构建零保证」「不要与他人共享 AnTT/Bazel 缓存」「`tools`、`tests` 目录下的脚本只对可信输入」。

**官方明确「不保证 / 不防」**
- **不保证时间、内存占用、侧信道**；*termination* 可证，但 *liveness* 与常量时间/侧信道不可证（Open questions）；
- **资源耗尽**：栈/堆/线程耗尽可中止；栈溢出在模型里满足任何契约；
- **恶意构建文件 / 伪造缓存**不防；构建机上的攻击者不防；
- **无证明构建零保证**（`--unproved` 时「even safe code can corrupt memory」）；
- **FFI**：外来函数契约是公理，且程序「只验证到 MIR」，链接器/libc 等一律信任；
- **平台**：仅 x86-64 Linux、无 glibc、单用户态进程；**无包管理**/无 registry；Bazel monorepo 假设；
- **契约的「诚实性」**：契约可以误导（`Some LIMIT` 模式会绑定新变量并匹配任意 `Some` 等已知例子）；
- **前端**：「correctness is best effort」，已知会静默 miscompile（如选错方法）；
- **AnTT**：已知漏洞清单在 `antt/docs/soundness-record.md` / `overview.md`；缓存是弱环节；AI 写的 kernel/elaborator 没人逐行读过；
- **模型**：x86/Linux 模型与真机一致性是**测试**不是证明；模型会漏掉一些罕见执行；「模型上能跑 Linux/Doom/GCC」只说明模型能执行它们，**不说明程序正确**。

**与我们无关但值得知道的边界**：仓库是 Apache-2.0（可以合法引用/复用，保留 NOTICE 与版权声明即可），但「研究预览、不维护、不收 PR」意味着**没有社区修复承诺**；第三方 bug 只能发 issue（现有 118 个 open issue 里很多是这类修复与讨论）。【官方事实】

---

## 6. 「AI 代码能数学证明吗」——正面回答

### 6.1 一句话

**能，但证明的是「实现 ⊨ 契约」这个狭窄命题；证明不了「契约 ⊨ 你的意图」，也证明不了「没写契约/没做证明的 AI 代码」。** Rattle 把「要信任什么」从「整份实现（每一行 AI 写的代码）」压缩成「**契约 + 信任基座**」——这是真实的进步，但也把责任转移到了**审规格**与**审 TCB**上。而这两件事，目前仍然主要是人的活（或者，像这份仓库一样，是 AI 红队 + 人类最后拍板）。

### 6.2 谁写证明？——人可以，AI 也可以，而且 Rattle 就是为 AI 写的

- **写的人**：契约与证明由**人或 AI**写成（AnTT 的证明是项，由小内核重检；Rattle 的 `proofs/` 由默认 tactic + 手写引理组成）。仓库自带的两个 Agent Skill 就是教模型写 Rattle/AnTT 的（`skills/rattle/SKILL.md` 的工作循环：写规格与契约 → `bazel run //PKG:NAME.dev` → 看 open goal → 加循环不变量/引理 → 逐条消目标，「expect twenty runs or more」）。【官方事实】
- **为 AI 而设计**：
  - README：「with increasing model intelligence, where smarter models can assist with mechanizing the proofs for increasingly complex implementations … formal verification … when LLMs write most code」；
  - AnTT README：「designed for large-scale verification projects **consisting primarily of agent-authored code**」— solver 偏向「可预测」、声明级并行 + 缓存、默认 opaque；有 `antt lsp`、hole、goal 打印，方便 agent 循环；
  - 反作弊写进 skill：「**Never get a pass by weakening a contract, strengthening a `requires`, or adding `proved = False`, `unproved` or `axioms`, unless you were asked to. If a claim can't be proved, say which goal is open and why.**」（`skills/rattle/SKILL.md`）；
  - 人类可审的接口：编译通过给出 **verdict**，列出 `NAME.verdict.axioms`（用到的公理）；「证明不能含洞、不能自加公理；规格不能依赖 `proofs/`」（THREAT_MODEL 首段）。
- **AI 写证明了，但检查靠谁**：靠**小内核**（AnTT 内核；两套内核，其中慢内核经 Aeneas 翻译到 Lean 有「不含 false 证明」的模型证明，但**证明未发表**、且不覆盖公理/周边代码）。内核本身是新代码、AI 写的、没人逐行读过——所以「AI 写证明」的可信度上限 = 「内核 + elaborator + 机器模型 + 前端」的可信度。【官方事实】

### 6.3 这份仓库里 AI 实际做了多少（可核查的例子）

| 事项 | 官方/第三方说法 | 意义 |
| --- | --- | --- |
| GRH 的 Lean 文本 | grh-lean credit：「The proof is Levent Alpöge's, with Claude.」「The Lean text in this repository was written by Claude (AI).」翻译为 1.4 GB AnTT 项并由 AnTT 检查；**未同行评审**；「None of this is new mathematics」 | 大模型写证明文本 → 机器检查器翻译并检查，已经跑通到研究级规模（但仍有一个人类数学家的原始证明） |
| AnTT 新内核（2026-12） | soundness-record：「its kernel and elaborator are new, and no person has read the kernel line by line」；「AnTT reports that AI agents wrote it in December 2026」；接受约 100 万既有条目；planted faults 捕获 4,710/7,081；草稿期 12 次 wrong yes（修/弃）；落地后 5 次 wrong yes（3 次 ⊥ 闭证明，已修）；「A review of a draft found one more」 | AI 写检查器可以，但「AI 写的检查器是否可信」只能靠攻击测试 + 人工审读——而**人工逐行审读还没做** |
| AI 红队审计整个 rattle 树 | THREAT_MODEL：AI agents 读了几乎整棵树（不含 AnTT 与 x86 模型）；**无 foreign code 时未发现 verified backend miscompile**；但找到约 40 个前端 bug、约 10 个 FFI bug、12+ 种契约误导；「Every search has found something, so expect more」 | 「AI 写 + AI 红队攻击 + 机器检查」三件套是现实可行的质量流程——但每次搜索都能找到东西 |
| 第三方独立找 bug | Modestas Valauskas 在「验证过的 parser」找到 3 个 bug（2026-12-19，HN 458 分） | 「证明通过」不等于「没有 bug」——要看证明的规格是不是你想要的 |

### 6.4 不能证明什么（必须一起说的清单）

1. **契约 ≠ 意图**：THREAT_MODEL：「You still need to review the contracts and specifications」；「misleading contracts」列了多个例子。3 个 parser bug 是最生动的注脚：parser 被证明与文法规格一致，但文法规格把「`#[allow]` 后跟 char 字面量」「名为 `spec` 的 supertrait」「`for "x86-64-v3"` 子句」写错了——合法程序被拒。【官方事实 + 第三方】
2. **源码 ≠ MIR**：前端不在证明内且已知会静默 miscompile；契约从源码读出来时也可能被误解。
3. **内核/elaborator/缓存 ≠ 经形式化验证的**：尽管「慢内核」有 Lean 证明，它不覆盖公理与周边代码，且证明未发表；快内核与 elaborator 是新的、AI 写的、没人逐行读过；缓存历史上有 21 次接受假命题。
4. **模型 ≠ 真机**：假设「CPU/内核无 bug、无 debugger、`/proc` 不被改、只收到特定信号、无 seccomp 拦截」等；模型漏掉一些罕见执行；真机一致性靠测试。
5. **FFI ≠ 已验证**：外来函数契约是公理；一条假公理作废全部保证；链接器/libc 等也信任。
6. **无 UB + 满足契约 ≠ 会完成**：资源耗尽（栈/堆/线程）可中止；栈溢出立即满足任何契约；终止只在 `main total` + 无饥饿 + Linux 响应调用时保证。
7. **正确性 ≠ 性能/资源/安全**：时间、内存、侧信道不保证；没有证明的构建零保证（安全代码都可内存损坏）。
8. **不能替代验收测试的两件事**：你仍需**运行**它（看是否推进、资源是否够用），仍需**审契约**（看是不是你想要的）。

### 6.5 那「AI 代码能数学证明吗」到底怎么答

- **对「AI 写的一段代码」**：如果它用 Rattle 写、带形式化契约、证明了、且你**审过契约与信任基座**——那么「在基座成立的条件下，这段代码对任意输入/线程调度无 UB 且满足契约」是一条数学定理。**证明是对「代码+契约」的，不是对「AI」的**。
- **对「普通 AI 生成的代码（Python/TS/GDScript/…）」**：Rattle 今天帮不上忙——它只支持 Rattle 语言与 x86-64 Linux 用户态；对已有语言/系统，能做的是**契约化的验收测试 + 独立 oracle + 明确不变量 + 红队**（见 §7）。
- **对「AI 能不能自己写证明」**：能，且这是 Rattle 的设计前提之一（两个 Skill、AnTT 的 agent-first 设计、GRH 的 Claude 文本、AI 写的 AnTT 内核）；但**证明是否可信**取决于内核/TCB，**证明是否可用**取决于规格是否被审——这两处目前都不是全自动的。

---

## 7. 对我们（AI 生成代码的验收 / 测试 / 形式化）的意义

### 7.1 可直接借鉴的做法（L1–L8）

| 编号 | 做法 | Rattle 里的出处 | 映射到我们的仓库 / 工作流（可落地） |
| --- | --- | --- | --- |
| **L1** | **契约先行**：每个函数写 `requires`/`ensures`，验收标准用「输入 → 可判定断言」表达，而非写死步骤 | README `Vec::at` 示例；zlib `compress`/`decompress` 的 `ensures` | task JSON `acceptance` 改成 3–5 条可判定断言 + `verify_cmd`（与 T-20261219-001 的 L1 一致）；README 结果段写「前置条件 / 后置条件 / 不变量」 |
| **L2** | **独立 oracle 差分测试**：规格用另一个可执行参考实现（interpreter / 500 行参考解码器）定义；再与真实实现（真实 zlib）对拍 | exprc 用解释器定义编译器正确性；zlib 用 500 行参考解码器；`tests/against_zlib.js` 对拍真实 zlib | QA 的 golden/参考实现对照；复刻项目的「参考帧 vs 实现」逐帧对照；Godot headless 同种子双跑 |
| **L3** | **把假设/公理逐条打印出来**（`NAME.verdict.axioms`）+ 「没有证明的构建零保证」二分 | THREAT_MODEL「With foreign code」「With axioms in proofs」；README「no guarantees for a program built without proofs」 | 每份 result 固定一栏「已验证 / 未验证 / 依赖假设」；已有三档证据标注可固化为交付模板；`verify.json` 记录「跑了什么、没跑什么」 |
| **L4** | **AI 红队审计制度化 + 错题回归**：AI agents 用 26,000 个生成程序对拍独立编译器、backend 对拍 MIR 解释器、190 个契约反例、230+ 和 1000+ 的 prover 攻击；「Every search has found something, so expect more」 | THREAT_MODEL_DETAILS「How it has been tested」 | 继续用 `game-qa-lead` / `game-red-team` 独立验收；每次打回 → +1 条回归题（T-20261219-001 的 L2「错题即考题」）；在 result 里如实写「还剩什么没测」 |
| **L5** | **每个交付写 THREAT_MODEL 式小节**：保证什么 / 不保证什么 / 信任基座 / 已知漏洞 / 已测试与未测试 | `rattle/docs/THREAT_MODEL.md`（第三方 temperature2 也认为这是整份仓库最该读的一页） | `docs/复刻来源与效果对照.md` + TECH 增加「保证/不保证/依赖」段；任务验收模板加「已知限制」必填 |
| **L6** | **口径分离**：目标（aims for）/ 初步测量（preliminary）/ 已验证（verified）三档分明，绝不把目标写成结果 | README 用 aims for；zlib 标 preliminary；THREAT_MODEL 单列「What isn't claimed」 | 本文的「官方事实 / 官方目标·未验证 / 官方初步 benchmark / 视频说法 / 第三方 / 推断」六标签即此原则；所有对外摘要沿用 |
| **L7** | **给 AI 的 skill / prompt 写死反作弊条款**：「Never get a pass by weakening a contract, strengthening a `requires`, or adding `proved = False`, `unproved` or `axioms`, unless you were asked to. If a claim can't be proved, say which goal is open and why.」 | `skills/rattle/SKILL.md`「The loop」第 6 条后的段落 | 写进 worker prompt 与 QA 门禁：**不许靠改验收标准 / 删测试 / 降低断言来「通过」；做不到就列出 open 项与原因**；检查 `commit_paths` 是否动了验收口径 |
| **L8** | **形式化的适用边界**：只给「窄、关键、规格稳定、输入输出可形式化」的内核做形式化（parser、codec、算法、内存安全边界）；其余用轻量替代（类型标注 + property-based test + differential test + invariant assert） | 仓库自己把示例限定在 exprc / zlib / ray_tracer + Mathlib/GRH 翻译 | 我们的 Godot/GDScript/HTML Demo **不适合**上 Rattle（平台/语言/成本都不匹配）；高价值候选是工具链小模块（如 dispatcher 的解析/校验、manifest 校验器）的纯函数，可先上 property-based test |

### 7.2 局限与不现实之处（别误用）

- **上手成本**：自举 4–6 小时 / 12 核 / 32 GiB；首次 logic+stdlib 检查约 5 分钟；完整测试 90 + 45 分钟 / 100 GB 磁盘；AnTT 构建约 15 分钟 / 9 GiB；GRH 检查另需 26 GiB 内存 + 约 1 小时 Lean 构建。**不是「pip install 就能用」**。【官方事实】
- **平台/生态**：仅 x86-64 Linux、无 glibc、单用户态进程；无包管理/registry；Bazel monorepo；标准库缺 `mmap`/`io_uring`/起进程；缺 `asm!`/proc macro/`static mut` 等；多数 std 无功能契约。【官方事实】
- **不是产品**：0 release / 0 tag、单 commit、不维护、不收 PR、未安全审计；118 个 open issue；第三方已在 parser 找到 3 个 bug。【官方事实 + 第三方】
- **证明 ≠ 省事**：契约要人审；FFI 无定理；并发/时间/内存/侧信道不保；资源耗尽仍可能崩；前端仍可信；AI 写的证明/内核仍需被审。【官方事实】
- **「10× / <100ms / O3 对标 LLVM」尚无公开数据支撑**；zlib 的 1.5× 只在特定机器、暖进程、两个优化版、解压路径成立（lean-zip 移植版 0.85× libdeflate）。【官方初步 benchmark】
- **总结一句**：Rattle 现在是「**研究预览 + 方法论样板**」，不是「工具选型」。值得花 1 小时读 THREAT_MODEL 与两个 SKILL.md 学它的工程习惯；不值得把它接进任何生产或交付链路。

---

## 8. 术语速读卡

| 术语 | 一句话解释 | 在 Rattle 里的位置 |
| --- | --- | --- |
| **依赖类型**（dependent type） | 类型可以依赖值（如「长度为 n 的数组」「索引 < 长度的下标」），让规格写得下 | Rattle 契约的底层类型论；AnTT |
| **契约** `requires` / `ensures` | 函数的前置/后置条件；`#[total]` = 已证终止且不 panic | Rattle 每函数可带，用 AnTT 写 |
| **证明义务**（proof obligation） | 编译器把契约提升成关于 MIR 的待证目标 | 由 AnTT + tactic / 手写证明消解 |
| **MIR** | 编译器中间表示；Rattle 的形式语义定义在 MIR 上——**证明是关于 MIR 的** | 前端（源码→MIR）因此必须被信任 |
| **AnTT** | Anthropic 的依赖类型论 + 证明助手（predicative Cartesian cubical type theory，Agda 风格语法，Rust 实现，读音 "ant"）；也是 Rattle 的自举工具 | `antt/`；契约与证明层 |
| **内核 / elaborator** | kernel 重检每个证明项（小、可信）；elaborator 把源文本变成项（复杂，也在 TCB） | AnTT 两套内核；elaborator 新写、AI 参与 |
| **证明项**（proof term） | 证明就是项，由内核检查；Rattle 程序证明不能有洞、不能自加公理 | THREAT_MODEL 首段 |
| **公理**（axiom） | 未经证明的假设（FFI 契约、LEM/choice 等）；`NAME.verdict.axioms` 会列出 | 一条假公理让全部保证失效 |
| **TCB / 信任基座** | 为保证成立而必须信任的全部东西（内核、前端、定义、模型、driver、工具链、构建） | THREAT_MODEL「What is trusted」 |
| **refinement（语义保持）** | 证明低层（后端/字节）与高层（MIR）语义一致 | 后端定理；`compiler/backend/refinement/README.md` |
| **自举**（bootstrap） | 用 AnTT 跑小编译器 → 编出真编译器 → 多次自举；最后两个 O3 构建逐字节一致 | `bootstrap/`；最终 `rattle` 可执行文件未被验证 |
| **x86-TSO / 机器模型** | x86 内存模型 + x86/Linux 的形式化语义模型（Lean 与 AnTT 双版）；「Linux 7.0 能在模型上启动」 | `x86-model/`；与真机一致是**测试**不是证明 |
| **Lean / Mathlib** | Lean 4 是证明助手；Mathlib 是其大型数学库；本仓库把 230,940 个定理中除 88 个外的全部翻译到 AnTT，并翻译了 GRH 的 Lean 证明（1.4 GB 项） | `antt/mathlib/` |
| **SMT** | Satisfiability Modulo Theories——用 SMT 求解器（如 Z3）自动找反例/证明的路线；**Rattle/AnTT 不是 SMT 路线**，走「证明项 + 小内核 + 内建 tactic（`rw`/`simp`/`omega`/`grind`）」 | 放在这里帮助区分常见验证路线 |
| **UB**（未定义行为） | 内存错误、数据竞争等「程序语义未定义」的行为；Rattle 已验证程序在任何输入/线程调度下无 UB | THREAT_MODEL「What a verified build guarantees」 |
| **CompCert / Iris / RustBelt** | 相关先验工作：后端证明效仿 CompCert；程序逻辑基于 Iris、RustBelt、RefinedRust 等 | README「Acknowledgments」 |

---

## 9. 来源清单、访问日期与证据分级

**访问/抓取时间：2026-12-19（CST）**。仓库 commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`。

### 9.1 官方（GitHub，Apache-2.0）

| 来源 | 用途 | 证据级别 |
| --- | --- | --- |
| <https://github.com/anthropics/rattle> · `README.md` | 定位、目标（10×/<100ms/O3）、Demo、红线、安全注意、开放问题、致谢 | 【官方事实】/【官方目标】 |
| `rattle/docs/THREAT_MODEL.md` | 保证/不保证、信任基座、机器假设、FFI 公理、已知坑、前端 bug、测试综述 | 【官方事实】 |
| `rattle/docs/THREAT_MODEL_DETAILS.md` | 测试细节（26,000 程序、fuzz、AI 红队、AnTT 内核攻击）；契约误导例子；已知漏洞全集 | 【官方事实】 |
| `rattle/README.md`、`rattle/docs/GUIDE.md` | 语言特性、自举 4–6h、构建要求、缺失功能清单 | 【官方事实】 |
| `antt/README.md`、`antt/docs/soundness-record.md`、`antt/docs/soundness-ledger.md` | AnTT 设计（agent-authored code）、受信基座、内核/elaborator 攻击与 wrong yes 记录、AI 写内核自述 | 【官方事实】 |
| `antt/mathlib/README.md`、`antt/mathlib/NOTICE.md`、`antt/mathlib/TRUST.md` | Mathlib 230,940（除 88）、GRH 1.4 GB 项、未同行评审、credit（Levent Alpöge + Claude） | 【官方事实】 |
| `rattle/examples/{exprc,zlib,ray_tracer}/README.md`、`rattle/examples/zlib/benchmark/README.md` | Demo 细节与 benchmark 表（held-out 42 文件、AMD EPYC 9R45 / Intel Xeon 6975P-C、0.85/1.51/1.56 等） | 【官方事实】/【官方初步 benchmark】 |
| `x86-model/README.md`、`x86-model/x86-examples/README.md` | 机器模型、能跑的软件与步数/耗时、运行限制 | 【官方事实】 |
| `skills/rattle/SKILL.md`、`skills/antt/SKILL.md` | 给 AI 的 Agent Skill、反作弊条款、工作循环 | 【官方事实】 |
| `LICENSE`、`NOTICE`、`antt/LICENSE`、`antt/mathlib/LICENSE` | Apache-2.0；Copyright 2026 Anthropic PBC；第三方 notice | 【官方事实】 |
| GitHub API `/repos/anthropics/rattle`（16:52→16:59 CST）、`/releases`、`/tags`、`/languages`、`/issues` | 元数据、星数快照、0 release/0 tag、语言构成、open issues 列表 | 【官方事实】 |

### 9.2 视频（B 站）

| 来源 | 用途 | 证据级别 |
| --- | --- | --- |
| <https://www.bilibili.com/video/BV18yUVz8E1z>（UP `_旅程_`，70.8 s，2026-12-19 13:05:37 CST；简介自述「含 AI 生成内容」） | 视频拆解（§2）、视频数字/说法（§4） | 【视频说法】 |
| yt-dlp 元数据 + 2 fps 抽帧 142 帧 + macOS Vision OCR（`/tmp/rattle_ref/`，未入库） | 字幕重建、关键帧核对（帧 004/013/052/086/108/122 目视复核） | 取证过程 |

### 9.3 第三方（非官方，用于旁证/交叉核对，不作为事实依据）

| 来源 | 日期 | 要点 | 证据级别 |
| --- | --- | --- | --- |
| HN「Anthropic's Rattle Language」<https://news.ycombinator.com/item?id=50953345> | 2026-12-18 | 647 分 / 381 评论（Algolia 快照）；评论两极：语言设计/编译速度/Uber TCB/「not maintained」等 | 【第三方】 |
| HN「Three bugs in Anthropic's verified Rattle parser」<https://news.ycombinator.com/item?id=50958822> | 2026-12-18 | 458 分 / 107 评论 | 【第三方】 |
| Modestas Valauskas, *Three bugs in Anthropic's verified Rattle parser* <https://modulovalue.com/blog/bugs-in-a-verified-parser/> | 2026-12-19 | 3 个「parser 符合规格但规格不合意图」的反例 + 核心论点 | 【第三方】 |
| gihyo.jp（日本語）<https://gihyo.jp/article/2026/12/rattle-research-preview> | 2026-12-19 | 作者团队 3 人（Sujay Jayakar / Rohan Yadav / Benjamin Driscoll·斯坦福博士生）；Sujay Jayakar 12-18 X 帖；zlib 1,880 vs 1,179 MiB/s | 【第三方】 |
| temperature2.com *Anthropic's Rattle proves programs down to x86 bytes* <https://temperature2.com/p/2026-12-18-anthropic-rattle-proves-down-to-x86/> | 2026-12-18 | 12-18 快照 3,379★/123 forks；威胁模型「栈溢出满足任何契约」、无人类逐行读内核；引用 Jayakar 在 HN 称其为「academic exercise and practice for a later language」 | 【第三方】 |

### 9.4 证据分级速查

- **【官方事实】**：可在仓库文本/数据/GitHub API 直接复核（含仓库内 benchmark 表格）。
- **【官方目标·未验证】 / 【官方初步 benchmark】**：官方自述但无独立复现（10×、<100ms、O3 对标 LLVM；zlib 1.5×、光追 0.9×–1.0× Embree、Mathlib 6 分钟冷检查等 preliminary 数字）。
- **【视频说法】**：UP 主张，本文已逐项对回官方文本（§4 显示基本一致）。
- **【第三方】**：博客/媒体/HN，仅作旁证，未独立复现。
- **【推断】**：本文分析（§6.5、§7 的 L1–L8 映射与「值不值得」判断）。
- **【未确认】**：无（视频里的每个数字都能在官方材料里找到出处；唯一无法回放的是 12:38 CST 的历史星数快照，但用 created_at + 当前 API 趋势可交叉验证）。

---

## 10. 取证方法（可复现）

```bash
# 1) 视频元数据 + 下载（只存 /tmp/rattle_ref/，不入库）
yt-dlp --skip-download --dump-json "https://www.bilibili.com/video/BV18yUVz8E1z" > /tmp/rattle_ref/meta.json
yt-dlp -f "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b" --merge-output-format mp4 \
       -o "video.%(ext)s" "https://www.bilibili.com/video/BV18yUVz8E1z"

# 2) 2 fps 抽帧（70.8 s → 142 帧）+ macOS Vision OCR（zh-Hans + en-US, accurate）
ffmpeg -i video.mp4 -vf "fps=2" -q:v 2 frames2/%03d.jpg
ls frames2/*.jpg | xargs -P 4 -n 1 ./visionocr > ocr_raw.tsv

# 3) 官方仓库浅克隆（只读；不复制进本项目）
git clone --depth 1 https://github.com/anthropics/rattle.git /tmp/rattle_repo
git -C /tmp/rattle_repo log -1 --format='%H %ci %s'    # 3237c14… Initial release

# 4) GitHub API 元数据
curl -s -H "Accept: application/vnd.github+json" https://api.github.com/repos/anthropics/rattle
curl -s https://api.github.com/repos/anthropics/rattle/releases   # []
curl -s https://api.github.com/repos/anthropics/rattle/tags      # []
```

- 字幕：B 站 `x/player/v2?bvid=BV18yUVz8E1z&cid=44577391204` → `subtitle.subtitles: []`；本文引用的「字幕」均为**画面烧录字幕 OCR**（时间码 ±0.5 s），核对原帧为准。
- 星数历史：GitHub 的 stargazers 列表接口需鉴权（匿名 401、gh token 404），**未能**拉全量 star 时间戳；因此「37 小时破 1.1 万」用「`created_at` 精确算 37h27m + 视频画面 11,119★ + 当前 API 13.6–13.7k + 第三方 12-18 的 3,379★」交叉印证，判「一致」而非「精确复现历史时点」。
- 参考帧 / OCR / 视频 / 浅克隆仓库**全部只在本机 `/tmp/`**，未入库；本文对官方的引用均为短引用并注明 Apache-2.0 来源。

---

## 附：一句话带走

**Rattle 证明了「代码对契约」可以做到 x86 字节；它没有、也不能证明「契约对意图」。AI 代码的验收，短期学它的习惯（契约、oracle、公理清单、红队、口径分离、反作弊 skill），长期再谈形式化。**
