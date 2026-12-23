# 2026-12-22 · Python 把实验性 JIT 移出主分支：先核实「决定」与「删到哪了」（T-20261222-001）

> 拆解对象：B 站 `BV15vUVzqE6x`（UP 码农高天，8:34，2026-12-19 18:00 CST 发布；无 CC 字幕）。
> 产出：`docs/pyjit-removal/README.md`、`index.html`、`shots/`；参考帧/OCR/视频只在 `/tmp/py_jit_ref/`，未入库。

## 7 条可复用结论

1. **事实链**：SC 2026-06-05 要求 6 个月内交 Standards Track PEP，否则从 `main` 移除 JIT → PEP 836（7/2 创建、7/3 发帖，Savannah Ostrowski / Ken Jin / Brandt Bucher）提出 2.5 年路线与 3.17b1 前 20% 目标 → SC 9/21 列 10 类关切 → 作者 10/19 撤回（「personal bandwidth」）→ SC 12/15 宣布「begin removing」；issue `python/cpython#163777` 跟进。
2. **「移出」≠「已删完」**：截至 2026-12-22，CI JIT（#163778，−218 行）与 uop 优化器（#163843，+586/−18,308，32 文件）已合并；#163808、#164068（+9,530/−15,781）open；`main` HEAD `f2467428` 上 `Python/jit.c`、`Tools/jit/`、`Python/optimizer.c` 仍在。SC 明确保留服务其他部分的组件（bytecode DSL、Tier 2/`sys._jit` 去留看 Draft PEP 853），未来 JIT 可从独立 fork/分支 + PEP 回来。
3. **不是永久判死刑**：SC 12/15 原文「We remain open to a JIT… separate fork or branch as an independent project」。PEP 836 参考实现在 `openai-oss-forks/cpython` 的 `public/pep-836` 分支（2026-10-19 最后提交）；PEP 853（Arm + Meta 作者）想给外部 JIT 标准 API。
4. **技术方案**：3.13–3.15 是 tracing JIT + Tier 2 优化器 + copy-and-patch 后端；copy-and-patch = 构建期 LLVM 把每个 uop 编成带孔机器码模板，运行时 copy 模板 + patch 常量/地址；不依赖运行时 LLVM，模板由 bytecode DSL 自动生成（PEP 744：初始约 900 行构建期 Python + 500 行运行时 C；内存约 +10–20%）。
5. **性能口径是最大坑**：流传的 3.13「2–9% faster」其实是 **vs Tier 2 解释器**，不是 CPython 解释器；真实 3.13 慢到持平，3.14 官方 −10%~+20%、用现代编译器常慢于解释器；3.15 才首次可复现 **x86-64 Linux +7–8%、AArch64 macOS +11–12%、跨平台 4–12%**（单基准 −15% ~ >+100%）。视频「3.15 不到 10%」需校正。
6. **失败是多因叠加**：收益不够（3.13/3.14 零、3.15 才 4–12%，目标 20%）+ tracing 复杂度/解释器侵入 + 工具链/FT/LLVM 版本/安全债 + 微软 2025-05 裁撤 Faster CPython 团队 + 作者带宽 + 只有 Informational PEP 744 的流程债。
7. **对用户与我们**：JIT 从未默认开启/从未准生产；3.13 自建、3.14/3.15 官方包 `PYTHON_JIT=1`、3.16.0a4 起安装包不再带、3.16.0 final 排期 2027-10-05。本机 Python 3.13.2 无 `sys._jit`，`tools/` 无 `PYTHON_JIT`，**工具链/worker 零影响**。可借鉴：基准带口径、优化打瓶颈、实验带 kill/exit 条件、关键子系统 bus-factor ≥2、保留可复用零件、流程早介入、写复盘。

## 取证经验

- **视频说「决定」时，要去 GitHub 看「删到哪了」**：标题/口播都说「移出主分支」，实际 12-15 只是 SC 宣布开始 + issue 开出；12-18 只合了 uop 优化器，后端仍在。用 `GET /repos/python/cpython/contents/Python/jit.c?ref=main` + `issues/163777/comments` 就能定锚。
- **PEP 本身是最强的一手来源**：`python/peps` raw `pep-0836.rst` 有状态、日期、Learnings、附录 4 机器数字、参考实现分支，比媒体二手准确得多。
- **Discourse JSON 好抓**：`/t/<id>.json` 默认只给前 20 帖；要第 45 帖用 `/t/<id>/45.json`（会返回包含 45 的 20 帖窗口）；`/t/<id>/posts.json` 仍只给 20。别以为帖数只有 20。
- **GitHub PR API 的 merged 字段有坑**：原始 JIT PR #113465 的 `merged: false`（closed 但 `merge_commit_sha` 有值），实际落地看 issue timeline 的 commit（`f6d9e5926b` / `a16a9f978f`）或 commit search。
- **B 站无字幕照旧可用 OCR**：720p H.264，`ffmpeg -filter_complex fps=1 + crop 底部 30%` 抽 514 帧，macOS Vision OCR 4 并发约 1 分钟；OCR 会把幻灯片文字整屏读进来，正好用来发现关键画面（00:25 SC 公告、01:10 邮件、06:18 PEP 836、06:25 SC 反馈），再目视复核。
- **个人在职信息用 GitHub 公开资料**：Brandt `company: @openai`、Savannah bio「Python Steering Council… @fastapilabs」可直接核实；Ken Jin 合同工未找到来源，标【存疑】。不要编造。

## 一句话

**「决定移出」与「已经删完」是两件事；「快了多少」与「和谁比」也是两件事。**

## 关联

- 主文档：`docs/pyjit-removal/README.md` · 交互页：`docs/pyjit-removal/index.html`
- 设计系统：`docs/ai-builders-2027/index.html`、`docs/ai-daily/2026-12-19-ep614.html`
- 视频拆解方法：`docs/experience/2026-12-03-bilibili-caption-ocr.md`、`docs/experience/2026-12-19-ai-builders-2027.md`
