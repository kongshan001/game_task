"""An external tool's first request must not land in a second that is already full.

`SecurityTool.execute` reserved the tool's share, which slows in-process requests
that come after it, but nothing put the tool's first request on the shared
clock. Measured at 3 rps (0b99e3c3): three in-process POSTs 0.335 s apart, then
arjun's first request in the same second, 4 against a declared 3 (punch 57).
A tool whose share is under 1 rps still sends whole requests, at most one per
second, so its reservation has to hold a whole request per second.
"""
from __future__ import annotations

import asyncio
import time

import pytest

from engine import http_client
from engine.probes.primitives import _apply_max_rps


@pytest.fixture(autouse=True)
def _fresh_clock():
    http_client.reset_shared_pacing_state()
    yield
    http_client.reset_shared_pacing_state()


def _extras(rps: float) -> dict:
    return {"max_rps": rps, "_shared_pacing": http_client.shared_pacing_state()}


@pytest.mark.needs_real_pacing
@pytest.mark.asyncio
async def test_a_tools_first_request_waits_for_a_clear_second():
    extras = _extras(3.0)
    for _ in range(3):
        await _apply_max_rps(extras)
    last_in_process = time.monotonic()

    http_client.reserve_rate(1.0)
    await http_client.claim_tool_start()
    tool_first = time.monotonic()
    assert tool_first - last_in_process >= 0.98

    await _apply_max_rps(extras)
    assert time.monotonic() - tool_first >= 1 / (3.0 - 1.0) - 0.02


@pytest.mark.needs_real_pacing
@pytest.mark.asyncio
async def test_no_wait_when_the_clock_is_already_quiet():
    started = time.monotonic()
    await http_client.claim_tool_start()
    assert time.monotonic() - started < 0.05


def test_a_sub_1_rps_tool_reserves_a_whole_request_per_second():
    from tools.registry import held_share

    assert held_share(0.43) == 1.0
    assert held_share(0.9) == 1.8
    assert held_share(2.5) == 5.0


@pytest.mark.asyncio
async def test_execute_claims_the_slot_before_it_spawns(monkeypatch):
    from engine.exec_context import scan_rate_context
    from tools import registry

    events: list[str] = []

    async def claim():
        events.append("claim")

    async def spawn(*a, **k):
        events.append("spawn")
        raise FileNotFoundError("no binary in tests")

    monkeypatch.setattr(http_client, "claim_tool_start", claim)
    monkeypatch.setattr(asyncio, "create_subprocess_exec", spawn)
    tool = registry.SecurityTool(
        "slot-test", "web", "test", "true", ["true"],
        build_args=lambda t, a: ["true", t], rate_flags=lambda rps: ["--rate", str(rps)],
    )
    with scan_rate_context(3.0):
        await tool.execute("http://127.0.0.1:4000")
    assert events[:2] == ["claim", "spawn"]


@pytest.mark.asyncio
async def test_a_cancel_while_waiting_for_the_slot_releases_the_share(monkeypatch):
    from engine.exec_context import scan_rate_context
    from tools import registry

    async def claim():
        raise asyncio.CancelledError

    monkeypatch.setattr(http_client, "claim_tool_start", claim)
    tool = registry.SecurityTool(
        "slot-test", "web", "test", "true", ["true"],
        build_args=lambda t, a: ["true", t], rate_flags=lambda rps: ["--rate", str(rps)],
    )
    with scan_rate_context(3.0), pytest.raises(asyncio.CancelledError):
        await tool.execute("http://127.0.0.1:4000")
    assert http_client.shared_pacing_state().get("_reserved_rps", 0.0) == 0.0
