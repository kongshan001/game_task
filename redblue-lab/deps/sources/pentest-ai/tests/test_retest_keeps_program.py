"""`ptai retest` keeps the parent engagement's program.

Retest cloned target, scope, intensity, strict_scope and scope_json and nothing
else, so a retest of a bug bounty engagement ran as an ordinary scan: the
intensity rate instead of the program's, race bursts, availability payloads and
no researcher header. It also dropped auto_auth, so the retest ran
unauthenticated and `ptai diff` reported every auth-gated finding as resolved.
"""

from __future__ import annotations

import asyncio

import pytest
from typer.testing import CliRunner

from engine.bugbounty import load_profile
from engine.findings_db import FindingsDB

TARGET = "http://127.0.0.1:9/"

PROGRAM_COLUMNS = (
    "program",
    "program_rps",
    "per_host_rps",
    "probe_budget",
    "exclude_probe_tags",
    "blind_discovery_off",
    "respect_rate_limits",
    "strict_scope",
    "intensity",
    "scope_json",
)


def _write_program(programs, rps: float, extra: str = "") -> None:
    programs.mkdir(exist_ok=True)
    (programs / "acme.toml").write_text(
        f'handle = "acme"\nresearcher = "h1-alice"\nrps = {rps}\nscope = ["127.0.0.1"]\n{extra}'
    )


@pytest.fixture
def cli(tmp_path, monkeypatch):
    """The CLI against a temp database and program directory, with the scan itself recorded instead of run."""
    programs = tmp_path / "programs"
    _write_program(programs, 4.0)
    db_path = str(tmp_path / "f.db")
    monkeypatch.setenv("PTAI_PROGRAMS_DIR", str(programs))
    monkeypatch.setenv("PTAI_DB_PATH", db_path)
    monkeypatch.setenv("PENTEST_AI_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("PENTEST_EVIDENCE_DIR", str(tmp_path / "evidence"))
    monkeypatch.setenv("HOME", str(tmp_path))
    # `ptai start` writes these to the process environment; registering them
    # here is what restores them after the test.
    monkeypatch.setenv("PTAI_BOUNTY_HEADER", "")
    monkeypatch.setenv("PENTEST_AI_LLM_PROVIDER", "skip")
    monkeypatch.chdir(tmp_path)

    scanned: list[dict] = []

    async def record(self, engagement):  # noqa: ANN001
        scanned.append(engagement)
        return {}

    monkeypatch.setattr("engine.orchestrator.AgentOrchestrator.start_engagement", record)
    return programs, db_path, scanned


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


def _child_of(db_path: str, parent_id: str) -> dict:
    return next(e for e in _rows(db_path) if e.get("parent_engagement_id") == parent_id)


def _seed(db_path: str, **fields) -> str:
    async def create() -> str:
        db = FindingsDB(db_path)
        try:
            return (await db.create_engagement(target=TARGET, scope="web", **fields))["id"]
        finally:
            await db.close()

    return asyncio.run(create())


def _start_program(scanned: list[dict], *extra: str) -> str:
    """Run `ptai start --program acme` and return the id of the engagement it created."""
    from cli.main import app

    result = CliRunner().invoke(app, ["start", TARGET, "--program", "acme", "--no-llm", "--yes", *extra])
    assert result.exit_code == 0, result.output
    return scanned[-1]["id"]


def _retest(parent_id: str):
    from cli.main import app

    return CliRunner().invoke(app, ["retest", parent_id])


def test_a_retest_row_matches_a_fresh_program_row(cli):
    programs, db_path, scanned = cli
    parent_id = _start_program(scanned)
    # The program tightens its rules between the scan and the retest.
    _write_program(programs, 2.0, 'per_host_rps = 1.0\nexcluded = ["127.0.0.2"]\n')

    result = _retest(parent_id)
    assert result.exit_code == 0, result.output
    fresh = _row(db_path, _start_program(scanned))
    child = _child_of(db_path, parent_id)

    assert child["program"] == "acme"
    assert child["program_rps"] == 2.0, "the retest ran on the parent's stale rate, not the current profile"
    assert {c: child[c] for c in PROGRAM_COLUMNS} == {c: fresh[c] for c in PROGRAM_COLUMNS}
    assert [e["id"] for e in scanned].count(child["id"]) == 1, "the retest did not scan the child"


def test_a_retest_pins_intensity_like_start_does(cli):
    """A program row that predates the pin must not hand `aggressive`, which is unpaced, to its retest."""
    _, db_path, _ = cli
    parent_id = _seed(db_path, intensity="aggressive", **load_profile("acme").engagement_fields())

    assert _retest(parent_id).exit_code == 0

    assert _child_of(db_path, parent_id)["intensity"] == "normal"


def test_a_retest_blocks_the_probes_bounty_mode_blocks(cli):
    import engine.probes.web  # noqa: F401
    from engine.probes import registry
    from engine.probes._safety import apply_engagement_safety, probe_blocked

    _, db_path, scanned = cli
    parent_id = _start_program(scanned)

    assert _retest(parent_id).exit_code == 0

    extras: dict = {}
    apply_engagement_safety(extras, _child_of(db_path, parent_id))
    blocked = {s.name for s in registry.all() if probe_blocked(s.tags, extras)}
    assert blocked == {
        "web.business_logic_fuzz",
        "web.coupon_forging",
        "web.password_reset_weak",
        "web.prototype_pollution",
        "web.race_condition",
        "web.stored_xss",
    }


@pytest.mark.parametrize("program", [True, False])
@pytest.mark.parametrize("auto_auth", [True, False])
def test_a_retest_inherits_auto_auth(cli, program, auto_auth):
    _, db_path, _ = cli
    fields = load_profile("acme").engagement_fields() if program else {}
    parent_id = _seed(db_path, auto_auth=auto_auth, **fields)

    assert _retest(parent_id).exit_code == 0

    assert bool(_child_of(db_path, parent_id)["auto_auth"]) is auto_auth


def test_retest_refuses_when_the_program_profile_is_gone(cli):
    programs, db_path, scanned = cli
    parent_id = _seed(db_path, **load_profile("acme").engagement_fields())
    (programs / "acme.toml").unlink()

    result = _retest(parent_id)

    assert result.exit_code != 0
    assert "acme.toml" in result.output.replace("\n", ""), result.output
    assert [e["id"] for e in _rows(db_path)] == [parent_id], "a refused retest must not create a child"
    assert scanned == [], "a refused retest must not start a scan"


def test_a_retest_without_a_program_is_unchanged(cli):
    _, db_path, _ = cli
    parent_id = _seed(db_path, intensity="stealth", strict_scope=True, scope_json='{"mode": "strict", "allowed": ["127.0.0.1"]}')

    assert _retest(parent_id).exit_code == 0

    child, parent = _child_of(db_path, parent_id), _row(db_path, parent_id)
    assert {c: child[c] for c in PROGRAM_COLUMNS} == {c: parent[c] for c in PROGRAM_COLUMNS}
    assert child["program"] == ""
