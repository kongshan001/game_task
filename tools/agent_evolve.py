#!/usr/bin/env python3
"""agent_evolve.py — 角色自迭代（Self-Evolving Agents）状态 / lint / 计划 / 入队工具。

T-20261219-007（follow-up of T-20261219-004）。只读本地文件、不调 LLM：
  --status           各角色经验条数 / 最近更新 / 是否到期 / lint 摘要（--json 机读）
  --lint             经验模板 lint + 链接检查 + agent 体积/§11 检查（有错 exit 1）
  --plan <role>      dry-run 生成一份 evolve 任务 JSON：打印 + 写 /tmp（默认不入队）
  --plan due         只给到期的角色生成（--limit 默认 1）
  --enqueue          仅与 --plan 合用：经 task_dispatcher.py 入队（默认不自动）

环境变量（隔离演练用，生产不需要）：
  AE_ROOT                 仓库根（默认脚本上级目录）
  AE_TASKS_DIR            任务队列根（默认 ~/.cc-connect/tasks）
  AE_ENQUEUE=file         --enqueue 时只写 <tasks>/pending/<id>.json，不启动 dispatcher
  AE_TODAY=YYYY-MM-DD     覆盖「今天」（测试到期逻辑）
  AE_DUE_DAYS / AE_DUE_VERSIONS  到期阈值（默认 7 天 / 2 个已发布版本）

设计文档：docs/workflows/agent-self-evolution.md · 知识库：docs/agent-knowledge/
"""

import argparse
import fcntl
import json
import os
import re
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

ROLES = [
    "game-market-researcher",
    "game-designer",
    "game-art-director",
    "game-artist",
    "game-engineer",
    "game-qa-lead",
    "game-red-team",
]

# 工具集含 WebSearch/WebFetch 的角色（其余角色用 Bash 只读 curl 或写「待检索」）
WEB_ROLES = {
    "game-market-researcher",
    "game-designer",
    "game-art-director",
    "game-artist",
}

KNOWLEDGE_FILES = ("README.md", "EXPERIENCE.md", "SOURCES.md", "CHANGELOG.md")
FIELD_KEYS = ("场景/问题", "做法", "效果/证据", "来源", "适用范围/限制", "状态")
ENTRY_RE = re.compile(r"^##\s+(E-(\d{8})-(\d{3}))\s*·\s*(.+?)\s*$")
FIELD_RE = re.compile(r"^\s*[-*]\s*(?:\*\*)?([^：:]+?)(?:\*\*)?\s*[:：]\s*(.*)$")
TASK_ID_RE = re.compile(r"T-\d{8}-\d{3}")
URL_RE = re.compile(r"https?://")
ISO_DATE_RE = re.compile(r"20\d{2}-\d{2}-\d{2}")
CHANGELOG_DATE_RE = re.compile(r"^##\s+(\d{4}-\d{2}-\d{2})\b")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
BACKFLOW_RE = re.compile(r"(?m)^\s*(?:[-*]\s*)?(?:经验回流)[:：]\s*(.+?)\s*$")
REPO_PATH_RE = re.compile(
    r"(docs/|game-tech/|game-assets/|\.claude/|tools/|godot-[a-z0-9-]+/|web-pixel-breath/|game_task/)"
)

AGENT_MAX_BYTES = 12 * 1024
MIN_SEEDS = 2

SEARCH_HINTS = {
    "game-market-researcher": [
        "extraction shooter / 2D 俯视角品类 top 游戏与玩家差评（公开商店页/评测/社区，记 URL+日期）",
        "玩家体验评分 rubric / playtest 访谈问题设计（公开来源）",
        "目标用户画像 / 可用性测试协议（公开来源）",
    ],
    "game-designer": [
        "玩法创新 / 机制拆解方法论（novelty / depth / clarity 评估）",
        "playtest 5 人通过线与 kill criteria 设计",
        "风险-回报 / 经济数值平衡与 [PLACEHOLDER] 管理",
    ],
    "game-art-director": [
        "游戏美术可读性 / 剪影 / 对比度量化标准",
        "2D 游戏 UI 可读性（字号 / 对比度 / 点击区）指南",
        "design finish-gate / art review rubric 样例",
    ],
    "game-artist": [
        "Godot 4.6 GL Compatibility 2D shader / CanvasItem 官方文档要点",
        "2D 像素动画 / 尾巴 / 描边与程序化 chibi 方法",
        "游戏 UI token / WCAG 对比度实践",
    ],
    "game-engineer": [
        "Godot 4.6 官方文档：GL Compatibility 限制、SubViewport HDR、headless 测试",
        "GDScript 4 静态类型 / 信号 / 组合模式与性能",
        "Godot 性能 profiling / 固定步长 / draw call 优化方法",
    ],
    "game-qa-lead": [
        "Godot headless / 真实 GPU 截图 / 性能采样自动化方法",
        "游戏 QA 冒烟 / 回归清单与可复现 bug 报告样例",
        "浏览器 / 桌面截图证据时间戳与后台节流说明",
    ],
    "game-red-team": [
        "对抗审查 / evidence audit checklist（公开来源）",
        "评分卡刷分 / 指标操纵常见模式与检测",
        "发布 / 提交链核对（git 对象 / stat / status 交叉验证）",
    ],
}


# ---------------------------------------------------------------------------
# 路径 / 基础工具
# ---------------------------------------------------------------------------

def repo_root() -> Path:
    env = os.environ.get("AE_ROOT")
    return Path(env).expanduser().resolve() if env else Path(__file__).resolve().parent.parent


def tasks_base() -> Path:
    env = os.environ.get("AE_TASKS_DIR")
    return Path(env).expanduser() if env else Path(os.path.expanduser("~/.cc-connect/tasks"))


def _today() -> date:
    env = os.environ.get("AE_TODAY")
    if env:
        try:
            return date.fromisoformat(env)
        except ValueError:
            pass
    return date.today()


def _read_json(path: Path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return None


def _write_json(path: Path, data) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


# ---------------------------------------------------------------------------
# 解析 / lint
# ---------------------------------------------------------------------------

def parse_experience(path: Path):
    """解析 EXPERIENCE.md 的 `## E-YYYYMMDD-NNN · 标题` 条目与六字段。"""
    entries = []
    if not path.is_file():
        return entries
    cur = None
    last_key = None
    for lineno, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
        m = ENTRY_RE.match(line)
        if m:
            if cur is not None:
                entries.append(cur)
            cur = {
                "id": m.group(1),
                "date": m.group(2),
                "seq": m.group(3),
                "title": m.group(4).strip(),
                "fields": {},
                "line": lineno,
            }
            last_key = None
            continue
        if line.startswith("## "):
            if cur is not None:
                entries.append(cur)
                cur = None
            last_key = None
            continue
        if cur is None:
            continue
        fm = FIELD_RE.match(line)
        if fm:
            key = re.sub(r"\s+", "", fm.group(1))
            cur["fields"][key] = fm.group(2).strip()
            last_key = key
        elif line.strip() and last_key and not line.lstrip().startswith(">"):
            # 续行：并入上一字段
            cur["fields"][last_key] = (cur["fields"].get(last_key, "") + " " + line.strip()).strip()
    if cur is not None:
        entries.append(cur)
    return entries


def entry_status(entry) -> str:
    val = (entry["fields"].get("状态") or "").strip()
    m = re.match(r"(active|superseded)\b", val)
    return m.group(1) if m else ""


def source_traceable(src: str) -> bool:
    src = src or ""
    if TASK_ID_RE.search(src):
        return True
    if URL_RE.search(src) and ISO_DATE_RE.search(src):
        return True
    if REPO_PATH_RE.search(src):
        return True
    return False


def lint_role(root: Path, role: str):
    kdir = root / "docs" / "agent-knowledge" / role
    issues = []
    for fn in KNOWLEDGE_FILES:
        if not (kdir / fn).is_file():
            issues.append(f"missing docs/agent-knowledge/{role}/{fn}")

    entries = []
    exp = kdir / "EXPERIENCE.md"
    if exp.is_file():
        entries = parse_experience(exp)
        if len(entries) < MIN_SEEDS:
            issues.append(f"EXPERIENCE.md 只有 {len(entries)} 条（种子要求 ≥{MIN_SEEDS}）")
        seen = set()
        for e in entries:
            eid = e["id"]
            if eid in seen:
                issues.append(f"{eid}: duplicate id")
            seen.add(eid)
            try:
                datetime.strptime(e["date"], "%Y%m%d")
            except ValueError:
                issues.append(f"{eid}: 日期非法（需 YYYYMMDD）")
            if not e["title"]:
                issues.append(f"{eid}: 标题为空")
            for key in FIELD_KEYS:
                if not (e["fields"].get(key) or "").strip():
                    issues.append(f"{eid}: 缺少字段「{key}」")
            st = entry_status(e)
            if st not in ("active", "superseded"):
                issues.append(f"{eid}: 状态必须是 active|superseded（实际：{e['fields'].get('状态', '')!r}）")
            src = e["fields"].get("来源") or ""
            if src and not source_traceable(src):
                issues.append(f"{eid}: 来源需含 task id（T-YYYYMMDD-NNN）或 URL+日期 或仓库路径")

    agent = root / ".claude" / "agents" / f"{role}.md"
    agent_bytes = None
    if not agent.is_file():
        issues.append(f"missing .claude/agents/{role}.md")
    else:
        agent_bytes = agent.stat().st_size
        if agent_bytes > AGENT_MAX_BYTES:
            issues.append(f"agent 文件 {agent_bytes}B > 上限 {AGENT_MAX_BYTES}B")
        txt = agent.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"^name:\s*(\S+)\s*$", txt, re.M)
        if not m or m.group(1) != role:
            issues.append("agent frontmatter name != 文件名")
        if "## 11." not in txt or "自迭代" not in txt:
            issues.append("agent 缺少 §11 自迭代与经验循环")
    return {"role": role, "issues": issues, "entries": entries, "agent_bytes": agent_bytes}


def check_links(root: Path):
    targets = []
    kdir = root / "docs" / "agent-knowledge"
    if kdir.is_dir():
        targets += sorted(kdir.rglob("*.md"))
    for rel in ("docs/workflows/agent-self-evolution.md",):
        p = root / rel
        if p.is_file():
            targets.append(p)
    agents_dir = root / ".claude" / "agents"
    if agents_dir.is_dir():
        targets += sorted(agents_dir.glob("game-*.md"))
    broken = []
    for f in targets:
        try:
            lines = f.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue
        for lineno, line in enumerate(lines, 1):
            for m in LINK_RE.finditer(line):
                raw = m.group(1).strip()
                raw = raw.split(' "')[0].split(" '")[0].strip()
                if raw.startswith("<") and raw.endswith(">"):
                    raw = raw[1:-1].strip()
                if not raw or raw.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                if raw.startswith(("docs/", "game-tech/", "game-assets/")) and "<" not in raw:
                    target = root / raw
                else:
                    target = f.parent / raw.split("#")[0]
                if "<" in raw or ">" in raw:
                    continue
                if not target.exists():
                    try:
                        relf = str(f.relative_to(root))
                    except ValueError:
                        relf = str(f)
                    broken.append({"file": relf, "line": lineno, "target": raw})
    return broken


def lint_report(root: Path):
    roles = {}
    for role in ROLES:
        r = lint_role(root, role)
        roles[role] = {
            "issues": r["issues"],
            "entries_total": len(r["entries"]),
            "agent_bytes": r["agent_bytes"],
        }
    broken = check_links(root)
    return {"roles": roles, "broken_links": broken}


# ---------------------------------------------------------------------------
# 状态 / 到期
# ---------------------------------------------------------------------------

def load_versions(root: Path):
    p = root / "docs" / "game-team" / "versions.json"
    data = _read_json(p) if p.is_file() else None
    if isinstance(data, dict):
        return data.get("versions") or []
    return []


def role_status(root: Path, role: str, days: int, max_versions: int, today: date):
    kdir = root / "docs" / "agent-knowledge" / role
    entries = parse_experience(kdir / "EXPERIENCE.md") if (kdir / "EXPERIENCE.md").is_file() else []
    clog_dates = []
    changelog = kdir / "CHANGELOG.md"
    if changelog.is_file():
        for line in changelog.read_text(encoding="utf-8", errors="ignore").splitlines():
            m = CHANGELOG_DATE_RE.match(line)
            if m:
                try:
                    clog_dates.append(date.fromisoformat(m.group(1)))
                except ValueError:
                    pass
    entry_dates = []
    for e in entries:
        try:
            entry_dates.append(datetime.strptime(e["date"], "%Y%m%d").date())
        except ValueError:
            pass
    dates = entry_dates + clog_dates
    last = max(dates) if dates else None

    versions = load_versions(root)
    if last is not None:
        since = [
            v for v in versions
            if str(v.get("date") or "") > last.isoformat() and v.get("kind") != "baseline"
        ]
    else:
        since = [v for v in versions if v.get("kind") != "baseline"]

    age_days = (today - last).days if last else None
    due_reasons = []
    if last is None:
        due_reasons.append("no dated knowledge entries")
    elif age_days is not None and age_days >= days:
        due_reasons.append(f"age {age_days}d >= {days}d")
    if len(since) >= max_versions:
        due_reasons.append(f"{len(since)} versions released since last update >= {max_versions}")

    lint = lint_role(root, role)
    active = sum(1 for e in entries if entry_status(e) == "active")
    superseded = sum(1 for e in entries if entry_status(e) == "superseded")
    agent_bytes = lint["agent_bytes"]
    return {
        "role": role,
        "active": active,
        "superseded": superseded,
        "total": len(entries),
        "last_update": last.isoformat() if last else None,
        "age_days": age_days,
        "versions_since": len(since),
        "due": bool(due_reasons),
        "due_reasons": due_reasons,
        "agent_bytes": agent_bytes,
        "agent_kb": round(agent_bytes / 1024, 1) if agent_bytes is not None else None,
        "issues": lint["issues"],
    }


def status_report(root: Path, days: int, max_versions: int, today: date):
    roles = {role: role_status(root, role, days, max_versions, today) for role in ROLES}
    totals = {
        "roles": len(roles),
        "active": sum(r["active"] for r in roles.values()),
        "superseded": sum(r["superseded"] for r in roles.values()),
        "due": sum(1 for r in roles.values() if r["due"]),
        "issues": sum(len(r["issues"]) for r in roles.values()),
    }
    return {
        "today": today.isoformat(),
        "thresholds": {"days": days, "max_versions": max_versions},
        "roles": roles,
        "totals": totals,
    }


def print_status_text(rep):
    t = rep["thresholds"]
    print(f"Agent 知识库状态 · today={rep['today']} · due 阈值: ≥{t['days']} 天 或 ≥{t['max_versions']} 个已发布版本")
    print(f"{'role':<24} {'active':>6} {'sup':>4} {'last':>10} {'due':>5} {'agent':>7}  issues")
    for role in ROLES:
        r = rep["roles"][role]
        last = r["last_update"] or "-"
        due = "YES" if r["due"] else "no"
        agent = f"{r['agent_kb']}KB" if r["agent_kb"] is not None else "-"
        iss = "ok" if not r["issues"] else f"{len(r['issues'])} issue(s): " + "; ".join(r["issues"][:2])
        print(f"{role:<24} {r['active']:>6} {r['superseded']:>4} {last:>10} {due:>5} {agent:>7}  {iss}")
        if r["due_reasons"]:
            print(f"{'':<24} └ due: " + "; ".join(r["due_reasons"]))
    tot = rep["totals"]
    print(f"TOTAL: {tot['roles']} roles / {tot['active']} active / {tot['superseded']} superseded / {tot['due']} due / {tot['issues']} issues")


# ---------------------------------------------------------------------------
# 近期失败 / 反馈摘要
# ---------------------------------------------------------------------------

def _result_text(task_dir: Path) -> str:
    rj = task_dir / "result.json"
    if rj.is_file():
        d = _read_json(rj) or {}
        res = str(d.get("result") or "").strip()
        if res:
            return res
    rm = task_dir / "result.md"
    if rm.is_file():
        txt = rm.read_text(encoding="utf-8", errors="ignore")
        parts = txt.split("## Result", 1)
        return (parts[1] if len(parts) == 2 else txt).strip()
    return ""


def _brief(text: str, limit: int = 240) -> str:
    text = re.sub(r"\s+", " ", (text or "").strip())
    return text[:limit] + ("…" if len(text) > limit else "")


def collect_context(root: Path, role: str, tasks_dir: Path):
    ctx = {
        "role_failures": [],
        "role_done": [],
        "loop": {},
        "recent_versions": [],
        "recent_experience": [],
    }
    for folder, key in (("failed", "role_failures"), ("done", "role_done")):
        d = tasks_dir / folder
        if not d.is_dir():
            continue
        rows = []
        for td in d.iterdir():
            if not td.is_dir():
                continue
            task = _read_json(td / "task.json") if (td / "task.json").is_file() else None
            if not isinstance(task, dict) or task.get("agent") != role:
                continue
            st = _read_json(td / "status.json") if (td / "status.json").is_file() else {}
            finished = (st or {}).get("finished") or task.get("finished") or ""
            result = _result_text(td)
            m = BACKFLOW_RE.search(result)
            rows.append({
                "id": task.get("id") or td.name,
                "title": task.get("title", ""),
                "finished": finished,
                "brief": _brief(result),
                "backflow": _brief(m.group(1), 160) if m else "",
            })
        rows.sort(key=lambda r: r["finished"] or "", reverse=True)
        ctx[key] = rows[:5]

    st = _read_json(root / "docs/game-team/state.json") if (root / "docs/game-team/state.json").is_file() else None
    if isinstance(st, dict):
        ctx["loop"] = {
            "status": st.get("status"),
            "paused": st.get("paused"),
            "current_version": st.get("current_version"),
            "current_stage": st.get("current_stage"),
            "version_state": st.get("version_state"),
            "streak": (st.get("stop_loss") or {}).get("no_improve_streak"),
            "last_error": _brief(st.get("last_error") or "", 160),
            "incidents": (st.get("incidents") or [])[-3:],
        }
    versions = load_versions(root)
    ctx["recent_versions"] = [
        {
            "version": v.get("version"),
            "date": v.get("date"),
            "kind": v.get("kind"),
            "verdict": v.get("effective_verdict") or v.get("verdict"),
            "one_line": v.get("one_line"),
            "next_hypothesis": v.get("next_hypothesis"),
        }
        for v in versions[-3:]
    ]
    exp_dir = root / "docs" / "experience"
    if exp_dir.is_dir():
        files = sorted(exp_dir.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)[:5]
        ctx["recent_experience"] = [p.name for p in files]
    return ctx


# ---------------------------------------------------------------------------
# 生成 evolve 任务
# ---------------------------------------------------------------------------

def next_task_id(root: Path, tasks_dir: Path, today: date, reserved=()):
    day = today.strftime("%Y%m%d")
    pat = re.compile(rf"T-{day}-(\d{{3}})")
    mx = 0
    for folder in ("pending", "running", "done", "failed"):
        d = tasks_dir / folder
        if not d.is_dir():
            continue
        try:
            for p in d.iterdir():
                name = p.stem if p.suffix == ".json" else p.name
                m = pat.match(name)
                if m:
                    mx = max(mx, int(m.group(1)))
        except OSError:
            pass
    pdir = root / "docs" / "task-plans"
    if pdir.is_dir():
        for f in pdir.glob("*.md"):
            try:
                txt = f.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for m in pat.finditer(txt):
                mx = max(mx, int(m.group(1)))
    for rid in reserved:
        m = pat.match(str(rid))
        if m:
            mx = max(mx, int(m.group(1)))
    return f"T-{day}-{mx + 1:03d}"


def build_prompt(role: str, st: dict, ctx: dict, today: date) -> str:
    web_line = (
        "用 `WebSearch`/`WebFetch` 检索 1–3 个针对上述问题的外部资料"
        if role in WEB_ROLES
        else "本角色工具不含 `WebSearch`/`WebFetch`：用 `Bash` 只读 `curl` 公开官方文档（记 URL+访问日期+许可）；"
             "查不到就把问题写进 `SOURCES.md`「待检索」，交下次 evolve 或有 web 工具的角色补查"
    )
    hints = "\n".join(f"  - {h}" for h in SEARCH_HINTS.get(role, []))
    failures = ctx.get("role_failures") or []
    done = ctx.get("role_done") or []
    if failures:
        fail_lines = "\n".join(
            f"- {x['id']} · {x['title']} · finished={x['finished'] or '?'} · {x['brief']}" for x in failures
        )
    else:
        fail_lines = "- （无：任务队列 failed/ 中没有该角色的失败任务）"
    if done:
        done_lines = "\n".join(
            f"- {x['id']} · {x['title']} · {x['finished'] or '?'}"
            + (f" · 经验回流: {x['backflow']}" if x.get("backflow") else "")
            + f" · 摘要: {x['brief'][:120]}"
            for x in done
        )
    else:
        done_lines = "- （无：任务队列 done/ 中没有该角色的近期任务）"
    loop = ctx.get("loop") or {}
    loop_line = (
        f"status={loop.get('status')} paused={loop.get('paused')} current_version={loop.get('current_version')} "
        f"current_stage={loop.get('current_stage')} version_state={loop.get('version_state')} "
        f"streak={loop.get('streak')} last_error={loop.get('last_error') or '-'}"
    )
    versions = ctx.get("recent_versions") or []
    ver_lines = "\n".join(
        f"- {v.get('version')} · {v.get('date')} · {v.get('kind')} · verdict={v.get('verdict')} · "
        f"{v.get('one_line') or ''} · next: {v.get('next_hypothesis') or '-'}"
        for v in versions
    ) or "- （暂无版本记录）"
    exp_files = ", ".join(ctx.get("recent_experience") or []) or "（无）"

    return f"""你是角色自迭代周期复盘（evolve）任务的 worker，角色 = {role}。本任务只服务 `.claude/agents/{role}.md` 与 `docs/agent-knowledge/{role}/`；不改别的角色、不动别的项目，不把本任务当新玩法/新功能实现（本任务不改游戏代码/资产）。

[必读] `docs/agent-knowledge/README.md`、`docs/agent-knowledge/TEMPLATE.md`、`docs/agent-knowledge/{role}/README.md`、`EXPERIENCE.md`、`SOURCES.md`、`CHANGELOG.md`、`docs/workflows/agent-self-evolution.md`。

[最近上下文摘要（agent_evolve.py 生成 · {today.isoformat()}）]
- 知识库：active 条目 {st['active']} / superseded {st['superseded']}；最近更新 {st['last_update'] or '无'}；到期原因：{'; '.join(st['due_reasons']) or '（手动触发）'}
- 本角色近期失败任务（≤5）：
{fail_lines}
- 本角色近期完成任务（≤5，含经验回流行）：
{done_lines}
- GTL 状态：{loop_line}
- 最近版本（≤3）：
{ver_lines}
- 近期 docs/experience 文件：{exp_files}

[外部检索方向（按实际问题挑 1–3 个；不要为了凑条数而查）]
{hints}

[要做的事]
1. 复盘：读上面摘要 + 知识库，找出 1–3 个**具体**可复用问题（失败根因、重复返工、外部新方法可解决的点）。没有就如实写「无可验证新经验」，0 条是合法结果。
2. 外部检索：{web_line}。把来源记到 `docs/agent-knowledge/{role}/SOURCES.md`（URL + 访问日期 + 许可 + 用在哪）；不整段复制受版权保护原文，不编造来源/数字。
3. 验证与沉淀：只把**验证过/有证据**的做法写入 `docs/agent-knowledge/{role}/EXPERIENCE.md`（新增/更新 **≤3 条**；严格按 `docs/agent-knowledge/TEMPLATE.md`：`## E-YYYYMMDD-NNN · 标题` + 场景/问题、做法、效果/证据、来源（task id 或 URL+访问日期）、适用范围/限制、状态 `active`）。冲突/过时旧条目改 `状态：superseded → 见 E-...`（不删除）。
4. 能力升级（可选，有证据才做）：只允许 ≤2–3 条具体、可检验的规则/checklist 改动写入 `.claude/agents/{role}.md`（保持 frontmatter `name/description/tools` 不变、文件名不变、文件 ≤12KB；不要重写整份 agent）；把改动与依据写 `docs/agent-knowledge/{role}/CHANGELOG.md`。
5. 自检：`python3 tools/agent_evolve.py --lint`（0 issue）；确认新增/修改的相对链接存在。
6. 提交路径（任务 JSON 的 commit_paths 已含）：`docs/agent-knowledge/{role}/`、`.claude/agents/{role}.md`、`docs/task-plans/infra.md`。
7. result 格式：结论 → 新增/更新/淘汰条目（E 编号 + 一句依据）→ 外部来源 → agent 规则改动（如有）→ 未做/风险。**末尾必须有两行**：
   - `经验回流：<新增/更新 N 条 E-... + 一句依据；没有则写 无（未发现可验证新经验）>`
   - `关键 skills / 工具：<实际使用的 1–5 条>`"""


def build_evolve_task(root: Path, role: str, st: dict, ctx: dict, today: date, task_id: str, trigger: str) -> dict:
    prompt = build_prompt(role, st, ctx, today)
    context_paths = [
        "docs/agent-knowledge/README.md",
        "docs/agent-knowledge/TEMPLATE.md",
        f"docs/agent-knowledge/{role}/README.md",
        f"docs/agent-knowledge/{role}/EXPERIENCE.md",
        f"docs/agent-knowledge/{role}/SOURCES.md",
        "docs/workflows/agent-self-evolution.md",
    ]
    return {
        "id": task_id,
        "title": f"[角色自迭代 · evolve] {role}：复盘经验/失败 → 外部检索 → 更新知识库",
        "category": "infra",
        "cwd": str(root),
        "plan_file": "docs/task-plans/infra.md",
        "agent": role,
        "model": "deepseek-flash",
        "notify": True,
        "tech_refs": ["GT-T01"],
        "asset_ids": [],
        "context_paths": context_paths,
        "commit_paths": [
            f"docs/agent-knowledge/{role}/",
            f".claude/agents/{role}.md",
            "docs/task-plans/infra.md",
        ],
        "evolve": {
            "role": role,
            "trigger": trigger,
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "due_reasons": st.get("due_reasons") or [],
            "last_update": st.get("last_update"),
            "active_entries": st.get("active"),
            "context_summary": {
                "role_failures": len(ctx.get("role_failures") or []),
                "role_done": len(ctx.get("role_done") or []),
                "recent_versions": len(ctx.get("recent_versions") or []),
            },
        },
        "prompt": prompt,
    }


def append_plan_block(root: Path, task: dict) -> bool:
    """入队后在 docs/task-plans/infra.md 追加任务记录块（dispatcher.update_plan 按 ## id 定位）。"""
    path = root / "docs" / "task-plans" / "infra.md"
    if not path.parent.is_dir():
        return False
    if not path.is_file():
        path.write_text("# 任务规划 · 环境 / 工具链\n\n## 进行中\n\n## 队列\n\n## 已完成\n", encoding="utf-8")
    role = (task.get("evolve") or {}).get("role") or task.get("agent")
    ev = task.get("evolve") or {}
    block = (
        f"## {task['id']} · {task['title']}\n"
        f"- 来源: agent_evolve.py（{role} 角色自迭代 evolve · trigger={ev.get('trigger', 'manual')} · {ev.get('generated_at', '')}）\n"
        f"- 类型: infra（角色自迭代 / 经验知识库 / 外部检索）\n"
        f"- 目标: 复盘 {role} 知识库 + 近期失败/反馈 → 外部检索 → 更新知识库与（有证据的）agent 规则\n"
        f"- 交付: `docs/agent-knowledge/{role}/`（EXPERIENCE/SOURCES/CHANGELOG）+ `.claude/agents/{role}.md`（仅证据支持的 ≤2–3 条规则改动）\n"
        f"- 约束: ≤3 条新经验（无则 0）；来源+日期+证据；不改 frontmatter/name/tools；agent ≤12KB；不改别的角色/项目\n"
        f"- 指派: {role}\n"
        f"- 状态: queued\n"
        f"- 产出: （待填）\n\n"
    )
    lock_path = path.with_suffix(path.suffix + ".lock")
    try:
        with open(lock_path, "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            text = path.read_text(encoding="utf-8")
            if f"## {task['id']} " in text or f"## {task['id']}·" in text:
                return False
            marker = "\n## 队列"
            if marker in text:
                idx = text.index(marker)
                text = text[:idx] + "\n" + block.rstrip("\n") + "\n" + text[idx:]
            else:
                text = text.rstrip("\n") + "\n\n" + block
            tmp = path.with_suffix(path.suffix + ".tmp")
            tmp.write_text(text, encoding="utf-8")
            os.replace(tmp, path)
    except OSError as e:
        print(f"[agent_evolve] append_plan_block failed: {e}", file=sys.stderr)
        return False
    return True


def enqueue_evolve(root: Path, task: dict, out_path: Path) -> str:
    """经 task_dispatcher 入队（AE_ENQUEUE=file 时只写 pending/，用于隔离演练）。"""
    if os.environ.get("AE_ENQUEUE") == "file":
        pending = tasks_base() / "pending"
        pending.mkdir(parents=True, exist_ok=True)
        t = dict(task)
        t.setdefault("cwd", str(root))
        t.setdefault("created", datetime.now().isoformat(timespec="seconds"))
        t.setdefault("model", "deepseek-flash")
        t.setdefault("permission_mode", "bypassPermissions")
        t.setdefault("notify", True)
        p = pending / f"{t['id']}.json"
        _write_json(p, t)
        return f"file:{p}"
    dispatcher = root / "tools" / "task_dispatcher.py"
    proc = subprocess.run(
        [sys.executable, str(dispatcher), "enqueue", "--file", str(out_path)],
        capture_output=True, text=True, timeout=60,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"dispatcher enqueue failed rc={proc.returncode}: {(proc.stderr or proc.stdout)[:300]}"
        )
    return (proc.stdout or "").strip()


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def cmd_status(args, root, today):
    rep = status_report(root, args.days, args.max_versions, today)
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        print_status_text(rep)
    return 0


def cmd_lint(args, root):
    rep = lint_report(root)
    has_err = bool(rep["broken_links"]) or any(r["issues"] for r in rep["roles"].values())
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=2))
    else:
        total_issues = 0
        for role in ROLES:
            r = rep["roles"][role]
            total_issues += len(r["issues"])
            state = "ok" if not r["issues"] else "FAIL"
            extra = f" ({r['entries_total']} entries, agent {r['agent_bytes']}B)" if r["agent_bytes"] else ""
            print(f"[{state}] {role}{extra}")
            for i in r["issues"]:
                print(f"    - {i}")
        if rep["broken_links"]:
            print(f"[FAIL] broken links: {len(rep['broken_links'])}")
            for b in rep["broken_links"]:
                print(f"    - {b['file']}:{b['line']} -> {b['target']}")
        else:
            print("[ok] links: 0 broken")
        print(f"LINT: {len(ROLES)} roles / {total_issues} issues / {len(rep['broken_links'])} broken links")
    return 1 if has_err else 0


def cmd_plan(args, root, today):
    want = args.plan.strip()
    if want == "due":
        rep = status_report(root, args.days, args.max_versions, today)
        due_roles = [r for r in ROLES if rep["roles"][r]["due"]]
        if not due_roles:
            print("没有到期的角色（--plan due）。", file=sys.stderr)
            return 0
        targets = due_roles[: max(1, args.limit)]
        trigger = args.reason or "periodic"
    elif want in ROLES:
        rep = status_report(root, args.days, args.max_versions, today)
        targets = [want]
        trigger = args.reason or "manual"
    else:
        print(f"未知角色：{want}（可选：{', '.join(ROLES)} 或 due）", file=sys.stderr)
        return 2

    tasks = []
    reserved = []
    tasks_dir = tasks_base()
    for role in targets:
        st = rep["roles"][role]
        tid = next_task_id(root, tasks_dir, today, reserved=reserved)
        reserved.append(tid)
        ctx = collect_context(root, role, tasks_dir)
        task = build_evolve_task(root, role, st, ctx, today, tid, trigger)
        out = Path(args.out) if (args.out and len(targets) == 1) else Path(
            f"/tmp/agent_evolve_{role}_{today.strftime('%Y%m%d')}.json"
        )
        _write_json(out, task)
        tasks.append((task, out))

    if args.enqueue:
        results = []
        for task, out in tasks:
            try:
                dest = enqueue_evolve(root, task, out)
            except Exception as e:  # noqa: BLE001
                print(f"入队失败 {task['id']}: {e}", file=sys.stderr)
                return 1
            appended = append_plan_block(root, task)
            results.append({
                "enqueued": True, "id": task["id"], "role": task["evolve"]["role"],
                "out": str(out), "dest": dest, "plan_block_appended": appended,
            })
        print(json.dumps(results if want == "due" else results[0], ensure_ascii=False, indent=2))
        return 0

    if want == "due":
        print(json.dumps([t for t, _ in tasks], ensure_ascii=False, indent=2))
    else:
        print(json.dumps(tasks[0][0], ensure_ascii=False, indent=2))
    print(
        f"dry-run: wrote {', '.join(str(o) for _, o in tasks)}（未入队；加 --enqueue 才入队）",
        file=sys.stderr,
    )
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="角色自迭代（self-evolving agents）状态 / lint / evolve 计划工具",
    )
    parser.add_argument("--status", action="store_true", help="打印各角色经验条数/最近更新/是否到期")
    parser.add_argument("--lint", action="store_true", help="经验模板 lint + 链接 + agent 体积/§11 检查（有错 exit 1）")
    parser.add_argument("--json", action="store_true", help="与 --status/--lint 合用：输出 JSON")
    parser.add_argument("--plan", metavar="ROLE", help="dry-run 生成 evolve 任务 JSON（ROLE 或 due）")
    parser.add_argument("--out", help="--plan 输出文件（默认 /tmp/agent_evolve_<role>_<date>.json）")
    parser.add_argument("--enqueue", action="store_true", help="仅与 --plan 合用：经 task_dispatcher 入队（默认否）")
    parser.add_argument("--limit", type=int, default=1, help="--plan due 时最多生成/入队几个角色（默认 1）")
    parser.add_argument("--reason", default="", help="evolve 触发标签（manual / periodic / version）")
    parser.add_argument("--days", type=int, default=int(os.environ.get("AE_DUE_DAYS", "7")),
                        help="到期天数阈值（默认 7）")
    parser.add_argument("--max-versions", dest="max_versions", type=int,
                        default=int(os.environ.get("AE_DUE_VERSIONS", "2")),
                        help="到期版本数阈值（默认 2）")
    args = parser.parse_args(argv)

    root = repo_root()
    today = _today()
    if args.lint:
        return cmd_lint(args, root)
    if args.status:
        return cmd_status(args, root, today)
    if args.plan:
        return cmd_plan(args, root, today)
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
