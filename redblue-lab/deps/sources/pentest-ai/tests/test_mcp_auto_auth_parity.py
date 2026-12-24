"""MCP must be able to opt into auto-auth, per engagement.

Punch 35, and the measured Path 1 ceiling. `--auto-auth` exists at
`cli/main.py:505`; `auto_auth` appeared nowhere in `mcp_server/`.
`start_engagement`'s docstring calls MCP "the AI path. You (the MCP host model)
are the LLM", yet that path could only reach auth-dependent findings through a
pre-created `auth_profile` whose password resolves from the *MCP server
process* environment, i.e. a server bounce.

Measured on TaskFlow 2026-10-12: deterministic CLI with `--auto-auth` scored
19/20 (95%) with 23 verified; Path 1 MCP unauthenticated scored 17/20 (85%)
with 18 verified. The 10-point gap is auth, not planning.

Per engagement, not per process. The CLI sets `PTAI_AUTO_AUTH=1` on its own
process, which is fine for a one-shot command and wrong for a long-lived MCP
server: one caller opting in would silently arm it for every later engagement
that server handles, and turning it off again needs a bounce. The flag mutates
the target by signing up, so it must not leak between engagements.
"""

from __future__ import annotations

import inspect

import pytest

from engine.findings_db import FindingsDB


@pytest.fixture
async def db(tmp_path, monkeypatch):
    monkeypatch.setenv("PTAI_DB_PATH", str(tmp_path / "f.db"))
    database = FindingsDB(str(tmp_path / "f.db"))
    yield database
    await database.close()


def test_mcp_start_engagement_exposes_auto_auth():
    from mcp_server import server as mcp

    sig = inspect.signature(mcp.start_engagement)
    assert "auto_auth" in sig.parameters, (
        "MCP cannot opt into auto-auth, so the AI path cannot reach "
        "auth-dependent findings without a pre-created profile and a server bounce"
    )
    assert sig.parameters["auto_auth"].default is False, (
        "auto-auth signs up on the target, so it must stay opt-in"
    )


@pytest.mark.asyncio
async def test_auto_auth_is_stored_on_the_engagement(db):
    eng = await db.create_engagement(
        target="http://t.test", scope="web", intensity="normal", auto_auth=True
    )
    row = await db.get_engagement(eng["id"])
    assert bool(row["auto_auth"]) is True


@pytest.mark.asyncio
async def test_auto_auth_defaults_off(db):
    eng = await db.create_engagement(target="http://t.test", scope="web", intensity="normal")
    row = await db.get_engagement(eng["id"])
    assert not row.get("auto_auth"), "auto-auth must never fire by default; it mutates the target"


@pytest.mark.asyncio
async def test_one_engagement_opting_in_does_not_arm_another(db):
    """The leak the env var would cause on a long-lived MCP server."""
    opted_in = await db.create_engagement(
        target="http://a.test", scope="web", intensity="normal", auto_auth=True
    )
    later = await db.create_engagement(target="http://b.test", scope="web", intensity="normal")

    assert bool((await db.get_engagement(opted_in["id"]))["auto_auth"]) is True
    assert not (await db.get_engagement(later["id"])).get("auto_auth")


def test_web_agent_reads_the_engagement_not_only_the_environment():
    """The agent must consult the engagement row, with env as the CLI fallback."""
    from pathlib import Path

    repo = Path(__file__).resolve().parent.parent
    src = (repo / "agents" / "web" / "web_agent.py").read_text()
    assert "_auto_auth_enabled" in src, (
        "web_agent still gates auto-auth on PTAI_AUTO_AUTH alone, so an MCP "
        "caller's per-engagement opt-in cannot reach it"
    )


@pytest.mark.asyncio
async def test_the_cli_env_opt_in_still_works_when_the_row_says_no(tmp_path, monkeypatch):
    """The regression that making the row authoritative caused.

    `--auto-auth` sets PTAI_AUTO_AUTH on the CLI process but creates the
    engagement without the column, so the row reads 0. Treating the row as
    authoritative meant auto-auth never fired and every authenticated probe was
    skipped. Measured on the honeypot: findings 39 -> 34, critical 14 -> 9,
    high 10 -> 4.

    Either opt-in enables it: the row is per engagement, the env var is per
    process.
    """
    monkeypatch.setenv("PTAI_DB_PATH", str(tmp_path / "f.db"))
    monkeypatch.setenv("PTAI_AUTO_AUTH", "1")

    from agents.web.web_agent import WebAgent

    database = FindingsDB(str(tmp_path / "f.db"))
    try:
        eng = await database.create_engagement(
            target="http://t.test", scope="web", intensity="normal"
        )
        assert not eng["auto_auth"], "fixture should start with the row off"

        agent = WebAgent(registry=None, db=database, llm=None)
        assert await agent._auto_auth_enabled(eng["id"]) is True, (
            "PTAI_AUTO_AUTH=1 did not enable auto-auth, so --auto-auth is broken "
            "and every authenticated probe is silently skipped"
        )
    finally:
        await database.close()


@pytest.mark.asyncio
async def test_neither_opt_in_means_disabled(tmp_path, monkeypatch):
    monkeypatch.setenv("PTAI_DB_PATH", str(tmp_path / "f.db"))
    monkeypatch.delenv("PTAI_AUTO_AUTH", raising=False)

    from agents.web.web_agent import WebAgent

    database = FindingsDB(str(tmp_path / "f.db"))
    try:
        eng = await database.create_engagement(
            target="http://t.test", scope="web", intensity="normal"
        )
        agent = WebAgent(registry=None, db=database, llm=None)
        assert await agent._auto_auth_enabled(eng["id"]) is False
    finally:
        await database.close()
