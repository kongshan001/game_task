"""`ptai start --cookie`, `--header` and `--basic-auth` reach the scan.

All three were declared on `start` and never read. A scan started with a
session cookie ran unauthenticated while the operator believed otherwise.
"""

from __future__ import annotations

import ast
import asyncio
import inspect
import json
import sys
import textwrap
import threading
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import AsyncMock, MagicMock

import pytest
from typer.testing import CliRunner

from engine.agent_loop import Action
from engine.findings_db import FindingsDB
from engine.probes import registry

RESEARCHER_HEADER = "x-bug-bounty"
REGISTER_PATHS = ("/api/Users/", "/api/Users", "/register")

CREDENTIALS = {
    "cookie": (["--cookie", "sid=abc"], "cookie", "sid=abc"),
    "api key header": (["--header", "X-Api-Key: k1"], "x-api-key", "k1"),
    "bearer header": (["--header", "Authorization: Bearer t0k"], "authorization", "Bearer t0k"),
    "basic auth": (["--basic-auth", "u:p"], "authorization", "Basic dTpw"),
}

ACCEPTED_AND_UNUSED = {("start", "fail_threshold")}


@dataclass
class Seen:
    method: str
    path: str
    headers: dict[str, str]
    body: str


def _carrying(seen: list[Seen], name: str, value: str) -> list[Seen]:
    return [r for r in seen if r.headers.get(name) == value]


def _signups(seen: list[Seen]) -> list[tuple[str, str]]:
    """Requests that register an account: a write to a register path carrying a password."""
    return [
        (r.path, r.body[:80])
        for r in seen
        if r.method == "POST" and r.path in REGISTER_PATHS and "password" in r.body.lower()
    ]


@pytest.fixture
def target():
    """A local app served from a thread, because `ptai start` owns the event loop."""
    seen: list[Seen] = []

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def _serve(self):
            length = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(length).decode("utf-8", "replace") if length else ""
            seen.append(Seen(self.command, self.path, {k.lower(): v for k, v in self.headers.items()}, body))
            home = self.path == "/"
            payload = b"<html><body>shop</body></html>" if home else b'{"error": "not found"}'
            self.send_response(200 if home else 404)
            self.send_header("Content-Type", "text/html" if home else "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(payload)

        do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = do_OPTIONS = do_HEAD = _serve  # noqa: N815

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_port}", seen
    finally:
        server.shutdown()
        server.server_close()


@pytest.fixture(autouse=True)
def _no_third_party_recon(monkeypatch):
    """--program runs passive recon first; tests must not reach crt.sh or Wayback."""
    from engine import passive_recon
    from engine.passive_recon import PassiveResult

    async def gather(roots, enforcer):
        return PassiveResult(hosts=[], urls=[], sources={})

    async def live_hosts(hosts, *a, **k):
        return []

    monkeypatch.setattr(passive_recon, "gather", gather)
    monkeypatch.setattr(passive_recon, "live_hosts", live_hosts)


@pytest.fixture
def cli_env(tmp_path, monkeypatch):
    """The CLI against a temp database, config and program directory."""
    programs = tmp_path / "programs"
    programs.mkdir()
    (programs / "acme.toml").write_text(
        'handle = "acme"\nresearcher = "h1-alice"\nrps = 4.0\nscope = ["127.0.0.1"]\nscanners_allowed = true\n'
    )
    db_path = str(tmp_path / "f.db")
    monkeypatch.setenv("PTAI_PROGRAMS_DIR", str(programs))
    monkeypatch.setenv("PTAI_DB_PATH", db_path)
    monkeypatch.setenv("PENTEST_AI_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("PENTEST_EVIDENCE_DIR", str(tmp_path / "evidence"))
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PTAI_SKIP_VERSION_CHECK", "1")
    monkeypatch.delenv("PTAI_BOUNTY_HEADER_NAME", raising=False)
    # `ptai start` writes these to the process environment. Setting them first
    # is what makes monkeypatch restore them after the test.
    for name in ("PTAI_BOUNTY_HEADER", "PTAI_AUTO_AUTH", "PTAI_NO_OAST", "PENTEST_AI_LLM_PROVIDER"):
        monkeypatch.setenv(name, "")
        monkeypatch.delenv(name)
    monkeypatch.chdir(tmp_path)
    return db_path


@pytest.fixture
def auth_probes_only():
    """Keep the discovery pass and one probe that only runs with a session."""
    kept = [registry.get(name) for name in ("web.api_path_discovery", "web.idor_authenticated")]
    registry.clear()
    for spec in kept:
        registry._PROBES[spec.name] = spec  # type: ignore[attr-defined]


@pytest.fixture
def scans(monkeypatch):
    """The credentials each orchestrator scan was started with, recorded instead of run."""
    started: list = []

    async def record(self, engagement):
        started.append(self._auth)

    monkeypatch.setattr("engine.orchestrator.AgentOrchestrator.start_engagement", record)
    return started


@pytest.fixture
def agent_loop(monkeypatch, scans):
    """The default run path with the model replaced by a script.

    Returns a function that sets the script. The loop finds nothing here, so
    the CLI escalates to the orchestrator, which `scans` records.
    """
    script: list[Action] = []

    class ScriptedAgent:
        last_error = None

        def __init__(self, client=None, registered_handlers=None):
            self._queue = list(script)

        async def decide_next_action(self, state):
            return self._queue.pop(0) if self._queue else Action(name="finish")

    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test-fake")
    monkeypatch.setenv("PTAI_FACTORY_VALIDATE", "0")
    monkeypatch.setitem(sys.modules, "anthropic", MagicMock(AsyncAnthropic=MagicMock()))
    monkeypatch.setattr("engine.agents.anthropic_agent.AnthropicAgent", ScriptedAgent)
    monkeypatch.setattr("engine.agent_loop._run_deterministic_fallback", AsyncMock())

    def run(*actions: str) -> None:
        script[:] = [Action(name=name) for name in actions]

    return run


def _start(*args: str):
    from cli.main import app

    return CliRunner().invoke(app, ["start", *args, "--yes", "--no-oast", "--no-sync"])


def _engagement_rows(db_path: str) -> str:
    async def read() -> str:
        db = FindingsDB(db_path)
        try:
            return json.dumps(await db.list_engagements(), default=str)
        finally:
            await db.close()

    return asyncio.run(read())


def _assert_kept_secret(result, db_path: str, *secrets: str) -> None:
    rows = _engagement_rows(db_path)
    assert rows != "[]", "no engagement row, so this proves nothing"
    for secret in secrets:
        assert secret not in result.output
        assert secret not in rows


# ─── The deterministic path ───────────────────────────────────────────────


@pytest.mark.parametrize("credential", sorted(CREDENTIALS))
def test_a_supplied_credential_reaches_probes_on_the_deterministic_path(
    credential, cli_env, target, auth_probes_only
):
    flags, name, value = CREDENTIALS[credential]
    base, seen = target

    result = _start(base, "--no-llm", "--scope", "web", *flags)

    assert result.exit_code == 0, result.output
    assert _carrying(seen, name, value), f"no request carried {name}: {value}"
    _assert_kept_secret(result, cli_env, flags[1], value)


# ─── The agent loop, which is the default ─────────────────────────────────


@pytest.mark.parametrize("credential", sorted(CREDENTIALS))
def test_a_supplied_credential_reaches_probes_on_the_agent_loop_path(
    credential, cli_env, target, agent_loop, scans
):
    flags, name, value = CREDENTIALS[credential]
    base, seen = target
    agent_loop("probe.web.idor_authenticated")

    result = _start(base, *flags)

    assert result.exit_code == 0, result.output
    assert _carrying(seen, name, value), f"no request carried {name}: {value}"
    assert [creds.is_set for creds in scans] == [True], "the escalation scan lost the credential"
    _assert_kept_secret(result, cli_env, flags[1], value)


# ─── Under a bug bounty program ───────────────────────────────────────────


def test_a_program_scan_sends_the_cookie_attributed_and_signs_up_nowhere(cli_env, target):
    base, seen = target

    result = _start(base, "--no-llm", "--program", "acme", "--cookie", "sid=abc")

    assert result.exit_code == 0, result.output
    with_cookie = _carrying(seen, "cookie", "sid=abc")
    assert with_cookie, "no request carried the cookie"
    assert {r.headers.get(RESEARCHER_HEADER) for r in with_cookie} == {"h1-alice"}
    assert {r.headers.get(RESEARCHER_HEADER) for r in seen} == {"h1-alice"}
    assert _signups(seen) == []


def test_a_program_agent_loop_uses_the_cookie_and_signs_up_nowhere(cli_env, target, agent_loop):
    base, seen = target
    agent_loop("meta.set_auth", "probe.web.idor_authenticated")

    outside = _start(base, "--cookie", "sid=abc")
    assert outside.exit_code == 0, outside.output
    assert _signups(seen), "control: outside a program the model's set_auth registers"

    seen.clear()
    result = _start(base, "--program", "acme", "--cookie", "sid=abc")

    assert result.exit_code == 0, result.output
    with_cookie = _carrying(seen, "cookie", "sid=abc")
    assert with_cookie, "no request carried the cookie"
    assert {r.headers.get(RESEARCHER_HEADER) for r in with_cookie} == {"h1-alice"}
    assert _signups(seen) == []


# ─── Input that cannot be carried says so ─────────────────────────────────


@pytest.mark.parametrize(
    ("flags", "named"),
    [
        (["--header", "Bearer t0k-without-a-name"], "--header"),
        (["--header", "X-Api-Key:"], "--header"),
        (["--header", ": k1-without-a-name"], "--header"),
        (["--basic-auth", "user-without-a-password"], "--basic-auth"),
    ],
)
def test_a_malformed_credential_exits_2_without_echoing_it(flags, named, cli_env, target):
    base, seen = target

    result = _start(base, "--no-llm", *flags)

    assert result.exit_code == 2, result.output
    assert named in result.output
    assert flags[1].split()[-1] not in result.output
    assert seen == []


@pytest.mark.parametrize(
    "flags",
    [
        ["--cookie", "sid=abc", "--header", "X-Api-Key: k1"],
        ["--cookie", "sid=abc", "--basic-auth", "u:p"],
        ["--header", "X-Api-Key: k1", "--basic-auth", "u:p"],
        ["--cookie", "sid=abc", "--login-url", "http://127.0.0.1:1/login"],
        ["--cookie", "sid=abc", "--auth-profile", "staging"],
    ],
)
def test_two_credentials_exit_2_instead_of_dropping_one(flags, cli_env, target):
    base, seen = target

    result = _start(base, "--no-llm", *flags)

    assert result.exit_code == 2, result.output
    assert flags[0] in result.output and flags[2] in result.output
    assert seen == []


def test_a_campaign_refuses_a_credential_it_would_not_keep(cli_env, target):
    base, seen = target

    result = _start(f"{base},http://127.0.0.1:1", "--no-llm", "--cookie", "sid=abc")

    assert result.exit_code == 2, result.output
    assert "--cookie" in result.output
    assert "sid=abc" not in result.output
    assert seen == []


def test_empty_values_supply_no_credential(cli_env, target, scans):
    base, _ = target

    result = _start(base, "--no-llm", "--cookie", "", "--header", "", "--basic-auth", "")

    assert result.exit_code == 0, result.output
    assert [creds.is_set for creds in scans] == [False]


# ─── The check that would have caught it ──────────────────────────────────


def _commands(typer_app, prefix: str = ""):
    for command in typer_app.registered_commands:
        yield prefix + (command.name or command.callback.__name__), command.callback
    for group in typer_app.registered_groups:
        yield from _commands(group.typer_instance, f"{prefix}{group.name} ")


def _unread_parameters(fn) -> list[str]:
    func = ast.parse(textwrap.dedent(inspect.getsource(fn))).body[0]
    read = {
        node.id
        for stmt in func.body
        for node in ast.walk(stmt)
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)
    }
    return [name for name in inspect.signature(fn).parameters if name not in read]


def test_no_command_accepts_an_option_it_never_reads():
    from cli.main import app

    commands = dict(_commands(app))
    assert "start" in commands and len(commands) > 40, sorted(commands)

    unread = {(name, param) for name, fn in commands.items() for param in _unread_parameters(fn)}

    assert unread - ACCEPTED_AND_UNUSED == set()
    assert ACCEPTED_AND_UNUSED - unread == set(), "an allowlisted option is read now; drop it from the list"
