"""Payloads four probes hold back under a bug bounty program.

`web.reflected_xss` logged in with an injection payload and posted
`javascript:alert` content to product and feedback endpoints.
`web.cve_poc_primitives` stored an `onerror=alert` comment, sent prototype
pollution keys and a regex-backtracking header. `web.ssti_stored` replaced the
session account's username and image URL with script payloads.
`web.file_upload_validation` uploaded a zip that writes outside the upload
directory and a YAML alias bomb. None of the four carries a tag bounty mode
refuses, so all of it reached a program's production site.
"""

from __future__ import annotations

import json
import socket
from dataclasses import dataclass, field
from typing import Any

import pytest
from aiohttp import web

from engine.bugbounty import ScanPlan, load_profile
from engine.http_client import client_session
from engine.orchestrator import engagement_context
from engine.probes import ProbeContext
from engine.probes._safety import GATED_VARIANTS, apply_engagement_safety
from engine.probes.web.cve_poc_primitives import probe_cve_poc_primitives
from engine.probes.web.file_upload_validation import probe_file_upload_validation
from engine.probes.web.reflected_xss import probe_reflected_xss
from engine.probes.web.ssti_stored import probe_ssti_stored

TOKEN = "t" * 40
MANIFEST = {
    "dependencies": {
        "marsdb": "0.6.10",
        "minimist": "1.2.5",
        "jsonwebtoken": "8.5.0",
        "sanitize-html": "2.3.1",
        "http-cache-semantics": "4.1.0",
        "tough-cookie": "4.1.2",
    }
}


@dataclass
class Target:
    """A target that accepts everything, and what it was sent."""

    requests: list[tuple[str, str, str, dict[str, str]]] = field(default_factory=list)

    def sent(self, method: str, path: str) -> list[str]:
        return [body for m, p, body, _ in self.requests if m == method and p == path]

    def paths(self, method: str) -> set[str]:
        return {p for m, p, _, _ in self.requests if m == method}

    def everything(self) -> str:
        return "\n".join(f"{body}\n{json.dumps(headers)}" for _, _, body, headers in self.requests)


@pytest.fixture
async def target():
    state = Target()

    async def handle(request: web.Request) -> web.Response:
        body = (await request.read()).decode("latin-1")
        state.requests.append((request.method, request.path, body, dict(request.headers)))
        if request.path == "/ftp/package.json.bak":
            return web.json_response(MANIFEST)
        if request.path == "/rest/user/login":
            return web.json_response({"authentication": {"token": TOKEN}})
        if "does-not-exist" in request.path:
            return web.Response(status=404)
        if request.path == "/rest/captcha/":
            return web.json_response({"captchaId": 1, "answer": "4"})
        return web.Response(text="ok", content_type="text/plain")

    app = web.Application(client_max_size=4 * 1024 * 1024)
    app.router.add_route("*", "/{tail:.*}", handle)
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    await web.SockSite(runner, sock).start()
    try:
        yield f"http://127.0.0.1:{sock.getsockname()[1]}", state
    finally:
        await runner.cleanup()


@pytest.fixture
def programs(tmp_path, monkeypatch):
    root = tmp_path / "programs"
    root.mkdir()
    (root / "acme.toml").write_text('handle = "acme"\nresearcher = "h1-alice"\nrps = 50.0\nscope = ["127.0.0.1"]\n')
    monkeypatch.setenv("PTAI_PROGRAMS_DIR", str(root))
    monkeypatch.setenv("PENTEST_AI_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("PTAI_AUTO_AUTH", "1")
    monkeypatch.delenv("PTAI_BOUNTY_HEADER", raising=False)
    monkeypatch.delenv("PTAI_BOUNTY_HEADER_NAME", raising=False)
    return root


async def _run(probe: Any, base: str, *, program: bool, **ctx_fields: Any) -> list[dict]:
    """A probe on a session built the way a scan builds one for this engagement."""
    row = {"id": "eng-acme", "target": base, "intensity": "normal"}
    if program:
        row |= load_profile("acme").engagement_fields()
    extras: dict[str, Any] = {"engagement_id": row["id"]}
    apply_engagement_safety(extras, row)
    with engagement_context(row):
        async with client_session(extras=extras) as session:
            return await probe(ProbeContext(session=session, base=base, **ctx_fields))


# ─── web.reflected_xss ────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_reflected_xss_stores_nothing_under_a_program(programs, target):
    base, state = target
    await _run(probe_reflected_xss, base, program=True)

    assert state.paths("POST") == set()
    assert not state.paths("GET") & {"/rest/saveLoginIp", "/rest/saveLoginIp/"}
    assert "/search" in state.paths("GET")


@pytest.mark.asyncio
async def test_reflected_xss_outside_a_program_sends_what_it_did(programs, target):
    base, state = target
    await _run(probe_reflected_xss, base, program=False)

    assert "' OR 1=1--" in state.sent("POST", "/rest/user/login")[0]
    assert "javascript:alert" in state.sent("POST", "/api/Products/")[0]
    assert "javascript:alert" in state.sent("POST", "/api/Feedbacks/")[0]
    assert "/rest/saveLoginIp" in state.paths("GET")


# ─── web.cve_poc_primitives ───────────────────────────────────────────────

HELD_BACK = ("ptai-xss-cve", "__proto__", '"prototype"', ",,,,,,,,,,")


@pytest.mark.asyncio
async def test_cve_checks_hold_back_stored_script_pollution_and_redos_under_a_program(programs, target):
    base, state = target
    await _run(probe_cve_poc_primitives, base, program=True)

    sent = state.everything()
    assert not [marker for marker in HELD_BACK if marker in sent]
    assert state.paths("POST") == set()
    assert "/rest/user/whoami" in state.paths("GET")


@pytest.mark.asyncio
async def test_cve_checks_outside_a_program_send_every_primitive(programs, target):
    base, state = target
    await _run(probe_cve_poc_primitives, base, program=False)

    sent = state.everything()
    assert [marker for marker in HELD_BACK if marker in sent] == list(HELD_BACK)
    assert "ptai-xss-cve" in state.sent("POST", "/api/Feedbacks/")[0]


# ─── web.ssti_stored ──────────────────────────────────────────────────────

OWN_SESSION = {"token": TOKEN, "kind": "bearer"}


@pytest.mark.asyncio
async def test_ssti_leaves_the_session_account_its_name_under_a_program(programs, target):
    base, state = target
    await _run(probe_ssti_stored, base, program=True, captured_auth=OWN_SESSION)

    assert state.sent("POST", "/profile/image/url") == []
    assert "alert(" not in state.everything()
    assert state.sent("POST", "/profile/update")


@pytest.mark.asyncio
async def test_ssti_outside_a_program_still_tries_the_profile_overwrite(programs, target):
    base, state = target
    await _run(probe_ssti_stored, base, program=False, captured_auth=OWN_SESSION)

    assert "script-src" in state.sent("POST", "/profile/image/url")[0]
    assert any("alert" in body for body in state.sent("POST", "/profile"))


# ─── web.file_upload_validation ───────────────────────────────────────────


@pytest.mark.asyncio
async def test_upload_sends_no_zip_slip_and_no_yaml_bomb_under_a_program(programs, target):
    base, state = target
    findings = await _run(probe_file_upload_validation, base, program=True, candidate_endpoints=("/file-upload",))

    uploads = "\n".join(state.sent("POST", "/file-upload"))
    assert "complaints.zip" not in uploads and "bomb.yml" not in uploads
    assert "../../" not in uploads
    assert "baseline.pdf" in uploads and "exploit.exe" in uploads and "polyglot.jpg" in uploads
    assert findings
    assert not [f for f in findings if "zip" in json.dumps(f).lower() or "yaml" in json.dumps(f).lower()]
    assert "/main.js" not in state.paths("GET")


@pytest.mark.asyncio
async def test_upload_outside_a_program_sends_all_six_shots(programs, target):
    base, state = target
    await _run(probe_file_upload_validation, base, program=False, candidate_endpoints=("/file-upload",))

    uploads = "\n".join(state.sent("POST", "/file-upload"))
    assert "complaints.zip" in uploads and "bomb.yml" in uploads
    assert "../../ftp/legal.md" in uploads


# ─── Dry run ──────────────────────────────────────────────────────────────

NEW_VARIANTS = (
    "reflected_xss.stored_writes",
    "cve_poc.stored_xss",
    "cve_poc.prototype_pollution",
    "cve_poc.redos",
    "ssti_stored.profile_overwrite",
    "file_upload.zip_slip",
    "file_upload.yaml_bomb",
)


def test_the_dry_run_names_each_payload_held_back(programs):
    plan = ScanPlan(profile=load_profile("acme"), hosts=["127.0.0.1"], estimated_requests=10).render()
    for key in NEW_VARIANTS:
        assert GATED_VARIANTS[key][1] in plan, key


def test_each_new_variant_carries_a_tag_bounty_mode_refuses(programs):
    excluded = load_profile("acme").engagement_fields()["exclude_probe_tags"].split(",")
    for key in NEW_VARIANTS:
        assert GATED_VARIANTS[key][0] in excluded, key
