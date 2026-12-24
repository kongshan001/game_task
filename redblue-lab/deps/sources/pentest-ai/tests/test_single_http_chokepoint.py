"""Every in-process aiohttp session must come from the one factory.

`engine/probes/primitives.py` applies jitter, 429 backoff, strict_scope, the
upstream proxy, evidence capture and the rps ceiling. All of that is driven by
the `_ptai_extras` dict attached to the session, and `_apply_max_rps` keeps its
lock and its `_last_http_monotonic` timestamp *inside that dict*.

So pacing state is per session. Twenty call sites constructed their own
`aiohttp.ClientSession()`, which means twenty independent rate budgets against
one host, and any session built without extras was not paced at all. Measured
2026-10-13 on the honeypot at a declared 10 rps: after external tools were
paced in 621e78e, the worst single second was still 327 requests, from parallel
in-process probe batches.

`tests/test_no_raw_http_call_sites.py` is the sibling gate. It catches
`session.get(...)` bypassing the primitives, but only under `engine/probes/`
and `agents/web/`, and it says nothing about who *constructs* the session. This
file covers construction, across the whole tree.

AST rather than grep so a mention in a comment or a docstring does not trip it.
"""

from __future__ import annotations

import ast
import os

import pytest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Every tree that can open a socket at an engagement target.
_GUARDED_TREES = ("engine", "agents", "mcp_server", "cli", "api", "tools")

# The factory itself, and nothing else. A new entry here needs a comment saying
# why that site cannot use the factory; "it was easier" is not a reason.
_EXEMPT = {
    os.path.join("engine", "http_client.py"),
}


def _sources() -> list[str]:
    out: list[str] = []
    for tree in _GUARDED_TREES:
        for dirpath, _dirnames, filenames in os.walk(os.path.join(_ROOT, tree)):
            if "__pycache__" in dirpath:
                continue
            for name in filenames:
                if not name.endswith(".py"):
                    continue
                full = os.path.join(dirpath, name)
                if os.path.relpath(full, _ROOT) in _EXEMPT:
                    continue
                out.append(full)
    return sorted(out)


def _construction_lines(path: str) -> list[tuple[int, str]]:
    """Lines constructing an aiohttp ClientSession, however it was imported."""
    with open(path, encoding="utf-8") as fh:
        tree = ast.parse(fh.read(), filename=path)

    hits: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        # aiohttp.ClientSession(...) / aio.ClientSession(...)
        if isinstance(func, ast.Attribute) and func.attr == "ClientSession":
            hits.append((node.lineno, "aiohttp.ClientSession(...)"))
        # from aiohttp import ClientSession; ClientSession(...)
        elif isinstance(func, ast.Name) and func.id == "ClientSession":
            hits.append((node.lineno, "ClientSession(...)"))
    return hits


@pytest.mark.parametrize("path", _sources(), ids=lambda p: os.path.relpath(p, _ROOT))
def test_no_direct_client_session_construction(path):
    hits = _construction_lines(path)
    rel = os.path.relpath(path, _ROOT)
    assert not hits, (
        f"{rel} constructs an aiohttp session directly at {hits}. Every session "
        f"built outside engine/http_client.py gets its own _ptai_extras, which "
        f"means its own rps budget, so N sessions deliver N times the declared "
        f"rate at one host. Use engine.http_client.client_session(), or add a "
        f"primitive, rather than an exemption."
    )
