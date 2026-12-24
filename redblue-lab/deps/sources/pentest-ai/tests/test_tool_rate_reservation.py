"""External tools and in-process HTTP spend one rate, not one each.

An asyncio limiter cannot pace a subprocess, so phase 0 gave each tool its own
rate flag. The in-process limiter never learned that a tool was running beside
it: measured on the honeypot bug bounty run, sqlmap, arjun and nuclei each held
their own ceiling while the probe battery held 10 rps, and seconds reached
14-18 against a declared 10. And each tool's share came from the intensity
ladder, not the program, so a 5 rps program would have handed tools a 10 rps
budget to split.

A running tool now reserves its share of the shared budget, and in-process
HTTP paces against what is left.
"""

from __future__ import annotations

import asyncio
import socket
import time

import pytest
from aiohttp import web

from engine.exec_context import current_scan_rps
from engine.http_client import _SHARED_PACING, client_session, release_rate, reserve_rate, reset_shared_pacing_state
from engine.probes.primitives import http_get
from tools.registry import SecurityTool, _active_rps

pytestmark = pytest.mark.needs_real_pacing


@pytest.fixture(autouse=True)
def _clean():
    reset_shared_pacing_state()
    yield
    reset_shared_pacing_state()


def test_a_tool_share_comes_from_the_program_rate_and_leaves_room_for_http():
    token = current_scan_rps.set(5.0)
    try:
        # normal runs up to 3 tools at once. A tool's fixed-window limiter can put
        # twice its rate into one wall second, so each holds two slots and one
        # more stays with in-process HTTP: 2 * 3 + 1.
        assert _active_rps() == pytest.approx(5.0 / 7)
    finally:
        current_scan_rps.reset(token)


def test_nuclei_is_skipped_below_one_rps():
    """-rlm hands out a minute's tokens at once, and -rl 1 -rld 3s did not hold
    either: at a 3 rps program (share 0.43) nuclei sent 4 template requests
    inside 0.45s, measured at arrival (punch 53)."""
    from tools.registry import _rate_nuclei

    assert _rate_nuclei(0.43) is None
    assert _rate_nuclei(2.9) == ["-rl", "2"]


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
async def ok_server():
    async def ok(_request):
        return web.Response(text="ok")

    app = web.Application()
    app.router.add_get("/{tail:.*}", ok)
    port = _free_port()
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "127.0.0.1", port).start()
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        await runner.cleanup()


async def _span(base: str, n: int) -> float:
    async with client_session(extras={"max_rps": 10.0}) as s:
        t0 = time.monotonic()
        for i in range(n):
            await http_get(s, f"{base}/p{i}")
        return time.monotonic() - t0


@pytest.mark.asyncio
async def test_a_held_reservation_slows_in_process_http(ok_server):
    reserve_rate(5.0)
    try:
        held = await _span(ok_server, 4)
    finally:
        release_rate(5.0)
    # 10 rps less a 5 rps reservation leaves 5: three gaps of 0.2s.
    assert held >= 0.55, f"4 requests took {held:.2f}s with half the budget reserved"


@pytest.mark.asyncio
async def test_a_running_tool_holds_its_share_until_it_exits(monkeypatch):
    tool = SecurityTool(
        name="sleeper",
        category="web",
        description="test",
        command="sleep",
        build_args=lambda target, args: ["sleep", "0.4"],
        rate_flags=lambda rps: [],
    )
    token = current_scan_rps.set(8.0)
    try:
        run = asyncio.create_task(tool.execute("http://t.test", timeout=5))
        await asyncio.sleep(0.15)
        assert _SHARED_PACING.get("_reserved_rps") == pytest.approx(2 * 8.0 / 7)
        await run
    finally:
        current_scan_rps.reset(token)
    assert not _SHARED_PACING.get("_reserved_rps")


def test_httpx_and_katana_cannot_hold_a_share_below_one_rps():
    """They have no -rld, and -rlm hands out a minute's tokens at once: a 5 rps
    program gives each tool 0.71 rps, which became -rlm 42 (punch 52)."""
    from tools.registry import _rate_projectdiscovery

    assert _rate_projectdiscovery(0.71) is None
    assert _rate_projectdiscovery(2.5) == ["-rl", "2"]


@pytest.mark.asyncio
async def test_a_tool_that_cannot_hold_its_share_is_skipped_not_run():
    tool = SecurityTool(
        name="burster",
        category="web",
        description="test",
        command="sleep",
        build_args=lambda target, args: ["sleep", "5"],
        rate_flags=lambda rps: ["-rl", str(int(rps))] if rps >= 1 else None,
    )
    token = current_scan_rps.set(3.0)
    try:
        result = await tool.execute("http://t.test", timeout=5)
    finally:
        current_scan_rps.reset(token)
    assert result.get("skipped") is True
    assert "burster" in result["skip_reason"]
    assert not _SHARED_PACING.get("_reserved_rps")


async def _run_unflagged(tool: SecurityTool, safety: dict) -> dict:
    from engine.exec_context import current_scan_safety

    t_rps = current_scan_rps.set(10.0)
    t_safety = current_scan_safety.set(safety)
    try:
        return await tool.execute("http://t.test", timeout=5)
    finally:
        current_scan_safety.reset(t_safety)
        current_scan_rps.reset(t_rps)


def _unflagged(**kw) -> SecurityTool:
    return SecurityTool(
        name=kw.pop("name", "fingerprinter"),
        category="web",
        description="test",
        command="true",
        build_args=lambda target, args: ["true"],
        **kw,
    )


@pytest.mark.asyncio
async def test_bounty_mode_skips_a_tool_it_cannot_hold_to_the_program_rate():
    """Measured at arrival: wafw00f (no rate flag, not marked flooding) added a
    5-request burst on top of a full 10 rps second; nmap and ldapsearch send
    target traffic the HTTP limiter never sees."""
    result = await _run_unflagged(_unflagged(), {"program": "acme"})
    assert result.get("skipped") is True
    assert "bug bounty" in result["skip_reason"]


@pytest.mark.asyncio
async def test_third_party_only_tools_still_run_in_bounty_mode():
    result = await _run_unflagged(_unflagged(name="passive", third_party_only=True), {"program": "acme"})
    assert not result.get("skipped")


@pytest.mark.asyncio
async def test_outside_bounty_mode_unflagged_tools_run_as_before():
    result = await _run_unflagged(_unflagged(), {})
    assert not result.get("skipped")


def test_subfinder_is_marked_third_party_only():
    """The passive phase calls it; it never touches the target."""
    from tools.registry import ToolRegistry

    assert ToolRegistry().get_tool("subfinder").third_party_only is True
