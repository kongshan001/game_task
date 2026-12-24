"""A declared rate must be the rate a target actually observes.

This is the test whose absence let a 4.6x overrun ship with punch 15 marked
DONE. Every earlier rate test asserted on a helper in isolation; none counted
what arrived at a socket, so two real bugs hid behind green unit tests:

1. External tools ignored the ceiling entirely (nuclei shipped a hardcoded
   `-rl 200`). Fixed in 621e78e, gated by `test_tool_rate_control.py`.
2. `_apply_max_rps` kept its state in the per-session extras dict, so each of
   26 session construction sites spent its own budget. Fixed in d68f76f.

Both were invisible to unit tests and obvious the moment anything counted
arrivals. So these assertions are deliberately crude: start a real server, send
real requests, count them per second.

The per-second assertion matters as much as the average. A burst of 300
followed by a long idle stretch averages out fine, and that burst is exactly
what gets a researcher banned.
"""

from __future__ import annotations

import asyncio
import socket
import time
from collections import Counter

import pytest
from aiohttp import web

from engine.http_client import client_session, reset_shared_pacing_state
from engine.probes.primitives import http_get
from engine.rate_limiter import ScanProfile


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Arrivals:
    """Server-side arrival log. The only trustworthy place to count."""

    def __init__(self) -> None:
        self.stamps: list[float] = []
        self.by_host: Counter[str] = Counter()

    def record(self, host: str) -> None:
        self.stamps.append(time.monotonic())
        self.by_host[host] += 1

    def per_second_peak(self) -> int:
        if not self.stamps:
            return 0
        base = self.stamps[0]
        buckets = Counter(int(t - base) for t in self.stamps)
        return max(buckets.values())

    def observed_rate(self) -> float:
        if len(self.stamps) < 2:
            return 0.0
        span = self.stamps[-1] - self.stamps[0]
        return (len(self.stamps) - 1) / span if span > 0 else float("inf")


@pytest.fixture
async def arrival_server():
    arrivals = Arrivals()

    async def handler(request: web.Request) -> web.Response:
        arrivals.record(request.host.split(":")[0])
        return web.Response(text="ok")

    app = web.Application()
    app.router.add_get("/{tail:.*}", handler)
    port = _free_port()
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "127.0.0.1", port).start()
    try:
        yield port, arrivals
    finally:
        await runner.cleanup()


@pytest.fixture(autouse=True)
def _clean_pacing():
    reset_shared_pacing_state()
    yield
    reset_shared_pacing_state()


@pytest.mark.parametrize("intensity", ["stealth", "safe", "normal"])
@pytest.mark.asyncio
async def test_declared_rate_is_the_rate_the_target_observes(arrival_server, intensity):
    port, arrivals = arrival_server
    declared = ScanProfile.from_intensity(intensity).requests_per_second
    assert declared > 0

    n = int(declared * 3) + 2

    async with client_session(extras={"max_rps": declared}) as s:
        await asyncio.gather(
            *[http_get(s, f"http://127.0.0.1:{port}/p{i}") for i in range(n)]
        )

    assert len(arrivals.stamps) == n
    assert arrivals.observed_rate() <= declared * 1.15, (
        f"{intensity}: observed {arrivals.observed_rate():.2f} rps against a "
        f"declared {declared}"
    )
    # ceil, because N requests at R rps can land N/R+1 inside one wall second.
    allowed = int(declared) + 1
    assert arrivals.per_second_peak() <= allowed, (
        f"{intensity}: {arrivals.per_second_peak()} requests in one second "
        f"against a declared {declared} rps. An average can hide a burst; this "
        f"is the assertion that cannot."
    )


@pytest.mark.asyncio
async def test_many_sessions_still_spend_one_budget(arrival_server):
    """26 construction sites used to mean 26 budgets. Four is enough to prove it."""
    port, arrivals = arrival_server
    declared = 4.0
    per_session = 3

    async def drive():
        async with client_session(extras={"max_rps": declared}) as s:
            for i in range(per_session):
                await http_get(s, f"http://127.0.0.1:{port}/s{i}")

    await asyncio.gather(*[drive() for _ in range(4)])

    total = per_session * 4
    assert len(arrivals.stamps) == total
    assert arrivals.observed_rate() <= declared * 1.15, (
        f"{total} requests across 4 sessions observed at "
        f"{arrivals.observed_rate():.2f} rps against a declared {declared}"
    )


@pytest.mark.asyncio
async def test_concurrent_bursts_cannot_outrun_the_ceiling(arrival_server):
    """The shape that actually gets people banned: wide fan-out, no ramp."""
    port, arrivals = arrival_server
    declared = 5.0

    async with client_session(extras={"max_rps": declared}) as s:
        await asyncio.gather(
            *[http_get(s, f"http://127.0.0.1:{port}/burst{i}") for i in range(25)]
        )

    assert arrivals.per_second_peak() <= int(declared) + 1, (
        f"a 25-wide fan-out delivered {arrivals.per_second_peak()} requests in one "
        f"second against a declared {declared} rps"
    )


@pytest.mark.asyncio
async def test_aggregate_cap_binds_across_hosts(arrival_server):
    """Per-host alone is not enough.

    A program saying "5 rps" means its infrastructure, and a wildcard scope can
    be dozens of hostnames. Per-host limits times N hosts is N times the rate
    the program asked for, which is the community's standing complaint about
    scanners: rate 5 with concurrency 25 is really 125 rps.
    """
    port, arrivals = arrival_server
    aggregate = 4.0

    # Two hostnames, one server. Same netloc host for the OS, different hosts
    # as far as any per-host bucket is concerned.
    urls = [f"http://127.0.0.1:{port}/a{i}" for i in range(6)] + [
        f"http://localhost:{port}/b{i}" for i in range(6)
    ]

    async with client_session(
        extras={"max_rps": aggregate, "aggregate_rps": aggregate}
    ) as s:
        await asyncio.gather(*[http_get(s, u) for u in urls])

    assert len(arrivals.stamps) == 12
    assert arrivals.observed_rate() <= aggregate * 1.15, (
        f"two hosts together observed {arrivals.observed_rate():.2f} rps against "
        f"an aggregate cap of {aggregate}"
    )


@pytest.mark.asyncio
async def test_a_session_built_with_no_extras_is_still_paced(arrival_server):
    """The gap d68f76f left open, and the reason the honeypot peak stayed at 359.

    `apply_engagement_safety` is the only thing that sets `max_rps`, and it runs
    only where a call site remembers to call it. Its own docstring complains
    about exactly this: three paths grew their own copy and drifted, so a
    `--intensity stealth` scan advertised pacing and then fired at full speed.

    Migrating 26 construction sites to one factory in d68f76f did not fix that,
    because most of them pass no extras. An engagement's declared rate has to
    come from the engagement, not from each caller's memory.
    """
    port, arrivals = arrival_server
    declared = 4.0

    from engine.exec_context import scan_rate_context

    with scan_rate_context(declared):
        # No extras. This is what 20-odd migrated call sites actually do.
        async with client_session() as s:
            await asyncio.gather(
                *[http_get(s, f"http://127.0.0.1:{port}/d{i}") for i in range(12)]
            )

    assert len(arrivals.stamps) == 12
    assert arrivals.observed_rate() <= declared * 1.15, (
        f"an extras-free session observed {arrivals.observed_rate():.2f} rps "
        f"against an engagement declaring {declared}. The rate has to come from "
        f"the engagement context, not from each call site remembering."
    )
    assert arrivals.per_second_peak() <= int(declared) + 1


@pytest.mark.asyncio
async def test_explicit_extras_win_over_the_context(arrival_server):
    """A caller that states a rate keeps it; the context is only a default."""
    port, arrivals = arrival_server

    from engine.exec_context import scan_rate_context

    with scan_rate_context(20.0):
        async with client_session(extras={"max_rps": 3.0}) as s:
            await asyncio.gather(
                *[http_get(s, f"http://127.0.0.1:{port}/e{i}") for i in range(9)]
            )

    assert arrivals.observed_rate() <= 3.0 * 1.2, (
        f"explicit max_rps=3 was overridden by the context: "
        f"{arrivals.observed_rate():.2f} rps"
    )


@pytest.mark.asyncio
async def test_no_rate_context_leaves_sessions_unpaced(arrival_server):
    """Outside an engagement (unit tests, bare run_probe) nothing is imposed."""
    port, arrivals = arrival_server

    async with client_session() as s:
        await asyncio.gather(
            *[http_get(s, f"http://127.0.0.1:{port}/f{i}") for i in range(10)]
        )

    assert len(arrivals.stamps) == 10
    assert arrivals.observed_rate() > 10.0, (
        "a session outside any engagement context should not be throttled; "
        f"observed {arrivals.observed_rate():.2f} rps"
    )


@pytest.mark.asyncio
async def test_per_host_ceiling_binds_even_when_the_aggregate_would_allow_more(
    arrival_server,
):
    """Programs write their caps per host, so a per-host ceiling must exist too.

    A generous aggregate with a tight per-host number is the real shape: "you
    may scan our estate at 20 rps, but no single host above 2".
    """
    port, arrivals = arrival_server

    async with client_session(extras={"max_rps": 20.0, "per_host_rps": 2.0}) as s:
        await asyncio.gather(
            *[http_get(s, f"http://127.0.0.1:{port}/h{i}") for i in range(6)]
        )

    assert len(arrivals.stamps) == 6
    assert arrivals.observed_rate() <= 2.0 * 1.25, (
        f"one host observed {arrivals.observed_rate():.2f} rps against a "
        f"per-host cap of 2.0 (aggregate was 20.0)"
    )


@pytest.mark.asyncio
async def test_per_host_is_tracked_separately_per_hostname(arrival_server):
    """Two hosts at 2 rps each may together exceed 2, bounded by the aggregate."""
    port, arrivals = arrival_server

    urls = [f"http://127.0.0.1:{port}/x{i}" for i in range(4)] + [
        f"http://localhost:{port}/y{i}" for i in range(4)
    ]
    async with client_session(extras={"max_rps": 20.0, "per_host_rps": 2.0}) as s:
        await asyncio.gather(*[http_get(s, u) for u in urls])

    assert len(arrivals.stamps) == 8
    # Each hostname is paced to 2 rps, so 8 requests over two hosts land at
    # about 4 rps, not 2 and not 20.
    rate = arrivals.observed_rate()
    assert 2.0 < rate <= 4.0 * 1.3, (
        f"two hostnames at a 2 rps per-host cap observed {rate:.2f} rps; "
        f"expected roughly 4, so the buckets are not per hostname"
    )


def test_429_backoff_is_on_by_default():
    """A bounty target saying "slow down" must be heard without being asked.

    `respect_rate_limits` defaulted to False in the schema, the DB helper and
    the MCP surface, so 429 / Retry-After handling was off unless the operator
    knew to switch it on. Ignoring a 429 from a real program is how a
    researcher gets blocked.
    """
    import inspect

    from engine.findings_db import FindingsDB
    from mcp_server import server as mcp

    sig = inspect.signature(FindingsDB.create_engagement)
    assert sig.parameters["respect_rate_limits"].default is True

    sig = inspect.signature(mcp.start_engagement)
    assert sig.parameters["respect_rate_limits"].default is True


def test_destructive_low_gate_stays_at_safe_only():
    """Widening this gate was tried, measured, and reverted.

    Excluding `destructive-low` at everything but `aggressive` cost four
    crit/high findings on the honeypot: stored SSTI, stored XSS, XXE
    /etc/passwd disclosure and XXE entity-expansion DoS. The tag covers 13
    probes and conflates writing a comment with exhausting a parser, so it
    cannot carry an availability decision. Catch rate beats finding count, and
    four high-value findings is too much to pay for a gate this blunt.

    The real hazard (the entity-expansion DoS that OOM-killed Juice Shop on
    2026-10-11) belongs to the degradation breaker, which backs off when the
    target slows and keeps the finding. Tracked as punch 39.
    """
    import re
    from pathlib import Path

    # Absolute, anchored to this file. A relative path passed in isolation and
    # failed in the full suite, because another test had changed the working
    # directory out from under it.
    repo = Path(__file__).resolve().parent.parent
    src = (repo / "agents" / "web" / "web_agent.py").read_text()
    m = re.search(
        r'if \(eng\.get\("intensity"\) or ""\)\.lower\(\) ([!=]=) "(\w+)":\s*\n'
        r'\s*exclude_tags = \("destructive-low",\)',
        src,
    )
    assert m, "the destructive-low gate moved; update this test deliberately"
    assert m.groups() == ("==", "safe"), (
        f"destructive-low is gated as intensity {m.group(1)} {m.group(2)!r}. "
        "Widening it past safe was measured to cost four crit/high findings."
    )


@pytest.mark.asyncio
async def test_a_concurrent_burst_pays_its_cost_to_the_shared_budget(arrival_server):
    """Bursts stay concurrent, but they cannot be free.

    `suppress_request_jitter` deliberately pops `max_rps` so a TOCTOU burst
    lands inside one check-to-use window; pacing within the burst would delete
    the finding. What it did not do was make the *next* burst wait. Measured on
    the honeypot, `web.race_condition` walked 11 endpoints fast enough to put
    508 requests into two seconds, peaking at 372 against a declared 10 rps.

    `charge_burst` advances the shared clock as if the burst had been spaced
    normally, so the peak is one burst and the sustained rate is honest.
    """
    port, arrivals = arrival_server
    declared = 10.0
    # Burst larger than the per-second budget, so charging it spaces the next
    # burst more than a second out and "one burst per second" is provable. At
    # burst 8 the charge is only 0.8s, so two bursts share a wall-clock second
    # while the sustained rate is still exactly right -- a bucket-alignment
    # artifact, not a pacing failure.
    burst = 12

    from engine.probes.primitives import charge_burst, suppress_request_jitter

    rounds = 3
    started = time.monotonic()
    async with client_session(extras={"max_rps": declared}) as s:
        for round_no in range(rounds):
            with suppress_request_jitter(s):
                await asyncio.gather(
                    *[
                        http_get(s, f"http://127.0.0.1:{port}/r{round_no}_{i}")
                        for i in range(burst)
                    ]
                )
            await charge_burst(s, burst)
    # Wall time for the whole loop, including the last charge. First-to-last
    # arrival would exclude it and overstate the rate: the opening burst is
    # free, so three bursts of 12 look like 14 rps measured arrival-to-arrival
    # while the work actually occupied the right amount of time.
    elapsed = time.monotonic() - started

    total = burst * rounds
    assert len(arrivals.stamps) == total
    assert arrivals.per_second_peak() <= burst + 1, (
        f"{arrivals.per_second_peak()} requests in one second; a single burst of "
        f"{burst} is the irreducible spike, several back-to-back is not"
    )
    assert total / elapsed <= declared * 1.1, (
        f"{total} requests in {elapsed:.2f}s = {total / elapsed:.2f} rps against "
        f"a declared {declared}; the bursts are not paying their cost"
    )


@pytest.mark.asyncio
async def test_charge_burst_is_inert_without_a_declared_rate(arrival_server):
    """Outside an engagement it must not invent a delay."""
    from engine.probes.primitives import charge_burst

    async with client_session() as s:
        start = time.monotonic()
        await charge_burst(s, 100)
        assert time.monotonic() - start < 0.5
