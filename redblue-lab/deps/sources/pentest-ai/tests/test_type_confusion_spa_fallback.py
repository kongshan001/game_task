"""Type confusion must not be found, or verified, on a page that never read
the request.

A single-page app answers every unknown path, POST included, with its HTML
shell and a 200. That shell contains short strings such as ``-1`` (a CSS
``unicode-range``) and ``0``, so "200 and the value appears in the body" is
true for the perturbed value while the junk control string is absent. Seen on
Juice Shop with 1.6.2: three VERIFIED findings at ``/cart/add``, a path the
app does not have.

Two rules pin it. Acceptance needs a JSON response, and the junk control has
to be refused by the server, not merely missing from the body.
"""
from __future__ import annotations

import socket

import aiohttp
import pytest
import pytest_asyncio
from aiohttp import web

from engine.oracles import build_oracle_from_finding
from engine.probes import ProbeContext
from engine.probes.web.type_confusion import probe_type_confusion

_SHELL = (
    "<!doctype html><html><head><style>@font-face{font-family:x;"
    "unicode-range:U+0100-02AF,U+1EA0-1EF9,U+20A0-20AB}</style></head>"
    "<body><app-root></app-root><script src='main.js'></script></body></html>"
)


@pytest.fixture(autouse=True)
def _stub_auth(monkeypatch):
    async def _fake_acquire(session, base):
        return {"token": "t"}

    monkeypatch.setattr("engine.probes.auth.runner.acquire_test_auth", _fake_acquire)
    monkeypatch.setattr("engine.probes.auth.runner.auth_headers", lambda c: {})


def _finding(bad_value: int) -> dict:
    return {
        "title": "Type confusion: quantity accepted at /cart/add",
        "target": "http://t/cart/add",
        "verification_recipe": {
            "oracle": "type_confusion",
            "url": "http://t/cart/add",
            "param": "quantity",
            "bad_value": bad_value,
            "good_value": 1,
            "accept_marker": None,
        },
    }


@pytest_asyncio.fixture
async def spa_url():
    async def shell(request: web.Request) -> web.Response:
        return web.Response(status=200, text=_SHELL, content_type="text/html")

    app = web.Application()
    app.router.add_route("*", "/{tail:.*}", shell)
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    await web.TCPSite(runner, "127.0.0.1", port).start()
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        await runner.cleanup()


@pytest.mark.asyncio
async def test_probe_finds_nothing_on_a_spa_fallback_page(spa_url):
    async with aiohttp.ClientSession() as session:
        ctx = ProbeContext(session=session, base=spa_url, captured_auth={"token": "t"})
        findings = await probe_type_confusion(ctx)

    assert findings == []


@pytest.mark.asyncio
async def test_oracle_abstains_on_a_spa_fallback_page(monkeypatch):
    async def fake_post_json(session, url, payload, headers=None, **kw):
        return 200, {"Content-Type": "text/html"}, _SHELL

    monkeypatch.setattr("engine.probes.primitives.http_post_json", fake_post_json)
    oracle = build_oracle_from_finding(_finding(-1), object(), "stealth")
    result = await oracle.verify()

    assert not result.passed


@pytest.mark.asyncio
async def test_oracle_abstains_when_the_junk_control_is_answered_200(monkeypatch):
    async def fake_post_json(session, url, payload, headers=None, **kw):
        # A JSON endpoint that ignores the field. The body holds -5 for an
        # unrelated reason and the junk string is not echoed.
        return 200, {"Content-Type": "application/json"}, '{"ok": true, "balance": -5}'

    monkeypatch.setattr("engine.probes.primitives.http_post_json", fake_post_json)
    oracle = build_oracle_from_finding(_finding(-5), object(), "stealth")
    result = await oracle.verify()

    assert not result.passed
