#!/usr/bin/env python3
"""检查 game_task 落后并 enqueue 一个 detached 同步任务（供 cc-connect cron 每日调用）。

设计约束：
- cc-connect cron 的 turn 在结束后约 2 分钟即被 SIGKILL，因此这里只做
  「只读落后检查 → 磁盘预检 → task_dispatcher.enqueue」然后立刻退出；
  真正的全量 sync（实测 ~47 分钟）由 dispatcher 的 detached runner 执行
  （exec 任务，不消耗 LLM，不受 cron turn 生命周期影响）。
- 磁盘 < MIN_FREE_GB（8GiB）时不入队，发一条 cc-connect 提醒后退出，不损坏现有归档。
- game_task 已是最新 / 已有 sync 任务 pending|running 时静默退出。
"""

import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TOOLS = REPO / "tools"
TASKS = Path(os.path.expanduser("~/.cc-connect/tasks"))
MIN_FREE_GB = 8.0


def notify(text: str) -> None:
    cmd = ["cc-connect", "send", "-m", text]
    project = os.environ.get("CC_PROJECT", "")
    if project:
        cmd += ["-p", project]
    try:
        subprocess.run(cmd, timeout=30, check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


def sync_in_flight() -> bool:
    for folder in (TASKS / "pending", TASKS / "running"):
        if not folder.is_dir():
            continue
        for p in folder.glob("*"):
            f = p if p.is_file() else p / "task.json"
            if f.suffix != ".json" or not f.is_file():
                continue
            try:
                if json.loads(f.read_text(encoding="utf-8")).get("autosync"):
                    return True
            except Exception:
                pass
    return False


def main() -> None:
    target = (REPO.parent / "game_task").resolve()
    if len(sys.argv) > 1:
        target = Path(sys.argv[1]).resolve()

    proc = subprocess.run(
        [sys.executable, str(TOOLS / "sync_game_task.py"),
         "--source", str(REPO), "--target", str(target), "--check"],
        capture_output=True, text=True)
    if proc.returncode != 0:
        print("check failed:", proc.stderr.strip()[:500])
        sys.exit(1)
    info = json.loads(proc.stdout)
    if info.get("synced"):
        return
    if sync_in_flight():
        print("sync task already pending/running; skip")
        return

    free = shutil.disk_usage(str(target.parent)).free
    need = int(MIN_FREE_GB * 1024 ** 3)
    if free < need:
        msg = (
            f"[game_task autosync] game_task 落后 {info.get('behind_commits')} 个提交，"
            f"但磁盘空闲 {free / 1024 ** 3:.1f} GiB < {MIN_FREE_GB:.0f} GiB，本次未入队 sync。"
            "请清理磁盘后手动执行：python3 tools/sync_game_task.py "
            "--target ../game_task --commit --push"
        )
        print(msg)
        notify(msg)
        return

    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    task = {
        "id": f"T-SYNC-{ts}",
        "title": f"game_task 自动同步归档（落后 {info.get('behind_commits')} 个提交）",
        "category": "infra",
        "cwd": str(REPO),
        "exec": f"python3 tools/sync_game_task.py --target {target} --commit --push",
        "notify": True,
        "autosync": True,
    }
    proc = subprocess.run(
        [sys.executable, str(TOOLS / "task_dispatcher.py"), "enqueue",
         "--json", json.dumps(task, ensure_ascii=False)],
        capture_output=True, text=True)
    if proc.returncode != 0:
        print("enqueue failed:", proc.stderr.strip()[:500])
        sys.exit(1)
    print(f"enqueued {task['id']}: game_task behind {info.get('behind_commits')} commits")


if __name__ == "__main__":
    main()
