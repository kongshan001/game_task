"""`ptai findings` shows the oracle verdict, not the stored status.

`status` defaults to `confirmed`, so a finding no oracle had proved read as
confirmed in the table.
"""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, MagicMock, patch

from typer.testing import CliRunner

from cli.main import app

runner = CliRunner()
WIDE = {"COLUMNS": "200"}

_UNSET = object()


def _row(finding_id: str, title: str, severity: str, verdict: object = _UNSET) -> dict:
    row = {
        "id": finding_id,
        "engagement_id": "eng-1",
        "title": title,
        "severity": severity,
        "category": "web",
        "target": "http://app.test/api",
        "status": "confirmed",
        "cvss_score": 7.5,
        "cwe_id": "CWE-89",
    }
    if verdict is not _UNSET:
        row["verdict"] = verdict
    return row


VERIFIED = _row("aaaa1111-2222", "Proven SQLi", "medium", "verified")
CANDIDATE = _row("bbbb3333-4444", "Unproven RCE", "critical", "candidate")


def _findings(rows: list[dict], *args: str):
    db = MagicMock()
    db.get_findings = AsyncMock(return_value=rows)
    db.close = AsyncMock()
    with patch("engine.findings_db.FindingsDB", return_value=db):
        return runner.invoke(app, ["findings", "eng-1", *args], env=WIDE)


def test_table_shows_the_verdict_and_a_short_id_never_the_status():
    result = _findings([CANDIDATE, VERIFIED])

    assert result.exit_code == 0, result.output
    assert "confirmed" not in result.output.lower()
    assert "Status" not in result.output
    assert "Verdict" in result.output
    assert "VERIFIED" in result.output
    assert "candidate" in result.output
    for row in (VERIFIED, CANDIDATE):
        assert row["id"][:8] in result.output
        assert row["id"] not in result.output


def test_verified_sorts_first_then_severity_and_ties_keep_their_order():
    rows = [
        _row("c0000001-0000", "Cand high first", "high", "candidate"),
        _row("c0000002-0000", "Cand critical", "critical", "candidate"),
        _row("c0000003-0000", "Cand high second", "high", "candidate"),
        _row("c0000004-0000", "Proven medium", "medium", "verified"),
        _row("c0000005-0000", "Proven high", "high", "verified"),
    ]

    out = _findings(rows).output

    order = sorted(
        ("Proven high", "Proven medium", "Cand critical", "Cand high first", "Cand high second"),
        key=out.index,
    )
    assert order == [
        "Proven high",
        "Proven medium",
        "Cand critical",
        "Cand high first",
        "Cand high second",
    ]


def test_verdict_option_keeps_only_that_verdict():
    verified_only = _findings([CANDIDATE, VERIFIED], "--verdict", "verified").output
    assert "Proven SQLi" in verified_only
    assert "Unproven RCE" not in verified_only

    candidate_only = _findings([CANDIDATE, VERIFIED], "--verdict", "candidate").output
    assert "Unproven RCE" in candidate_only
    assert "Proven SQLi" not in candidate_only


def test_verdict_option_accepts_refuted():
    refuted = _row("dddd5555-6666", "Disproved XSS", "high", "refuted")

    out = _findings([CANDIDATE, refuted, VERIFIED], "--verdict", "refuted").output

    assert "Disproved XSS" in out
    assert "refuted" in out
    assert "Unproven RCE" not in out
    assert "Proven SQLi" not in out


def test_an_unknown_verdict_exits_2_with_one_line():
    for extra in ([], ["--ci"]):
        result = _findings([CANDIDATE, VERIFIED], "--verdict", "confirmed", *extra)

        assert result.exit_code == 2, result.output
        lines = [line for line in result.output.splitlines() if line.strip()]
        assert len(lines) == 1, result.output
        for valid in ("verified", "candidate", "refuted"):
            assert valid in lines[0]
        assert "Proven SQLi" not in result.output


def test_ci_json_is_byte_identical_to_the_stored_rows():
    rows = [CANDIDATE, VERIFIED, _row("eeee7777-8888", "Legacy row", "low", None)]

    result = _findings(rows, "--ci")

    assert result.exit_code == 0
    assert result.output == json.dumps(rows, default=str) + "\n"


def test_ci_json_keeps_its_shape_under_the_verdict_filter():
    result = _findings([CANDIDATE, VERIFIED], "--ci", "--verdict", "verified")

    data = json.loads(result.output)
    assert data == [VERIFIED]
    assert [(k, type(v)) for k, v in data[0].items()] == [(k, type(v)) for k, v in VERIFIED.items()]


def test_a_finding_stored_without_a_verdict_reads_as_candidate():
    rows = [
        _row("ffff0001-0000", "Null verdict", "high", None),
        _row("ffff0002-0000", "Absent verdict", "low"),
    ]

    result = _findings(rows)

    assert "confirmed" not in result.output.lower()
    assert result.output.count("candidate") == 2

    filtered = _findings(rows + [VERIFIED], "--verdict", "candidate").output
    assert "Null verdict" in filtered
    assert "Absent verdict" in filtered
    assert "Proven SQLi" not in filtered
