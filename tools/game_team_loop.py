#!/usr/bin/env python3
"""Game Team Loop（GTL）状态机 + 快速 tick 入口。

设计：docs/workflows/game-team-loop.md（以它为准；实现差异见其 §8.1）
用法：
  python3 tools/game_team_loop.py --init --project <proj> --category <cat> [--category-label "..."]
  python3 tools/game_team_loop.py --status [--json]
  python3 tools/game_team_loop.py tick [--dry-run]
  python3 tools/game_team_loop.py --pause [--reason "..."] / --resume
  python3 tools/game_team_loop.py --decide pivot|iterate|stop [--note "..."] [--hypothesis "..."]
  python3 tools/game_team_loop.py --user-verdict <ver> positive|negative [--note "..."]
  python3 tools/game_team_loop.py --abandon-version [--reason "..."]
  python3 tools/game_team_loop.py --reset-budget
  python3 tools/game_team_loop.py finalize --version <ver>
  python3 tools/game_team_loop.py digest

约束（对应设计 §5.5 不死循环不变量）：
  - tick 秒级返回：不调 LLM、不打网络、不跑 git/Godot；至多 enqueue 1 个阶段任务；
  - 同一时刻只有 1 个 team 任务 in-flight（state.inflight + 扫描 pending/running 兜底）；
  - 先写 state 再 enqueue（原子写 + state.json.bak），任务目录丢了用同一 id 补发；
  - 只在 done + git.json 已发布（与 task_dispatcher.dep_ready 同口径）后推进；
  - 预算/磁盘/暂停/停止任一命中 → 不 enqueue；无自动 resume / pivot / reset-budget；
  - 默认 paused（--init 后 paused: true），人工 --resume 才真正跑。
"""

import argparse
import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

REPO = Path(os.environ.get("GTL_ROOT") or Path(__file__).resolve().parents[1]).resolve()
GT_DIR = Path(os.environ.get("GTL_GAME_TEAM_DIR") or (REPO / "docs" / "game-team")).resolve()
TASKS = Path(os.environ.get("GTL_TASKS_DIR") or os.path.expanduser("~/.cc-connect/tasks")).resolve()
ENQUEUE_MODE = os.environ.get("GTL_ENQUEUE", "dispatcher")  # dispatcher | file（演练隔离用）
NO_NOTIFY = os.environ.get("GTL_NO_NOTIFY", "") not in ("", "0")

STATE_FILE = GT_DIR / "state.json"
STATE_BAK = GT_DIR / "state.json.bak"
VERSIONS_FILE = GT_DIR / "versions.json"
VERSIONS_HTML = GT_DIR / "versions.html"
VERSIONS_TPL = GT_DIR / "versions.template.html"
VERSIONS_MD = GT_DIR / "VERSIONS.md"
PAUSED_FILE = GT_DIR / "PAUSED"
LOCK_FILE = GT_DIR / ".tick.lock"
BACKLOG_FILE = GT_DIR / "backlog.md"
TASTE_FILE = GT_DIR / "taste-rejections.md"

STAGE_ORDER = [
    "S1_market", "S2_design", "S3a_art_brief", "S3b_art", "S4_engineer",
    "S5_qa", "S6_art_review", "S7_player_review", "S8_release",
]
ART_STAGES = ("S3a_art_brief", "S3b_art", "S6_art_review")
REVIEW_STAGES = ("S5_qa", "S6_art_review")

STAGE_INFO = {
    "S1_market": {"short": "S1", "title": "市场/品类调研", "agent": "game-market-researcher",
                  "gate": "G1_market", "timeout": 45},
    "S2_design": {"short": "S2", "title": "策划：≥20 发散→五项评分→主假设", "agent": "game-designer",
                  "gate": "G2_design", "timeout": 45},
    "S3a_art_brief": {"short": "S3a", "title": "美术 brief", "agent": "game-art-director",
                      "gate": "G3_art_brief", "timeout": 45},
    "S3b_art": {"short": "S3b", "title": "美术实现", "agent": "game-artist",
                "gate": "G4_art_impl", "timeout": 45},
    "S4_engineer": {"short": "S4", "title": "程序实现", "agent": "game-engineer",
                    "gate": "G5_engineer", "timeout": 45},
    "S5_qa": {"short": "S5", "title": "QA 独立验收", "agent": "game-qa-lead",
              "gate": "G6_qa", "timeout": 45},
    "S6_art_review": {"short": "S6", "title": "独立美术复评", "agent": "game-art-director",
                      "gate": "G7_art_review", "timeout": 45},
    "S7_player_review": {"short": "S7", "title": "玩家体验复盘", "agent": "game-market-researcher",
                         "gate": "G8_player_review", "timeout": 45},
    "S8_release": {"short": "S8", "title": "版本发布 + 看板", "agent": None,
                   "gate": "G9_release", "timeout": 10},
    "S0_red_team": {"short": "S0", "title": "红队止损审计", "agent": "game-red-team",
                    "gate": "G0_red_team", "timeout": 45},
}

DEFAULT_CONFIG = {
    "tick_interval_min": 60,
    "active_hours": [8, 23],
    "max_in_flight": 1,
    "max_attempts_per_stage": 2,
    "max_fix_rounds_per_review": 2,
    "stage_timeout_min": 45,
    "exec_timeout_min": 10,
    "daily_max_stage_tasks": 12,
    "daily_max_versions": 1,
    "weekly_max_versions": 5,
    "daily_time_budget_min": 360,
    "no_improve_threshold": 2,
    "experience_delta_threshold": 0.5,
    "perf_p95_limit_ms": 33.33,
    "perf_avg_min": 30.0,
    "perf_regression_max_pct": 10,
    "art_score_min": 7.0,
    "min_free_disk_gb": 3,
    "model": "deepseek-flash",
    "plan_file": "docs/task-plans/game-team.md",
    "rubric_version": 1,
    "experience_weights": {
        "fun": 0.20, "clarity": 0.15, "novelty": 0.20,
        "depth": 0.15, "polish": 0.15, "replay": 0.15,
    },
}

GIT_DONE_STATUSES = ("local_committed", "published", "no_changes", "skipped")


# --------------------------------------------------------------------------
# 小工具
# --------------------------------------------------------------------------

def now_iso():
    return datetime.now().isoformat(timespec="seconds")


def iso(dt):
    return dt.isoformat(timespec="seconds")


def parse_dt(raw):
    if not raw:
        return None
    try:
        return datetime.fromisoformat(str(raw))
    except (TypeError, ValueError):
        return None


def read_json(path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return default


def write_json_atomic(path, data, keep_bak=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if keep_bak and path.exists():
        try:
            bak = path.with_suffix(path.suffix + ".bak")
            tmpb = bak.with_suffix(bak.suffix + ".tmp")
            tmpb.write_bytes(path.read_bytes())
            os.replace(tmpb, bak)
        except OSError:
            pass
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def write_text_atomic(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def read_state():
    data = read_json(STATE_FILE)
    if isinstance(data, dict):
        return data
    data = read_json(STATE_BAK)
    if isinstance(data, dict):
        return data
    return None


def save_state(state):
    state["updated_at"] = now_iso()
    write_json_atomic(STATE_FILE, state, keep_bak=True)


def read_versions():
    data = read_json(VERSIONS_FILE)
    if isinstance(data, dict):
        return data
    return {"schema": 1, "versions": []}


class TickLock:
    """flock 互斥：tick 用非阻塞（重叠直接退出）；变更命令用阻塞。"""

    def __init__(self, blocking=False):
        self.blocking = blocking
        self.fh = None

    def __enter__(self):
        LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
        self.fh = open(LOCK_FILE, "a+")
        try:
            flags = fcntl.LOCK_EX | (0 if self.blocking else fcntl.LOCK_NB)
            fcntl.flock(self.fh, flags)
        except (BlockingIOError, OSError):
            self.fh.close()
            self.fh = None
        return self.fh is not None

    def __exit__(self, *exc):
        if self.fh is not None:
            try:
                fcntl.flock(self.fh, fcntl.LOCK_UN)
            finally:
                self.fh.close()
                self.fh = None
        return False


def touch_paused(reason):
    GT_DIR.mkdir(parents=True, exist_ok=True)
    PAUSED_FILE.write_text(f"{now_iso()} {reason}\n", encoding="utf-8")


def clear_paused():
    try:
        PAUSED_FILE.unlink()
    except OSError:
        pass


def notify(state, key, text, dry_run=False):
    """cc-connect 通知；同一 key 每天只发一次（避免每小时 tick 刷屏）。"""
    today = datetime.now().strftime("%Y-%m-%d")
    notified = state.setdefault("notified", {})
    if notified.get(key) == today:
        return False
    notified[key] = today
    if NO_NOTIFY or dry_run:
        print(f"[GTL][notify{'(dry)' if dry_run else ''}] {text}")
        return True
    try:
        subprocess.run(["cc-connect", "send", "-m", text], timeout=30, check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        print(f"[GTL] notify failed: {e}")
    return True


def bump_minor(version):
    m = re.match(r"^v0\.(\d+)\.\d+$", version or "")
    if not m:
        return "v0.1.0"
    return f"v0.{int(m.group(1)) + 1}.0"


# --------------------------------------------------------------------------
# 任务队列（与 task_dispatcher 同口径）
# --------------------------------------------------------------------------

def locate_task(task_id):
    """返回 (location, path)；location ∈ running|pending|done|failed|None。"""
    for name in ("running", "pending", "done", "failed"):
        d = TASKS / name / task_id
        if d.is_dir():
            return name, d
        f = TASKS / name / f"{task_id}.json"
        if f.is_file():
            return "pending", f
    return None, None


def git_published(task_id):
    loc, path = locate_task(task_id)
    if loc != "done" or path is None:
        return False
    g = read_json(Path(path) / "git.json")
    return isinstance(g, dict) and g.get("status") in GIT_DONE_STATUSES


def task_started_at(path):
    path = Path(path)
    st = read_json(path / "status.json", {}) if path.is_dir() else {}
    for raw in ((st or {}).get("started"), (read_json(path / "task.json", {}) or {}).get("created") if path.is_dir() else None):
        if raw:
            try:
                return datetime.fromisoformat(str(raw))
            except ValueError:
                pass
    try:
        return datetime.fromtimestamp((path / "task.json").stat().st_mtime if path.is_dir() else path.stat().st_mtime)
    except OSError:
        return None


def task_finished_at(path):
    """任务真实完成时间：done/failed 目录 status.json 的 finished（兜底 result.json）。"""
    path = Path(path)
    if not path.is_dir():
        return None
    for name in ("status.json", "result.json"):
        st = read_json(path / name, {})
        raw = st.get("finished") if isinstance(st, dict) else None
        dt = parse_dt(raw)
        if dt is not None:
            return dt
    return None


def task_created_at(path):
    """任务入队时间：task.json 的 created（adopted 收编时用来还原真实起点）。"""
    path = Path(path)
    t = read_json(path / "task.json" if path.is_dir() else path, {})
    return parse_dt(t.get("created")) if isinstance(t, dict) else None


def next_task_id(state, now):
    """T-YYYYMMDD-NNN：扫当天全部 task-plans/*.md + 任务队列目录 + state.allocated_ids 取最大 +1。"""
    day = now.strftime("%Y%m%d")
    pat = re.compile(rf"T-{day}-(\d{{3}})")
    mx = 0
    ids = set()
    for folder in ("pending", "running", "done", "failed"):
        d = TASKS / folder
        if d.is_dir():
            try:
                for p in d.iterdir():
                    ids.add(p.stem if p.suffix == ".json" else p.name)
            except OSError:
                pass
    for i in ids:
        m = pat.match(i)
        if m:
            mx = max(mx, int(m.group(1)))
    plan_dir = REPO / "docs" / "task-plans"
    if plan_dir.is_dir():
        for f in plan_dir.glob("*.md"):
            try:
                for m in pat.finditer(f.read_text(encoding="utf-8", errors="ignore")):
                    mx = max(mx, int(m.group(1)))
            except OSError:
                pass
    for i in state.get("allocated_ids") or []:
        m = pat.match(str(i))
        if m:
            mx = max(mx, int(m.group(1)))
    return f"T-{day}-{mx + 1:03d}"


def enqueue_task(task, dry_run=False):
    """把 task 交给 task_dispatcher（生产）或只写 pending JSON（隔离演练）。"""
    if dry_run:
        return
    if ENQUEUE_MODE == "file":
        pending = TASKS / "pending"
        pending.mkdir(parents=True, exist_ok=True)
        task = dict(task)
        task.setdefault("id", "T-" + datetime.now().strftime("%Y%m%d") + "-999")
        task.setdefault("cwd", str(REPO))
        task.setdefault("created", now_iso())
        task.setdefault("model", DEFAULT_CONFIG["model"])
        task.setdefault("permission_mode", "bypassPermissions")
        task.setdefault("notify", True)
        task.setdefault("cc_project", os.environ.get("CC_PROJECT", ""))
        task.setdefault("cc_session", os.environ.get("CC_SESSION_KEY", ""))
        write_json_atomic(pending / f"{task['id']}.json", task)
        return
    dispatcher = REPO / "tools" / "task_dispatcher.py"
    proc = subprocess.run(
        [sys.executable, str(dispatcher), "enqueue", "--json",
         json.dumps(task, ensure_ascii=False)],
        capture_output=True, text=True, timeout=60)
    if proc.returncode != 0:
        raise RuntimeError(f"dispatcher enqueue failed rc={proc.returncode}: {(proc.stderr or proc.stdout)[:300]}")


# --------------------------------------------------------------------------
# 状态骨架
# --------------------------------------------------------------------------

def new_stage_entries(project, version):
    out = {}
    for key in STAGE_ORDER:
        out[key] = {
            "status": "pending", "task_id": None, "attempt": 0, "fix_round": 0,
            "enqueued_at": None, "finished_at": None, "gate_pass": None,
            "gate_file": f"{project}/docs/team/{version}/{key}.json",
            "artifact_dir": f"{project}/docs/team/{version}",
        }
    return out


def load_baseline(project):
    perf = read_json(REPO / project / "docs" / "perf.json", {}) or {}
    raid = perf.get("raid") or {}
    dc = (perf.get("raid_draw_calls") or {}).get("max") if isinstance(perf.get("raid_draw_calls"), dict) else None
    return {
        "experience": None,
        "perf": {
            "fps_avg": raid.get("fps_avg"),
            "p95_ms": raid.get("frame_ms_p95"),
            "dc_max": dc or perf.get("raid_draw_calls_max"),
            "loadavg": perf.get("loadavg"),
        },
        "smoke_checks": None,
    }


def baseline_entry(state):
    perf = (state.get("metrics", {}).get("baseline") or {}).get("perf") or {}
    return {
        "version": state.get("baseline_version", "v0.0.0"),
        "kind": "baseline",
        "date": (state.get("created_at") or now_iso())[:10],
        "one_line": "基线快照（init 时项目 HEAD）",
        "perceivable_delta": False,
        "verdict": "baseline",
        "effective_verdict": None,
        "experience": {"total": None, "dims": {}, "delta_vs_prev": None},
        "idea": None,
        "perf": perf,
        "qa": None,
        "art_review": None,
        "media": {"before": [], "after": [], "gif": None, "mp4": None},
        "next_hypothesis": None,
        "user_verdict": None,
        "commit": None,
    }


# --------------------------------------------------------------------------
# gate / 产物解析
# --------------------------------------------------------------------------

def read_gate_file(rel_path):
    p = REPO / rel_path
    if not p.is_file():
        return None, f"gate json missing: {rel_path}"
    data = read_json(p)
    if not isinstance(data, dict):
        return None, f"gate json invalid: {rel_path}"
    gate = data.get("gate")
    if "status" not in data or not isinstance(gate, dict) or not isinstance(gate.get("pass"), bool):
        return None, f"gate json incomplete (need status, gate.pass): {rel_path}"
    return data, None


def gate_file_passed(data):
    if not isinstance(data, dict):
        return False
    gate = data.get("gate")
    if not isinstance(gate, dict) or gate.get("pass") is not True:
        return False
    return data.get("status") not in ("fail", "blocked", "skipped")


def read_stage_gate(state, stage_key):
    st = state["stages"].get(stage_key) or {}
    rel = st.get("gate_file") or f"{state['project']}/docs/team/{state['current_version']}/{stage_key}.json"
    return read_gate_file(rel)


def _as_bool(v, default=True):
    if isinstance(v, bool):
        return v
    if isinstance(v, str):
        if v.strip().lower() in ("false", "0", "no", "否"):
            return False
        if v.strip().lower() in ("true", "1", "yes", "是"):
            return True
    return default


def extract_visual_delta(gate):
    if not isinstance(gate, dict):
        return True
    for src in (gate, gate.get("gate") if isinstance(gate.get("gate"), dict) else {}):
        if "visual_delta" in src:
            return _as_bool(src["visual_delta"], True)
    return True


def extract_hypothesis(state, gate):
    h = gate.get("main_hypothesis") or gate.get("hypothesis")
    idea = gate.get("idea") or gate.get("top_idea") or {}
    out = {"id": None, "one_line": "", "acceptance": [], "kill_criteria": []}
    if isinstance(h, dict):
        out["id"] = h.get("id") or (idea.get("id") if isinstance(idea, dict) else None)
        out["one_line"] = h.get("one_line") or h.get("one_line_change") or h.get("title") or ""
        out["acceptance"] = h.get("acceptance") or gate.get("acceptance") or []
        out["kill_criteria"] = h.get("kill_criteria") or gate.get("kill_criteria") or []
    elif isinstance(h, str):
        out["id"] = idea.get("id") if isinstance(idea, dict) else gate.get("idea_id")
        out["one_line"] = h
        out["acceptance"] = gate.get("acceptance") or []
        out["kill_criteria"] = gate.get("kill_criteria") or []
    elif isinstance(idea, dict):
        out["id"] = idea.get("id")
        out["one_line"] = idea.get("title") or idea.get("one_line") or ""
        out["acceptance"] = gate.get("acceptance") or []
        out["kill_criteria"] = gate.get("kill_criteria") or []
    if not out["one_line"] and state.get("hypothesis"):
        keep = state["hypothesis"]
        if isinstance(keep, dict) and keep.get("one_line"):
            out = dict(keep)
            out["acceptance"] = out.get("acceptance") or gate.get("acceptance") or []
            out["kill_criteria"] = out.get("kill_criteria") or gate.get("kill_criteria") or []
    return out


def _num(v):
    if v is None or isinstance(v, bool):
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


# --------------------------------------------------------------------------
# 任务 JSON 构建
# --------------------------------------------------------------------------

def context_paths_for(state, stage_key, version):
    project = state["project"]
    ad = f"{project}/docs/team/{version}"
    head = ["docs/workflows/game-team-loop.md", "docs/game-team/state.json"]
    prevs, extras = [], []
    if stage_key == "S1_market":
        extras = ["docs/game-team/taste-rejections.md", f"{project}/docs/TECH.md"]
    elif stage_key == "S2_design":
        prevs = [f"{ad}/S1_market.md", f"{ad}/S1_market.json"]
        extras = [f"{project}/docs/TECH.md", "game-tech/INDEX.md"]
    elif stage_key == "S3a_art_brief":
        prevs = [f"{ad}/S2_design.md", f"{ad}/S2_design.json"]
        extras = [f"{project}/README.md"]
    elif stage_key == "S3b_art":
        prevs = [f"{ad}/S3a_art_brief.md", f"{ad}/S3a_art_brief.json"]
        extras = [f"{project}/docs/TECH.md"]
    elif stage_key == "S4_engineer":
        prevs = [f"{ad}/S2_design.md", f"{ad}/S2_design.json"]
        if state["flags"].get("art_skipped"):
            extras = [f"{project}/docs/TECH.md"]
        else:
            extras = [f"{ad}/S3a_art_brief.md", f"{project}/docs/TECH.md"]
    elif stage_key == "S5_qa":
        prevs = [f"{ad}/S4_engineer.md", f"{ad}/S4_engineer.json"]
        extras = [f"{ad}/S2_design.json", f"{ad}/S3a_art_brief.md"]
    elif stage_key == "S6_art_review":
        prevs = [f"{ad}/S3a_art_brief.md", f"{ad}/S5_qa.json"]
        extras = [f"{ad}/S3b_art.md", f"{project}/README.md"]
    elif stage_key == "S7_player_review":
        prevs = [f"{ad}/S5_qa.json", f"{ad}/S6_art_review.json"]
        extras = [f"{ad}/S2_design.json", "docs/game-team/versions.json"]
    elif stage_key == "S8_release":
        prevs = [f"{ad}/S7_player_review.json", f"{ad}/version-metrics.json"]
    out = []
    for p in head + prevs + extras:
        if p and p not in out:
            out.append(p)
    return out[:6]


def commit_paths_for(state, stage_key, version):
    """只包含「已存在路径」或「worker 必定创建的版本产物目录」，避免 git add 因 pathspec 失败。"""
    project = state["project"]
    ad = f"{project}/docs/team/{version}/"
    plan = state["config"]["plan_file"]
    always = {ad}
    if stage_key == "S3b_art":
        cand = [f"{project}/scripts/", f"{project}/shaders/", f"{project}/assets/",
                f"{project}/README.md", plan]
    elif stage_key == "S4_engineer":
        cand = [f"{project}/scripts/", f"{project}/tools/", f"{project}/docs/TECH.md",
                f"{project}/docs/迭代记录.md", f"{project}/docs/perf.json", plan]
    elif stage_key == "S5_qa":
        cand = [f"{project}/docs/verification.txt", plan]
    elif stage_key == "S2_design":
        cand = [f"{project}/docs/design/", "docs/game-team/taste-rejections.md", plan]
    elif stage_key == "S8_release":
        cand = ["docs/game-team/", plan]
    elif stage_key == "S0_red_team":
        cand = [ad, plan]
    else:
        cand = [plan]
    out = [ad]
    for p in cand:
        if (p in always or (REPO / p).exists()) and p not in out:
            out.append(p)
    return out


COMMON_RULES = (
    "【硬约束】\n"
    "- 一任务一角色：只做本 stage 交给你的角色职责，不代替下一棒/其他角色签字（实现者不自审）。\n"
    "- 禁止修改 docs/game-team/state.json、versions.json、versions.html、VERSIONS.md、其他 stage 的 .json、"
    "已发布版本目录；发现上一棒有错写进自己 gate json 的 notes/result，不要直接改。\n"
    "- 产物写入 {adir}/；媒体证据（before_*.png / after_*.png / demo.gif ≤8MB）写入 {adir}/shots/，"
    "文件名版本内唯一、不覆盖旧版本。\n"
    "- 复刻/开发规则：先读 docs/workflows/game-replication-playbook.md 与项目 README/TECH；"
    "复用 game-tech/、game-assets/MANIFEST.json 已有方案，禁止重复造轮子；默认 Godot 4.6 GL Compatibility；"
    "素材原创/CC0，不复制竞品 IP（参考帧只放 /tmp）。\n"
    "- gate JSON（tick 机读，缺失/字段不全按 fail）：\n"
    '  {{"stage":"{stage}","version":"{ver}","task_id":"{tid}","generated_at":"YYYY-MM-DDTHH:MM:SS",'
    '"status":"pass|fail|blocked|skipped","gate":{{"name":"{gname}","pass":true,'
    '"checks":[{{"id":"...","pass":true,"value":"..."}}],"notes":""}},"artifacts":["..."]}}\n'
    "- result 末尾必须附一行 `关键 skills / 工具：...`（实际用到的 1–5 条）；"
    "如产出图片/GIF/视频，用 `cc-connect send --image/--video <绝对路径>` 发 1–3 个代表性附件。\n"
    "- 数值必须来自实际命令/文件；不编造；中文。\n"
)

STAGE_PROMPTS = {
    "S1_market": (
        "执行 S1 市场/品类调研（角色 = game-market-researcher，见 .claude/agents/game-market-researcher.md）。\n"
        "先读 context_paths（含 state.json、已有 gameplay 创新 seed、taste-rejections、项目 README/TECH），"
        "避免重复调研已有 seed。用 WebSearch/WebFetch 做品类公开检索并记录链接+访问日期。\n"
        "输出 {adir}/S1_market.md（结论→品类版图→差评痛点→机会清单→用户画像→backlog 建议→来源与边界）"
        "与 {adir}/S1_market.json：top_games[] ≥5、pain_points[] ≥5（原话+来源+日期）、"
        "opportunities[] ≥5（痛点/玩家感知变化/只借抽象结构说明）、profile[] 2–3、backlog_suggestions[]。\n"
        "G1 门槛：痛点/机会有来源+日期+玩家感知变化；无 IP 复制；否则 gate.pass=false 并说明原因。"
    ),
    "S2_design": (
        "执行 S2 策划（角色 = game-designer，见 .claude/agents/game-designer.md）。\n"
        "流程：2–3 条体验支柱 → ≥20 个一句话方案（至少 10 个本版新产，用 ≥3 种发散方法）→ "
        "五项评分（novelty/depth/clarity/feasibility/audience 1–5）→ top brief → "
        "选定本版唯一主假设（单变量）+ 可量化 acceptance[] + 可证伪 kill_criteria[] + visual_delta(bool)。\n"
        "追加更新 docs/game-team/taste-rejections.md（append-only，≥5 条被否方案+重审条件）。\n"
        "输出 {adir}/S2_design.md 与 {adir}/S2_design.json，必须含："
        "ideas_count(≥20)、idea{{id,novelty,depth,clarity,feasibility,audience,total}}、"
        "main_hypothesis、acceptance、kill_criteria、visual_delta、tech_refs、file_ownership。\n"
        "G2 门槛：≥20 ideas、五项评分、1 个主假设（单变量）、验收可量化、kill 条件、非换皮；"
        "若 state.hypothesis 来自用户 iterate 决策，必须换新主假设。"
    ),
    "S3a_art_brief": (
        "执行 S3a 美术 brief（角色 = game-art-director，见 .claude/agents/game-art-director.md）。\n"
        "读 S2_design、当前 build 的真实截图与目标尺寸（如 1280×720），"
        "输出 {adir}/S3a_art_brief.md 与 {adir}/S3a_art_brief.json：P0–P2 整改项 + 具体参数 + 验收矩阵 + 评分维度。\n"
        "G3 门槛：每个 P0 有可量化指标 + 阈值 + 复现命令；禁止「更精致/更好看」等无验收描述；"
        "标注只读现有工程、不改代码/资产。"
    ),
    "S3b_art": (
        "执行 S3b 美术实现（角色 = game-artist，见 .claude/agents/game-artist.md）。\n"
        "按 S3a_art_brief 逐条实现视觉改动（只改视觉文件：scripts/ 视觉脚本、shaders/、assets/；不改玩法逻辑），"
        "产出同机位 before_*.png / after_*.png 与 demo.gif（≤8MB）到 {adir}/shots/，"
        "更新项目 README「效果展示」（如需），写 {adir}/S3b_art.md 与 {adir}/S3b_art.json。\n"
        "G4 门槛：P0 逐条 before/after 自测通过；未触碰玩法逻辑；新文件放既有目录"
        "（commit_paths 只含已存在目录 + 版本产物目录）。"
    ),
    "S4_engineer": (
        "执行 S4 程序实现（角色 = game-engineer，见 .claude/agents/game-engineer.md）。\n"
        "按 S2_design（+ S3a/S3b 如有）实现玩法/系统/性能/工具改动；自测："
        "headless 0 ERROR / 0 WARNING、smoke 旧检查全过 + 本版新逻辑检查 ≥20、固定种子可复现、"
        "性能 avg ≥30 FPS 且 P95 ≤33.33ms 且相对上一版退化 ≤10%（记录 loadavg）。\n"
        "更新项目 docs/TECH.md、docs/迭代记录.md、docs/perf.json；"
        "输出 {adir}/S4_engineer.md 与 {adir}/S4_engineer.json（含 gate：G5_engineer + 实测数值与命令）。"
        "若是修复回合：先读上一轮 S5_qa/S6_art_review 的 REJECT 项逐条修复。"
    ),
    "S5_qa": (
        "执行 S5 QA 独立验收（角色 = game-qa-lead，见 .claude/agents/game-qa-lead.md）。\n"
        "fail-closed 门禁：headless 0 ERROR/0 WARNING；smoke 末行 OK；autoplay 全过；"
        "性能 avg ≥30 FPS、P95 ≤33.33ms、相对上一版退化 ≤10%；P0=0、P1 不增；无回归；"
        "可玩性 checklist（首操作 ≤60s、核心循环走通、无卡死、重开/存档正常）。\n"
        "QA 不修改游戏代码（只写 {adir}/S5_qa.md/.json、shots/qa_*.png、项目 docs/verification.txt）。\n"
        "{adir}/S5_qa.json 必须含：qa{{verdict:'PASS'|'REJECT',p0,p1,smoke_checks}}、"
        "perf{{fps_avg,p95_ms,dc_max,loadavg}}、回归结论；gate.pass 与 verdict 一致（REJECT → gate.pass=false）。"
    ),
    "S6_art_review": (
        "执行 S6 独立美术复评（角色 = game-art-director，见 .claude/agents/game-art-director.md）。\n"
        "只读 QA 后构建与 S3a 美术 brief；按摘要维度打分 + 加权分 + P0–P2 + verdict（APPROVE/CONCERNS/REJECT）。\n"
        "输出 {adir}/S6_art_review.md 与 {adir}/S6_art_review.json，必须含 "
        "art_review{{score,verdict,p0}}；外放线：加权分 ≥7.0 且无 P0 → APPROVE；否则 REJECT（gate.pass=false）。"
    ),
    "S7_player_review": (
        "执行 S7 玩家体验复盘（角色 = game-market-researcher，见 .claude/agents/game-market-researcher.md）。\n"
        "体验分 0–10 六维（权重：fun .20 / clarity .15 / novelty .20 / depth .15 / polish .15 / replay .15），"
        "每维必须挂证据（GIF/截图/QA 数据/机制对比）；无证据标 NOT ASSESSED 且总分封顶 6.0；"
        "5 类模拟玩家（硬核/轻中度/新人/品类老玩家/美术向）必须标【模拟推断】。\n"
        "计算 delta_vs_prev（v0.1 用同 rubric 给 v0.0.0 基线补算并写 baseline_experience）；"
        "判定 perceivable_delta(bool) + one_line_change（≤40 字玩家语言，禁止「重构/优化」）；"
        "next_backlog ≥3 条、next_hypothesis（可证伪）。\n"
        "输出 {adir}/S7_player_review.md、S7_player_review.json、version-metrics.json（含 experience、perceivable_delta、"
        "one_line_change、next_hypothesis、next_backlog、perf、smoke_checks）。G8 门槛见设计 §4.1/§2.1。"
    ),
}


def build_task_prompt(state, stage_key, task_id, version, attempt, extra_inf=None):
    meta = STAGE_INFO[stage_key]
    adir = f"{state['project']}/docs/team/{version}"
    gname = meta["gate"]
    parts = [f"[GTL {state['loop_id']} · {version} · {stage_key} · 第 {attempt} 次尝试] {meta['title']}"]
    if stage_key == "S0_red_team":
        body = (
            f"执行 S0 红队止损审计（角色 = game-red-team）：连续 {state['stop_loss'].get('no_improve_streak')} 版非正反馈，"
            f"审计 {version} 版本链。按 docs/workflows/game-team-loop.md §4.5 做 7 项抽查："
            "(a) 是否改过 rubric/权重/对比基线；(b) 体验分证据与实物是否一致；(c) 是否把 P2/P1 说成 P0 或用旧截图；"
            "(d) 是否把工程重构包装成玩家可感知 delta；(e) 是否重复计同一改进；(f) 是否重提已否决方案（查 taste-rejections.md）；"
            "(g) 性能/回归是否被隐藏。给出 pivot / iterate / stop 建议与理由（不改代码/资产/评分）。\n"
            f"输出 {adir}/S0_red_team.md 与 {adir}/S0_red_team.json（gate.name=G0_red_team）。"
        )
        parts.append(body)
    else:
        body = STAGE_PROMPTS[stage_key].format(adir=adir, tid=task_id, ver=version)
        parts.append(body)
        if state.get("hypothesis") and stage_key in ("S2_design", "S4_engineer", "S5_qa", "S6_art_review", "S7_player_review"):
            h = state["hypothesis"]
            if isinstance(h, dict) and (h.get("one_line") or h.get("id")):
                parts.append(f"【本版主假设（state.hypothesis）】id={h.get('id')} · {h.get('one_line')}；"
                             f"acceptance={json.dumps(h.get('acceptance') or [], ensure_ascii=False)}；"
                             f"kill_criteria={json.dumps(h.get('kill_criteria') or [], ensure_ascii=False)}")
    st = state["stages"].get(stage_key) or {}
    if attempt > 1:
        reason = st.get("retry_reason") or (extra_inf or {}).get("retry_reason") or "上一次尝试失败或未过 gate"
        parts.append(f"【重试】本 stage 第 {attempt}/{state['config']['max_attempts_per_stage']} 次尝试。"
                     f"上次原因：{reason}。先读上一棒 result（或 {adir} 已有产物）定位问题再重做，重新写完整 gate JSON。")
    fc = state["flags"].get("fix_context")
    if fc and stage_key == fc.get("target"):
        src = fc.get("from")
        parts.append(f"【修复回合】{src} 判定 REJECT（第 {fc.get('round')}/{state['config']['max_fix_rounds_per_review']} 轮）。"
                     f"先读 {adir}/{src}.md 与 {adir}/{src}.json 的 REJECT/P0 原因并逐条修复，再重跑本 stage 产物。")
    parts.append(COMMON_RULES.format(adir=adir, stage=stage_key, ver=version, tid=task_id, gname=gname))
    return "\n\n".join(parts)


def build_stage_task(state, stage_key, task_id, attempt, extra_inf=None):
    cfg = state["config"]
    meta = STAGE_INFO[stage_key]
    ver = state["current_version"]
    project = state["project"]
    title = f"[GTL {ver} · {meta['short']}] {meta['title']}"
    ides = [state.get("last_done_task_id")]
    depends_on = [x for x in ides if x]
    parent = state.get("last_done_task_id")
    root = state.get("version_root_task") or parent or task_id
    task = {
        "id": task_id,
        "title": title,
        "category": "game-demo",
        "cwd": str(REPO),
        "plan_file": cfg["plan_file"],
        "notify": True,
        "model": cfg["model"],
        "depends_on": depends_on,
        "context_paths": context_paths_for(state, stage_key, ver),
        "commit_paths": commit_paths_for(state, stage_key, ver),
        "team": {"loop": state["loop_id"], "version": ver, "stage": stage_key, "attempt": attempt},
    }
    if parent:
        task["parent"] = parent
        task["root_task"] = root
    if stage_key == "S8_release":
        task["exec"] = f"python3 tools/game_team_loop.py finalize --version {ver}"
    else:
        task["agent"] = meta["agent"]
        task["prompt"] = build_task_prompt(state, stage_key, task_id, ver, attempt, extra_inf)
    return task


def build_red_team_task(state, task_id, attempt):
    cfg = state["config"]
    rt = state["red_team"]
    ver = rt.get("last_version") or state["current_version"]
    project = state["project"]
    ad = f"{project}/docs/team/{ver}"
    parent = state.get("last_done_task_id")
    task = {
        "id": task_id,
        "title": f"[GTL {ver} · S0] 红队止损审计（连续 {state['stop_loss'].get('no_improve_streak')} 版非正反馈）",
        "category": "game-demo",
        "cwd": str(REPO),
        "plan_file": cfg["plan_file"],
        "notify": True,
        "model": cfg["model"],
        "agent": "game-red-team",
        "depends_on": [parent] if parent else [],
        "context_paths": [
            "docs/workflows/game-team-loop.md",
            "docs/game-team/state.json",
            "docs/game-team/versions.json",
            "docs/game-team/taste-rejections.md",
            f"{ad}/S5_qa.json",
            f"{ad}/S7_player_review.json",
        ],
        "commit_paths": [ad + "/", cfg["plan_file"]],
        "team": {"loop": state["loop_id"], "version": ver, "stage": "S0_red_team", "attempt": attempt},
        "prompt": build_task_prompt(state, "S0_red_team", task_id, ver, attempt,
                                    {"retry_reason": rt.get("retry_reason")}),
    }
    if parent:
        task["parent"] = parent
        task["root_task"] = state.get("version_root_task") or parent
    return task


def append_plan_block(state, task):
    """在 docs/task-plans/game-team.md 追加任务记录块（dispatcher.update_plan 按 ## <id> 定位）。"""
    plan_rel = state["config"]["plan_file"]
    path = REPO / plan_rel
    lock_path = path.with_suffix(path.suffix + ".lock")
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        write_text_atomic(path, "# 任务规划 · 持续迭代游戏团队（Game Team Loop）\n\n## 进行中\n\n## 队列\n\n## 已完成\n")
    meta = STAGE_INFO.get((task.get("team") or {}).get("stage"), {})
    agent = task.get("agent") or "exec: finalize"
    block = (
        f"## {task['id']} · {task['title']}\n"
        f"- 来源: GTL tick（{state['loop_id']} · {task['team']['version']} · {task['team']['stage']} · attempt {task['team']['attempt']}）\n"
        f"- 类型: {task.get('category', 'game-demo')}（GTL stage，meta.gate={meta.get('gate', '')}）\n"
        f"- 目标: {meta.get('title', task['title'])}\n"
        f"- 交付: {state['project']}/docs/team/{task['team']['version']}/（md + gate json + shots）\n"
        f"- 约束: 一任务一角色；读 docs/workflows/game-team-loop.md；不改 state/versions；产物写固定路径\n"
        f"- 指派: {agent}\n"
        f"- 状态: queued\n"
        f"- 产出: （待填）\n\n"
    )
    try:
        with open(lock_path, "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            text = path.read_text(encoding="utf-8")
            if f"## {task['id']} " in text or f"## {task['id']}·" in text:
                return
            marker = "\n## 队列"
            if marker in text:
                idx = text.index(marker)
                text = text[:idx] + "\n" + block.rstrip("\n") + "\n" + text[idx:]
            else:
                text = text.rstrip("\n") + "\n\n" + block
            write_text_atomic(path, text)
    except OSError as e:
        print(f"[GTL] append_plan_block failed: {e}")


# --------------------------------------------------------------------------
# 预算 / tick 辅助
# --------------------------------------------------------------------------

def rollover_budget(state, now):
    b = state.setdefault("budget", {})
    day = now.strftime("%Y-%m-%d")
    iso_week = now.isocalendar()
    week = f"{iso_week[0]}-W{iso_week[1]:02d}"
    if b.get("day") != day:
        b["day"] = day
        b["tasks_enqueued_today"] = 0
        b["versions_released_today"] = 0
        b["wall_min_today"] = 0
    if b.get("week") != week:
        b["week"] = week
        b["versions_released_week"] = 0
    b.setdefault("consecutive_task_failures", 0)


def in_active_hours(now, cfg):
    hours = cfg.get("active_hours") or [8, 23]
    return int(hours[0]) <= now.hour < int(hours[1])


def is_version_start(state):
    return state.get("current_stage") == "S1_market" and all(
        (state["stages"].get(k) or {}).get("status") == "pending" for k in STAGE_ORDER
    )


def active_window_minutes(start, end, active_hours):
    """[start, end] 内落在 active_hours 窗口里的分钟数（逐日切窗，跨夜/非活跃时段不计）。"""
    if start is None or end is None or end <= start:
        return 0.0
    try:
        h0, h1 = [int(x) for x in (active_hours or [8, 23])[:2]]
    except (TypeError, ValueError):
        h0, h1 = 8, 23
    h0, h1 = max(0, min(24, h0)), max(0, min(24, h1))
    if h1 <= h0:
        return 0.0
    total = 0.0
    day, last = start.date(), end.date()
    while day <= last:
        w0 = datetime(day.year, day.month, day.day) + timedelta(hours=h0)
        w1 = datetime(day.year, day.month, day.day) + timedelta(hours=h1)
        lo, hi = max(start, w0), min(end, w1)
        if hi > lo:
            total += (hi - lo).total_seconds() / 60.0
        day += timedelta(days=1)
    return total


def accrue_wall(state, inf, now, task_path=None, finished=None):
    """记实际活跃耗时（分钟）到 budget.wall_min_today。

    - 优先用任务真实完成时间（task 目录 status.json/result.json 的 finished）算 finished - enqueued_at；
    - 拿不到 finished 时退化为 now，并按 active_hours 裁剪（跨夜/非活跃时段不计入当天）；
    - 单任务封顶 stage_timeout_min（S8 exec 用 exec_timeout_min）。
    """
    try:
        cfg = state.get("config") or {}
        if task_path is None and inf.get("task_id"):
            _, task_path = locate_task(inf.get("task_id"))
        starts = [d for d in (parse_dt(inf.get("enqueued_at")),
                              task_created_at(task_path) if task_path else None) if d is not None]
        if not starts:
            return
        start = min(starts)
        end = finished or (task_finished_at(task_path) if task_path else None) or now
        if end < start:
            end = start
        mins = active_window_minutes(start, end, cfg.get("active_hours") or [8, 23])
        cap = cfg.get("exec_timeout_min", 10) if inf.get("stage") == "S8_release" else cfg.get("stage_timeout_min", 45)
        try:
            mins = min(mins, max(0.0, float(cap)))
        except (TypeError, ValueError):
            pass
        b = state.setdefault("budget", {})
        b["wall_min_today"] = round(float(b.get("wall_min_today") or 0) + mins, 1)
    except Exception:
        pass


def adopt_orphan_inflight(state):
    """state.inflight 为空时扫描 pending/running 里同 loop 的团队任务（防止漏记）。"""
    for folder in ("running", "pending"):
        d = TASKS / folder
        if not d.is_dir():
            continue
        for p in d.iterdir():
            f = p if p.suffix == ".json" else p / "task.json"
            if not f.is_file() or f.suffix != ".json":
                continue
            t = read_json(f)
            if not isinstance(t, dict):
                continue
            team = t.get("team") or {}
            if team.get("loop") != state.get("loop_id"):
                continue
            kind = "red_team" if team.get("stage") == "S0_red_team" else "stage"
            state["inflight"] = {
                "task_id": t.get("id") or p.stem,
                "stage": team.get("stage"),
                "version": team.get("version"),
                "attempt": team.get("attempt", 1),
                "kind": kind,
                "enqueued_at": now_iso(),
                "adopted": True,
            }
            return state["inflight"]["task_id"]
    return None


# --------------------------------------------------------------------------
# tick 状态机
# --------------------------------------------------------------------------

def block_version(state, reason, version_state="blocked", dry_run=False):
    state["status"] = "paused"
    state["paused"] = True
    state["pause_reason"] = reason
    state["version_state"] = version_state
    state["flags"]["needs_human"] = True
    state["inflight"] = None
    state["incidents"].append({
        "at": now_iso(), "type": "blocked", "version": state.get("current_version"),
        "version_state": version_state, "reason": reason,
    })
    if not dry_run:
        touch_paused(reason)
    notify(state, f"blocked:{state.get('current_version')}:{version_state}",
           f"[GTL] {state.get('current_version')} {version_state}，已暂停等人工：{reason}", dry_run)
    return {"action": "halted", "note": f"{version_state}: {reason}"}


def handle_attempt_failure(state, inf, now, reason, dry_run=False):
    cfg = state["config"]
    if inf.get("kind") == "red_team":
        rt = state["red_team"]
        if rt.get("attempt", 0) < cfg["max_attempts_per_stage"]:
            rt["status"] = "retry_ready"
            rt["retry_reason"] = reason
            state["inflight"] = None
            return {"action": "retry_ready", "note": f"S0_red_team retry: {reason}"}
        rt["active"] = False
        rt["status"] = "exhausted"
        state["inflight"] = None
        state["status"] = "awaiting_user"
        state["flags"]["needs_human"] = True
        state["stop_loss"]["awaiting_user"] = True
        notify(state, f"awaiting_user:{inf.get('version')}",
               f"[GTL] 红队审计失败/耗尽（{reason}）→ 仍转 await_user，请人工决策 pivot/iterate/stop", dry_run)
        return {"action": "halted", "note": f"red team exhausted: {reason}"}
    stage_key = inf.get("stage")
    st = state["stages"].get(stage_key) or {}
    consec = state["budget"].get("consecutive_task_failures", 0)
    if consec >= 3:
        return block_version(state, f"连续 {consec} 个任务失败（last {inf.get('task_id')}: {reason}）",
                             "blocked", dry_run)
    if st.get("attempt", 0) < cfg["max_attempts_per_stage"]:
        st["status"] = "pending"
        st["retry_reason"] = reason
        state["inflight"] = None
        return {"action": "retry_ready", "note": f"{stage_key} retry: {reason}"}
    return block_version(state, f"{stage_key} 重试耗尽（attempt={st.get('attempt')}）: {reason}",
                         "blocked", dry_run)


def handle_review_reject(state, stage_key, gate, now, dry_run=False):
    cfg = state["config"]
    st = state["stages"][stage_key]
    reason = ""
    if isinstance(gate, dict):
        reason = str((gate.get("gate") or {}).get("notes") or gate.get("notes") or "")
    if st.get("fix_round", 0) < cfg["max_fix_rounds_per_review"]:
        st["fix_round"] = st.get("fix_round", 0) + 1
        st["status"] = "fix_requested"
        st["gate_pass"] = False
        st["finished_at"] = iso(now)
        target = "S4_engineer"
        if stage_key == "S6_art_review" and not state["flags"].get("art_skipped"):
            target = "S3b_art"
        ts = state["stages"][target]
        ts["status"] = "pending"
        ts["task_id"] = None
        ts["attempt"] = 0
        ts["gate_pass"] = None
        ts["finished_at"] = None
        ts["retry_reason"] = f"fix_round {st['fix_round']} from {stage_key} REJECT"
        state["current_stage"] = target
        state["flags"]["fix_context"] = {"from": stage_key, "target": target, "round": st["fix_round"]}
        state["inflight"] = None
        state["incidents"].append({
            "at": iso(now), "type": "review_reject", "stage": stage_key,
            "fix_round": st["fix_round"], "target": target,
            "version": state.get("current_version"), "note": reason[:300],
        })
        return {"action": "retry_ready",
                "note": f"{stage_key} REJECT → fix_round {st['fix_round']} → {target}"}
    return block_version(state, f"{stage_key} 修复轮次耗尽（fix_round={st.get('fix_round')}）→ 本版 abandoned",
                         "abandoned", dry_run)


def advance_after_pass(state, stage_key, gate, now):
    nxt = None
    if stage_key == "S1_market":
        nxt = "S2_design"
    elif stage_key == "S2_design":
        vd = extract_visual_delta(gate)
        state["flags"]["visual_delta"] = bool(vd)
        state["hypothesis"] = extract_hypothesis(state, gate)
        if not vd:
            state["flags"]["art_skipped"] = True
            for k in ART_STAGES:
                state["stages"][k]["status"] = "skipped"
                state["stages"][k]["skipped_reason"] = "S2 visual_delta=false waiver"
            nxt = "S4_engineer"
        else:
            state["flags"]["art_skipped"] = False
            nxt = "S3a_art_brief"
    elif stage_key == "S3a_art_brief":
        nxt = "S3b_art"
    elif stage_key == "S3b_art":
        nxt = "S4_engineer"
    elif stage_key == "S4_engineer":
        nxt = "S5_qa"
    elif stage_key == "S5_qa":
        nxt = "S7_player_review" if state["flags"].get("art_skipped") else "S6_art_review"
    elif stage_key == "S6_art_review":
        nxt = "S7_player_review"
    elif stage_key == "S7_player_review":
        nxt = "S8_release"
    if nxt:
        state["current_stage"] = nxt
        st_n = state["stages"][nxt]
        if st_n["status"] != "pending":
            # 重新进入（修复回合/回退重跑）：清本轮尝试计数（fix_round 保留在 review stage 上限制轮次）
            st_n["status"] = "pending"
            st_n["task_id"] = None
            st_n["gate_pass"] = None
            st_n["finished_at"] = None
            st_n["attempt"] = 0
    return nxt


def on_stage_pass(state, inf, gate, now, dry_run=False):
    stage_key = inf["stage"]
    st = state["stages"][stage_key]
    st["status"] = "pass"
    st["finished_at"] = iso(now)
    st["gate_pass"] = True
    state["inflight"] = None
    if stage_key in REVIEW_STAGES:
        state["flags"]["fix_context"] = None
    nxt = advance_after_pass(state, stage_key, gate, now)
    return {"action": "advanced", "note": f"{stage_key} PASS → {nxt}"}


def reconcile_inflight(state, now, dry_run=False):
    inf = state["inflight"]
    tid = inf["task_id"]
    cfg = state["config"]
    loc, path = locate_task(tid)
    if loc == "pending":
        return {"action": "wait", "note": f"task {tid} pending"}
    if loc == "running":
        if not inf.get("stalled"):
            started = task_started_at(path)
            limit = cfg.get("exec_timeout_min", 10) if inf.get("stage") == "S8_release" else cfg.get("stage_timeout_min", 45)
            if started and (now - started).total_seconds() / 60.0 > limit:
                inf["stalled"] = True
                state["incidents"].append({"at": iso(now), "type": "stalled", "task_id": tid,
                                           "stage": inf.get("stage"), "limit_min": limit})
                notify(state, f"stalled:{tid}",
                       f"[GTL] 任务 {tid}（{inf.get('stage')}）运行超过 {limit} 分钟，仍等待（不自动杀/不重派）", dry_run)
                return {"action": "wait", "note": f"task {tid} running (stalled > {limit}m, warned)", "mutated": True}
        return {"action": "wait", "note": f"task {tid} running"}
    if loc == "failed":
        state["budget"]["consecutive_task_failures"] = int(state["budget"].get("consecutive_task_failures") or 0) + 1
        state["incidents"].append({"at": iso(now), "type": "task_failed", "task_id": tid,
                                   "stage": inf.get("stage"), "version": inf.get("version"),
                                   "consecutive": state["budget"]["consecutive_task_failures"]})
        accrue_wall(state, inf, now, path)
        notify(state, f"failed:{tid}",
               f"[GTL] 任务 {tid}（{inf.get('stage')}）失败（连续 {state['budget']['consecutive_task_failures']} 次）", dry_run)
        return handle_attempt_failure(state, inf, now, "task failed", dry_run)
    if loc == "done":
        if not git_published(tid):
            return {"action": "wait", "note": f"task {tid} done; waiting git publish"}
        accrue_wall(state, inf, now, path)
        state["budget"]["consecutive_task_failures"] = 0
        state["last_done_task_id"] = tid
        git_info = read_json(Path(path) / "git.json", {}) or {}
        inf["git_commit"] = git_info.get("commit")
        if inf.get("kind") == "red_team":
            return finish_red_team(state, inf, now, dry_run)
        stage_key = inf["stage"]
        if stage_key == "S8_release":
            lf = state.get("last_finalize") or {}
            if lf.get("version") == inf.get("version") and lf.get("task_id") == tid:
                state["inflight"] = None
                return {"action": "advanced",
                        "note": f"S8 released {lf.get('version')} kind={lf.get('kind')} verdict={lf.get('verdict')}"}
            return handle_attempt_failure(state, inf, now, "S8 finalize did not update state", dry_run)
        gate, err = read_stage_gate(state, stage_key)
        if err is None and gate_file_passed(gate):
            return on_stage_pass(state, inf, gate, now, dry_run)
        reason = err or f"gate fail: {(gate.get('gate') or {}).get('notes') or gate.get('status')}"
        state["last_error"] = {"at": iso(now), "stage": stage_key, "task_id": tid, "reason": reason}
        state["incidents"].append({"at": iso(now), "type": "gate_fail", "stage": stage_key,
                                   "task_id": tid, "reason": reason[:300]})
        if err is None and stage_key in REVIEW_STAGES:
            return handle_review_reject(state, stage_key, gate, now, dry_run)
        return handle_attempt_failure(state, inf, now, reason, dry_run)
    # loc is None
    if inf.get("kind") == "red_team":
        rt = state["red_team"]
        if rt.get("status") == "enqueued" and rt.get("task_id") == tid:
            task = build_red_team_task(state, tid, inf.get("attempt", 1))
            try:
                enqueue_task(task, dry_run)
            except Exception as e:
                state["last_error"] = {"at": iso(now), "stage": "S0_red_team", "task_id": tid,
                                       "reason": f"re-enqueue failed: {e}"}
                return {"action": "wait", "note": f"re-enqueue failed: {e}", "mutated": True}
            return {"action": "re-enqueued", "note": f"re-enqueued missing pending {tid}"}
        state["inflight"] = None
        return {"action": "advanced", "note": "inflight red team task vanished; cleared"}
    st = state["stages"].get(inf.get("stage")) or {}
    if st.get("status") == "enqueued" and st.get("task_id") == tid:
        task = build_stage_task(state, inf["stage"], tid, inf.get("attempt") or st.get("attempt") or 1)
        try:
            enqueue_task(task, dry_run)
        except Exception as e:
            state["last_error"] = {"at": iso(now), "stage": inf.get("stage"), "task_id": tid,
                                   "reason": f"re-enqueue failed: {e}"}
            return {"action": "wait", "note": f"re-enqueue failed: {e}", "mutated": True}
        return {"action": "re-enqueued", "note": f"re-enqueued missing pending {tid}"}
    state["inflight"] = None
    return {"action": "advanced", "note": "inflight task vanished; cleared"}


def finish_red_team(state, inf, now, dry_run=False):
    rt = state["red_team"]
    gate, err = read_gate_file(rt.get("gate_file") or
                               f"{state['project']}/docs/team/{rt.get('last_version')}/S0_red_team.json")
    rt["status"] = "done"
    rt["active"] = False
    rt["finished_at"] = iso(now)
    rt["gate_pass"] = bool(err is None and gate_file_passed(gate))
    state["inflight"] = None
    state["status"] = "awaiting_user"
    state["flags"]["needs_human"] = True
    state["stop_loss"]["status"] = "awaiting_user"
    state["stop_loss"]["awaiting_user"] = True
    can_iterate = state["stop_loss"].get("iterate_count", 0) < 1
    opts = "pivot（换方向，streak 归零）/ iterate（同方向但必须换主假设，最多 1 次）/ stop（停线归档）"
    if not can_iterate:
        opts = "pivot / stop（iterate 已用过，不再允许）"
    notify(state, f"awaiting_user:{inf.get('version')}",
           f"[GTL] 红队止损审计完成 → 等用户决策：{opts}。\n"
           "命令：python3 tools/game_team_loop.py --decide pivot|iterate|stop [--hypothesis \"...\"] [--note \"...\"]",
           dry_run)
    return {"action": "advanced", "note": "red team done → awaiting_user"}


def enqueue_stage(state, stage_key, now, dry_run=False):
    cfg = state["config"]
    st = state["stages"][stage_key]
    attempt = int(st.get("attempt") or 0) + 1
    task_id = next_task_id(state, now)
    if is_version_start(state):
        state["version_root_task"] = task_id
    task = build_stage_task(state, stage_key, task_id, attempt)
    st["attempt"] = attempt
    st["status"] = "enqueued"
    st["task_id"] = task_id
    st["enqueued_at"] = iso(now)
    st["gate_file"] = f"{state['project']}/docs/team/{state['current_version']}/{stage_key}.json"
    state["inflight"] = {
        "task_id": task_id, "stage": stage_key, "version": state["current_version"],
        "attempt": attempt, "kind": "stage", "enqueued_at": iso(now), "title": task["title"],
    }
    state["budget"]["tasks_enqueued_today"] = int(state["budget"].get("tasks_enqueued_today") or 0) + 1
    state["last_task_id"] = task_id
    state.setdefault("allocated_ids", []).append(task_id)
    state["allocated_ids"] = state["allocated_ids"][-200:]
    state["last_tick"] = {"at": iso(now), "action": "enqueue",
                          "note": f"{task_id} {stage_key} v{state['current_version']} attempt={attempt}"}
    if dry_run:
        return {"action": "dry_run_enqueue", "note": state["last_tick"]["note"], "task": task}
    append_plan_block(state, task)
    save_state(state)          # 先写 state（含 task_id）再 enqueue → 幂等
    try:
        enqueue_task(task)
    except Exception as e:
        state["last_error"] = {"at": iso(now), "stage": stage_key, "task_id": task_id, "reason": f"enqueue failed: {e}"}
        save_state(state)
        return {"action": "error", "note": f"enqueue failed ({e}); 下次 tick 用同 id 补发 {task_id}"}
    return {"action": "enqueued", "note": state["last_tick"]["note"]}


def enqueue_red_team(state, now, dry_run=False):
    rt = state["red_team"]
    attempt = int(rt.get("attempt") or 0) + 1
    task_id = next_task_id(state, now)
    version = rt.get("last_version") or state["current_version"]
    rt["status"] = "enqueued"
    rt["task_id"] = task_id
    rt["attempt"] = attempt
    rt["gate_file"] = f"{state['project']}/docs/team/{version}/S0_red_team.json"
    rt["enqueued_at"] = iso(now)
    task = build_red_team_task(state, task_id, attempt)
    state["inflight"] = {
        "task_id": task_id, "stage": "S0_red_team", "version": version,
        "attempt": attempt, "kind": "red_team", "enqueued_at": iso(now), "title": task["title"],
    }
    state["budget"]["tasks_enqueued_today"] = int(state["budget"].get("tasks_enqueued_today") or 0) + 1
    state["last_task_id"] = task_id
    state.setdefault("allocated_ids", []).append(task_id)
    state["allocated_ids"] = state["allocated_ids"][-200:]
    state["last_tick"] = {"at": iso(now), "action": "enqueue_red_team",
                          "note": f"{task_id} S0_red_team {version} attempt={attempt}"}
    if dry_run:
        return {"action": "dry_run_enqueue", "note": state["last_tick"]["note"], "task": task}
    append_plan_block(state, task)
    save_state(state)
    try:
        enqueue_task(task)
    except Exception as e:
        state["last_error"] = {"at": iso(now), "stage": "S0_red_team", "task_id": task_id,
                               "reason": f"enqueue failed: {e}"}
        save_state(state)
        return {"action": "error", "note": f"enqueue failed ({e}); 下次 tick 补发 {task_id}"}
    return {"action": "enqueued", "note": state["last_tick"]["note"]}


def tick_run(dry_run=False, now=None):
    """tick 主体（调用方负责加锁）。秒级返回。"""
    now = now or datetime.now()
    state = read_state()
    if state is None:
        return {"action": "error", "note": "state.json 不可读（含 .bak 失败）→ 不新建，exit"}
    cfg = state.setdefault("config", {})
    for k, v in DEFAULT_CONFIG.items():
        cfg.setdefault(k, v)

    if state.get("paused") or state.get("status") in ("paused", "stopped", "awaiting_user"):
        return {"action": "skip", "note": f"paused/status={state.get('status')} ({state.get('pause_reason') or ''})"}
    if PAUSED_FILE.exists():
        return {"action": "skip", "note": "PAUSED sentinel exists"}
    if not in_active_hours(now, cfg):
        return {"action": "skip", "note": f"outside active_hours {cfg.get('active_hours')}"}

    rollover_budget(state, now)
    free_gb = shutil.disk_usage(str(REPO)).free / (1024 ** 3)
    if free_gb < float(cfg.get("min_free_disk_gb", 3)):
        notify(state, "disk_low",
               f"[GTL] 磁盘空闲 {free_gb:.1f} GiB < {cfg.get('min_free_disk_gb')} GiB，tick 不再入队", dry_run)
        return {"action": "skip", "note": f"disk low ({free_gb:.1f} GiB)", "mutated": True}

    if not state.get("inflight"):
        tid = adopt_orphan_inflight(state)
        if tid:
            state["last_tick"] = {"at": iso(now), "action": "adopt_inflight", "note": tid}
            if not dry_run:
                save_state(state)
            return {"action": "wait", "note": f"adopted orphan inflight task {tid}"}

    if state.get("inflight"):
        res = reconcile_inflight(state, now, dry_run)
        if not dry_run and (res.get("mutated") or res["action"] != "wait"):
            save_state(state)
        if res["action"] in ("wait", "halted", "re-enqueued"):
            return res
        # advanced / retry_ready → 继续走到 enqueue（同一 tick 至多 enqueue 1 个）

    if state.get("status") == "stop_loss_review":
        rt = state["red_team"]
        if rt.get("active") and rt.get("status") in ("pending", "retry_ready"):
            return enqueue_red_team(state, now, dry_run)
        return {"action": "skip", "note": "stop_loss_review waiting"}
    if state.get("status") != "active":
        return {"action": "skip", "note": f"status={state.get('status')}"}

    stage_key = state.get("current_stage")
    if not stage_key or stage_key not in state.get("stages", {}):
        return {"action": "skip", "note": f"no current_stage ({stage_key})"}
    st = state["stages"][stage_key]
    if st.get("status") in ("pass", "skipped", "enqueued"):
        return {"action": "skip", "note": f"stage {stage_key} status={st.get('status')} inconsistent; wait"}

    b = state["budget"]
    if int(b.get("tasks_enqueued_today") or 0) >= int(cfg.get("daily_max_stage_tasks", 12)):
        return {"action": "skip", "note": "daily stage-task budget reached"}
    if float(b.get("wall_min_today") or 0) >= float(cfg.get("daily_time_budget_min", 360)):
        return {"action": "skip", "note": "daily wall-time budget reached"}
    if stage_key == "S1_market" and is_version_start(state):
        if int(b.get("versions_released_today") or 0) >= int(cfg.get("daily_max_versions", 1)):
            return {"action": "skip", "note": "daily version budget reached"}
        if int(b.get("versions_released_week") or 0) >= int(cfg.get("weekly_max_versions", 5)):
            return {"action": "skip", "note": "weekly version budget reached"}

    return enqueue_stage(state, stage_key, now, dry_run)


def cmd_tick(args):
    dry = bool(getattr(args, "dry_run", False))
    with TickLock(blocking=False) as got:
        if not got:
            print("[GTL] tick: lock busy（另一个 tick 在跑）→ exit 0")
            return 0
        t0 = time.time()
        try:
            res = tick_run(dry_run=dry)
        except Exception as e:  # tick 自身异常：写日志 exit 0，不新建/不猜
            print(f"[GTL] tick ERROR: {type(e).__name__}: {e}")
            return 0
        dt = time.time() - t0
        tag = "DRY-RUN " if dry else ""
        if res.get("task") is not None and dry:
            print(f"[GTL] {tag}tick → {res['action']}: {res['note']}")
            print(json.dumps(res["task"], ensure_ascii=False, indent=2))
        else:
            print(f"[GTL] {tag}tick → {res['action']}: {res.get('note', '')} ({dt:.2f}s)")
        return 0


# --------------------------------------------------------------------------
# finalize（S8 exec；确定性、不耗 LLM）
# --------------------------------------------------------------------------

def read_artifact_json(adir, name):
    p = adir / name
    if not p.is_file():
        return None
    data = read_json(p)
    return data if isinstance(data, dict) else None


def extract_qa(s5):
    qa = dict(s5.get("qa") or {}) if isinstance(s5, dict) else {}
    verdict = qa.get("verdict") or ("PASS" if gate_file_passed(s5) else "REJECT")
    p0 = qa.get("p0", s5.get("p0"))
    p1 = qa.get("p1", s5.get("p1"))
    smoke = qa.get("smoke_checks", s5.get("smoke_checks"))
    return {
        "verdict": str(verdict).upper() if verdict is not None else None,
        "p0": int(p0) if isinstance(p0, (int, float)) and not isinstance(p0, bool) else p0,
        "p1": int(p1) if isinstance(p1, (int, float)) and not isinstance(p1, bool) else p1,
        "smoke_checks": smoke,
    }


def extract_art(s6):
    art = dict(s6.get("art_review") or {}) if isinstance(s6, dict) else {}
    verdict = art.get("verdict") or (s6.get("verdict") if isinstance(s6, dict) else None)
    score = _num(art.get("score", s6.get("score") if isinstance(s6, dict) else None))
    p0 = art.get("p0", s6.get("p0") if isinstance(s6, dict) else None)
    return {
        "score": score,
        "verdict": str(verdict).upper() if verdict else None,
        "p0": p0,
    }


def extract_perf(s5, vm):
    p = {}
    for src in ((vm or {}).get("perf"), (s5 or {}).get("perf")):
        if isinstance(src, dict):
            for k, v in src.items():
                if v is not None and k not in p:
                    p[k] = v
    return {
        "fps_avg": _num(p.get("fps_avg", p.get("avg_fps"))),
        "p95_ms": _num(p.get("p95_ms", p.get("frame_ms_p95"))),
        "dc_max": p.get("dc_max"),
        "loadavg": p.get("loadavg"),
    }


def extract_experience(s7, vm):
    exp = None
    for src in (s7 or {}, vm or {}):
        if isinstance(src.get("experience"), dict):
            exp = src["experience"]
            break
    if not exp:
        return {"total": None, "dims": {}, "delta_vs_prev": None}
    total = _num(exp.get("total"))
    dims = exp.get("dims") if isinstance(exp.get("dims"), dict) else {}
    dims = {k: _num(v) for k, v in dims.items()}
    delta = _num(exp.get("delta_vs_prev"))
    if total is None and dims and all(v is not None for v in dims.values()):
        # 未给总分但有 6 维 → 用冻结权重算（保留 1 位）
        w = DEFAULT_CONFIG["experience_weights"]
        if all(k in dims for k in w):
            total = round(sum(w[k] * dims[k] for k in w), 1)
    return {"total": total, "dims": dims, "delta_vs_prev": delta}


def extract_idea(s2):
    if not isinstance(s2, dict):
        return None
    idea = s2.get("idea") or s2.get("top_idea")
    if not isinstance(idea, dict):
        return None
    out = {"id": idea.get("id")}
    total = 0.0
    ok = True
    for k in ("novelty", "depth", "clarity", "feasibility", "audience"):
        v = _num(idea.get(k))
        out[k] = int(v) if v is not None and v == int(v) else v
        if v is None:
            ok = False
        else:
            total += v
    out["total"] = _num(idea.get("total")) or (total if ok else None)
    if out["total"] is not None and out["total"] == int(out["total"]):
        out["total"] = int(out["total"])
    return out


def extract_next_hypothesis(s7, vm, s2):
    for src in (s7 or {}, vm or {}):
        v = src.get("next_hypothesis")
        if isinstance(v, str) and v.strip():
            return v.strip()
    if isinstance(s2, dict):
        for k in ("next_hypothesis", "next_hypothesis_after"):
            v = s2.get(k)
            if isinstance(v, str) and v.strip():
                return v.strip()
    return ""


def collect_media(adir_rel, adir):
    shots = adir / "shots"
    before, after = [], []
    gif = mp4 = None
    if shots.is_dir():
        for p in sorted(shots.iterdir()):
            if not p.is_file() or p.stat().st_size <= 0:
                continue
            n = p.name.lower()
            rel = f"../../{adir_rel}/shots/{p.name}"
            suf = p.suffix.lower()
            if suf in (".png", ".jpg", ".jpeg", ".webp"):
                if n.startswith("before"):
                    before.append(rel)
                elif n.startswith("after"):
                    after.append(rel)
            elif suf == ".gif" and gif is None:
                gif = rel
            elif suf == ".mp4" and mp4 is None:
                mp4 = rel
    return {"before": before[:3], "after": after[:3], "gif": gif, "mp4": mp4}


def compute_gates_pass(s5, s6, qa, art, perf, visual_delta, cfg):
    qa_gate = gate_file_passed(s5)
    p0 = qa.get("p0")
    avg = perf.get("fps_avg")
    p95 = perf.get("p95_ms")
    perf_ok = (avg is not None and p95 is not None
               and avg >= float(cfg.get("perf_avg_min", 30.0))
               and p95 <= float(cfg.get("perf_p95_limit_ms", 33.33)))
    regression_ok = s5.get("regression", True) is not False if isinstance(s5, dict) else False
    if visual_delta:
        art_ok = (gate_file_passed(s6)
                  and art.get("verdict") in ("APPROVE", "CONCERNS")
                  and art.get("score") is not None
                  and art.get("score") >= float(cfg.get("art_score_min", 7.0))
                  and art.get("p0") in (0, None))
    else:
        art_ok = True
    return bool(qa_gate and p0 == 0 and perf_ok and regression_ok and art_ok)


def recompute_streak(entries, reset_index=0):
    """从 versions 历史尾部重算连续非正反馈数；pivot 后从 streak_reset_index 起算。"""
    streak = 0
    start = max(0, int(reset_index or 0))
    for e in reversed(entries[start:]):
        if e.get("kind") == "baseline":
            break
        if e.get("effective_verdict") == "positive":
            break
        streak += 1
    return streak


def _fmt_delta(d):
    if d is None:
        return "—"
    return f"{d:+.1f}" if isinstance(d, (int, float)) else str(d)


def render_version_md(entry, prev_ver, gates_pass, g9_ok, baseline=True):
    exp = entry.get("experience") or {}
    dims = exp.get("dims") or {}
    perf = entry.get("perf") or {}
    qa = entry.get("qa") or {}
    art = entry.get("art_review") or {}
    idea = entry.get("idea") or {}
    lines = [
        f"# {entry['version']} · {entry.get('one_line') or '（无一句话变更）'}",
        "",
        f"- 日期：{entry.get('date')} · 上一版：{prev_ver or '—'} · 类型：{entry.get('kind')}",
        f"- 主假设：{(entry.get('hypothesis') or {}).get('one_line') or '—'}"
        f"（id={((entry.get('hypothesis') or {}).get('id')) or '—'}）",
        f"- 一句话变更（玩家语言）：{entry.get('one_line') or '（缺失）'}",
        f"- 用户可感知 delta：{'是' if entry.get('perceivable_delta') else '否'} · "
        f"判定：{entry.get('verdict')}（effective={entry.get('effective_verdict')}）"
        f" · 体验分 Δ {_fmt_delta(exp.get('delta_vs_prev'))}",
        f"- gates_pass={gates_pass} · g9_ok={g9_ok} · commit={entry.get('commit') or '—'}",
        "",
        "## 效果对比（同机位 / 同场景）",
        "",
    ]
    media = entry.get("media") or {}
    before = media.get("before") or []
    after = media.get("after") or []
    shot_rel = lambda p: os.path.relpath(str(REPO / p), str(GT_DIR / "versions" / entry["version"]))  # noqa: E731
    if before or after:
        lines += ["| 之前 | 之后 |", "| --- | --- |"]
        for i in range(max(len(before), len(after))):
            b = f"![before]({shot_rel(before[i])})" if i < len(before) else "（待补图）"
            a = f"![after]({shot_rel(after[i])})" if i < len(after) else "（待补图）"
            lines.append(f"| {b} | {a} |")
    else:
        lines.append("（本版无 before/after 截图证据 → 若 perceivable_delta 为真需要补）")
    if media.get("gif"):
        lines.append(f"- GIF：`{media['gif']}`")
    if media.get("mp4"):
        lines.append(f"- MP4：`{media['mp4']}`")
    lines += [
        "",
        "## 指标 before → after",
        "",
        "| 指标 | 本版 | Δ | 来源 |",
        "| --- | ---: | ---: | --- |",
        f"| 体验分（0–10） | {exp.get('total') if exp.get('total') is not None else '—'} | "
        f"{_fmt_delta(exp.get('delta_vs_prev'))} | S7_player_review.json |",
        f"| 六维 fun/clarity/novelty/depth/polish/replay | "
        f"{dims.get('fun', '—')}/{dims.get('clarity', '—')}/{dims.get('novelty', '—')}/"
        f"{dims.get('depth', '—')}/{dims.get('polish', '—')}/{dims.get('replay', '—')} | — | S7 |",
        f"| idea N/D/C/F/A | {idea.get('novelty', '—')}/{idea.get('depth', '—')}/{idea.get('clarity', '—')}/"
        f"{idea.get('feasibility', '—')}/{idea.get('audience', '—')} = {idea.get('total', '—')} | — | S2_design.json |",
        f"| FPS avg / P95 / dc max | {perf.get('fps_avg', '—')} / {perf.get('p95_ms', '—')} / "
        f"{perf.get('dc_max', '—')} | — | perf |",
        f"| QA verdict / P0 / P1 / smoke | {qa.get('verdict', '—')} / {qa.get('p0', '—')} / "
        f"{qa.get('p1', '—')} / {qa.get('smoke_checks', '—')} | — | S5_qa.json |",
        f"| 美术复评（分 / verdict） | {art.get('score', '—')} / {art.get('verdict', '—')} | — | S6_art_review.json |",
        f"| 用户裁定 | {entry.get('user_verdict') or '未评'} | — | user_verdict |",
        "",
        "## 下一版假设",
        "",
        f"- {entry.get('next_hypothesis') or '（缺失）'}",
        "",
        "## 证据与链接",
        "",
        f"- QA：`{entry.get('links', {}).get('qa', '—')}` · 美术复评：`{entry.get('links', {}).get('art_review', '—')}`"
        f" · 调研：`{entry.get('links', {}).get('s1', '—')}`",
        "",
    ]
    return "\n".join(lines)


def render_versions_md(vj):
    lines = [
        "# 版本记录 · VERSIONS",
        "",
        f"> 数据源：`versions.json`（唯一） · 看板：`versions.html` · loop: `{vj.get('loop_id', '—')}` · "
        f"项目：`{vj.get('project', '—')}`（{vj.get('category_label', '—')}）",
        "",
        "| 版本 | 日期 | 类型 | 判定 | 体验分 | Δ | 一句话变更 | 用户裁定 |",
        "| --- | --- | --- | --- | ---: | ---: | --- | --- |",
    ]
    vs = [v for v in vj.get("versions") or []]
    if not vs:
        lines.append("| — | — | — | — | — | — | 尚未发布任何版本 | — |")
    for e in reversed(vs):
        exp = e.get("experience") or {}
        lines.append(
            f"| {e.get('version')} | {e.get('date', '—')} | {e.get('kind', '—')} | "
            f"{e.get('effective_verdict') or e.get('verdict', '—')} | "
            f"{exp.get('total') if exp.get('total') is not None else '—'} | "
            f"{_fmt_delta(exp.get('delta_vs_prev'))} | {(e.get('one_line') or '—').replace('|', '/')} | "
            f"{e.get('user_verdict') or '—'} |"
        )
    sl = vj.get("stop_loss") or {}
    lines += ["", f"止损状态：连续无改进 streak = {sl.get('no_improve_streak', 0)}/{sl.get('threshold', 2)}"
                  f" · status={sl.get('status', 'ok')} · iterate_count={sl.get('iterate_count', 0)}", ""]
    return "\n".join(lines)


def update_backlog(doc_dir, ver, next_backlog, next_hyp, today):
    path = doc_dir / "backlog.md"
    if not path.exists():
        write_text_atomic(path, "# TODO / Backlog · Game Team Loop\n\n> 每版复盘追加；append-only。\n")
    items = next_backlog if isinstance(next_backlog, list) else []
    lines = [f"\n## {ver} 复盘追加（{today}）", f"- 下一版假设：{next_hyp or '（未填写）'}"]
    for it in items:
        if isinstance(it, dict):
            it = it.get("title") or it.get("one_line") or json.dumps(it, ensure_ascii=False)
        lines.append(f"- [ ] {it}")
    text = path.read_text(encoding="utf-8")
    if f"## {ver} 复盘追加" in text:
        return
    write_text_atomic(path, text.rstrip("\n") + "\n" + "\n".join(lines) + "\n")


def build_dashboard_data(state, vj):
    data = dict(vj)
    sl = (vj.get("stop_loss") or {})
    data["loop_state"] = {
        "loop_id": state.get("loop_id"),
        "project": state.get("project"),
        "category_label": state.get("category_label"),
        "status": state.get("status"),
        "paused": state.get("paused"),
        "pause_reason": state.get("pause_reason"),
        "current_version": state.get("current_version"),
        "current_stage": state.get("current_stage"),
        "no_improve_streak": sl.get("no_improve_streak", (state.get("stop_loss") or {}).get("no_improve_streak", 0)),
        "threshold": sl.get("threshold", state["config"].get("no_improve_threshold", 2)),
        "iterate_count": (state.get("stop_loss") or {}).get("iterate_count", 0),
        "red_team": state.get("red_team"),
        "backlog": (state.get("backlog") or [])[:5],
        "updated_at": state.get("updated_at"),
        "config": {
            "experience_delta_threshold": state["config"].get("experience_delta_threshold", 0.5),
            "art_score_min": state["config"].get("art_score_min", 7.0),
            "perf_p95_limit_ms": state["config"].get("perf_p95_limit_ms", 33.33),
            "perf_avg_min": state["config"].get("perf_avg_min", 30.0),
        },
    }
    return data


def render_versions_html(state, vj=None):
    vj = vj if vj is not None else read_versions()
    tpl_path = VERSIONS_TPL
    if not tpl_path.exists():
        tpl_path = GT_DIR / "versions.html"
        if not tpl_path.exists():
            return False
    tpl = tpl_path.read_text(encoding="utf-8")
    data = build_dashboard_data(state, vj)
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    if "__GTL_DATA__" in tpl:
        html = tpl.replace("__GTL_DATA__", blob)
    else:
        html = re.sub(
            r'(<script type="application/json" id="gtl-versions-data">).*?(</script>)',
            lambda m: m.group(1) + blob + m.group(2), tpl, count=1, flags=re.S)
    write_text_atomic(VERSIONS_HTML, html)
    return True


def cmd_finalize(args):
    with TickLock(blocking=True) as got:
        if not got:
            print("[GTL] finalize: lock busy")
            return 1
        state = read_state()
        if state is None:
            print("[GTL] finalize: state.json unreadable")
            return 1
        now = datetime.now()
        cfg = state["config"]
        inflight = state.get("inflight") or {}
        ver = getattr(args, "finalize_version", None) or inflight.get("version") or state.get("current_version")
        project = state["project"]
        adir_rel = f"{project}/docs/team/{ver}"
        adir = REPO / adir_rel
        vj = read_versions()
        entries = vj.setdefault("versions", [])
        existing = next((e for e in entries if e.get("version") == ver), None)
        if existing:
            print(f"[GTL] finalize: {ver} 已发布（幂等跳过）")
            print(render_finalize_summary(existing, state))
            return 0

        s2 = read_artifact_json(adir, "S2_design.json") or {}
        s5 = read_artifact_json(adir, "S5_qa.json") or {}
        s6 = read_artifact_json(adir, "S6_art_review.json") or {}
        s7 = read_artifact_json(adir, "S7_player_review.json") or {}
        vm = read_artifact_json(adir, "version-metrics.json") or {}

        # 1) baseline experience 回填（仅首次；append-only）
        base_entry = next((e for e in entries if e.get("kind") == "baseline"), None)
        baseline_exp = s7.get("baseline_experience") or vm.get("baseline_experience")
        if base_entry is not None and isinstance(baseline_exp, dict):
            bexp = base_entry.setdefault("experience", {"total": None, "dims": {}, "delta_vs_prev": None})
            if bexp.get("total") is None and baseline_exp is not None:
                bt = baseline_exp.get("total") if isinstance(baseline_exp, dict) else _num(baseline_exp)
                if bt is None and isinstance(baseline_exp, dict) and baseline_exp.get("dims"):
                    w = cfg.get("experience_weights") or DEFAULT_CONFIG["experience_weights"]
                    dims = {k: _num(v) for k, v in baseline_exp["dims"].items()}
                    if all(k in dims and dims[k] is not None for k in w):
                        bt = round(sum(w[k] * dims[k] for k in w), 1)
                if bt is not None:
                    bexp["total"] = _num(bt)
                    if isinstance(baseline_exp, dict) and isinstance(baseline_exp.get("dims"), dict):
                        bexp["dims"] = {k: _num(v) for k, v in baseline_exp["dims"].items()}

        visual_delta = extract_visual_delta(s2) if s2 else bool(state["flags"].get("visual_delta", True))
        qa = extract_qa(s5)
        art = extract_art(s6)
        perf = extract_perf(s5, vm)
        experience = extract_experience(s7, vm)
        delta = experience.get("delta_vs_prev")
        prev_entry = next((e for e in reversed(entries) if e is not base_entry), None) if entries else None
        prev_ver = prev_entry.get("version") if prev_entry else (base_entry or {}).get("version")
        if delta is None and experience.get("total") is not None:
            prev_total = None
            if prev_entry is not None:
                prev_total = _num((prev_entry.get("experience") or {}).get("total"))
            if prev_total is None and base_entry is not None:
                prev_total = _num((base_entry.get("experience") or {}).get("total"))
            if prev_total is not None:
                delta = round(experience["total"] - prev_total, 2)
                experience["delta_vs_prev"] = delta

        perceivable = bool(s7.get("perceivable_delta", vm.get("perceivable_delta", False)))
        one_line = str(s7.get("one_line_change") or vm.get("one_line_change")
                       or s7.get("one_line") or "").strip()
        next_hyp = extract_next_hypothesis(s7, vm, s2)
        next_backlog = s7.get("next_backlog") or vm.get("next_backlog") or []
        idea = extract_idea(s2)
        media = collect_media(adir_rel, adir)
        gates_pass = compute_gates_pass(s5, s6, qa, art, perf, visual_delta, cfg)
        media_ok = (len(media["before"]) > 0 and len(media["after"]) > 0) or bool(media["gif"])
        g9_ok = bool(perceivable and one_line and media_ok and gates_pass and next_hyp)
        kind = "minor" if g9_ok else "internal"
        thr = float(cfg.get("experience_delta_threshold", 0.5))
        if (not gates_pass) or (delta is not None and delta <= -thr):
            auto_verdict = "negative"
        elif g9_ok and delta is not None and delta >= thr:
            auto_verdict = "positive"
        else:
            auto_verdict = "flat"
        effective = auto_verdict

        def link(name):
            rel = f"{adir_rel}/{name}"
            return rel if (REPO / rel).exists() else None

        hypothesis = state.get("hypothesis") if isinstance(state.get("hypothesis"), dict) else {}
        entry = {
            "version": ver,
            "kind": kind,
            "date": now.strftime("%Y-%m-%d"),
            "one_line": one_line,
            "perceivable_delta": perceivable,
            "verdict": auto_verdict,
            "effective_verdict": effective,
            "experience": experience,
            "idea": idea,
            "perf": perf,
            "qa": qa,
            "art_review": art,
            "media": media,
            "next_hypothesis": next_hyp,
            "user_verdict": None,
            "user_note": None,
            "commit": inflight.get("git_commit"),
            "task_id": inflight.get("task_id"),
            "visual_delta": visual_delta,
            "gates_pass": gates_pass,
            "g9_ok": g9_ok,
            "prev_version": prev_ver,
            "hypothesis": {"id": hypothesis.get("id"), "one_line": hypothesis.get("one_line")},
            "links": {
                "version_md": f"versions/{ver}/VERSION.md",
                "metrics": f"versions/{ver}/metrics.json",
                "qa": link("S5_qa.md"),
                "art_review": link("S6_art_review.md"),
                "s1": link("S1_market.md"),
                "s2": link("S2_design.md"),
                "s7": link("S7_player_review.md"),
            },
            "changed_by_role": s7.get("changed_by_role") or {},
            "next_backlog": next_backlog,
        }
        entries.append(entry)
        reset_index = int((vj.get("stop_loss") or {}).get("streak_reset_index", 0) or 0)
        streak = recompute_streak(entries, reset_index)
        threshold = int(cfg.get("no_improve_threshold", 2))
        triggered = streak >= threshold
        sl_state = state.setdefault("stop_loss", {})
        sl_state["no_improve_streak"] = streak
        sl_state["threshold"] = threshold
        sl_state["status"] = "triggered" if triggered else "ok"
        sl_state["awaiting_user"] = False
        vj["schema"] = 1
        vj["loop_id"] = state.get("loop_id")
        vj["project"] = project
        vj["category_label"] = state.get("category_label")
        vj["updated_at"] = iso(now)
        vj["stop_loss"] = {
            "no_improve_streak": streak, "threshold": threshold,
            "status": "triggered" if triggered else "ok",
            "iterate_count": sl_state.get("iterate_count", 0),
            "pivot_count": sl_state.get("pivot_count", 0),
            "streak_reset_index": reset_index,
        }
        write_json_atomic(VERSIONS_FILE, vj)

        vdir = GT_DIR / "versions" / ver
        vdir.mkdir(parents=True, exist_ok=True)
        metrics_obj = dict(entry)
        metrics_obj["gates"] = {
            "visual_delta": visual_delta, "qa_gate_pass": gate_file_passed(s5),
            "art_gate_pass": gate_file_passed(s6), "perf_ok": (perf.get("fps_avg") is not None
            and perf.get("p95_ms") is not None),
        }
        write_json_atomic(vdir / "metrics.json", metrics_obj)
        write_text_atomic(vdir / "VERSION.md", render_version_md(entry, prev_ver, gates_pass, g9_ok))
        write_text_atomic(VERSIONS_MD, render_versions_md(vj))
        if next_backlog or next_hyp:
            update_backlog(GT_DIR, ver, next_backlog, next_hyp, now.strftime("%Y-%m-%d"))

        # 2) state 推进（version 前进；触发止损则进 stop_loss_review）
        next_ver = bump_minor(ver)
        state.setdefault("history", []).append({
            "version": ver, "kind": kind, "verdict": effective,
            "experience_total": experience.get("total"),
            "delta_vs_prev": experience.get("delta_vs_prev"),
            "streak_after": streak, "released_at": iso(now),
            "task_id": inflight.get("task_id"),
        })
        if kind == "minor":
            state["budget"]["versions_released_today"] = int(state["budget"].get("versions_released_today") or 0) + 1
            state["budget"]["versions_released_week"] = int(state["budget"].get("versions_released_week") or 0) + 1
        state["metrics"].setdefault("versions", {})[ver] = {"experience": experience, "verdict": effective}
        state["last_finalize"] = {
            "version": ver, "task_id": inflight.get("task_id"), "at": iso(now),
            "kind": kind, "verdict": effective, "streak": streak,
        }
        state["current_version"] = next_ver
        keep_iterate = bool(state["flags"].get("iterate_required"))
        state["flags"] = {
            "visual_delta": None, "art_skipped": False,
            "needs_human": bool(triggered or not gates_pass),
            "iterate_required": keep_iterate, "fix_context": None,
        }
        state["stages"] = new_stage_entries(project, next_ver)
        state["stage_order"] = STAGE_ORDER
        state["current_stage"] = "S1_market"
        state["version_root_task"] = None
        if triggered:
            state["status"] = "stop_loss_review"
            state["paused"] = False
            state["version_state"] = "stop_loss_review"
            state["red_team"] = {
                "active": True, "task_id": None, "last_version": ver, "status": "pending",
                "attempt": 0, "gate_file": f"{project}/docs/team/{ver}/S0_red_team.json",
            }
            notify(state, f"stop_loss:{ver}",
                   f"[GTL] 连续 {streak} 版非正反馈（阈值 {threshold}）→ 自动暂停开新版本并启动红队审计（{ver}），"
                   "完成后等用户 pivot / iterate / stop。", dry_run=False)
        else:
            state["red_team"] = {"active": False, "task_id": None, "last_version": None,
                                 "status": "idle", "attempt": 0, "gate_file": None}
            state["version_state"] = "in_progress"
            if not gates_pass:
                state["status"] = "paused"
                state["paused"] = True
                state["pause_reason"] = f"{ver} gates_pass=false → 未发布为 minor，已暂停等人工检查"
                touch_paused(state["pause_reason"])
            else:
                state["status"] = "paused" if state.get("paused") else "active"
        save_state(state)
        render_versions_html(state, vj)
        print(render_finalize_summary(entry, state))
        return 0


def render_finalize_summary(entry, state):
    exp = entry.get("experience") or {}
    sl = state.get("stop_loss") or {}
    lines = [
        f"[GTL finalize] {entry.get('version')} · kind={entry.get('kind')} · verdict={entry.get('effective_verdict')}",
        f"一句话变更：{entry.get('one_line') or '（缺失）'}",
        f"体验分：{exp.get('total')}（Δ {_fmt_delta(exp.get('delta_vs_prev'))}） · "
        f"perceivable_delta={entry.get('perceivable_delta')} · gates_pass={entry.get('gates_pass')} · g9_ok={entry.get('g9_ok')}",
        f"止损 streak：{sl.get('no_improve_streak', 0)}/{sl.get('threshold', 2)} · status={sl.get('status')} · "
        f"当前版本→ {state.get('current_version')}（{state.get('status')}）",
        f"下一版假设：{entry.get('next_hypothesis') or '（缺失）'}",
        "看板：docs/game-team/versions.html · 数据：docs/game-team/versions.json · "
        f"版本条目：docs/game-team/versions/{entry.get('version')}/VERSION.md",
    ]
    return "\n".join(lines)


# --------------------------------------------------------------------------
# 人工命令
# --------------------------------------------------------------------------

def cmd_init(args):
    if STATE_FILE.exists() and not args.force:
        print(f"[GTL] init: {STATE_FILE} 已存在（--force 才覆盖）")
        return 1
    now = now_iso()
    project = args.project
    if not project:
        print("[GTL] --init 需要 --project <项目目录>")
        return 1
    if not (REPO / project).is_dir():
        print(f"[GTL] --init: 项目目录不存在 {REPO / project}")
        return 1
    version = args.init_version or "v0.1.0"
    loop_id = f"GTL-{datetime.now().strftime('%Y%m%d')}-{datetime.now().strftime('%H%M%S')}"
    baseline = load_baseline(project)
    if args.baseline_smoke is not None:
        baseline["smoke_checks"] = args.baseline_smoke
    backlog = []
    if args.backlog:
        for item in args.backlog.split(";"):
            parts = [x.strip() for x in item.split("|")]
            if len(parts) >= 2:
                backlog.append({"id": parts[0], "title": parts[1],
                                "score": int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else None,
                                "status": "open"})
    state = {
        "schema": 1,
        "loop_id": loop_id,
        "project": project,
        "category": args.category or "",
        "category_label": args.category_label or args.category or project,
        "status": "paused",
        "paused": True,
        "pause_reason": "init：待人工 --resume 启动",
        "created_at": now,
        "updated_at": now,
        "baseline_version": "v0.0.0",
        "current_version": version,
        "version_kind": "minor",
        "version_state": "in_progress",
        "stage_order": STAGE_ORDER,
        "current_stage": "S1_market",
        "stages": new_stage_entries(project, version),
        "hypothesis": {"id": None, "one_line": "", "acceptance": [], "kill_criteria": []},
        "flags": {"visual_delta": None, "art_skipped": False, "needs_human": False,
                  "iterate_required": False, "fix_context": None},
        "red_team": {"active": False, "task_id": None, "last_version": None,
                     "status": "idle", "attempt": 0, "gate_file": None},
        "backlog": backlog,
        "metrics": {"baseline": baseline, "versions": {}},
        "stop_loss": {"no_improve_streak": 0, "threshold": DEFAULT_CONFIG["no_improve_threshold"],
                      "status": "ok", "iterate_count": 0, "pivot_count": 0, "awaiting_user": False},
        "budget": {
            "day": datetime.now().strftime("%Y-%m-%d"),
            "tasks_enqueued_today": 0, "versions_released_today": 0,
            "week": _iso_week(datetime.now()), "versions_released_week": 0,
            "consecutive_task_failures": 0, "wall_min_today": 0,
        },
        "inflight": None,
        "incidents": [],
        "history": [],
        "allocated_ids": [],
        "notified": {},
        "last_tick": {"at": None, "action": "none", "note": ""},
        "config": dict(DEFAULT_CONFIG),
    }
    GT_DIR.mkdir(parents=True, exist_ok=True)
    # versions.json（基线 + 空主序列）
    vj = {
        "schema": 1, "loop_id": loop_id, "project": project,
        "category_label": state["category_label"], "updated_at": now,
        "stop_loss": {"no_improve_streak": 0, "threshold": DEFAULT_CONFIG["no_improve_threshold"],
                      "status": "ok", "iterate_count": 0},
        "versions": [baseline_entry(state)],
    }
    write_json_atomic(VERSIONS_FILE, vj)
    write_text_atomic(VERSIONS_MD, render_versions_md(vj))
    if not BACKLOG_FILE.exists():
        write_text_atomic(BACKLOG_FILE, (
            f"# TODO / Backlog · {state['category_label']}（{project}）\n\n"
            "> 每次 S7 复盘由 finalize 追加（append-only）。\n\n"
            + "".join(f"- [ ] {b['id']} {b['title']}（{b['score']}）\n" for b in backlog)
        ))
    if not TASTE_FILE.exists():
        write_text_atomic(TASTE_FILE, read_template("taste-rejections.template.md") or
                          "# 已否决方案清单（taste rejections）\n\n> append-only：日期 / 版本 / 方案 / 原因+证据 / 保留替代 / 重审条件\n\n")
    plan_path = REPO / DEFAULT_CONFIG["plan_file"]
    if not plan_path.exists():
        write_text_atomic(plan_path, (
            "# 任务规划 · 持续迭代游戏团队（Game Team Loop）\n\n"
            "> 本文件专放 `tools/game_team_loop.py tick` 生成的 GTL stage 任务记录；"
            "`task_dispatcher.update_plan` 按 `## T-...` 块更新状态。\n\n"
            "## 进行中\n\n## 队列\n\n## 已完成\n"
        ))
    save_state(state)
    clear_paused()
    render_versions_html(state, vj)
    print(f"[GTL] init 完成：{loop_id} · project={project} · category={state['category_label']} · "
          f"version={version} · paused=True（人工 --resume 才启动）")
    print(f"[GTL] 已写：{STATE_FILE}、versions.json、versions.html、VERSIONS.md、backlog.md、{DEFAULT_CONFIG['plan_file']}")
    return 0


def _iso_week(now):
    iw = now.isocalendar()
    return f"{iw[0]}-W{iw[1]:02d}"


def read_template(name):
    p = GT_DIR / "templates" / name
    try:
        return p.read_text(encoding="utf-8")
    except OSError:
        return None


def cmd_status(args):
    state = read_state()
    if state is None:
        print("[GTL] state.json 不存在（先 --init）")
        return 1
    if args.json:
        print(json.dumps(state, ensure_ascii=False, indent=2))
        return 0
    sl = state.get("stop_loss") or {}
    b = state.get("budget") or {}
    inf = state.get("inflight")
    print(f"GTL {state.get('loop_id')} · {state.get('project')}（{state.get('category_label')}）")
    print(f"status={state.get('status')} · paused={state.get('paused')} · reason={state.get('pause_reason') or '—'}")
    print(f"version={state.get('current_version')}（{state.get('version_kind')}, {state.get('version_state')}）"
          f" · stage={state.get('current_stage')}"
          f" · attempt={((state.get('stages') or {}).get(state.get('current_stage')) or {}).get('attempt', 0)}")
    if inf:
        print(f"inflight: {inf.get('task_id')} · {inf.get('stage')} · v{inf.get('version')} · "
              f"attempt={inf.get('attempt')} · kind={inf.get('kind')}" + (" · STALLED" if inf.get("stalled") else ""))
    else:
        print("inflight: —")
    print(f"streak={sl.get('no_improve_streak', 0)}/{sl.get('threshold', 2)} · status={sl.get('status')} · "
          f"iterate={sl.get('iterate_count', 0)}/1 · pivot={sl.get('pivot_count', 0)} · "
          f"awaiting_user={sl.get('awaiting_user')}")
    print(f"budget: day={b.get('day')} tasks={b.get('tasks_enqueued_today', 0)}/{state['config'].get('daily_max_stage_tasks')}"
          f" versions_today={b.get('versions_released_today', 0)}/{state['config'].get('daily_max_versions')}"
          f" week={b.get('week')} versions_week={b.get('versions_released_week', 0)}/{state['config'].get('weekly_max_versions')}"
          f" failures={b.get('consecutive_task_failures', 0)} wall_min={b.get('wall_min_today', 0)}")
    stages = state.get("stages") or {}
    print("stages: " + " · ".join(
        f"{k}={stages[k].get('status')}"
        + (f"({(stages[k].get('attempt') or 0)}a/{stages[k].get('fix_round') or 0}f)" if stages[k].get("attempt") or stages[k].get("fix_round") else "")
        for k in STAGE_ORDER if k in stages))
    lt = state.get("last_tick") or {}
    print(f"last_tick: {lt.get('at')} · {lt.get('action')} · {lt.get('note')}")
    return 0


def cmd_pause(args):
    with TickLock(blocking=True):
        state = read_state()
        if state is None:
            print("[GTL] state.json 不存在")
            return 1
        reason = args.reason or "manual --pause"
        state["paused"] = True
        if state.get("status") in ("active", "paused", None):
            state["status"] = "paused"
        state["pause_reason"] = reason
        touch_paused(reason)
        save_state(state)
        print(f"[GTL] paused: {reason}")
        return 0


def cmd_resume(args):
    with TickLock(blocking=True):
        state = read_state()
        if state is None:
            print("[GTL] state.json 不存在")
            return 1
        if state.get("status") == "stopped":
            print("[GTL] stopped 状态不可 resume（需人工 reset/重新 init）")
            return 1
        state["paused"] = False
        if state.get("status") == "paused":
            state["status"] = "active"
        state["pause_reason"] = None
        clear_paused()
        save_state(state)
        print(f"[GTL] resumed: status={state.get('status')} · {state.get('current_version')} {state.get('current_stage')}")
        return 0


def cmd_decide(args):
    with TickLock(blocking=True):
        state = read_state()
        if state is None:
            print("[GTL] state.json 不存在")
            return 1
        decision = args.decide
        sl = state.setdefault("stop_loss", {})
        if state.get("status") not in ("awaiting_user", "stop_loss_review") and not sl.get("awaiting_user"):
            print(f"[GTL] --decide 仅用于止损回合（当前 status={state.get('status')}）")
            return 1
        now = now_iso()
        if decision == "stop":
            state["status"] = "stopped"
            state["paused"] = True
            state["pause_reason"] = f"用户决定 stop：{args.note or ''}".strip()
            sl["status"] = "stopped"
            sl["awaiting_user"] = False
            sl["decided_at"] = now
            sl["decision"] = "stop"
            state["red_team"]["active"] = False
            touch_paused(state["pause_reason"])
            save_state(state)
            print("[GTL] 已 stop：tick 永久 no-op，看板保留")
            return 0
        if decision == "iterate":
            if int(sl.get("iterate_count") or 0) >= 1:
                print("[GTL] iterate 已用过 1 次 → 只允许 pivot 或 stop")
                return 1
            if not (args.hypothesis or "").strip():
                print("[GTL] --decide iterate 必须带 --hypothesis \"新主假设\"")
                return 1
            sl["iterate_count"] = int(sl.get("iterate_count") or 0) + 1
            state["hypothesis"] = {
                "id": f"iterate-{sl['iterate_count']}",
                "one_line": args.hypothesis.strip(),
                "acceptance": [], "kill_criteria": [],
                "source": "user-decide-iterate",
            }
            state["flags"]["iterate_required"] = True
            # streak 不归零（由 versions.json 重算）：再非正反馈立即再次触发止损（此时只许 pivot/stop）
            state["status"] = "active"
            state["paused"] = False
            state["pause_reason"] = None
            sl["status"] = "ok"
            sl["awaiting_user"] = False
            sl["decided_at"] = now
            sl["decision"] = "iterate"
            if args.note:
                sl["note"] = args.note
            state["red_team"]["active"] = False
            state["red_team"]["status"] = "done"
            clear_paused()
            save_state(state)
            vj = read_versions()
            vj.setdefault("stop_loss", {}).update({
                "no_improve_streak": sl.get("no_improve_streak", 0),
                "status": "ok", "iterate_count": sl["iterate_count"],
                "pivot_count": sl.get("pivot_count", 0),
            })
            vj["updated_at"] = now
            write_json_atomic(VERSIONS_FILE, vj)
            print(f"[GTL] iterate #{sl['iterate_count']}：下一版 v{state.get('current_version')} 必须换主假设 → "
                  f"{args.hypothesis.strip()}（streak 保持 {sl.get('no_improve_streak')}，再非正反馈只许 pivot/stop）")
            return 0
        if decision == "pivot":
            sl["pivot_count"] = int(sl.get("pivot_count") or 0) + 1
            sl["no_improve_streak"] = 0
            sl["status"] = "ok"
            sl["awaiting_user"] = False
            sl["decided_at"] = now
            sl["decision"] = "pivot"
            if args.note:
                sl["note"] = args.note
            state["status"] = "active"
            state["paused"] = False
            state["pause_reason"] = None
            state["flags"]["iterate_required"] = False
            if (args.hypothesis or "").strip():
                state["hypothesis"] = {"id": f"pivot-{sl['pivot_count']}",
                                       "one_line": args.hypothesis.strip(),
                                       "acceptance": [], "kill_criteria": [],
                                       "source": "user-decide-pivot"}
            # 重写 versions stop_loss + 清空 state 版本 streak（保持 versions.json 单一数据源一致）
            vj = read_versions()
            vj.setdefault("stop_loss", {})
            vj["stop_loss"].update({"no_improve_streak": 0, "status": "ok",
                                    "pivot_count": sl["pivot_count"], "iterate_count": sl["iterate_count"],
                                    "streak_reset_index": len(vj.get("versions") or [])})
            vj["updated_at"] = now
            write_json_atomic(VERSIONS_FILE, vj)
            state["red_team"]["active"] = False
            state["red_team"]["status"] = "done"
            clear_paused()
            save_state(state)
            render_versions_html(state, vj)
            print(f"[GTL] pivot #{sl['pivot_count']}：streak=0 → {state.get('current_version')} 从 S1_market 开始"
                  + (f"；note={args.note}" if args.note else ""))
            return 0
        print(f"[GTL] 未知 decide: {decision}")
        return 1


def cmd_user_verdict(args):
    ver, verdict = args.user_verdict[0], args.user_verdict[1].lower()
    if verdict not in ("positive", "negative"):
        print("[GTL] --user-verdict 只接受 positive|negative")
        return 1
    with TickLock(blocking=True):
        state = read_state()
        vj = read_versions()
        entry = next((e for e in vj.get("versions", []) if e.get("version") == ver), None)
        if entry is None:
            print(f"[GTL] versions.json 中找不到 {ver}")
            return 1
        entry["user_verdict"] = verdict
        entry["user_note"] = args.note
        entry["user_verdict_at"] = now_iso()
        entry["effective_verdict"] = "positive" if verdict == "positive" else "negative"
        if entry.get("verdict") not in ("baseline",):
            entry["verdict_is_user_overridden"] = True
        reset_index = int((vj.get("stop_loss") or {}).get("streak_reset_index", 0) or 0)
        streak = recompute_streak(vj.get("versions", []), reset_index)
        threshold = int((state or {}).get("config", {}).get("no_improve_threshold", 2))
        vj.setdefault("stop_loss", {})
        vj["stop_loss"]["no_improve_streak"] = streak
        vj["stop_loss"]["threshold"] = threshold
        triggered = streak >= threshold
        vj["stop_loss"]["status"] = "triggered" if triggered else "ok"
        vj["updated_at"] = now_iso()
        write_json_atomic(VERSIONS_FILE, vj)
        if state is not None:
            sl = state.setdefault("stop_loss", {})
            sl["no_improve_streak"] = streak
            sl["threshold"] = threshold
            if triggered and state.get("status") == "active":
                latest = (vj.get("versions") or [{}])[-1].get("version")
                state["status"] = "stop_loss_review"
                state["paused"] = False
                state["version_state"] = "stop_loss_review"
                state["red_team"] = {
                    "active": True, "task_id": None, "last_version": latest, "status": "pending",
                    "attempt": 0, "gate_file": f"{state.get('project')}/docs/team/{latest}/S0_red_team.json",
                }
                sl["status"] = "triggered"
            save_state(state)
            render_versions_html(state, vj)
        print(f"[GTL] user-verdict {ver}={verdict} → effective_verdict={entry['effective_verdict']}; "
              f"streak={streak}/{threshold}" + ("（已触发止损回合：下次 tick 入队红队）" if triggered else ""))
        return 0


def cmd_abandon_version(args):
    with TickLock(blocking=True):
        state = read_state()
        if state is None:
            print("[GTL] state.json 不存在")
            return 1
        old = state.get("current_version")
        reason = args.reason or "manual --abandon-version"
        nxt = bump_minor(old)
        state["incidents"].append({"at": now_iso(), "type": "abandon_version", "version": old,
                                   "reason": reason, "next_version": nxt})
        state["history"].append({"version": old, "kind": "abandoned", "verdict": "abandoned",
                                 "reason": reason, "at": now_iso()})
        state["current_version"] = nxt
        state["version_state"] = "in_progress"
        if state.get("inflight"):
            inf = state["inflight"]
            state["incidents"].append({"at": now_iso(), "type": "inflight_orphaned",
                                       "task_id": inf.get("task_id"), "note": "abandon-version 时仍有 in-flight"})
        state["inflight"] = None
        state["stages"] = new_stage_entries(state["project"], nxt)
        state["stage_order"] = STAGE_ORDER
        state["current_stage"] = "S1_market"
        state["version_root_task"] = None
        state["flags"] = {"visual_delta": None, "art_skipped": False, "needs_human": False,
                          "iterate_required": False, "fix_context": None}
        state["status"] = "paused" if state.get("paused") else "active"
        save_state(state)
        print(f"[GTL] 已放弃 {old}（{reason}）→ 下一版 {nxt}（status={state['status']}）")
        return 0


def cmd_reset_budget(args):
    with TickLock(blocking=True):
        state = read_state()
        if state is None:
            print("[GTL] state.json 不存在")
            return 1
        b = state.setdefault("budget", {})
        b["tasks_enqueued_today"] = 0
        b["versions_released_today"] = 0
        b["wall_min_today"] = 0
        save_state(state)
        print(f"[GTL] 今日预算已重置：day={b.get('day')} tasks=0 versions=0 wall_min=0")
        return 0


def cmd_digest(args):
    state = read_state()
    if state is None:
        print("[GTL] state.json 不存在")
        return 1
    vj = read_versions()
    sl = state.get("stop_loss") or {}
    b = state.get("budget") or {}
    vs = [v for v in (vj.get("versions") or []) if v.get("kind") != "baseline"]
    latest = vs[-1] if vs else None
    print(f"[GTL 每日摘要] {state.get('loop_id')} · {state.get('project')}（{state.get('category_label')}）")
    print(f"- 状态：{state.get('status')} · paused={state.get('paused')} · "
          f"当前 {state.get('current_version')} {state.get('current_stage')}")
    print(f"- 已发布版本：{len(vs)} · 最新 {latest['version'] if latest else '—'}"
          + (f"（{latest.get('effective_verdict')}，Δ {_fmt_delta((latest.get('experience') or {}).get('delta_vs_prev'))}）" if latest else ""))
    print(f"- streak：{sl.get('no_improve_streak', 0)}/{sl.get('threshold', 2)} · status={sl.get('status')} · "
          f"iterate={sl.get('iterate_count', 0)}/1 · pivot={sl.get('pivot_count', 0)}")
    print(f"- 今日任务：{b.get('tasks_enqueued_today', 0)}/{state['config'].get('daily_max_stage_tasks')} · "
          f"今日版本：{b.get('versions_released_today', 0)}/{state['config'].get('daily_max_versions')}")
    lt = state.get("last_tick") or {}
    print(f"- 最近 tick：{lt.get('at')} · {lt.get('action')} · {lt.get('note')}")
    if state.get("inflight"):
        inf = state["inflight"]
        print(f"- in-flight：{inf.get('task_id')} {inf.get('stage')}")
    return 0


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Game Team Loop orchestrator（设计见 docs/workflows/game-team-loop.md）")
    parser.add_argument("--init", action="store_true", help="写初始 state/versions.html 等（paused: true）")
    parser.add_argument("--project", help="--init：基线项目目录（如 godot-extraction-raid）")
    parser.add_argument("--category", help="--init：品类 slug（如 2d-extraction-raid）")
    parser.add_argument("--category-label", help="--init：品类中文名")
    parser.add_argument("--init-version", dest="init_version", help="--init：起始版本（默认 v0.1.0）")
    parser.add_argument("--backlog", help='--init：初始 backlog，"B2|背包即护甲|19; B9|假声源|19"')
    parser.add_argument("--baseline-smoke", dest="baseline_smoke", type=int, help="--init：基线 smoke checks")
    parser.add_argument("--force", action="store_true", help="--init 覆盖已有 state")
    parser.add_argument("--status", action="store_true", help="打印当前状态")
    parser.add_argument("--json", action="store_true", help="--status 输出 JSON")
    parser.add_argument("--pause", action="store_true", help="暂停")
    parser.add_argument("--resume", action="store_true", help="恢复")
    parser.add_argument("--reason", help="--pause/--abandon-version 原因")
    parser.add_argument("--decide", choices=["pivot", "iterate", "stop"], help="止损回合用户决策")
    parser.add_argument("--hypothesis", help="--decide iterate 必需：新的主假设")
    parser.add_argument("--note", help="附注（decide / user-verdict）")
    parser.add_argument("--user-verdict", nargs=2, metavar=("VERSION", "POSITIVE|NEGATIVE"),
                        help="用户在看板上对某版的裁定：positive|negative")
    parser.add_argument("--abandon-version", action="store_true", help="放弃当前阻塞版本→下一版")
    parser.add_argument("--reset-budget", action="store_true", help="重置当日预算计数")
    sub = parser.add_subparsers(dest="cmd")
    p_tick = sub.add_parser("tick", help="cron 入口：秒级检查 + 至多 enqueue 1 个任务")
    p_tick.add_argument("--dry-run", action="store_true", help="只打印将要做的事，不写盘不入队")
    p_fin = sub.add_parser("finalize", help="S8 exec：聚合 gates → 版本发布/看板/state 推进")
    p_fin.add_argument("--version", dest="finalize_version", help="要发布的版本（默认 in-flight/current）")
    sub.add_parser("digest", help="每日摘要")
    args = parser.parse_args(argv)

    if args.init:
        return cmd_init(args)
    if args.cmd == "tick":
        return cmd_tick(args)
    if args.cmd == "finalize":
        return cmd_finalize(args)
    if args.cmd == "digest":
        return cmd_digest(args)
    if args.status:
        return cmd_status(args)
    if args.pause:
        return cmd_pause(args)
    if args.resume:
        return cmd_resume(args)
    if args.decide:
        return cmd_decide(args)
    if args.user_verdict:
        return cmd_user_verdict(args)
    if args.abandon_version:
        return cmd_abandon_version(args)
    if args.reset_budget:
        return cmd_reset_budget(args)
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
