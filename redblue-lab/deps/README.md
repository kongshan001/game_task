# redblue-lab/deps — 打包好的红队依赖（T-20261224-015）

`redblue-lab/tools/run_*_round.py` 用到的三个开源工具在这里**原样 vendor**：
源码快照 + 离线 wheels + 一条命令建 venv。**不需要再克隆 GitHub / 连 PyPI。**

```
deps/
  sources/           上游源码快照（保留各自 LICENSE + README，无 .git）
    cairn/             oritera/Cairn @ 8e7e0ea  (0.2.1, AGPL-3.0)     包在 cairn/ 子目录
    pentest-ai/        0xSteph/pentest-ai @ fd091a9 (1.6.3, MIT)
    pentestgpt/
      repo/            GreyDGL/PentestGPT @ e8b1bb7 (1.0.0, MIT)
      patched/         pentestgpt_agent 构建用 pyproject（+ cryptography<46; unified-agent 指向 ../unified-agent）+ src/
      unified-agent/   UnifedAgentWrapper @ acff8ee (unified-agent 0.3.0，上游未声明 license)
  wheels/            138 个离线 wheel（40 MB）：第三方依赖 + 从 sources 现场构建的 cairn/ptai/pentestgpt_agent/unified_agent/claude_agent_sdk
  requirements/      cairn.txt (33) · ptai.txt (105) · pentestgpt.txt (34)  —— 精确 pin 自实测 venv
  setup_deps.py      建 venvs + 离线安装 + --check / --smoke / --force
  manifest.json      provenance：repo URL / commit / version / license / wheel 数 / 大小 / 脱敏
  CREDITS.md         第三方许可 + AGPL 说明 + 未打包项 + 脱敏记录
  venvs/             setup_deps.py 生成（gitignored；不含仓库）
```

## 用法

```bash
# 1) 离线安装三个 venv（幂等；已装则跳过）
python3 redblue-lab/deps/setup_deps.py
# 2) 校验：assets + 三个 bin 各跑一次 --help
python3 redblue-lab/deps/setup_deps.py --check
# 3) 单工具 / 重建
python3 redblue-lab/deps/setup_deps.py --tool ptai
python3 redblue-lab/deps/setup_deps.py --tool cairn --force
```

离线安装的实质（每个工具一步）：

```bash
python3 -m venv redblue-lab/deps/venvs/<tool>
redblue-lab/deps/venvs/<tool>/bin/python -m pip install --no-index --find-links redblue-lab/deps/wheels -r redblue-lab/deps/requirements/<tool>.txt
```

`run_cairn_round.py` / `run_ptai_round.py` / `run_pentestgpt_round.py` 的解析顺序：
`RBL_CAIRN_BIN` / `RBL_PTAI_BIN` / `RBL_PTG_BIN` 环境变量 → `deps/venvs/...` → 旧 `/tmp/attack-agents-*` 路径（向后兼容）。

## 平台与限制

- wheels 面向 **CPython 3.13 / macOS x86_64**（`pydantic-core`、`cryptography`、`uvloop`、`watchfiles`、`websockets`、`cffi` 等编译型 wheel 带平台标签；纯 Python wheel 可移植）。
- **其他平台 / Python 版本**：用 `sources/` + `requirements/` 重建 wheels：
  ```bash
  pip wheel --no-deps redblue-lab/deps/sources/pentest-ai -w /tmp/w
  pip wheel --no-deps redblue-lab/deps/sources/pentestgpt/patched -w /tmp/w
  pip wheel --no-deps redblue-lab/deps/sources/pentestgpt/unified-agent -w /tmp/w
  (cd redblue-lab/deps/sources/cairn/cairn && uv build --wheel --out-dir /tmp/w)
  pip download -r redblue-lab/deps/requirements/ptai.txt -d /tmp/w   # 去掉本地包那几行
  ```
- **`claude-agent-sdk`**：PyPI 平台 wheel 152.7 MB（内嵌 Claude Code CLI，超 GitHub 100 MB 单文件上限）**没打包**；用 sdist 构建的纯 Python wheel（188 KB）代替，运行时回退到 `PATH` 上的 `claude`（Cairn local 模式本来就要它）。
- **体积**：不含 venv 65 MB（sources 25 MB + wheels 40 MB）；装完 venv 约 +218 MB。
- 来源 / 许可 / 脱敏：见 [`CREDITS.md`](CREDITS.md) 与 [`manifest.json`](manifest.json)。抓取日期 2026-12-24。
