"""The researcher header belongs to the engagement, not to the process.

The value was a process environment variable written by `ptai start` and by
the MCP `start_engagement`. `ptai resume` never wrote it, so a resumed bounty
scan went out unattributed. The MCP server never cleared it, so one program's
handle rode on every later engagement in that process, and two programs in one
process shared whichever handle was written last.
"""

from __future__ import annotations

import asyncio
import base64
import json
import socket
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import MagicMock

import pytest
from aiohttp import web
from typer.testing import CliRunner

from engine.bugbounty import load_profile
from engine.findings_db import FindingsDB
from engine.orchestrator import engagement_context

HEADER = "X-Bug-Bounty"


def _b64url(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


FORGED = f"{_b64url(json.dumps({'alg': 'none', 'typ': 'JWT'}).encode())}.{_b64url(json.dumps({'sub': 'admin'}).encode())}."


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _write_program(programs, name: str, researcher: str) -> None:
    programs.mkdir(exist_ok=True)
    (programs / f"{name}.toml").write_text(
        f'handle = "{name}"\nresearcher = "{researcher}"\nrps = 4.0\nscope = ["127.0.0.1"]\n'
    )


@pytest.fixture
def programs(tmp_path, monkeypatch):
    """Two programs with different researchers, and no header from anywhere else."""
    root = tmp_path / "programs"
    _write_program(root, "acme", "h1-alice")
    _write_program(root, "beta", "bc-bob")
    monkeypatch.setenv("PTAI_PROGRAMS_DIR", str(root))
    monkeypatch.setenv("PENTEST_AI_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("PENTEST_EVIDENCE_DIR", str(tmp_path / "evidence"))
    monkeypatch.delenv("PTAI_BOUNTY_HEADER", raising=False)
    monkeypatch.delenv("PTAI_BOUNTY_HEADER_NAME", raising=False)
    return root


@pytest.fixture
async def target():
    """A local app whose /api/Users accepts an unsigned token and rejects a bad signature."""
    seen: list[tuple[str, dict]] = []

    async def users(request: web.Request) -> web.Response:
        seen.append((request.path, dict(request.headers)))
        if request.headers.get("Authorization", "") == f"Bearer {FORGED}":
            return web.json_response({"role": "admin", "users": ["a", "b", "c"]})
        return web.json_response({"error": "Unauthorized"}, status=401)

    async def page(request: web.Request) -> web.Response:
        seen.append((request.path, dict(request.headers)))
        return web.Response(text='<html><body><script src="/asset.js"></script></body></html>', content_type="text/html")

    async def anything(request: web.Request) -> web.Response:
        seen.append((request.path, dict(request.headers)))
        return web.Response(text="ok")

    app = web.Application()
    app.router.add_get("/api/Users", users)
    app.router.add_get("/page", page)
    app.router.add_route("*", "/{tail:.*}", anything)
    port = _free_port()
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "127.0.0.1", port).start()
    try:
        yield f"http://127.0.0.1:{port}", seen
    finally:
        await runner.cleanup()


@pytest.fixture
async def mcp(tmp_path, monkeypatch, programs):
    from mcp_server import server as srv

    db = FindingsDB(str(tmp_path / "f.db"))
    monkeypatch.setattr(srv, "findings_db", db)
    monkeypatch.setattr(srv, "_launch_engagement", MagicMock())
    yield srv, db
    await db.close()


async def _program_engagement(db: FindingsDB, base: str, program: str) -> dict:
    """A program engagement as an earlier process left it: a row, and nothing in the environment."""
    return await db.create_engagement(target=base, scope="web", **load_profile(program).engagement_fields())


def _jwt_finding(base: str, engagement_id: str) -> dict:
    return {
        "title": "JWT alg none",
        "engagement_id": engagement_id,
        "target": base + "/api/Users",
        "severity": "critical",
        "category": "auth",
        "verification_recipe": {"oracle": "jwt_alg_none", "url": base + "/api/Users", "forged_token": FORGED},
    }


# ─── Where the value comes from ───────────────────────────────────────────


def test_the_engagements_program_wins_over_the_environment(programs, monkeypatch):
    from engine import http_identity

    monkeypatch.setenv("PTAI_BOUNTY_HEADER", "left-over-from-another-run")
    with engagement_context({"target": "http://127.0.0.1:1", "program": "acme"}):
        assert http_identity.bounty_headers() == {HEADER: "h1-alice"}
    assert http_identity.bounty_headers() == {HEADER: "left-over-from-another-run"}


def test_a_program_engagement_keeps_the_configured_header_name(programs, monkeypatch):
    from engine import http_identity

    monkeypatch.setenv("PTAI_BOUNTY_HEADER_NAME", "X-Bugcrowd-Researcher")
    with engagement_context({"target": "http://127.0.0.1:1", "program": "beta"}):
        assert http_identity.bounty_headers() == {"X-Bugcrowd-Researcher": "bc-bob"}


def test_without_a_program_the_environment_and_config_file_still_apply(programs, monkeypatch, tmp_path):
    from engine import http_identity

    with engagement_context({"target": "http://127.0.0.1:1"}):
        assert http_identity.bounty_headers() == {}
        (tmp_path / "config").mkdir()
        (tmp_path / "config" / "bounty_header").write_text("from-config-file\n")
        assert http_identity.bounty_headers() == {HEADER: "from-config-file"}
        monkeypatch.setenv("PTAI_BOUNTY_HEADER", "from-env")
        assert http_identity.bounty_headers() == {HEADER: "from-env"}


# ─── Senders that sat outside the engagement's context ────────────────────


@pytest.mark.asyncio
async def test_a_run_probe_oracle_request_carries_the_header(mcp, target):
    from engine.probes import registry
    from engine.probes.primitives import http_get
    from mcp_server.probes import run_probe

    _, db = mcp
    base, seen = target
    eng = await _program_engagement(db, base, "acme")

    @registry.probe(name="web.header_travels_fixture", bug_class="jwt_alg_none", severity_max="critical")
    async def emits_a_recipe(ctx):
        await http_get(ctx.session, ctx.base + "/probe")
        return [_jwt_finding(base, eng["id"])]

    out = await run_probe("web.header_travels_fixture", base, engagement_id=eng["id"])

    assert out.get("findings_count") == 1, out
    assert out["findings"][0].get("verdict") == "verified", "the oracle's decision must not change"
    by_path = {path: [h.get(HEADER) for p, h in seen if p == path] for path, _ in seen}
    assert by_path["/probe"] == ["h1-alice"]
    assert by_path["/api/Users"], "the oracle sent nothing"
    assert set(by_path["/api/Users"]) == {"h1-alice"}


@pytest.mark.asyncio
async def test_a_prove_attack_chain_request_carries_the_header(mcp, target):
    srv, db = mcp
    base, seen = target
    eng = await _program_engagement(db, base, "acme")
    fid = await db.add_finding(_jwt_finding(base, eng["id"]))
    await db.add_attack_chain({
        "id": "chain-header", "engagement_id": eng["id"], "name": "forged token to admin",
        "description": "", "severity": "critical", "impact": "", "status": "discovered",
        "steps": [{"finding_id": fid, "action": "forge token"}], "finding_ids": [fid],
    })

    out = await srv.prove_attack_chain("chain-header")

    assert out.get("status") == "ok", out
    assert out["all_verified"] is True, "the oracle's decision must not change"
    sent = [h.get(HEADER) for _, h in seen]
    assert sent, "the chain's oracle sent nothing"
    assert set(sent) == {"h1-alice"}


@pytest.mark.asyncio
async def test_a_chain_whose_program_profile_is_gone_is_not_proven_unattributed(mcp, target, programs):
    srv, db = mcp
    base, seen = target
    eng = await _program_engagement(db, base, "acme")
    fid = await db.add_finding(_jwt_finding(base, eng["id"]))
    await db.add_attack_chain({
        "id": "chain-gone", "engagement_id": eng["id"], "name": "forged token to admin",
        "description": "", "severity": "critical", "impact": "", "status": "discovered",
        "steps": [{"finding_id": fid, "action": "forge token"}], "finding_ids": [fid],
    })
    (programs / "acme.toml").unlink()

    out = await srv.prove_attack_chain("chain-gone")

    assert out.get("status") == "error", out
    assert "acme.toml" in out["error"]
    assert seen == []


@pytest.fixture
def real_playwright(monkeypatch):
    # tests/test_browser_agent.py leaves stub modules in sys.modules. Dropping
    # only the stubs is not enough: a real submodule imported earlier is not an
    # attribute of the freshly imported package, so the import fails halfway.
    for name in [n for n in sys.modules if n == "playwright" or n.startswith("playwright.")]:
        monkeypatch.delitem(sys.modules, name)
    return pytest.importorskip("playwright.async_api")


@pytest.mark.asyncio
async def test_a_governed_browser_context_sends_the_header_on_the_wire(programs, target, real_playwright):
    playwright_api = real_playwright
    from engine.playwright_chromium import govern_context
    from engine.probes.web.dom_xss import _launch_chromium

    base, seen = target
    async with playwright_api.async_playwright() as p:
        try:
            browser = await _launch_chromium(p)
        except Exception as exc:  # noqa: BLE001
            pytest.skip(f"no Chromium on this machine: {exc}")
        try:
            with engagement_context({"target": base, **load_profile("acme").engagement_fields()}):
                context = await browser.new_context()
                await govern_context(context)
                page = await context.new_page()
                await page.goto(base + "/page", wait_until="networkidle")
        finally:
            await browser.close()

    sent = {path: h.get(HEADER) for path, h in seen}
    assert sent.get("/page") == "h1-alice", sent
    assert sent.get("/asset.js") == "h1-alice", sent
    assert set(sent.values()) == {"h1-alice"}


# ─── One process, more than one engagement ────────────────────────────────


@pytest.mark.asyncio
async def test_an_engagement_after_a_program_one_sends_no_header(mcp, target):
    from mcp_server.probes import http_request

    srv, _ = mcp
    base, seen = target
    first = (await srv.start_engagement(target=base, program="acme"))["engagement_id"]
    assert (await http_request("GET", base + "/first", engagement_id=first)).get("status") == 200
    await srv.close_engagement(first)
    second = (await srv.start_engagement(target=base))["engagement_id"]
    assert (await http_request("GET", base + "/second", engagement_id=second)).get("status") == 200

    sent = {path: h.get(HEADER) for path, h in seen}
    assert sent == {"/first": "h1-alice", "/second": None}


@pytest.mark.asyncio
async def test_two_concurrent_programs_never_send_each_others_researcher(mcp, target):
    from mcp_server.probes import http_request

    srv, _ = mcp
    base, seen = target
    alice = (await srv.start_engagement(target=base, program="acme"))["engagement_id"]
    bob = (await srv.start_engagement(target=base, program="beta"))["engagement_id"]

    async def burst(engagement_id: str, path: str) -> None:
        for _ in range(6):
            out = await http_request("GET", base + path, engagement_id=engagement_id)
            assert out.get("status") == 200, out
            await asyncio.sleep(0)

    await asyncio.gather(burst(alice, "/alice"), burst(bob, "/bob"), burst(alice, "/alice"), burst(bob, "/bob"))

    by_path = {path: {h.get(HEADER) for p, h in seen if p == path} for path, _ in seen}
    assert by_path == {"/alice": {"h1-alice"}, "/bob": {"bc-bob"}}


@pytest.mark.asyncio
async def test_concurrent_engagement_contexts_reach_their_own_child_tasks(programs, target):
    """What the orchestrator does: one context per engagement, probes fanned out beneath it."""
    from engine.http_client import client_session
    from engine.probes.primitives import http_get

    base, seen = target

    async def engagement(program: str, path: str) -> None:
        with engagement_context({"target": base, **load_profile(program).engagement_fields()}):
            async with client_session() as session:
                await asyncio.gather(*(http_get(session, base + path) for _ in range(5)))

    await asyncio.gather(engagement("acme", "/alice"), engagement("beta", "/bob"))

    by_path = {path: {h.get(HEADER) for p, h in seen if p == path} for path, _ in seen}
    assert by_path == {"/alice": {"h1-alice"}, "/bob": {"bc-bob"}}


# ─── Resume ───────────────────────────────────────────────────────────────


@pytest.fixture
def threaded_target():
    """A local app served from a thread, for commands that own the event loop."""
    seen: list[dict[str, str]] = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            seen.append({k.lower(): v for k, v in self.headers.items()})
            self.send_response(200)
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"ok")

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_port}", seen
    finally:
        server.shutdown()
        server.server_close()


def _interrupted_before_validation(db_path: str, base: str, program: str) -> str:
    async def seed() -> str:
        db = FindingsDB(db_path)
        try:
            eng = await db.create_engagement(target=base, scope="web", **load_profile(program).engagement_fields())
            for phase in ("passive", "recon", "web", "chaining"):
                await db.update_engagement_phase(eng["id"], phase, completed=True)
            await db.update_engagement_status(eng["id"], "interrupted")
            return eng["id"]
        finally:
            await db.close()

    return asyncio.run(seed())


def _status(db_path: str, engagement_id: str) -> str:
    async def read() -> str:
        db = FindingsDB(db_path)
        try:
            return (await db.get_engagement(engagement_id))["status"]
        finally:
            await db.close()

    return asyncio.run(read())


@pytest.fixture
def cli_env(tmp_path, monkeypatch, programs):
    monkeypatch.setenv("PTAI_DB_PATH", str(tmp_path / "f.db"))
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    return str(tmp_path / "f.db")


def test_a_resumed_program_engagement_sends_the_header_from_its_first_request(cli_env, threaded_target):
    from cli.main import app

    base, seen = threaded_target
    eid = _interrupted_before_validation(cli_env, base, "acme")

    result = CliRunner().invoke(app, ["resume", eid])

    assert result.exit_code == 0, result.output
    assert seen, "the resumed scan sent nothing"
    assert seen[0].get(HEADER.lower()) == "h1-alice"
    assert {h.get(HEADER.lower()) for h in seen} == {"h1-alice"}


def test_resume_refuses_when_the_program_profile_is_gone(cli_env, threaded_target, programs):
    from cli.main import app

    base, seen = threaded_target
    eid = _interrupted_before_validation(cli_env, base, "acme")
    (programs / "acme.toml").unlink()

    result = CliRunner().invoke(app, ["resume", eid])

    assert result.exit_code != 0
    assert "acme.toml" in result.output.replace("\n", ""), result.output
    assert seen == []
    assert _status(cli_env, eid) == "interrupted", "a refused resume must not mark the engagement running"


@pytest.mark.asyncio
async def test_mcp_resume_refuses_when_the_program_profile_is_gone(mcp, target, programs, monkeypatch):
    srv, db = mcp
    base, seen = target
    eng = await _program_engagement(db, base, "acme")
    await db.update_engagement_status(eng["id"], "interrupted")
    (programs / "acme.toml").unlink()
    resumed = MagicMock()
    monkeypatch.setattr(srv, "get_orchestrator", lambda: MagicMock(resume_engagement=resumed))

    out = await srv.resume_engagement(eng["id"])

    assert "acme.toml" in (out.get("error") or ""), out
    assert not resumed.called
    assert seen == []
    assert (await db.get_engagement(eng["id"]))["status"] == "interrupted"
