"""No caller may run an external tool on `execute()`'s 600s default.

`SecurityTool.execute` takes `timeout: float = 600.0`. That default was
harmless while the scanners ran unpaced: nuclei had a hardcoded `-rl 200` and
finished a target in seconds, so nothing ever approached ten minutes.

Once 621e78e held every external tool to the declared ScanProfile rate, the
default became reachable. nuclei carries far more templates than it can serve
inside any budget, so at `-rl 2` it runs until something stops it. An unbounded
call in `VulnScannerAgent._run_deterministic_vuln` did exactly that: it wedged
the whole phase for the full 600s, and the test suite hung at 22% for an hour
with `nuclei -rl 2` as a live child process.

`WebAgent` already had the right shape (`timeout=self._DETERMINISTIC_TOOL_TIMEOUT`).
This gate makes that the rule rather than one agent's good habit.
"""

from __future__ import annotations

import ast
import os

import pytest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_GUARDED_TREES = ("agents", "engine", "mcp_server", "cli")


def _sources() -> list[str]:
    out: list[str] = []
    for tree in _GUARDED_TREES:
        for dirpath, _dirnames, filenames in os.walk(os.path.join(_ROOT, tree)):
            if "__pycache__" in dirpath:
                continue
            out += [
                os.path.join(dirpath, n) for n in filenames if n.endswith(".py")
            ]
    return sorted(out)


def _is_tool_execute(node: ast.AST) -> bool:
    if not isinstance(node, ast.Call):
        return False
    func = node.func
    if not isinstance(func, ast.Attribute) or func.attr != "execute":
        return False
    owner = func.value
    name = owner.id if isinstance(owner, ast.Name) else getattr(owner, "attr", "")
    return "tool" in (name or "").lower()


def _bounded_by_wait_for(tree: ast.AST) -> set[int]:
    """Lines whose execute() sits inside a `wait_for(..., timeout=...)`.

    That bounds the call, so it is not what this gate is looking for. It is a
    weaker shape than passing the timeout into execute(): wait_for cancels the
    coroutine but execute() is what actually kills the subprocess, and
    `agents/web/web_agent.py` carries a comment about orphaned subprocesses
    keeping pipe fds on the loop and hanging ptai for minutes. Tightening those
    call sites is worth doing, and is tracked separately rather than smuggled
    into this gate.
    """
    bounded: set[int] = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        fn = node.func
        fname = fn.attr if isinstance(fn, ast.Attribute) else getattr(fn, "id", "")
        if fname != "wait_for":
            continue
        if not any(kw.arg == "timeout" for kw in node.keywords):
            continue
        for inner in ast.walk(node):
            if inner is not node and _is_tool_execute(inner):
                bounded.add(inner.lineno)
    return bounded


def _unbounded_execute_calls(path: str) -> list[int]:
    with open(path, encoding="utf-8") as fh:
        tree = ast.parse(fh.read(), filename=path)

    bounded = _bounded_by_wait_for(tree)
    return [
        node.lineno
        for node in ast.walk(tree)
        if _is_tool_execute(node)
        and node.lineno not in bounded
        and not any(kw.arg == "timeout" for kw in node.keywords)
    ]


@pytest.mark.parametrize("path", _sources(), ids=lambda p: os.path.relpath(p, _ROOT))
def test_tool_execute_always_carries_a_timeout(path):
    bad = _unbounded_execute_calls(path)
    rel = os.path.relpath(path, _ROOT)
    assert not bad, (
        f"{rel} calls tool.execute(...) with no timeout= at lines {bad}. That "
        f"takes the 600s default, and a rate-limited scanner will sit there for "
        f"the whole ten minutes instead of returning. Pass an explicit timeout, "
        f"as WebAgent does with _DETERMINISTIC_TOOL_TIMEOUT."
    )
