"""Adaptive pacing: wait when the target asks, slow when it struggles, stop if it keeps struggling.

Before this, a 429 slept at most 30 seconds and gave up after three tries, so a
program asking for a two-minute pause got three retries inside it and then lost
the finding the request was carrying. And nothing noticed a target slowing
down: the entity-expansion probe that OOM-killed Juice Shop on 2026-10-11 ran
at full rate to the end.
"""

from __future__ import annotations

import socket
import time
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime

import pytest
from aiohttp import web

from engine import adaptive_pacing
from engine.http_client import _SHARED_PACING, client_session, reset_shared_pacing_state
from engine.probes.primitives import http_get

pytestmark = pytest.mark.needs_real_pacing


@pytest.fixture(autouse=True)
def _clean():
    reset_shared_pacing_state()
    yield
    reset_shared_pacing_state()


@pytest.fixture
def parks(monkeypatch):
    """Record park durations instead of sleeping through them."""
    seen: list[float] = []

    async def fake(seconds):
        seen.append(seconds)

    monkeypatch.setattr(adaptive_pacing, "_park_sleep", fake)
    return seen


def _http_date(seconds_from_now: int) -> str:
    return format_datetime(datetime.now(timezone.utc) + timedelta(seconds=seconds_from_now), usegmt=True)


SHAPES = {
    "retry-after seconds": {"Retry-After": "40"},
    "retry-after date": lambda: {"Retry-After": _http_date(45)},
    "legacy x-ratelimit": lambda: {"X-RateLimit-Limit": "100", "X-RateLimit-Remaining": "0",
                                   "X-RateLimit-Reset": str(int(time.time()) + 45)},
    "ratelimit triple": {"RateLimit-Limit": "100", "RateLimit-Remaining": "0", "RateLimit-Reset": "45"},
    "structured draft": {"RateLimit": '"default";r=0;t=50', "RateLimit-Policy": '"default";q=100;w=60'},
}


def _headers(shape):
    h = SHAPES[shape]
    return h() if callable(h) else dict(h)


@pytest.mark.parametrize("shape", list(SHAPES))
def test_every_header_shape_says_how_long_to_wait(shape):
    wait = adaptive_pacing.parse_rate_signal(_headers(shape)).wait_s()
    assert 38 <= wait <= 61, f"{shape}: {wait}"


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


async def _serve(handler):
    app = web.Application()
    app.router.add_get("/{tail:.*}", handler)
    port = _free_port()
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "127.0.0.1", port).start()
    return runner, f"http://127.0.0.1:{port}"


def _bounty_extras(rps: float = 20.0) -> dict:
    return {"max_rps": rps, "respect_rate_limits": True}


@pytest.mark.parametrize("shape", list(SHAPES))
@pytest.mark.asyncio
async def test_a_long_rate_limit_parks_and_the_finding_still_arrives(shape, parks):
    """The brief's acceptance: >30s in each header shape, finding produced after the park."""
    import engine.probes.web  # noqa: F401
    from engine.probes import ProbeContext, registry

    calls = {"n": 0}

    async def handler(request):
        calls["n"] += 1
        if calls["n"] == 1:
            return web.Response(status=429, headers=_headers(shape), text="slow down")
        return web.Response(text="internal: secret-marker")

    @registry.probe(name="test.park_and_find", bug_class="info_disclosure", severity_max="high")
    async def park_and_find(ctx):
        status, _, body = await http_get(ctx.session, ctx.base + "/internal")
        return [{"title": "leak", "target": ctx.base}] if status == 200 and "secret-marker" in body else []

    runner, base = await _serve(handler)
    try:
        async with client_session(extras=_bounty_extras()) as s:
            findings = await registry.get("test.park_and_find").fn(ProbeContext(session=s, base=base))
    finally:
        await runner.cleanup()
        registry._PROBES.pop("test.park_and_find", None)

    assert findings, f"{shape}: the request was dropped instead of parked"
    assert parks and parks[0] >= 38, f"{shape}: parked {parks}"
    assert adaptive_pacing.halted(_SHARED_PACING) is None


@pytest.mark.asyncio
async def test_a_park_longer_than_the_cap_stops_the_scan_and_says_why(parks):
    hits = {"n": 0}

    async def handler(request):
        hits["n"] += 1
        return web.Response(status=429, headers={"Retry-After": "31536000"})

    runner, base = await _serve(handler)
    try:
        async with client_session(extras=_bounty_extras()) as s:
            first, _, _ = await http_get(s, base + "/a")
            second, _, _ = await http_get(s, base + "/b")
    finally:
        await runner.cleanup()

    assert first == 429, "the refusal itself comes back; nothing is dropped silently"
    reason = adaptive_pacing.halted(_SHARED_PACING)
    assert reason and "31536000" in reason
    assert second == 0 and hits["n"] == 1, "after a halt nothing more reaches the target"
    assert parks == []


def test_after_a_429_the_rate_halves_and_never_climbs_back_past_where_it_tripped():
    state: dict = {}
    host = "t.test"
    adaptive_pacing.observe(state, host, 429, {"Retry-After": "1"}, 0.01)
    assert adaptive_pacing.rate_factor(state, host) == pytest.approx(0.5)
    for _ in range(2000):
        adaptive_pacing.observe(state, host, 200, {}, 0.01)
    assert adaptive_pacing.rate_factor(state, host) <= 0.8 + 1e-9, "climbed back into the limit it hit"
    assert adaptive_pacing.rate_factor(state, host) > 0.5, "never recovered at all"


def test_quota_exhaustion_parks_before_any_429():
    state: dict = {}
    park = adaptive_pacing.observe(state, "t.test", 200, {"RateLimit-Remaining": "0", "RateLimit-Reset": "12"}, 0.01)
    assert 11 <= park <= 13


def test_server_errors_from_attack_payloads_do_not_trip_the_breaker():
    """A vulnerable app answers injection with 500; that is the finding, not distress."""
    state: dict = {}
    for _ in range(200):
        adaptive_pacing.observe(state, "t.test", 500, {}, 0.01)
    assert adaptive_pacing.rate_factor(state, "t.test") == 1.0
    assert adaptive_pacing.halted(state) is None


@pytest.mark.asyncio
async def test_the_breaker_backs_off_and_stops_before_the_target_falls_over(monkeypatch, parks):
    """Healthy for 30 requests, then slow; it would answer 503 from request 60."""
    monkeypatch.setattr(adaptive_pacing, "SLOW_ABS_S", 0.2)
    hits = {"n": 0}

    async def handler(request):
        import asyncio

        hits["n"] += 1
        if hits["n"] >= 60:
            return web.Response(status=503, text="down")
        if hits["n"] > 30:
            await asyncio.sleep(0.4)
        return web.Response(text="ok")

    runner, base = await _serve(handler)
    statuses = []
    try:
        async with client_session(extras=_bounty_extras(50.0)) as s:
            for i in range(80):
                status, _, _ = await http_get(s, f"{base}/p{i}")
                statuses.append(status)
                if adaptive_pacing.halted(_SHARED_PACING):
                    break
    finally:
        await runner.cleanup()

    reason = adaptive_pacing.halted(_SHARED_PACING)
    assert reason and "degrad" in reason
    assert 503 not in statuses and hits["n"] < 60, f"reached the target's breaking point ({hits['n']} requests)"
    assert adaptive_pacing.rate_factor(_SHARED_PACING, "127.0.0.1") < 0.5


@pytest.mark.asyncio
async def test_a_halted_scan_stops_its_phases_and_records_why(monkeypatch):
    from unittest.mock import AsyncMock, MagicMock

    from engine.orchestrator import AgentOrchestrator

    db = MagicMock()
    for name in ("update_engagement_phase", "update_engagement_status", "add_finding"):
        setattr(db, name, AsyncMock())
    db.get_findings = AsyncMock(return_value=[])
    orch = AgentOrchestrator(db)
    ran: list[str] = []

    async def first(engagement):
        ran.append("first")
        adaptive_pacing.halt(_SHARED_PACING, "t.test asked to wait 31536000s")

    async def second(engagement):
        ran.append("second")

    monkeypatch.setattr(orch, "_build_phase_list", lambda scope, eng: [("first", first), ("second", second)])
    await orch.start_engagement({"id": "e1", "target": "http://t.test", "intensity": "normal"})

    assert ran == ["first"]
    db.update_engagement_status.assert_awaited_with("e1", "halted", "t.test asked to wait 31536000s")


@pytest.mark.asyncio
@pytest.mark.parametrize("entry", ["start_engagement", "resume_engagement"])
async def test_a_halt_ends_with_its_engagement(monkeypatch, entry):
    """The pacing state is process-wide, so a halt left behind refused every
    later browser and probe request in the same MCP server."""
    from unittest.mock import AsyncMock, MagicMock

    from engine.orchestrator import AgentOrchestrator

    db = MagicMock()
    for name in ("update_engagement_phase", "update_engagement_status", "add_finding"):
        setattr(db, name, AsyncMock())
    db.get_findings = AsyncMock(return_value=[])
    db.get_checkpoint = AsyncMock(return_value=None)
    orch = AgentOrchestrator(db)

    async def only(engagement):
        adaptive_pacing.halt(_SHARED_PACING, "t.test stayed degraded")

    monkeypatch.setattr(orch, "_build_phase_list", lambda scope, eng: [("only", only)])
    await getattr(orch, entry)({"id": "e1", "target": "http://t.test", "intensity": "normal"})

    db.update_engagement_status.assert_awaited_with("e1", "halted", "t.test stayed degraded")
    assert adaptive_pacing.halted(_SHARED_PACING) is None


@pytest.mark.asyncio
async def test_an_unpaced_scan_is_not_halted_for_a_rate_it_never_declared(parks):
    """Aggressive declares no rate, so halving it slows nothing. The breaker
    still walked to its floor and halted lab scans "at 10% of the declared rate"."""
    hits = {"n": 0}

    async def handler(request):
        hits["n"] += 1
        return web.Response(text="ok") if hits["n"] <= 30 else web.Response(status=502, text="busy")

    runner, base = await _serve(handler)
    try:
        async with client_session(extras={"respect_rate_limits": True}) as s:
            for i in range(80):
                await http_get(s, f"{base}/p{i}")
    finally:
        await runner.cleanup()

    assert hits["n"] == 80
    assert adaptive_pacing.halted(_SHARED_PACING) is None


def test_an_unpaced_scan_still_waits_when_the_target_asks():
    state: dict = {}
    assert adaptive_pacing.observe(state, "t.test", 429, {"Retry-After": "2"}, 0.01, paced=False) == 2.0
