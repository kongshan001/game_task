"""A session from the factory must not be used raw.

`tests/test_no_raw_http_call_sites.py` already forbids raw calls, but only
under `engine/probes/` and `agents/web/`, and only on variables whose name ends
in "session". `agents/web/spa_probes.py` named its session `fresh`, so three
`fresh.get(...)` calls in the JWT alg-confusion probes sat outside the
chokepoint for as long as that gate existed.

Those three mattered. They GET one URL with many different Authorization
headers, which is the widest fan-out shape in the probe set, and on the
honeypot they delivered 34 requests inside a single second against a declared
10 rps -- after both the external-tool fix (621e78e) and the shared budget
(d68f76f) were in place.

This gate binds to the factory instead of a naming convention: whatever name a
`client_session()` / `new_session()` result is bound to, HTTP calls on it must
go through `engine/probes/primitives.py`.
"""

from __future__ import annotations

import ast
import os

import pytest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_GUARDED_TREES = ("engine", "agents", "mcp_server", "cli")
_HTTP_METHODS = {"get", "post", "put", "patch", "delete", "head", "options", "request"}
_FACTORIES = {"client_session", "new_session"}

# Each exemption names why the primitives cannot serve that call site.
_EXEMPT: dict[str, str] = {
    # osv.dev, not the engagement target. It must not spend the target's rate
    # budget, and it needs the raw JSON body rather than a truncated string.
    os.path.join("engine", "cve_db.py"): "third-party CVE lookup, not the target",
    # The target-liveness poll distinguishes ClientConnectorDNSError and
    # InvalidURL to tell "not up yet" from "never will be". http_get collapses
    # every transport failure to status 0, which would turn a typo'd target
    # into a minutes-long silent stall.
    os.path.join("engine", "orchestrator.py"): "liveness poll needs transport exception types",
    # MCP http_request is an operator-driven passthrough: the caller chooses the
    # method, headers and body and expects the response unmodified.
    os.path.join("mcp_server", "probes.py"): "operator-invoked raw HTTP passthrough",
}


def _sources() -> list[str]:
    out: list[str] = []
    for tree in _GUARDED_TREES:
        for dirpath, _dirnames, filenames in os.walk(os.path.join(_ROOT, tree)):
            if "__pycache__" in dirpath:
                continue
            for name in filenames:
                if name.endswith(".py"):
                    out.append(os.path.join(dirpath, name))
    return sorted(out)


def _factory_bound_names(tree: ast.AST) -> set[str]:
    names: set[str] = set()

    def _factory_name(call: ast.AST) -> str:
        if not isinstance(call, ast.Call):
            return ""
        fn = call.func
        return fn.attr if isinstance(fn, ast.Attribute) else getattr(fn, "id", "")

    for node in ast.walk(tree):
        if isinstance(node, (ast.AsyncWith, ast.With)):
            for item in node.items:
                if _factory_name(item.context_expr) in _FACTORIES and isinstance(
                    item.optional_vars, ast.Name
                ):
                    names.add(item.optional_vars.id)
        elif isinstance(node, ast.Assign) and _factory_name(node.value) in _FACTORIES:
            names.update(t.id for t in node.targets if isinstance(t, ast.Name))
    return names


def _raw_calls(path: str) -> list[tuple[int, str]]:
    with open(path, encoding="utf-8") as fh:
        tree = ast.parse(fh.read(), filename=path)

    bound = _factory_bound_names(tree)
    if not bound:
        return []
    return [
        (node.lineno, f"{node.func.value.id}.{node.func.attr}(...)")
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr in _HTTP_METHODS
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id in bound
    ]


@pytest.mark.parametrize("path", _sources(), ids=lambda p: os.path.relpath(p, _ROOT))
def test_factory_sessions_are_not_called_raw(path):
    rel = os.path.relpath(path, _ROOT)
    hits = _raw_calls(path)
    if rel in _EXEMPT:
        pytest.skip(f"exempt: {_EXEMPT[rel]}")
    assert not hits, (
        f"{rel} calls a factory-built session directly at {hits}. Raw calls skip "
        f"pacing, 429 backoff, strict_scope, the proxy, evidence capture and the "
        f"response cache, so the declared rate does not apply to them. Use the "
        f"primitives in engine/probes/primitives.py."
    )
