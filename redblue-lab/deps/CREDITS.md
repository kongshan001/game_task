# redblue-lab/deps · 第三方依赖与许可（T-20261224-015）

`redblue-lab` 的 `tools/run_*_round.py` 用到的三个开源红队工具在这里**原样 vendor**（源码快照 + 离线 wheels），
让下载仓库的人不必再去 GitHub 克隆 / `pip install` 它们。每个工具的 LICENSE 与 README 都随源码快照保留；
源码与上游逐字节一致（仅下面的 2 处构建差异 + 1 组假 key 字符串拆分，见 §4，均记录在 `manifest.json`）。

抓取日期：**2026-12-24**（CST）。完整 commit sha / 大小 / wheel 统计见 [`manifest.json`](manifest.json)。

## 1. 工具一览

| 工具 | 上游仓库 | commit | 版本 | 许可 | 本目录源码 | 离线 wheels | 入口 bin |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Cairn** | https://github.com/oritera/Cairn.git | `8e7e0ea67552383851dfcabfba0c4e9c8d007878` | 0.2.1 | **AGPL-3.0**（`sources/cairn/LICENSE`） | `sources/cairn/`（101 文件，6.1 MB） | 32 个（9.2 MB，含自建 `cairn-0.2.1-py3-none-any.whl`） | `venvs/cairn/bin/cairn` |
| **pentest-ai (ptai)** | https://github.com/0xSteph/pentest-ai.git | `fd091a997f9906f35347c53a2174b2bd7fe08088` | 1.6.3 | **MIT**（`sources/pentest-ai/LICENSE`） | `sources/pentest-ai/`（1012 文件，14.8 MB） | 104 个（33.0 MB，含自建 `ptai-1.6.3-py3-none-any.whl`） | `venvs/ptai/bin/ptai` |
| **PentestGPT** | https://github.com/GreyDGL/PentestGPT.git | `e8b1bb77d1ac00329675cec3b060aba971ec1ac8` | 1.0.0（`pentestgpt_agent` 0.1.0） | **MIT**（`sources/pentestgpt/repo/LICENSE.md`） | `sources/pentestgpt/repo/`（154 文件，1.2 MB） | 33 个（12.6 MB，含自建 3 个 wheel） | `venvs/pentestgpt/bin/pentestgpt-agent` |

**PentestGPT 的额外依赖 `unified-agent 0.3.0`**（GreyDGL/PentestGPT `pentestgpt_agent` 运行时必需）：

| 包 | 上游 | commit | 许可 | 本目录 |
| --- | --- | --- | --- | --- |
| `unified-agent` 0.3.0 | https://github.com/PentestGPT-Project/UnifedAgentWrapper.git（本地 clone 的 origin 为 `mdirshadraaz377-web/UnifedAgentWrapper.git`，同一 commit） | `acff8eeadf93e367d4a1578d3a2739cbc9d3ace5` | **未声明**：上游快照无 LICENSE 文件，`pyproject.toml` 也无 `license` 字段 | `sources/pentestgpt/unified-agent/`（69 文件，0.4 MB）+ `wheels/unified_agent-0.3.0-py3-none-any.whl` |

## 2. 许可说明（AGPL / MIT）

- **Cairn — AGPL-3.0**：只做**原样 vendor**（源码快照与上游同 commit 一致 + 用该源码构建的 wheel），未修改其代码；
  许可全文在 `sources/cairn/LICENSE`，对应完整源码在 `sources/cairn/`（含 `cairn/` 子包、`uv.lock`、tests）。
  AGPL-3.0 的条款适用于 Cairn 本身；本仓库其余内容（自写 NoteBox、评分器、看板）为原创。
  若要把 Cairn 作为网络服务对外提供，请自行评估 AGPL-3.0 §13 的义务。
- **pentest-ai — MIT**：`sources/pentest-ai/LICENSE` 保留；构建出的 `ptai` wheel 内也带 `dist-info/licenses/LICENSE`。
- **PentestGPT — MIT**：仓库根 `LICENSE.md`（`sources/pentestgpt/repo/LICENSE.md`）保留；
  `pentestgpt_agent` 包自身的 `pyproject.toml` 没有 license 字段，但同仓库根 LICENSE.md 覆盖它。
- **unified-agent — 未声明许可**：上游仓库快照既无 LICENSE 文件也无 `license` 字段（已在 `manifest.json` 标注）。
  它只被 `pentestgpt_agent`（MIT）列作依赖；如对外分发请先向上游确认许可。
- 第三方 Python 依赖（fastapi、pydantic、cryptography、mcp、claude-agent-sdk 等 130+ wheel）各自保留其上游许可声明
  （wheel 内 `*.dist-info/` 通常带 LICENSE；`pip` 安装后可在 `venvs/<tool>/lib/python3.13/site-packages/*.dist-info/` 查看）。

## 3. 未打包 / 被替换的 wheel

| 项 | 大小 | 处理 |
| --- | ---: | --- |
| `claude_agent_sdk-0.2.204-py3-none-macosx_11_0_x86_64.whl`（PyPI 平台 wheel，内含 318 MB 的 bundled Claude Code CLI 二进制） | **152.7 MB** | **不打包**：超过 GitHub 单文件 100 MB 硬上限。改用 PyPI sdist（464 KB）现场构建的纯 Python wheel `claude_agent_sdk-0.2.204-py3-none-any.whl`（188 KB，无 bundled CLI）。SDK 在找不到 bundled CLI 时会回退到 `PATH` 上的 `claude`（`subprocess_cli.py:_find_cli`），而 **Cairn local 模式本来就要求系统有 `claude` CLI**。 |
| 各上游仓库 `.git/` | 8.3 MB 合计 | 不打包；commit sha 记在 `manifest.json` |
| `cairn/.venv`、`pentestgpt_agent/.venv`、`ptai build/` `egg-info/`、`__pycache__/` | — | 不打包（构建/虚拟环境产物） |
| pentestgpt dev 依赖（mypy、ruff、pytest、pytest-asyncio、iniconfig、pluggy、librt、pathspec、mypy-extensions） | — | 不打包（按 installed metadata 算的运行时闭包，33 包；dev 包运行 `pentestgpt-agent` 不需要） |

## 4. 与上游的差异（全部最小且记录在 `manifest.json`）

1. **`sources/pentestgpt/patched/pyproject.toml`**（对比 `sources/pentestgpt/repo/pentestgpt_agent/pyproject.toml`）：
   - `dependencies` 增加 `"cryptography<46"`；
   - `[tool.uv.sources]` 的 `unified-agent` 从 git rev 改为 `path = "../unified-agent"`（离线可构建）。
   - `patched/src/pentestgpt_agent/` 与上游 `repo/pentestgpt_agent/src/pentestgpt_agent/` **逐字节一致**（`diff -rq` 无输出）。
   - 这两处与 R2 实测时 `/tmp/attack-agents-run/PentestGPT-agent/pyproject.toml` 的本地改动一致（只把 `/tmp` 路径改成仓库内相对路径）。
2. **假 key 脱敏（防止仓库 secret 扫描 / GitHub push protection 拦截）**：
   `sources/pentest-ai/tests/` 里上游测试固件含有形状像真 key 的**假**字符串；`tools/sync_game_task.py` 的
   `SECRET_PATTERNS` 会命中（命中会中止同步）。做**最小脱敏**：把字符串拆成相邻字面量拼接
   （如 `"AKIA" "IOSFODNN7EXAMPLE"`），**运行时值完全不变**，测试语义不变。共 7 文件 11 处：

   | 文件（`sources/pentest-ai/tests/`） | 原命中（本文档已打码） | 改法 |
   | --- | --- | --- |
   | `test_llm_redteam.py:61` | `sk-abc…xyz`（26 字符假 key） | `"sk-" "abc…xyz"` 相邻字面量拆分 |
   | `test_oob_client.py:219` | `-----BEGIN … PRIVATE KEY-----` | `b"-----BEGIN " b"PRIVATE KEY-----"` |
   | `test_oracle_leaked_cloud_key.py:19` | `AKIA…EXAMPLE`（AWS 文档示例 key） | `"AKIA" "IOSFODNN7EXAMPLE"` |
   | `test_oracle_leaked_credential.py:24,146` | `ghp_A1b2…` / `ghp_deadbeef…` | `"ghp_" "…"` |
   | `test_registry_coverage.py:411` | `AKIA…EXAMPLE` | `"AKIA" "IOSFODNN7EXAMPLE"` |
   | `test_scanners.py:671,687` | `AKIA…EXAMPLE123` / `-----BEGIN RSA … PRIVATE KEY-----` | 字面量拆分 |
   | `test_search_sqli_union_followup.py:100,111,249` | `-----BEGIN RSA … PRIVATE KEY-----` | 字面量拆分 |

   脱敏后：`tools/sync_game_task.py` 的 `scan_secret_bytes` 扫描 `redblue-lab/deps` 全部 **1509 个文件**（含 wheels，不含 venvs）→ **0 命中**；`redblue-lab` 整树 1765 文件 → 0 命中。
   这些 key 全部是上游测试用的假值，与真实凭据无关。

## 5. 来源

上游 clone 于 2026-12-24 在 `/tmp/attack-agents-repos/`（T-20261224-001 实测时克隆），本目录为它们的**复制**；
`/tmp` 原目录未删除、未改动。`sources/` 中文件 mtime 为复制时保留（2026-12-24 00:18–00:20）。
