"""Behaviour of the shared session factory: one rate budget, safe dedup.

Two properties are load-bearing here.

**One budget.** `_apply_max_rps` used to keep its lock and timestamp in the
per-session extras dict, so each of the 26 session construction sites spent its
own budget. Two sessions at a declared 2 rps delivered 4. The factory shares
that state at module level.

**Dedup that cannot delete a finding.** Of 4,232 duplicate requests measured in
one honeypot engagement, 2,290 were POST and 1,861 GET. Caching a POST would
break the race-condition probe, which sends 96 identical POSTs on purpose, and
caching a GET across a write would make a stored-XSS or IDOR oracle read back a
stale body and lose the finding.
"""

from __future__ import annotations

import asyncio
import socket
import time

import pytest
from aiohttp import web

from engine.http_client import (
    ResponseCache,
    client_session,
    reset_shared_pacing_state,
    with_cache,
)
from engine.probes.primitives import http_get, http_post_json


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
async def counting_server():
    """Serves a mutable body and counts every request it receives."""
    state = {"hits": [], "body": "original"}

    async def read(request: web.Request) -> web.Response:
        state["hits"].append(("GET", request.path))
        return web.Response(text=state["body"])

    async def write(request: web.Request) -> web.Response:
        state["hits"].append(("POST", request.path))
        state["body"] = "mutated"
        return web.json_response({"ok": True})

    app = web.Application()
    app.router.add_get("/read", read)
    app.router.add_post("/write", write)

    port = _free_port()
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", port)
    await site.start()
    try:
        yield f"http://127.0.0.1:{port}", state
    finally:
        await runner.cleanup()


@pytest.fixture(autouse=True)
def _clean_pacing():
    reset_shared_pacing_state()
    yield
    reset_shared_pacing_state()


@pytest.mark.asyncio
async def test_two_sessions_share_one_rate_budget(counting_server):
    """The bug this factory exists for: N sessions must not mean N budgets."""
    base, state = counting_server
    rps = 4.0
    per_session = 4

    async def drive():
        async with client_session(extras={"max_rps": rps}) as s:
            for _ in range(per_session):
                await http_get(s, f"{base}/read")

    start = time.monotonic()
    await asyncio.gather(drive(), drive())
    elapsed = time.monotonic() - start

    total = per_session * 2
    assert len(state["hits"]) == total
    # 8 requests at 4 rps cannot finish faster than (8-1)/4 seconds. With
    # per-session state the two sessions interleave freely and this lands at
    # roughly half the floor.
    floor = (total - 1) / rps
    assert elapsed >= floor * 0.9, (
        f"{total} requests at {rps} rps took {elapsed:.2f}s, under the {floor:.2f}s "
        f"floor, so the two sessions are not sharing one budget"
    )


@pytest.mark.asyncio
async def test_repeated_read_is_served_from_cache(counting_server):
    base, state = counting_server
    async with client_session(extras=with_cache()) as s:
        first = await http_get(s, f"{base}/read")
        second = await http_get(s, f"{base}/read")

    assert first == second
    assert len(state["hits"]) == 1, f"cache did not dedup: {state['hits']}"


@pytest.mark.asyncio
async def test_identical_posts_are_never_cached(counting_server):
    """The race-condition probe sends 96 identical POSTs and means all of them."""
    base, state = counting_server
    async with client_session(extras=with_cache()) as s:
        for _ in range(3):
            await http_post_json(s, f"{base}/write", {"a": 1})

    posts = [h for h in state["hits"] if h[0] == "POST"]
    assert len(posts) == 3, f"a POST was served from cache: {state['hits']}"


@pytest.mark.asyncio
async def test_write_invalidates_cached_read_so_oracles_still_see_the_change(
    counting_server,
):
    """Read-after-write. Without invalidation a stored-XSS oracle loses its finding."""
    base, state = counting_server
    async with client_session(extras=with_cache()) as s:
        _, _, before = await http_get(s, f"{base}/read")
        await http_post_json(s, f"{base}/write", {"a": 1})
        _, _, after = await http_get(s, f"{base}/read")

    assert before == "original"
    assert after == "mutated", "cached read survived a write; the finding would vanish"


@pytest.mark.asyncio
async def test_cache_is_off_unless_asked_for(counting_server):
    base, state = counting_server
    async with client_session(extras={"max_rps": 0}) as s:
        await http_get(s, f"{base}/read")
        await http_get(s, f"{base}/read")

    assert len(state["hits"]) == 2, "caching happened without with_cache()"


@pytest.mark.asyncio
async def test_suppressed_jitter_bypasses_the_cache(counting_server):
    """Deliberate concurrent bursts must reach the target every time."""
    base, state = counting_server
    extras = with_cache()
    extras["_suppress_jitter"] = True
    async with client_session(extras=extras) as s:
        await http_get(s, f"{base}/read")
        await http_get(s, f"{base}/read")

    assert len(state["hits"]) == 2, "burst reads were deduped"


def test_cache_invalidates_only_the_host_that_was_written():
    cache = ResponseCache()
    cache.store("GET", "http://a.test/x", (200, {}, "a"))
    cache.store("GET", "http://b.test/y", (200, {}, "b"))

    cache.note_write("POST", "http://a.test/anything")

    assert cache.get("GET", "http://a.test/x") is None
    assert cache.get("GET", "http://b.test/y") == (200, {}, "b")


def test_cache_refuses_to_store_a_write():
    cache = ResponseCache()
    cache.store("POST", "http://a.test/x", (200, {}, "nope"))
    assert cache.get("POST", "http://a.test/x") is None


@pytest.mark.asyncio
async def test_two_principals_reading_one_url_do_not_share_a_cache_entry(
    counting_server,
):
    """The defect that deleted findings on a measured honeypot run.

    A URL-only cache key cost three real findings: `BOLA: cross-user read by
    authenticated low-priv account`, `Stored SSTI: 'bio' field evaluated as
    jinja2 template on read-back` and `Authenticated IDOR: sequential IDs return
    distinct user records without auth`. Every differential-privilege oracle
    reads the same URL as two principals and compares the bodies, so handing
    principal B the entry cached for principal A erases the difference it exists
    to find.
    """
    base, state = counting_server
    async with client_session(extras=with_cache()) as s:
        await http_get(s, f"{base}/read", headers={"Authorization": "Bearer alice"})
        await http_get(s, f"{base}/read", headers={"Authorization": "Bearer bob"})

    assert len(state["hits"]) == 2, (
        "bob was served alice's cached body, so a cross-user read would look "
        f"identical and the finding would vanish: {state['hits']}"
    )


@pytest.mark.asyncio
async def test_same_principal_still_hits_the_cache(counting_server):
    """Identity in the key must not defeat caching for one principal."""
    base, state = counting_server
    headers = {"Authorization": "Bearer alice"}
    async with client_session(extras=with_cache()) as s:
        await http_get(s, f"{base}/read", headers=headers)
        await http_get(s, f"{base}/read", headers=headers)

    assert len(state["hits"]) == 1, f"identical principal did not dedup: {state['hits']}"


def test_volatile_headers_do_not_split_the_key():
    """A per-request id or a rotated UA must not make every read a miss."""
    from engine.http_client import request_identity

    a = request_identity({"Authorization": "x", "X-Request-ID": "1", "User-Agent": "ua1"})
    b = request_identity({"Authorization": "x", "X-Request-ID": "2", "User-Agent": "ua2"})
    assert a == b

    c = request_identity({"Authorization": "y", "X-Request-ID": "1", "User-Agent": "ua1"})
    assert a != c


def test_custom_auth_headers_split_the_key():
    """Probes authenticate through custom headers, not only Authorization."""
    from engine.http_client import request_identity

    for header in ("X-Auth-Token", "X-API-Key", "X-Forwarded-User", "Cookie"):
        assert request_identity({header: "a"}) != request_identity({header: "b"}), header
