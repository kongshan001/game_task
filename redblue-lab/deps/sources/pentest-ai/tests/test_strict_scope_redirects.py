"""Under strict scope, redirects inside scope are followed and nothing else is.

Measured on the honeypot when bug bounty mode first turned strict_scope on:

- GET, form POST and raw POST refused every redirect, in scope or not. Stored
  SSTI reads its render off the 302 a form POST returns, so a critical vanished.
- JSON POST, PUT, PATCH and DELETE followed every redirect, out of scope
  included, because nothing told aiohttp otherwise.
- A followed redirect paid the rate limiter once for two requests. The verify
  phase's login replays (POST /login -> 302 /dashboard) peaked at 21 requests in
  one second against a declared 10.
"""

from __future__ import annotations

import socket

import pytest
from aiohttp import web

from engine.http_client import client_session
from engine.probes import primitives
from engine.probes.primitives import http_get, http_post_form, http_post_json


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
async def redirecting_server():
    hits: list[str] = []

    async def bounce(request: web.Request) -> web.Response:
        hits.append(f"{request.method} {request.path}")
        raise web.HTTPFound("/landing")

    async def bounce_off_scope(request: web.Request) -> web.Response:
        hits.append(f"{request.method} {request.path}")
        raise web.HTTPFound("http://off-scope.invalid/steal")

    async def landing(request: web.Request) -> web.Response:
        hits.append(f"{request.method} {request.path}")
        return web.Response(text="rendered marker-13289")

    app = web.Application()
    app.router.add_route("*", "/bounce", bounce)
    app.router.add_route("*", "/off", bounce_off_scope)
    app.router.add_get("/landing", landing)
    port = _free_port()
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "127.0.0.1", port).start()
    try:
        yield f"http://127.0.0.1:{port}", hits
    finally:
        await runner.cleanup()


def _strict(base: str) -> dict:
    return {"strict_scope": True, "engagement_target": base}


@pytest.mark.asyncio
async def test_form_post_follows_an_in_scope_redirect(redirecting_server):
    base, hits = redirecting_server
    async with client_session(extras=_strict(base)) as s:
        status, _, body = await http_post_form(s, base + "/bounce", {"bio": "x"})
    assert status == 200
    assert "marker-13289" in body
    assert hits == ["POST /bounce", "GET /landing"]


@pytest.mark.asyncio
async def test_json_post_does_not_follow_a_redirect_out_of_scope(redirecting_server):
    base, hits = redirecting_server
    async with client_session(extras=_strict(base)) as s:
        status, headers, _ = await http_post_json(s, base + "/off", {"a": 1})
    assert status == 302, "the redirect itself comes back; the off-scope hop is refused"
    assert "off-scope.invalid" in headers.get("Location", "")
    assert hits == ["POST /off"]


@pytest.mark.asyncio
async def test_get_does_not_follow_when_the_caller_did_not_ask(redirecting_server):
    base, hits = redirecting_server
    async with client_session(extras=_strict(base)) as s:
        status, _, _ = await http_get(s, base + "/bounce")
    assert status == 302
    assert hits == ["GET /bounce"]


@pytest.mark.asyncio
async def test_every_hop_pays_the_rate_limiter(redirecting_server, monkeypatch):
    base, _ = redirecting_server
    paced: list[str] = []
    real = primitives._pace_request

    async def counting(extras, url):
        paced.append(url)
        return await real(extras, url)

    monkeypatch.setattr(primitives, "_pace_request", counting)
    async with client_session(extras=_strict(base)) as s:
        await http_post_json(s, base + "/bounce", {"a": 1})
    assert paced == [base + "/bounce", base + "/landing"]
