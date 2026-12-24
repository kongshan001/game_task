"""Under a bug bounty program, stored XSS leaves nothing a reader can see or lose.

`web.stored_xss` posts a `<script>alert(...)</script>` comment to public comment
and review endpoints and reads it back. On a program's production site that is
a dialog in every reader's browser, and nothing removed it. With an engagement
id and OAST on, the probe also posted payloads that send `document.cookie` to
the collaborator: on a shared page those are other users' session cookies.
"""

from __future__ import annotations

import html
import json
import re
import socket
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import parse_qsl

import pytest
from aiohttp import web

from engine.bugbounty import ScanPlan, load_profile
from engine.http_client import client_session
from engine.http_identity import bounty_header_name
from engine.orchestrator import engagement_context
from engine.probes import ProbeContext
from engine.probes._safety import apply_engagement_safety
from engine.probes.web.stored_xss import _field_canary, probe_stored_xss

OAST_HOST = "c0ffee.oast.test"


@dataclass
class Board:
    """A comment board, and everything it was sent."""

    accepts: tuple[str, ...] = ("comment",)
    renders_raw: str = "comment"
    returns_id: bool = True
    reported_id: int | None = None
    delete_status: int = 204
    next_id: int = 1
    comments: dict[int, tuple[str, str]] = field(default_factory=dict)
    requests: list[tuple[str, str, str, Any]] = field(default_factory=list)

    def sent(self, method: str) -> list[str]:
        return [path for m, path, _, _ in self.requests if m == method]

    def bodies(self) -> str:
        return "\n".join(body for _, _, body, _ in self.requests)

    def render(self, cid: int) -> str:
        name, value = self.comments[cid]
        return value if name == self.renders_raw else html.escape(value)


def _fields(raw: str) -> dict:
    try:
        parsed = json.loads(raw)
    except ValueError:
        return dict(parse_qsl(raw))
    return parsed if isinstance(parsed, dict) else {}


@pytest.fixture
async def board():
    state = Board()

    @web.middleware
    async def record(request: web.Request, handler):
        request["body"] = (await request.read()).decode("utf-8", "replace")
        state.requests.append((request.method, request.path, request["body"], request.headers.copy()))
        return await handler(request)

    async def create(request: web.Request) -> web.Response:
        body = _fields(request["body"])
        name = next((n for n in state.accepts if n in body), None)
        if name is None:
            return web.json_response({"error": "no comment"}, status=400)
        cid, state.next_id = state.next_id, state.next_id + 1
        state.comments[cid] = (name, str(body[name]))
        if not state.returns_id:
            return web.json_response({"status": "ok"}, status=201)
        return web.json_response({"id": state.reported_id or cid}, status=201)

    async def listing(request: web.Request) -> web.Response:
        items = "".join(f"<li>{state.render(cid)}</li>" for cid in state.comments)
        return web.Response(text=f"<ul>{items}</ul>", content_type="text/html")

    async def one(request: web.Request) -> web.Response:
        cid = int(request.match_info["cid"])
        if cid not in state.comments:
            return web.Response(status=404)
        return web.Response(text=f"<p>{state.render(cid)}</p>", content_type="text/html")

    async def delete(request: web.Request) -> web.Response:
        if state.delete_status == 204:
            state.comments.pop(int(request.match_info["cid"]), None)
        return web.Response(status=state.delete_status)

    app = web.Application(middlewares=[record])
    app.router.add_post("/comments", create)
    app.router.add_get("/comments", listing)
    app.router.add_get(r"/comments/{cid:\d+}", one)
    app.router.add_delete(r"/comments/{cid:\d+}", delete)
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
    (root / "acme.toml").write_text('handle = "acme"\nresearcher = "h1-alice"\nrps = 4.0\nscope = ["127.0.0.1"]\n')
    monkeypatch.setenv("PTAI_PROGRAMS_DIR", str(root))
    monkeypatch.setenv("PENTEST_AI_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.delenv("PTAI_BOUNTY_HEADER", raising=False)
    monkeypatch.delenv("PTAI_BOUNTY_HEADER_NAME", raising=False)
    return root


@pytest.fixture
def oast(monkeypatch):
    """A collaborator that hands out one host, and counts how often it was asked."""
    import engine.oob.registry as oob_registry

    asked: list[str] = []

    async def register(**kwargs: Any) -> str:
        asked.append(kwargs["target"])
        return OAST_HOST

    monkeypatch.setattr(oob_registry, "register_oob_probe", register)
    return asked


@pytest.fixture
def paced(monkeypatch):
    """Every URL that waited on the rate limiter."""
    from engine.probes import primitives

    urls: list[str] = []
    real = primitives._pace_request

    async def recording(extras, url=""):
        urls.append(url)
        return await real(extras, url)

    monkeypatch.setattr(primitives, "_pace_request", recording)
    return urls


def _row(base: str, *, program: bool) -> dict:
    row = {"id": "eng-acme", "target": base, "intensity": "normal"}
    return {**row, **load_profile("acme").engagement_fields()} if program else row


async def _probe(base: str, *, program: bool) -> list[dict]:
    """The probe on a session built the way a scan builds one for this engagement."""
    row = _row(base, program=program)
    extras: dict[str, Any] = {"engagement_id": row["id"]}
    apply_engagement_safety(extras, row)
    with engagement_context(row):
        async with client_session(extras=extras) as session:
            ctx = ProbeContext(session=session, base=base, candidate_endpoints=("/comments",))
            return await probe_stored_xss(ctx)


# ─── The canary ───────────────────────────────────────────────────────────


def test_the_canary_outside_a_program_is_the_one_it_always_was():
    assert _field_canary("comment", "0123456789ab") == "<script>alert('ptaiSX_0123456789ab_comment')</script>"


def test_the_canary_under_a_program_logs_instead_of_opening_a_dialog():
    canary = _field_canary("comment", "0123456789ab", quiet=True)
    assert "alert(" not in canary
    assert canary == "<script>console.log('ptaiSX_0123456789ab_comment')</script>"


@pytest.mark.asyncio
async def test_no_alert_reaches_a_program(programs, board, oast):
    base, state = board
    await _probe(base, program=True)
    assert "alert(" not in state.bodies()
    assert "console.log('ptaiSX_" in state.bodies()


@pytest.mark.asyncio
async def test_outside_a_program_the_alert_canary_is_still_posted(programs, board, oast):
    base, state = board
    findings = await _probe(base, program=False)
    assert re.fullmatch(r"<script>alert\('ptaiSX_[0-9a-f]{12}_comment'\)</script>", findings[0]["evidence"])
    assert "console.log(" not in state.bodies()


# ─── The finding survives ─────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_a_program_scan_still_reports_the_raw_sink(programs, board, oast):
    base, _ = board
    findings = await _probe(base, program=True)

    assert len(findings) == 1
    assert findings[0]["bug_class"] == "xss_stored"
    assert re.fullmatch(r"<script>console\.log\('ptaiSX_[0-9a-f]{12}_comment'\)</script>", findings[0]["evidence"])
    assert findings[0]["verification_recipe"] == {
        "oracle": "stored_xss",
        "store_url": f"{base}/comments",
        "store_param": "comment",
        "read_url": f"{base}/comments",
    }


@pytest.mark.asyncio
async def test_a_program_scan_reports_nothing_on_a_board_that_escapes(programs, board, oast):
    base, state = board
    state.renders_raw = ""
    assert await _probe(base, program=True) == []


# ─── Other readers' cookies ───────────────────────────────────────────────


@pytest.mark.asyncio
async def test_no_cookie_payload_is_posted_under_a_program(programs, board, oast):
    base, state = board
    await _probe(base, program=True)

    assert OAST_HOST not in state.bodies()
    assert "document.cookie" not in state.bodies()
    assert oast == [], "a collaborator host was allocated for a payload that must not be sent"


@pytest.mark.asyncio
async def test_cookie_payloads_are_still_posted_outside_a_program(programs, board, oast):
    """Control: the same session extras without a program, so the test above cannot pass vacuously."""
    base, state = board
    await _probe(base, program=False)

    assert OAST_HOST in state.bodies()
    assert "document.cookie" in state.bodies()


# ─── Cleaning up ──────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_the_comment_is_deleted_after_the_read_back(programs, board, oast, paced):
    base, state = board
    findings = await _probe(base, program=True)

    assert len(findings) == 1
    assert state.sent("DELETE") == ["/comments/1"]
    order = [(method, path) for method, path, _, _ in state.requests]
    assert order.index(("DELETE", "/comments/1")) > order.index(("GET", "/comments"))
    assert state.comments == {}, "the probe's comment is still on the board"

    headers = next(h for method, _, _, h in state.requests if method == "DELETE")
    assert headers.get(bounty_header_name()) == "h1-alice"
    assert f"{base}/comments/1" in paced
    assert len(paced) == len(state.requests), "a request went out without waiting on the rate limiter"


@pytest.mark.asyncio
async def test_each_comment_the_probe_created_is_deleted_once(programs, board, oast):
    base, state = board
    state.accepts = ("comment", "text")
    state.renders_raw = "text"
    findings = await _probe(base, program=True)

    assert [f["verification_recipe"]["store_param"] for f in findings] == ["text"]
    assert state.sent("DELETE") == ["/comments/1", "/comments/2"]
    assert state.comments == {}


@pytest.mark.asyncio
async def test_nothing_is_deleted_when_the_write_returned_no_id(programs, board, oast):
    base, state = board
    state.returns_id = False
    findings = await _probe(base, program=True)

    assert len(findings) == 1
    assert state.sent("DELETE") == []


@pytest.mark.asyncio
async def test_a_refused_delete_is_sent_once_and_keeps_the_finding(programs, board, oast):
    base, state = board
    state.delete_status = 405
    findings = await _probe(base, program=True)

    assert len(findings) == 1
    assert state.sent("DELETE") == ["/comments/1"]


@pytest.mark.asyncio
async def test_an_id_that_is_not_the_probes_comment_is_left_alone(programs, board, oast):
    """A create response can name a parent or an author before the new object."""
    base, state = board
    state.comments[1] = ("comment", "a reader's review")
    state.next_id, state.reported_id = 2, 1
    findings = await _probe(base, program=True)

    assert len(findings) == 1
    assert state.sent("DELETE") == []
    assert state.comments[1] == ("comment", "a reader's review")


@pytest.mark.asyncio
async def test_nothing_is_deleted_outside_a_program(programs, board, oast):
    base, state = board
    await _probe(base, program=False)
    assert state.sent("DELETE") == []


# ─── The dry run ──────────────────────────────────────────────────────────


_STORED_XSS_LINE = "    stored XSS  "


def _dry_run() -> list[str]:
    return ScanPlan(profile=load_profile("acme"), hosts=["127.0.0.1"], estimated_requests=3000).render().splitlines()


def test_the_probe_does_not_run_under_a_program(programs):
    lines = _dry_run()

    assert any("web.stored_xss (shared-state)" in ln for ln in lines)
    assert not [ln for ln in lines if ln.startswith(_STORED_XSS_LINE)]


def test_the_dry_run_drops_the_stored_xss_line_when_the_probe_will_not_run(programs, monkeypatch):
    import engine.bugbounty as bugbounty

    monkeypatch.setattr(bugbounty, "BOUNTY_EXCLUDED_TAGS", (*bugbounty.BOUNTY_EXCLUDED_TAGS, "destructive-low"))
    lines = _dry_run()

    assert any("web.stored_xss (destructive-low)" in ln for ln in lines)
    assert not [ln for ln in lines if ln.startswith(_STORED_XSS_LINE)]
