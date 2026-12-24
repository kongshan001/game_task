"""publish must not wait on the ollama e2e cell.

The ollama cell shared a matrix job with the deterministic cell. When it hit
its 40 minute timeout the whole matrix job read "cancelled", and publish
(needs: build, release-e2e) was skipped, so v1.5.0 got a GitHub release on
2026-10-07 and never reached PyPI.
"""
from __future__ import annotations

from pathlib import Path

import yaml

WORKFLOW = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "release.yml"


def _cells(job: dict) -> list[str]:
    matrix = (job.get("strategy") or {}).get("matrix") or {}
    return [c.get("name") for c in matrix.get("provider") or []]


def test_publish_never_waits_on_a_job_that_runs_the_ollama_cell():
    jobs = yaml.safe_load(WORKFLOW.read_text())["jobs"]
    needs = jobs["publish"]["needs"]
    needs = [needs] if isinstance(needs, str) else needs
    for name in needs:
        assert "ollama" not in _cells(jobs[name]), f"publish waits on {name}, which runs the ollama cell"


def test_publish_still_waits_on_build_and_the_deterministic_cell():
    jobs = yaml.safe_load(WORKFLOW.read_text())["jobs"]
    needs = jobs["publish"]["needs"]
    assert "build" in needs
    assert any("deterministic" in _cells(jobs[n]) for n in needs)


def test_the_ollama_cell_still_runs_and_cannot_fail_the_workflow():
    jobs = yaml.safe_load(WORKFLOW.read_text())["jobs"]
    ollama = [j for j in jobs.values() if "ollama" in _cells(j)]
    assert len(ollama) == 1
    assert ollama[0].get("continue-on-error") is True
