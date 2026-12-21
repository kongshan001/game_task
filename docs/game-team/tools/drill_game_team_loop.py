#!/usr/bin/env python3
"""GTL 最小演练（隔离临时目录；不写真实 state.json / 不碰 ~/.cc-connect/tasks / 不调 LLM）。

用法：python3 docs/game-team/tools/drill_game_team_loop.py [--keep]
验证：
  1 init(paused) → tick/--dry-run no-op
  2 resume → dry-run 生成 S1 task JSON（不写盘）→ tick 入队 1 个（幂等）
  3 幂等：pending 时重复 tick 不二次入队；state.inflight 丢失时自动 adopt
  4 running/done 无 git → 等待；git 发布 + gate pass → 推进 S2
  5 S2 visual_delta=false → 美术 waiver → S4；gate 缺失→重试 attempt=2；任务 failed→blocked+paused
  6 pause/resume/abandon-version
  7 预算 guard（日任务/日版本）→ --reset-budget
  8 v0.2 全链：S1→S2→S3a→S3b→S4→S5(REJECT→fix→PASS)→S6→S7→S8 exec finalize
  9 --user-verdict 覆盖 → streak 重算；v0.3 flat → streak=2 → 止损 → S0_red_team → awaiting_user
 10 --decide iterate（需新主假设、仅 1 次）/ pivot（streak 归零）/ stop（永久 no-op）
 11 wall-time 跨夜回归：S4 22:07 enqueue → 22:24 finished；次日 08:07 tick → wall_min_today≈17（不是 600）、
    不 skip 且入队 S5；无 finished 按 active_hours 裁剪 + 单任务封顶
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

REAL_REPO = Path(__file__).resolve().parents[3]
TOOL = REAL_REPO / "tools" / "game_team_loop.py"
PROJECT = "godot-extraction-raid"

CHECKS = []


def check(name, cond, detail=""):
    CHECKS.append((name, bool(cond), detail))
    print(("PASS " if cond else "FAIL ") + name + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        raise AssertionError(f"{name}: {detail}")


class Drill:
    def __init__(self, root):
        self.root = Path(root)
        self.tasks = self.root / "tasks"
        self.env = os.environ.copy()
        self.env.update({
            "GTL_ROOT": str(self.root),
            "GTL_TASKS_DIR": str(self.tasks),
            "GTL_ENQUEUE": "file",
            "GTL_NO_NOTIFY": "1",
        })

    # --- paths ---
    def p(self, *parts):
        return self.root.joinpath(*parts)

    def state(self):
        return json.loads(self.p("docs", "game-team", "state.json").read_text(encoding="utf-8"))

    def versions(self):
        return json.loads(self.p("docs", "game-team", "versions.json").read_text(encoding="utf-8"))

    def pending(self):
        d = self.tasks / "pending"
        return sorted(d.glob("*.json")) if d.is_dir() else []

    def edit_state(self, fn):
        s = self.state()
        fn(s)
        self.p("docs", "game-team", "state.json").write_text(
            json.dumps(s, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def run(self, *args, expect_rc=0):
        proc = subprocess.run([sys.executable, str(TOOL), *args], cwd=str(self.root),
                              env=self.env, capture_output=True, text=True, timeout=120)
        if expect_rc is not None and proc.returncode != expect_rc:
            raise AssertionError(f"cmd {args} rc={proc.returncode} != {expect_rc}\n"
                                 f"stdout={proc.stdout[-1500:]}\nstderr={proc.stderr[-1500:]}")
        return proc.stdout

    def run_inline(self, code):
        """在隔离 env 下执行 import game_team_loop as gtl 的代码片段（可传固定 now 给 tick_run）。"""
        prefix = (
            "import sys\n"
            f"sys.path.insert(0, {str(TOOL.parent)!r})\n"
            "import game_team_loop as gtl\n"
        )
        proc = subprocess.run([sys.executable, "-c", prefix + code], cwd=str(self.root),
                              env=self.env, capture_output=True, text=True, timeout=120)
        if proc.returncode != 0:
            raise AssertionError(f"inline rc={proc.returncode}\n"
                                 f"stdout={proc.stdout[-1500:]}\nstderr={proc.stderr[-1500:]}")
        return proc.stdout

    # --- task lifecycle simulation (same layout as task_dispatcher + git_publisher) ---
    def task_json(self, task_id):
        f = self.tasks / "pending" / f"{task_id}.json"
        return json.loads(f.read_text(encoding="utf-8"))

    def start_task(self, task_id):
        src = self.tasks / "pending" / f"{task_id}.json"
        rd = self.tasks / "running" / task_id
        rd.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(rd / "task.json"))
        (rd / "status.json").write_text(json.dumps({
            "id": task_id, "status": "running", "pid": 1,
            "started": datetime.now().isoformat(timespec="seconds"),
        }), encoding="utf-8")
        (rd / "result.md").write_text(f"# {task_id}\n\n## Result\n\n(模拟完成)\n", encoding="utf-8")

    def finish_task(self, task_id, ok=True, git_commit="abc1234"):
        rd = self.tasks / "running" / task_id
        dst = self.tasks / ("done" if ok else "failed") / task_id
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.exists():
            shutil.rmtree(dst)
        if ok:
            (rd / "git.json").write_text(json.dumps({
                "status": "local_committed", "commit": git_commit, "branch": "feat/ai-slice",
                "local": True, "pending_sync": True,
            }), encoding="utf-8")
        (rd / "status.json").write_text(json.dumps({
            "id": task_id, "status": "done" if ok else "failed",
            "finished": datetime.now().isoformat(timespec="seconds"),
        }), encoding="utf-8")
        shutil.move(str(rd), str(dst))
        return dst

    def write_gate(self, version, stage, data):
        d = self.p(PROJECT, "docs", "team", version)
        d.mkdir(parents=True, exist_ok=True)
        f = d / f"{stage}.json"
        base = {
            "stage": stage, "version": version, "task_id": "T-drill",
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "artifacts": [f"{PROJECT}/docs/team/{version}/{stage}.md"],
        }
        base.update(data)
        f.write_text(json.dumps(base, ensure_ascii=False, indent=2), encoding="utf-8")

    def gate_pass(self, version, stage, gate_name="G", extra=None):
        body = {"status": "pass", "gate": {"name": gate_name, "pass": True,
                                           "checks": [{"id": "ok", "pass": True, "value": "ok"}], "notes": ""}}
        if extra:
            body.update(extra)
        self.write_gate(version, stage, body)

    def write_artifacts(self, version, stage, extra=None):
        d = self.p(PROJECT, "docs", "team", version)
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{stage}.md").write_text(f"# {stage} ({version})\n", encoding="utf-8")

    def mk_media(self, version):
        shots = self.p(PROJECT, "docs", "team", version, "shots")
        shots.mkdir(parents=True, exist_ok=True)
        for name, content in (("before_raid.png", b"PNG-before"), ("after_raid.png", b"PNG-after"),
                              ("demo.gif", b"GIF89a-demo")):
            (shots / name).write_bytes(content)

    def complete_stage(self, task_id, version, stage, gate_name, extra=None, ok=True, write_gate=True):
        """模拟 worker 完成：start → 写 gate → done(+git)。返回入队前的 task JSON。"""
        t = self.task_json(task_id)
        check(f"{stage} task fields", t["team"]["stage"] == stage and t["team"]["version"] == version
              and t["team"]["loop"] == self.state()["loop_id"], str(t.get("team")))
        self.start_task(task_id)
        if write_gate and ok:
            self.write_artifacts(version, stage)
            self.gate_pass(version, stage, gate_name, extra)
        self.finish_task(task_id, ok=ok)
        return t

    def complete_exec_finalize(self, task_id, version):
        t = self.task_json(task_id)
        self.start_task(task_id)
        out = self.run("finalize", "--version", version)
        self.finish_task(task_id, ok=True, git_commit="fin9")
        return t, out


def _seed_skeleton(root):
    """隔离演练骨架：固定 v0.0.0 基线 perf.json（不读真实项目，避免被后续版本改动污染）+ 模板。"""
    (root / PROJECT / "docs").mkdir(parents=True, exist_ok=True)
    (root / PROJECT / "docs" / "perf.json").write_text(json.dumps({
        "raid": {"fps_avg": 51.04, "frame_ms_p95": 28.46},
        "raid_draw_calls": {"max": 230},
        "loadavg": "{ 6.57 5.83 6.26 }",
    }, ensure_ascii=False), encoding="utf-8")
    (root / "docs" / "task-plans").mkdir(parents=True, exist_ok=True)
    shutil.copytree(REAL_REPO / "docs" / "game-team" / "templates", root / "docs" / "game-team" / "templates")
    shutil.copy2(REAL_REPO / "docs" / "game-team" / "versions.template.html",
                 root / "docs" / "game-team" / "versions.template.html")


def main():
    keep = "--keep" in sys.argv
    root = Path(tempfile.mkdtemp(prefix="gtl-drill-"))
    print(f"[drill] isolated root: {root}")
    _seed_skeleton(root)
    d = Drill(root)
    try:
        _run_all(d)
        root2 = root / "wall-time"
        _seed_skeleton(root2)
        _run_wall_time(Drill(root2))
    finally:
        if keep:
            print(f"[drill] kept: {root}")
        else:
            shutil.rmtree(root, ignore_errors=True)
    failed = [c for c in CHECKS if not c[1]]
    print(f"\n[drill] {len(CHECKS) - len(failed)}/{len(CHECKS)} checks passed")
    sys.exit(1 if failed else 0)


def _run_wall_time(d):
    """11. wall-time 跨夜记账回归（T-20261220-002）。

    复现：S4 于 12-19 22:07 enqueue、22:24 完成；23:07 tick 因 active_hours 被 skip；
    次日 08:07 tick 先 rollover（wall_min_today 归 0）再对账 → 只计 22:07→22:24 的 ~17 分钟，
    不得把整夜 ~600 分钟计入当天（旧实现 now-enqueued_at → >360 上限 → 当天死锁 skip）。
    """
    d.run("--init", "--project", PROJECT, "--category", "2d-extraction-raid",
          "--category-label", "2D 俯视角搜打撤", "--baseline-smoke", "286")
    d.run("--resume")
    d.gate_pass("v0.1.0", "S4_engineer", "G5_engineer")
    tid = "T-20261219-013"
    dd = d.tasks / "done" / tid
    dd.mkdir(parents=True, exist_ok=True)
    (dd / "task.json").write_text(json.dumps({
        "id": tid, "created": "2026-12-19T22:07:00",
        "team": {"loop": d.state()["loop_id"], "version": "v0.1.0", "stage": "S4_engineer", "attempt": 1},
    }, ensure_ascii=False), encoding="utf-8")
    (dd / "status.json").write_text(json.dumps({
        "id": tid, "status": "done", "pid": 1, "finished": "2026-12-19T22:24:00",
    }, ensure_ascii=False), encoding="utf-8")
    (dd / "git.json").write_text(json.dumps({
        "status": "local_committed", "commit": "s4c0ffee", "local": True, "pending_sync": True,
    }, ensure_ascii=False), encoding="utf-8")

    def setup(st):
        st["current_version"] = "v0.1.0"
        st["current_stage"] = "S4_engineer"
        for k in ("S1_market", "S2_design", "S3a_art_brief", "S3b_art"):
            st["stages"][k]["status"] = "pass"
        st["stages"]["S4_engineer"].update({
            "status": "enqueued", "task_id": tid, "attempt": 1, "enqueued_at": "2026-12-19T22:07:00",
        })
        st["inflight"] = {
            "task_id": tid, "stage": "S4_engineer", "version": "v0.1.0", "attempt": 1,
            "kind": "stage", "enqueued_at": "2026-12-19T22:07:00", "title": "[GTL v0.1.0 · S4] 程序实现",
        }
        # 前一天已被旧实现污染成 600min（>360 上限）：rollover 应清零，再按真实完成记 17
        st["budget"].update({
            "day": "2026-12-19", "week": "2026-W51", "tasks_enqueued_today": 0,
            "versions_released_today": 0, "wall_min_today": 600.0,
        })
    d.edit_state(setup)

    out = d.run_inline(
        "import json\n"
        "from datetime import datetime\n"
        "res = gtl.tick_run(dry_run=False, now=datetime(2026, 12, 20, 8, 7))\n"
        "print('__RES__' + json.dumps(res, ensure_ascii=False))\n"
    )
    res = json.loads(out.split("__RES__", 1)[1].strip().splitlines()[0])
    s = d.state()
    check("11 wall-time tick not budget-skip", res.get("action") == "enqueued", str(res))
    check("11 wall-time == ~17min (not 600)", abs(float(s["budget"]["wall_min_today"]) - 17.0) <= 0.1
          and float(s["budget"]["wall_min_today"]) < 360, str(s["budget"]))
    check("11 wall-time rollover day", s["budget"]["day"] == "2026-12-20" and s["inflight"]["task_id"] ==
          d.pending()[0].stem and s["inflight"]["enqueued_at"] == "2026-12-20T08:07:00")
    check("11 wall-time S4 pass → S5 enqueued", s["current_stage"] == "S5_qa"
          and s["stages"]["S4_engineer"]["status"] == "pass" and len(d.pending()) == 1
          and d.task_json(d.pending()[0].stem)["team"]["stage"] == "S5_qa"
          and d.task_json(d.pending()[0].stem)["team"]["version"] == "v0.1.0")

    # 退化路径：无 finished 按 active_hours 裁剪 + 单任务封顶（均不得出现 600）
    out = d.run_inline(
        "import json\n"
        "from datetime import datetime\n"
        "def run(inf, now, finished=None):\n"
        "    st = {'config': {'active_hours': [8, 23], 'stage_timeout_min': 45, 'exec_timeout_min': 10},\n"
        "          'budget': {'wall_min_today': 0}}\n"
        "    gtl.accrue_wall(st, inf, now, finished=finished)\n"
        "    return st['budget']['wall_min_today']\n"
        "out = {\n"
        "  'same_window': run({'enqueued_at': '2026-12-19T22:07:00', 'stage': 'S4_engineer'},\n"
        "                     datetime(2026, 12, 20, 8, 7), datetime(2026, 12, 19, 22, 24)),\n"
        "  'no_finished_overnight': run({'enqueued_at': '2026-12-19T22:07:00', 'stage': 'S4_engineer'},\n"
        "                               datetime(2026, 12, 20, 8, 7)),\n"
        "  'cross_active_end': run({'enqueued_at': '2026-12-19T22:50:00', 'stage': 'S4_engineer'},\n"
        "                          datetime(2026, 12, 20, 8, 7), datetime(2026, 12, 19, 23, 30)),\n"
        "  'exec_cap': run({'enqueued_at': '2026-12-19T10:00:00', 'stage': 'S8_release'},\n"
        "                  datetime(2026, 12, 19, 11, 0), datetime(2026, 12, 19, 10, 30)),\n"
        "}\n"
        "print('__RES__' + json.dumps(out))\n"
    )
    w = json.loads(out.split("__RES__", 1)[1].strip().splitlines()[0])
    check("11 wall accrue same-window 17", abs(w["same_window"] - 17.0) <= 0.1, str(w))
    check("11 wall accrue no-finished clipped+cap 45", abs(w["no_finished_overnight"] - 45.0) <= 0.1, str(w))
    check("11 wall accrue cross active end only 10", abs(w["cross_active_end"] - 10.0) <= 0.1, str(w))
    check("11 wall accrue exec cap 10", abs(w["exec_cap"] - 10.0) <= 0.1, str(w))


def _run_all(d):
    # ---------- 1. init paused ----------
    out = d.run("--init", "--project", PROJECT, "--category", "2d-extraction-raid",
                "--category-label", "2D 俯视角搜打撤", "--backlog", "B2|背包即护甲|19; B9|假声源|19",
                "--baseline-smoke", "286")
    s = d.state()
    check("1 init paused", s["paused"] is True and s["status"] == "paused")
    check("1 init files", all(d.p("docs", "game-team", n).exists() for n in
                              ("state.json", "versions.json", "versions.html", "VERSIONS.md",
                               "backlog.md", "taste-rejections.md"))
          and d.p("docs", "task-plans", "game-team.md").exists())
    check("1 init baseline perf", s["metrics"]["baseline"]["perf"]["fps_avg"] == 51.04
          and s["metrics"]["baseline"]["smoke_checks"] == 286)
    html = d.p("docs", "game-team", "versions.html").read_text(encoding="utf-8")
    check("1 versions.html placeholder", "尚未发布任何版本" in html and "__GTL_DATA__" not in html)
    out = d.run("tick")
    check("1 tick paused noop", "skip" in out and not d.pending())
    out = d.run("tick", "--dry-run")
    check("1 dry-run paused noop", "skip" in out and not d.pending())

    # ---------- 2. resume + dry-run + enqueue ----------
    d.edit_state(lambda st: st["config"].update({"active_hours": [0, 24]}))
    out = d.run("--resume")
    check("2 resume active", d.state()["status"] == "active" and not d.state()["paused"])
    out = d.run("tick", "--dry-run")
    check("2 dry-run prints S1 json", "DRY-RUN" in out and '"stage": "S1_market"' in out
          and '"agent": "game-market-researcher"' in out)
    check("2 dry-run writes nothing", not d.pending() and d.state()["inflight"] is None
          and d.state()["budget"]["tasks_enqueued_today"] == 0)
    out = d.run("tick")
    pend = d.pending()
    check("2 tick enqueues 1", "enqueued" in out and len(pend) == 1)
    task = d.task_json(pend[0].stem)
    tid = task["id"]
    check("2 task id format", tid.startswith("T-" + datetime.now().strftime("%Y%m%d") + "-") and len(tid) >= 14, tid)
    check("2 task fields", task["agent"] == "game-market-researcher" and task["category"] == "game-demo"
          and task["plan_file"] == "docs/task-plans/game-team.md" and task["notify"] is True
          and task["model"] == "deepseek-flash" and task["team"]["attempt"] == 1
          and task["team"]["stage"] == "S1_market" and task["team"]["version"] == "v0.1.0")
    check("2 context_paths <=6", len(task["context_paths"]) <= 6
          and "docs/workflows/game-team-loop.md" in task["context_paths"]
          and "docs/game-team/state.json" in task["context_paths"], str(task["context_paths"]))
    check("2 commit_paths", f"{PROJECT}/docs/team/v0.1.0/" in task["commit_paths"]
          and "docs/task-plans/game-team.md" in task["commit_paths"], str(task["commit_paths"]))
    check("2 prompt self-contained", "GTL" in task["prompt"] and "S1_market.json" in task["prompt"]
          and "关键 skills" in task["prompt"] and "state.json" in task["prompt"])
    s = d.state()
    check("2 state after enqueue", s["inflight"]["task_id"] == tid and s["stages"]["S1_market"]["status"] == "enqueued"
          and s["stages"]["S1_market"]["attempt"] == 1 and s["budget"]["tasks_enqueued_today"] == 1)
    plan = d.p("docs", "task-plans", "game-team.md").read_text(encoding="utf-8")
    check("2 plan block appended", f"## {tid} · " in plan and "- 状态: queued" in plan)
    check("2 state.json.bak created", d.p("docs", "game-team", "state.json.bak").exists())

    # ---------- 3. idempotence + adopt ----------
    d.run("tick")
    check("3 pending in-flight idempotent", len(d.pending()) == 1 and d.state()["inflight"]["task_id"] == tid
          and d.state()["budget"]["tasks_enqueued_today"] == 1)
    d.edit_state(lambda st: st.update({"inflight": None}))
    out = d.run("tick")
    check("3 adopt orphan inflight", "adopted" in out and d.state()["inflight"]["task_id"] == tid
          and len(d.pending()) == 1)

    # ---------- 4. running/done/git gating + gate pass advance ----------
    d.start_task(tid)
    out = d.run("tick")
    check("4 running → wait", "wait" in out and len(d.pending()) == 0)
    rd = d.tasks / "running" / tid
    dd = d.tasks / "done" / tid
    dd.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(rd), str(dd))
    (dd / "status.json").write_text(json.dumps({"id": tid, "status": "done"}), encoding="utf-8")
    out = d.run("tick")
    check("4 done without git → wait", "waiting git" in out and len(d.pending()) == 0
          and d.state()["current_stage"] == "S1_market")
    (dd / "git.json").write_text(json.dumps({"status": "local_committed", "commit": "c1"}), encoding="utf-8")
    out = d.run("tick")
    check("4 done+git but gate missing → retry attempt 2", len(d.pending()) == 1
          and d.task_json(d.pending()[0].stem)["team"]["stage"] == "S1_market"
          and d.state()["stages"]["S1_market"]["attempt"] == 2
          and "重试" in d.task_json(d.pending()[0].stem)["prompt"])
    tid2 = d.pending()[0].stem
    d.run("--pause", "--reason", "drill pause")
    check("6 pause writes sentinel", d.p("docs", "game-team", "PAUSED").exists() and d.state()["paused"] is True)
    out = d.run("tick")
    check("6 tick paused noop", "skip" in out and len(d.pending()) == 1)
    d.run("--resume")
    check("6 resume clears sentinel", not d.p("docs", "game-team", "PAUSED").exists()
          and d.state()["status"] == "active")
    # S1 attempt 2 成功 + gate pass → S2
    d.write_gate("v0.1.0", "S1_market", {"status": "pass", "gate": {"name": "G1_market", "pass": True, "checks": []}})
    d.complete_stage(tid2, "v0.1.0", "S1_market", "G1_market", write_gate=False, ok=True)
    out = d.run("tick")
    s = d.state()
    check("4 S1 PASS → S2 enqueued", s["current_stage"] == "S2_design" and s["stages"]["S1_market"]["status"] == "pass"
          and len(d.pending()) == 1)
    t2 = d.task_json(d.pending()[0].stem)
    check("4 S2 task chaining", t2["agent"] == "game-designer" and t2["depends_on"] == [tid2]
          and t2["parent"] == tid2 and t2["team"]["attempt"] == 1
          and f"{PROJECT}/docs/team/v0.1.0/S1_market.md" in t2["context_paths"]
          and f"{PROJECT}/docs/team/v0.1.0/S1_market.json" in t2["context_paths"])
    tid_s2 = t2["id"]

    # ---------- 5. visual_delta=false waiver + gate fail retry + failed block ----------
    d.write_gate("v0.1.0", "S2_design", {
        "status": "pass", "gate": {"name": "G2_design", "pass": True, "checks": []},
        "ideas_count": 20, "visual_delta": False,
        "idea": {"id": "B2", "novelty": 5, "depth": 4, "clarity": 3, "feasibility": 3, "audience": 4, "total": 19},
        "main_hypothesis": {"id": "B2", "one_line": "背包物品真实阻挡子弹", "acceptance": ["H1"], "kill_criteria": ["K1"]},
    })
    d.complete_stage(tid_s2, "v0.1.0", "S2_design", "G2_design", write_gate=False)
    out = d.run("tick")
    s = d.state()
    check("5 visual_delta=false skips art", s["flags"]["art_skipped"] is True
          and s["stages"]["S3a_art_brief"]["status"] == "skipped"
          and s["stages"]["S3b_art"]["status"] == "skipped"
          and s["stages"]["S6_art_review"]["status"] == "skipped"
          and s["current_stage"] == "S4_engineer" and len(d.pending()) == 1)
    check("5 hypothesis extracted", s["hypothesis"]["one_line"] == "背包物品真实阻挡子弹")
    tid_s4 = d.pending()[0].stem
    check("5 S4 task", d.task_json(tid_s4)["agent"] == "game-engineer")
    # S4 第 1 次：gate 缺失 → 视为 fail → 重试 attempt 2
    d.start_task(tid_s4)
    d.finish_task(tid_s4, ok=True)
    out = d.run("tick")
    s = d.state()
    check("5 gate missing → retry attempt 2", len(d.pending()) == 1 and s["stages"]["S4_engineer"]["attempt"] == 2
          and "gate json missing" in s["last_error"]["reason"])
    tid_s4b = d.pending()[0].stem
    # S4 第 2 次：任务 failed → 重试耗尽 → blocked + paused
    d.start_task(tid_s4b)
    d.finish_task(tid_s4b, ok=False)
    out = d.run("tick")
    s = d.state()
    check("5 failed exhausted → blocked+paused", s["status"] == "paused" and s["paused"] is True
          and s["version_state"] == "blocked" and s["inflight"] is None
          and d.p("docs", "game-team", "PAUSED").exists() and len(d.pending()) == 0)
    out = d.run("tick")
    check("5 blocked tick noop", "skip" in out and len(d.pending()) == 0)
    out = d.run("--resume")
    d.run("--abandon-version", "--reason", "drill abandon")
    s = d.state()
    check("6 abandon → next version", s["current_version"] == "v0.2.0" and s["current_stage"] == "S1_market"
          and s["stages"]["S1_market"]["status"] == "pending" and s["status"] == "active")

    # ---------- 7. budget guard ----------
    d.edit_state(lambda st: st["budget"].update({"versions_released_today": 1}))
    out = d.run("tick")
    check("7 daily version budget guard", "daily version budget" in out and not d.pending())
    d.edit_state(lambda st: st["budget"].update({"versions_released_today": 0, "tasks_enqueued_today": 12}))
    out = d.run("tick")
    check("7 daily task budget guard", "daily stage-task budget" in out and not d.pending())
    out = d.run("--reset-budget")
    check("7 reset-budget", d.state()["budget"]["tasks_enqueued_today"] == 0
          and d.state()["budget"]["versions_released_today"] == 0)
    out = d.run("tick")
    check("7 tick after reset enqueues", len(d.pending()) == 1)
    t_s1 = d.task_json(d.pending()[0].stem)
    check("7 v0.2 S1 task", t_s1["team"]["version"] == "v0.2.0" and t_s1["agent"] == "game-market-researcher"
          and t_s1["depends_on"] == [tid_s4], str(t_s1.get("depends_on")))

    # ---------- 8. v0.2 全链（含 S5 REJECT→fix→PASS）----------
    v = "v0.2.0"
    tid = d.pending()[0].stem
    d.write_gate(v, "S1_market", {"status": "pass", "gate": {"name": "G1_market", "pass": True, "checks": []}})
    d.complete_stage(tid, v, "S1_market", "G1_market", write_gate=False)
    d.run("tick")
    tid = d.pending()[0].stem
    d.write_gate(v, "S2_design", {
        "status": "pass", "gate": {"name": "G2_design", "pass": True, "checks": []},
        "ideas_count": 22, "visual_delta": True,
        "idea": {"id": "B2", "novelty": 5, "depth": 4, "clarity": 4, "feasibility": 3, "audience": 4, "total": 20},
        "main_hypothesis": {"id": "B2", "one_line": "背包物品真实阻挡子弹（可读化）", "acceptance": ["H1"], "kill_criteria": ["K1"]},
    })
    d.complete_stage(tid, v, "S2_design", "G2_design", write_gate=False)
    d.run("tick")
    check("8 S3a enqueued", d.task_json(d.pending()[0].stem)["team"]["stage"] == "S3a_art_brief")
    tid = d.pending()[0].stem
    d.gate_pass(v, "S3a_art_brief", "G3_art_brief")
    d.complete_stage(tid, v, "S3a_art_brief", "G3_art_brief", write_gate=False)
    d.run("tick")
    tid = d.pending()[0].stem
    check("8 S3b enqueued", d.task_json(tid)["team"]["stage"] == "S3b_art")
    d.mk_media(v)
    d.gate_pass(v, "S3b_art", "G4_art_impl")
    d.complete_stage(tid, v, "S3b_art", "G4_art_impl", write_gate=False)
    d.run("tick")
    tid = d.pending()[0].stem
    check("8 S4 enqueued", d.task_json(tid)["team"]["stage"] == "S4_engineer")
    d.gate_pass(v, "S4_engineer", "G5_engineer")
    d.complete_stage(tid, v, "S4_engineer", "G5_engineer", write_gate=False)
    d.run("tick")
    tid = d.pending()[0].stem
    check("8 S5 enqueued", d.task_json(tid)["team"]["stage"] == "S5_qa")
    # S5 第 1 次 REJECT → fix_round 1 → 回 S4
    d.write_gate(v, "S5_qa", {"status": "fail", "gate": {"name": "G6_qa", "pass": False, "checks": [], "notes": "P0 受击反馈缺失"},
                              "qa": {"verdict": "REJECT", "p0": 1, "p1": 0, "smoke_checks": 300}})
    d.complete_stage(tid, v, "S5_qa", "G6_qa", write_gate=False)
    d.run("tick")
    s = d.state()
    check("8 S5 REJECT → fix_round 1 → S4", s["current_stage"] == "S4_engineer"
          and s["stages"]["S5_qa"]["fix_round"] == 1 and s["flags"]["fix_context"]["from"] == "S5_qa"
          and len(d.pending()) == 1 and d.task_json(d.pending()[0].stem)["team"]["stage"] == "S4_engineer")
    tid = d.pending()[0].stem
    check("8 S4 fix prompt mentions 修复回合", "修复回合" in d.task_json(tid)["prompt"])
    d.gate_pass(v, "S4_engineer", "G5_engineer")
    d.complete_stage(tid, v, "S4_engineer", "G5_engineer", write_gate=False)
    d.run("tick")
    tid = d.pending()[0].stem
    check("8 S5 re-enqueued attempt reset", d.task_json(tid)["team"]["stage"] == "S5_qa"
          and d.task_json(tid)["team"]["attempt"] == 1 and d.state()["stages"]["S5_qa"]["fix_round"] == 1)
    qa_extra = {
        "qa": {"verdict": "PASS", "p0": 0, "p1": 1, "smoke_checks": 320},
        "perf": {"fps_avg": 49.8, "p95_ms": 29.1, "dc_max": 236, "loadavg": "5.1"},
        "regression": True,
    }
    d.gate_pass(v, "S5_qa", "G6_qa", qa_extra)
    d.complete_stage(tid, v, "S5_qa", "G6_qa", write_gate=False)
    d.run("tick")
    tid = d.pending()[0].stem
    check("8 S6 enqueued", d.task_json(tid)["team"]["stage"] == "S6_art_review")
    d.gate_pass(v, "S6_art_review", "G7_art_review",
                {"art_review": {"score": 7.1, "verdict": "APPROVE", "p0": 0}})
    d.complete_stage(tid, v, "S6_art_review", "G7_art_review", write_gate=False)
    d.run("tick")
    tid = d.pending()[0].stem
    check("8 S7 enqueued", d.task_json(tid)["team"]["stage"] == "S7_player_review")
    d.gate_pass(v, "S7_player_review", "G8_player_review", {
        "experience": {"total": 6.8, "dims": {"fun": 7, "clarity": 6, "novelty": 7, "depth": 6, "polish": 7, "replay": 6},
                       "delta_vs_prev": 0.9},
        "baseline_experience": {"total": 5.9, "dims": {"fun": 6, "clarity": 5, "novelty": 6, "depth": 5, "polish": 6, "replay": 6}},
        "perceivable_delta": True,
        "one_line_change": "背包里的物品现在真的会挡子弹",
        "next_backlog": ["B2 可读化", "B2 可构筑", "B9 假声源"],
        "next_hypothesis": "v0.3.0：方向性命中提示 + 防弹板",
    })
    d.complete_stage(tid, v, "S7_player_review", "G8_player_review", write_gate=False)
    d.run("tick")
    tid_s8 = d.pending()[0].stem
    t_s8 = d.task_json(tid_s8)
    check("8 S8 exec enqueued", t_s8["team"]["stage"] == "S8_release" and "finalize" in t_s8.get("exec", "")
          and "agent" not in t_s8 and "docs/game-team/" in t_s8["commit_paths"])
    _, fin_out = d.complete_exec_finalize(tid_s8, v)
    check("8 finalize output", "verdict=positive" in fin_out and "kind=minor" in fin_out, fin_out)
    vj = d.versions()
    e2 = next(e for e in vj["versions"] if e["version"] == v)
    check("8 finalize entry", e2["kind"] == "minor" and e2["effective_verdict"] == "positive"
          and e2["experience"]["total"] == 6.8 and e2["experience"]["delta_vs_prev"] == 0.9
          and e2["qa"]["p0"] == 0 and e2["art_review"]["score"] == 7.1
          and len(e2["media"]["before"]) == 1 and len(e2["media"]["after"]) == 1 and e2["media"]["gif"])
    base = next(e for e in vj["versions"] if e["kind"] == "baseline")
    check("8 baseline experience backfilled", base["experience"]["total"] == 5.9)
    check("8 VERSION.md/metrics.json", d.p("docs", "game-team", "versions", v, "VERSION.md").exists()
          and d.p("docs", "game-team", "versions", v, "metrics.json").exists())
    html = d.p("docs", "game-team", "versions.html").read_text(encoding="utf-8")
    check("8 versions.html rendered", "背包里的物品现在真的会挡子弹" in html and '"v0.2.0"' in html)
    s = d.state()
    check("8 state advanced to v0.3.0", s["current_version"] == "v0.3.0" and s["current_stage"] == "S1_market"
          and s["status"] == "active" and s["last_finalize"]["version"] == v
          and s["stop_loss"]["no_improve_streak"] == 0 and s["inflight"]["task_id"] == tid_s8)
    # 当日已发布 1 版 → 日版本预算 guard 拦住开下一版；把 day/week 拨到过去模拟跨天 rollover
    out = d.run("tick")
    check("8 daily version budget blocks next version", "daily version budget" in out and not d.pending()
          and d.state()["inflight"] is None)
    d.edit_state(lambda st: st["budget"].update({"day": "2000-01-01", "week": "2000-W01"}))
    out = d.run("tick")
    check("8 rollover + S8 git → next version S1", len(d.pending()) == 1
          and d.task_json(d.pending()[0].stem)["team"]["version"] == "v0.3.0"
          and d.task_json(d.pending()[0].stem)["team"]["stage"] == "S1_market"
          and d.state()["budget"]["versions_released_today"] == 0
          and d.state()["budget"]["tasks_enqueued_today"] == 1)
    # finalize 幂等
    out2 = d.run("finalize", "--version", v)
    check("8 finalize idempotent", "幂等" in out2 and len([x for x in d.versions()["versions"] if x["version"] == v]) == 1)

    # ---------- 9. user-verdict + stop-loss ----------
    out = d.run("--user-verdict", v, "negative", "--note", "drill 不认可")
    vj = d.versions()
    e2 = next(e for e in vj["versions"] if e["version"] == v)
    check("9 user-verdict negative", e2["user_verdict"] == "negative" and e2["effective_verdict"] == "negative"
          and d.state()["stop_loss"]["no_improve_streak"] == 1 and d.state()["status"] == "active")
    out = d.run("--user-verdict", v, "positive", "--note", "drill 认可")
    check("9 user-verdict positive resets streak", d.state()["stop_loss"]["no_improve_streak"] == 0
          and next(e for e in d.versions()["versions"] if e["version"] == v)["effective_verdict"] == "positive")
    # v0.3 flat → streak 1 → 再 v0.4 flat（直接 --user-verdict 触发更简单，也可走 finalize）
    # 走完整 v0.3 但只到 S7 快速路径：直接复用各 stage（visual_delta=true 完整链）
    v3 = "v0.3.0"
    stages_v3 = ["S1_market", "S2_design", "S3a_art_brief", "S3b_art", "S4_engineer", "S5_qa", "S6_art_review", "S7_player_review"]
    gates = {
        "S1_market": ("G1_market", {}),
        "S2_design": ("G2_design", {"ideas_count": 20, "visual_delta": True,
                                    "idea": {"id": "B9", "novelty": 5, "depth": 4, "clarity": 4, "feasibility": 4, "audience": 4, "total": 21},
                                    "main_hypothesis": {"id": "B9", "one_line": "假声源引开敌人", "acceptance": [], "kill_criteria": []}}),
        "S3a_art_brief": ("G3_art_brief", {}),
        "S3b_art": ("G4_art_impl", {}),
        "S4_engineer": ("G5_engineer", {}),
        "S5_qa": ("G6_qa", {"qa": {"verdict": "PASS", "p0": 0, "p1": 0, "smoke_checks": 330},
                            "perf": {"fps_avg": 50.0, "p95_ms": 29.5, "dc_max": 240, "loadavg": "5.0"}, "regression": True}),
        "S6_art_review": ("G7_art_review", {"art_review": {"score": 7.2, "verdict": "APPROVE", "p0": 0}}),
        "S7_player_review": ("G8_player_review", {
            "experience": {"total": 6.9, "dims": {"fun": 7, "clarity": 6, "novelty": 7, "depth": 6, "polish": 7, "replay": 6},
                           "delta_vs_prev": 0.1},
            "perceivable_delta": True, "one_line_change": "扔罐子可以引开敌人",
            "next_backlog": ["a", "b", "c"], "next_hypothesis": "v0.4.0：…"}),
    }
    d.mk_media(v3)
    for stg in stages_v3:
        tid = d.pending()[0].stem
        t = d.task_json(tid)
        check(f"9 v0.3 enqueued {stg}", t["team"]["stage"] == stg and t["team"]["version"] == v3, str(t.get("team")))
        gname, extra = gates[stg]
        d.write_gate(v3, stg, dict({"status": "pass", "gate": {"name": gname, "pass": True, "checks": []}}, **extra))
        d.complete_stage(tid, v3, stg, gname, write_gate=False)
        d.run("tick")
    tid_s8 = d.pending()[0].stem
    _, fin_out = d.complete_exec_finalize(tid_s8, v3)
    check("9 v0.3 flat (delta 0.1)", "verdict=flat" in fin_out, fin_out)
    s = d.state()
    check("9 streak=1 no stop-loss yet", s["stop_loss"]["no_improve_streak"] == 1 and s["status"] == "active"
          and s["current_version"] == "v0.4.0")
    # v0.3 是 minor（有可感知 delta 但 Δ 0.1 → flat），占用当日 1 版预算 → 模拟跨天再开 v0.4
    d.edit_state(lambda st: st["budget"].update({"day": "2000-01-01", "week": "2000-W01"}))
    d.run("tick")  # rollover → 清 S8 inflight → 入队 v0.4 S1
    check("9 v0.4 S1 enqueued", len(d.pending()) == 1
          and d.task_json(d.pending()[0].stem)["team"]["version"] == "v0.4.0")
    # 用户把 v0.2 改判 negative（不认可）→ 与 v0.3 flat 连续 2 版非正反馈 → 触发止损回合
    out = d.run("--user-verdict", v, "negative", "--note", "drill 重评 v0.2 不认可")
    s = d.state()
    check("9 streak=2 triggers stop_loss_review", s["stop_loss"]["no_improve_streak"] == 2
          and s["status"] == "stop_loss_review" and s["red_team"]["active"] is True
          and s["red_team"]["last_version"] == v3)
    # 此时 v0.4 S1 任务还在 pending（之前已入队）→ 模拟该 in-flight 中断失败；
    # tick 先 reconcile failed（attempt 1<2 → retry_ready），再落 stop_loss_review 分支入队红队 S0
    pend_task = d.pending()[0].stem
    d.start_task(pend_task)
    d.finish_task(pend_task, ok=False)
    out = d.run("tick")
    s = d.state()
    check("9 red team enqueued", len(d.pending()) == 1 and d.task_json(d.pending()[0].stem)["team"]["stage"] == "S0_red_team"
          and d.task_json(d.pending()[0].stem)["agent"] == "game-red-team"
          and d.task_json(d.pending()[0].stem)["team"]["version"] == v3)
    tid_rt = d.pending()[0].stem
    d.write_gate(v3, "S0_red_team", {"status": "pass", "gate": {"name": "G0_red_team", "pass": True, "checks": []},
                                     "recommendation": "pivot"})
    d.complete_stage(tid_rt, v3, "S0_red_team", "G0_red_team", write_gate=False)
    out = d.run("tick")
    s = d.state()
    check("9 red team done → awaiting_user", s["status"] == "awaiting_user" and s["red_team"]["active"] is False
          and s["stop_loss"]["awaiting_user"] is True and s["inflight"] is None)
    out = d.run("tick")
    check("9 awaiting_user tick noop", "skip" in out and not d.pending())

    # ---------- 10. decide ----------
    rc = d.run("--decide", "iterate", expect_rc=1)
    check("10 iterate requires --hypothesis", "hypothesis" in rc)
    out = d.run("--decide", "iterate", "--hypothesis", "B1 声音即地图")
    s = d.state()
    check("10 iterate ok", s["status"] == "active" and s["stop_loss"]["iterate_count"] == 1
          and s["hypothesis"]["one_line"] == "B1 声音即地图" and s["flags"]["iterate_required"] is True
          and s["stop_loss"]["no_improve_streak"] == 2)
    d.edit_state(lambda st: st.update({"status": "awaiting_user"}))
    out = d.run("--decide", "iterate", "--hypothesis", "x", expect_rc=1)
    check("10 iterate max 1", "只允许 pivot 或 stop" in out)
    out = d.run("--decide", "pivot", "--note", "改做 B1 方向")
    s = d.state()
    vj = d.versions()
    check("10 pivot resets streak", s["status"] == "active" and s["stop_loss"]["no_improve_streak"] == 0
          and s["stop_loss"]["pivot_count"] == 1
          and vj["stop_loss"].get("streak_reset_index") == len(vj["versions"]))
    d.edit_state(lambda st: st.update({"status": "awaiting_user"}))
    d.run("--decide", "stop", "--note", "drill 停线")
    s = d.state()
    check("10 stop → stopped", s["status"] == "stopped" and s["paused"] is True)
    out = d.run("tick")
    check("10 stopped tick noop forever", "skip" in out and not d.pending())
    out = d.run("--status")
    check("10 status prints", "status=stopped" in out and "version=" in out)
    out = d.run("--status", "--json")
    check("10 status --json valid", json.loads(out)["status"] == "stopped")
    out = d.run("digest")
    check("10 digest prints", "每日摘要" in out)


if __name__ == "__main__":
    main()
