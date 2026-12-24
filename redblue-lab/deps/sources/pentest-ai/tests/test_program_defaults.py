"""Two defaults that were wrong under a bug bounty program.

sqlmap ran at `--risk=2`, which adds heavy time-based payloads, and
`ptai start --program` with no `--scope` ran `full`, which adds the AD and
cloud phases to what is a web target.
"""

from __future__ import annotations

import asyncio

import pytest
from typer.testing import CliRunner

from engine import http_client
from engine.bugbounty import ScanPlan, load_profile
from engine.findings_db import FindingsDB
from engine.orchestrator import AgentOrchestrator, engagement_context
from tools.registry import ToolRegistry, configure_cache

TARGET = "http://127.0.0.1:9/"
SQLMAP_TODAY = ["sqlmap", "-u", TARGET, "--batch", "--level=3", "--risk=2", "--threads=1", "--delay=0.700"]


@pytest.fixture
def cli(tmp_path, monkeypatch):
    """The CLI against a temp database and program directory, with the scan itself recorded instead of run."""
    programs = tmp_path / "programs"
    programs.mkdir()
    (programs / "acme.toml").write_text(
        'handle = "acme"\nresearcher = "h1-alice"\nrps = 4.0\nscope = ["127.0.0.1", "127.0.0.2"]\n'
    )
    db_path = str(tmp_path / "f.db")
    monkeypatch.setenv("PTAI_PROGRAMS_DIR", str(programs))
    monkeypatch.setenv("PTAI_DB_PATH", db_path)
    monkeypatch.setenv("PENTEST_AI_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("PENTEST_EVIDENCE_DIR", str(tmp_path / "evidence"))
    monkeypatch.setenv("HOME", str(tmp_path))
    # `ptai start` writes these to the process environment; registering them
    # here is what restores them after the test.
    monkeypatch.setenv("PTAI_BOUNTY_HEADER", "")
    monkeypatch.delenv("PTAI_BOUNTY_HEADER_NAME", raising=False)
    monkeypatch.setenv("PENTEST_AI_LLM_PROVIDER", "skip")
    monkeypatch.chdir(tmp_path)
    configure_cache(None, intensity="normal")
    http_client.reset_shared_pacing_state()

    scanned: list[dict] = []

    async def record(self, engagement):  # noqa: ANN001
        scanned.append(engagement)
        return {}

    monkeypatch.setattr("engine.orchestrator.AgentOrchestrator.start_engagement", record)
    yield db_path, scanned
    configure_cache(None, intensity="normal")
    http_client.reset_shared_pacing_state()


def _rows(db_path: str) -> list[dict]:
    async def read() -> list[dict]:
        db = FindingsDB(db_path)
        try:
            return await db.list_engagements()
        finally:
            await db.close()

    return asyncio.run(read())


def _row(db_path: str, engagement_id: str) -> dict:
    return next(e for e in _rows(db_path) if e["id"] == engagement_id)


def _start(scanned: list[dict], *args: str) -> str:
    from cli.main import app

    result = CliRunner().invoke(app, ["start", TARGET, "--no-llm", "--yes", *args])
    assert result.exit_code == 0, result.output
    return scanned[-1]["id"]


def _phases(row: dict) -> list[str]:
    return [name for name, _ in AgentOrchestrator(db=None)._build_phase_list(row["scope"], row)]


# --- sqlmap ------------------------------------------------------------------


def _sqlmap_argv() -> list[str]:
    return ToolRegistry().get_tool("sqlmap")._build_command(TARGET)


def test_sqlmap_runs_at_risk_one_under_a_program(cli):
    with engagement_context({"target": TARGET, "intensity": "normal", **load_profile("acme").engagement_fields()}):
        argv = _sqlmap_argv()

    assert "--risk=1" in argv
    assert not [a for a in argv if a.startswith("--risk") and a != "--risk=1"]
    assert argv[:5] == SQLMAP_TODAY[:5]


def test_sqlmap_argv_outside_a_program_is_what_it_was(cli):
    assert _sqlmap_argv() == SQLMAP_TODAY
    with engagement_context({"target": TARGET, "intensity": "normal"}):
        assert _sqlmap_argv() == SQLMAP_TODAY


# --- scope -------------------------------------------------------------------


def test_a_program_engagement_started_without_a_scope_runs_web(cli):
    db_path, scanned = cli
    row = _row(db_path, _start(scanned, "--program", "acme"))

    assert row["scope"] == "web"
    phases = _phases(row)
    assert "web" in phases
    assert "ad" not in phases and "cloud" not in phases


def test_an_explicit_full_scope_wins_under_a_program(cli):
    db_path, scanned = cli
    row = _row(db_path, _start(scanned, "--program", "acme", "--scope", "full"))

    assert row["scope"] == "full"
    assert {"web", "ad", "cloud"} <= set(_phases(row))


def test_an_explicit_narrower_scope_wins_under_a_program(cli):
    db_path, scanned = cli
    assert _row(db_path, _start(scanned, "--program", "acme", "--scope", "recon"))["scope"] == "recon"


def test_a_start_outside_a_program_without_a_scope_still_runs_full(cli):
    db_path, scanned = cli
    row = _row(db_path, _start(scanned))

    assert row["scope"] == "full"
    assert {"web", "ad", "cloud"} <= set(_phases(row))


@pytest.mark.parametrize(("extra", "expected"), [((), "web"), (("--scope", "full"), "full")])
def test_a_program_campaign_follows_the_same_rule(cli, extra, expected):
    from cli.main import app

    db_path, _ = cli
    result = CliRunner().invoke(
        app, ["start", "http://127.0.0.1:9/,http://127.0.0.2:9/", "--program", "acme", "--ci", *extra]
    )

    assert result.exit_code == 0, result.output
    rows = _rows(db_path)
    assert len(rows) == 2
    assert {r["scope"] for r in rows} == {expected}
    assert {r["program"] for r in rows} == {"acme"}


def test_a_campaign_outside_a_program_still_runs_full(cli):
    from cli.main import app

    db_path, _ = cli
    result = CliRunner().invoke(app, ["start", "http://127.0.0.1:9/,http://127.0.0.2:9/", "--ci"])

    assert result.exit_code == 0, result.output
    assert [r["scope"] for r in _rows(db_path)] == ["full", "full"]


@pytest.mark.parametrize("extra", [(), ("--scope", "full"), ("--scope", "recon")])
def test_a_retest_keeps_the_scope_its_parent_ran(cli, extra):
    from cli.main import app

    db_path, scanned = cli
    parent = _row(db_path, _start(scanned, "--program", "acme", *extra))

    assert CliRunner().invoke(app, ["retest", parent["id"]]).exit_code == 0

    child = next(e for e in _rows(db_path) if e.get("parent_engagement_id") == parent["id"])
    assert child["program"] == "acme"
    assert child["scope"] == parent["scope"]


# --- dry run -----------------------------------------------------------------


def _phases_line(text: str) -> str:
    lines = [line for line in text.splitlines() if line.strip().startswith("phases ")]
    assert len(lines) == 1, text
    return lines[0]


@pytest.mark.parametrize(("extra", "expected"), [((), "web"), (("--scope", "full"), "full")])
def test_the_cli_dry_run_prints_the_scope_that_will_run(cli, extra, expected):
    from cli.main import app

    db_path, scanned = cli
    result = CliRunner().invoke(app, ["start", TARGET, "--program", "acme", "--dry-run", *extra])

    assert result.exit_code == 0, result.output
    assert _phases_line(result.output).split()[1] == expected
    assert _rows(db_path) == [] and scanned == []


def test_the_dry_run_and_the_real_run_agree_on_the_default(cli):
    db_path, scanned = cli
    planned = _phases_line(ScanPlan(profile=load_profile("acme"), hosts=["127.0.0.1"], estimated_requests=10).render())

    assert planned.split()[1] == _row(db_path, _start(scanned, "--program", "acme"))["scope"]


# --- MCP ---------------------------------------------------------------------


@pytest.fixture
async def mcp(cli, tmp_path, monkeypatch):
    from unittest.mock import MagicMock

    from mcp_server import server as srv

    db = FindingsDB(str(tmp_path / "mcp.db"))
    monkeypatch.setattr(srv, "findings_db", db)
    monkeypatch.setattr(srv, "_launch_engagement", MagicMock())
    yield srv, db
    await db.close()


@pytest.mark.asyncio
async def test_mcp_keeps_an_explicit_scope_under_a_program(mcp):
    srv, db = mcp
    for scope in ("full", "recon"):
        out = await srv.start_engagement(target=TARGET, program="acme", scope=scope)
        assert out["scope"] == scope
        assert (await db.get_engagement(out["engagement_id"]))["scope"] == scope


@pytest.mark.asyncio
async def test_mcp_under_a_program_defaults_to_web(mcp):
    srv, db = mcp
    out = await srv.start_engagement(target=TARGET, program="acme")
    assert out["scope"] == "web"
    assert (await db.get_engagement(out["engagement_id"]))["scope"] == "web"

    plan = await srv.start_engagement(target=TARGET, program="acme", dry_run=True)
    assert _phases_line(plan["plan"]).split()[1] == "web"


@pytest.mark.asyncio
async def test_mcp_outside_a_program_keeps_its_default(mcp):
    srv, db = mcp
    out = await srv.start_engagement(target=TARGET)
    assert (await db.get_engagement(out["engagement_id"]))["scope"] == "full"


@pytest.mark.asyncio
async def test_the_mcp_dry_run_prints_the_scope_that_would_run(mcp):
    srv, db = mcp
    for scope in ("web", "full"):
        out = await srv.start_engagement(target=TARGET, program="acme", scope=scope, dry_run=True)
        assert _phases_line(out["plan"]).split()[1] == scope
