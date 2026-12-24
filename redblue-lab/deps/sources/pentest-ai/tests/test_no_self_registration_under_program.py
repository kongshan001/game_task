"""Under a bug bounty program, ptai signs up no account unless the operator asked for one.

`acquire_test_auth` registers a throwaway account on the target. The web agent
gated its own call on `auto_auth` and nothing else did: the oracles, the
two-account IDOR probe and the agent-loop handler called it regardless, and a
dozen probes registered an account by hand. A bounty scan started without
`--auto-auth` still left accounts behind on someone else's production estate.
"""

from __future__ import annotations

import json
import logging
import secrets
import socket
from dataclasses import dataclass, field
from unittest.mock import MagicMock
from urllib.parse import parse_qsl

import pytest
from aiohttp import web
from typer.testing import CliRunner

from engine.bugbounty import ScanPlan, load_profile
from engine.findings_db import FindingsDB
from engine.http_client import client_session
from engine.orchestrator import AgentOrchestrator, engagement_context, scan_wide_settings
from engine.probes import ProbeContext, registry
from engine.probes._safety import may_create_accounts

REGISTER_PATHS = ("/api/Users/", "/api/Users", "/register")


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@dataclass
class Shop:
    """What the local app saw, and the accounts it created."""

    requests: list[tuple[str, str, str]] = field(default_factory=list)
    accounts: dict[str, int] = field(default_factory=dict)
    tokens: dict[str, str] = field(default_factory=dict)

    def signups(self) -> list[tuple[str, str]]:
        """Requests that register an account: a write to a register path carrying a password."""
        return [
            (path, body[:80])
            for method, path, body in self.requests
            if method == "POST" and path in REGISTER_PATHS and "password" in body.lower()
        ]

    def posts_to(self, path: str) -> int:
        return sum(1 for method, p, _ in self.requests if method == "POST" and p == path)


def _fields(raw: str) -> dict:
    try:
        parsed = json.loads(raw)
    except ValueError:
        return dict(parse_qsl(raw))
    return parsed if isinstance(parsed, dict) else {}


@pytest.fixture
async def shop():
    """A shop that registers whoever asks, logs them in, and keeps baskets behind the session."""
    state = Shop()

    @web.middleware
    async def record(request: web.Request, handler):
        request["body"] = (await request.read()).decode("utf-8", "replace")
        state.requests.append((request.method, request.path, request["body"]))
        return await handler(request)

    def _user(request: web.Request) -> str | None:
        bearer = request.headers.get("Authorization", "").removeprefix("Bearer ").strip()
        cookie = request.cookies.get("token", "")
        return state.tokens.get(bearer) or state.tokens.get(cookie)

    async def register(request: web.Request) -> web.Response:
        body = _fields(request["body"])
        email, password = body.get("email"), body.get("password")
        if not isinstance(email, str) or not email or not password:
            return web.json_response({"error": "email and password are required"}, status=400)
        uid = state.accounts.setdefault(email, len(state.accounts) + 10)
        return web.json_response(
            {"status": "success", "data": {"id": uid, "email": email, "role": "customer"}}, status=201
        )

    async def login(request: web.Request) -> web.Response:
        body = _fields(request["body"])
        email = body.get("email")
        if not isinstance(email, str) or email not in state.accounts:
            return web.json_response({"error": "Invalid email or password."}, status=401)
        token = secrets.token_hex(20)
        state.tokens[token] = email
        return web.json_response({"authentication": {"token": token, "bid": state.accounts[email], "umail": email}})

    async def whoami(request: web.Request) -> web.Response:
        email = _user(request)
        if not email:
            return web.json_response({"error": "Unauthorized"}, status=401)
        return web.json_response({"user": {"id": state.accounts[email], "email": email}})

    async def basket(request: web.Request) -> web.Response:
        if not _user(request):
            return web.json_response({"error": "Unauthorized"}, status=401)
        bid = int(request.match_info["bid"])
        return web.json_response({"status": "success", "data": {"id": bid, "UserId": bid, "Products": []}})

    async def home(request: web.Request) -> web.Response:
        return web.Response(text="<html><body>shop</body></html>", content_type="text/html")

    app = web.Application(middlewares=[record])
    for path in REGISTER_PATHS:
        app.router.add_post(path, register)
    app.router.add_post("/rest/user/login", login)
    app.router.add_get("/rest/user/whoami", whoami)
    app.router.add_get(r"/rest/basket/{bid:\d+}", basket)
    app.router.add_get("/", home)
    port = _free_port()
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "127.0.0.1", port).start()
    try:
        yield f"http://127.0.0.1:{port}", state
    finally:
        await runner.cleanup()


@pytest.fixture
def programs(tmp_path, monkeypatch):
    root = tmp_path / "programs"
    root.mkdir()
    (root / "acme.toml").write_text('handle = "acme"\nresearcher = "h1-alice"\nrps = 4.0\nscope = ["127.0.0.1"]\n')
    monkeypatch.setenv("PTAI_PROGRAMS_DIR", str(root))
    monkeypatch.setenv("PENTEST_AI_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("PENTEST_EVIDENCE_DIR", str(tmp_path / "evidence"))
    monkeypatch.delenv("PTAI_AUTO_AUTH", raising=False)
    monkeypatch.delenv("PTAI_BOUNTY_HEADER", raising=False)
    return root


@pytest.fixture
async def db(tmp_path):
    database = FindingsDB(str(tmp_path / "f.db"))
    yield database
    await database.close()


@pytest.fixture
async def mcp(db, monkeypatch, programs):
    from mcp_server import auth_cache
    from mcp_server import server as srv

    monkeypatch.setattr(srv, "findings_db", db)
    monkeypatch.setattr(srv, "_launch_engagement", MagicMock())
    yield srv
    auth_cache._reset_for_tests()


def _program_row(base: str, *, auto_auth: bool = False) -> dict:
    return {
        "id": "eng-acme",
        "target": base,
        "intensity": "normal",
        "auto_auth": auto_auth,
        **load_profile("acme").engagement_fields(),
    }


async def _engagement(db: FindingsDB, base: str, kind: str) -> dict:
    if kind == "outside a program":
        return await db.create_engagement(target=base, scope="web")
    return await db.create_engagement(
        target=base, scope="web", auto_auth=kind == "program with auto-auth", **load_profile("acme").engagement_fields()
    )


def _basket_finding(base: str, engagement_id: str) -> dict:
    """A BOLA candidate whose oracle needs two accounts of its own."""
    return {
        "title": "Basket readable by any session",
        "engagement_id": engagement_id,
        "target": base + "/rest/basket/1",
        "severity": "high",
        "category": "idor",
        "evidence": "GET /rest/basket/1 returned a basket that is not the caller's",
        "verification_recipe": {
            "oracle": "differential",
            "victim_url": base + "/rest/basket/1",
            "id_field": "id",
            "expect_id": "1",
        },
    }


async def _sweep_and_verify(db: FindingsDB, engagement: dict) -> None:
    """The web agent's probe sweep, then the orchestrator's verify phase, as a scan runs them."""
    from agents.web.web_agent import WebAgent

    base, eid = engagement["target"], engagement["id"]
    await db.add_finding(_basket_finding(base, eid))
    with engagement_context(engagement):
        agent = WebAgent(MagicMock(), db, llm=None, scope=None)

        async def probes_only(target, _focus_areas, engagement_id):
            return {"findings": await agent._run_spa_probes(target, engagement_id, [])}

        agent._run_deterministic = probes_only
        await agent.run_assessment(base, engagement_id=eid)
        await AgentOrchestrator(db=db)._verify_findings(eid, engagement.get("intensity") or "normal")


async def _basket_verdict(db: FindingsDB, engagement_id: str) -> str:
    rows = await db.get_findings(engagement_id=engagement_id)
    return next(r.get("verdict") or "candidate" for r in rows if r["title"] == "Basket readable by any session")


# ─── The gate ─────────────────────────────────────────────────────────────


def test_only_a_program_without_auto_auth_says_no(monkeypatch):
    monkeypatch.delenv("PTAI_AUTO_AUTH", raising=False)
    assert may_create_accounts({}) is True
    assert may_create_accounts({"program": "acme"}) is False
    assert may_create_accounts({"program": "acme", "auto_auth": True}) is True
    assert may_create_accounts({"auto_auth": True}) is True
    assert may_create_accounts() is True, "outside an engagement nothing changes"


def test_the_engagement_row_and_the_cli_env_var_both_opt_in(programs, monkeypatch):
    base = "http://127.0.0.1:1"
    assert "auto_auth" not in scan_wide_settings(_program_row(base))[1]
    assert scan_wide_settings(_program_row(base, auto_auth=True))[1]["auto_auth"] is True

    with engagement_context(_program_row(base)):
        assert may_create_accounts() is False
    with engagement_context(_program_row(base, auto_auth=True)):
        assert may_create_accounts() is True
    with engagement_context({"target": base, "intensity": "normal"}):
        assert may_create_accounts() is True

    monkeypatch.setenv("PTAI_AUTO_AUTH", "1")
    with engagement_context(_program_row(base)):
        assert may_create_accounts() is True, "`ptai start --auto-auth` sets the env var"


# ─── The scan: web sweep, then verify ─────────────────────────────────────


@pytest.mark.asyncio
async def test_a_program_scan_without_auto_auth_signs_up_nowhere(programs, shop, db):
    base, state = shop
    engagement = await _engagement(db, base, "program without auto-auth")

    await _sweep_and_verify(db, engagement)

    assert state.requests, "the scan sent nothing, so this proves nothing"
    assert state.signups() == []
    assert state.accounts == {}
    assert await _basket_verdict(db, engagement["id"]) == "candidate", "no session, so the oracle abstains"


@pytest.mark.asyncio
async def test_the_same_program_scan_with_auto_auth_still_signs_up(programs, shop, db):
    base, state = shop
    engagement = await _engagement(db, base, "program with auto-auth")

    await _sweep_and_verify(db, engagement)

    assert state.signups(), "auto-auth is the operator's opt-in and must still register"
    assert await _basket_verdict(db, engagement["id"]) == "verified"


@pytest.mark.asyncio
async def test_a_scan_outside_a_program_is_unchanged(programs, shop, db):
    base, state = shop
    engagement = await _engagement(db, base, "outside a program")

    await _sweep_and_verify(db, engagement)

    assert state.signups(), "probes and oracles registered here before, and still do"
    assert await _basket_verdict(db, engagement["id"]) == "verified"


# ─── MCP run_probe ────────────────────────────────────────────────────────


def _oracle_verified_fixture(base: str, engagement_id: str) -> str:
    name = "web.no_self_registration_fixture"

    @registry.probe(name=name, bug_class="idor", severity_max="high")
    async def emits_a_recipe(ctx):
        return [_basket_finding(base, engagement_id)]

    return name


_OPERATOR_SESSION = {
    "token": "operator-supplied-session-token",
    "auth_header": "Authorization",
    "auth_value": "Bearer operator-supplied-session-token",
}


async def _run_probes_over_mcp(db: FindingsDB, base: str, kind: str) -> dict:
    from mcp_server.auth_cache import set_engagement_auth
    from mcp_server.probes import run_probe

    engagement = await _engagement(db, base, kind)
    eid = engagement["id"]
    set_engagement_auth(eid, _OPERATOR_SESSION)
    out = {}
    for name in ("web.idor_authz_differential", "web.nosql_fuzz", _oracle_verified_fixture(base, eid)):
        out[name] = await run_probe(name, base, engagement_id=eid)
        assert "error" not in out[name], out[name]
    return out[_oracle_verified_fixture(base, eid)]


@pytest.mark.asyncio
async def test_mcp_run_probe_without_auto_auth_signs_up_nowhere(mcp, shop, db):
    base, state = shop

    oracle_run = await _run_probes_over_mcp(db, base, "program without auto-auth")

    assert state.requests, "the probes sent nothing, so this proves nothing"
    assert state.signups() == []
    assert oracle_run["findings"][0].get("verdict") == "candidate"


@pytest.mark.asyncio
async def test_mcp_run_probe_with_auto_auth_still_signs_up(mcp, shop, db):
    base, state = shop

    oracle_run = await _run_probes_over_mcp(db, base, "program with auto-auth")

    assert len(state.signups()) >= 3, "the probe's second account and the oracle's two"
    assert oracle_run["findings"][0].get("verdict") == "verified"


@pytest.mark.asyncio
async def test_mcp_run_probe_outside_a_program_is_unchanged(mcp, shop, db):
    base, state = shop

    oracle_run = await _run_probes_over_mcp(db, base, "outside a program")

    assert len(state.signups()) >= 4
    assert oracle_run["findings"][0].get("verdict") == "verified"


# ─── Every probe that registers by hand ───────────────────────────────────


async def _coupon_forging(ctx: ProbeContext) -> None:
    from engine.probes.web.coupon_forging import _register_and_login

    await _register_and_login(ctx)


async def _leaked_url_follow_up(ctx: ProbeContext) -> None:
    from agents.web.spa_probes import _throwaway_token

    await _throwaway_token(ctx.session, ctx.base)


async def _cve_registration_primitive(ctx: ProbeContext) -> None:
    from engine.probes.web.cve_poc_primitives import CVE_PRIMITIVES, _run_primitive

    await _run_primitive(ctx, next(p for p in CVE_PRIMITIVES if p["cve"] == "CVE-2017-1000048"))


def _whole_probe(name: str):
    async def run(ctx: ProbeContext) -> None:
        await registry.get(name).fn(ctx)

    return run


_REGISTERS_BY_HAND = {
    "coupon_forging": _coupon_forging,
    "idor_sequential": _whole_probe("web.idor_sequential"),
    "business_logic_fuzz": _whole_probe("web.business_logic_fuzz"),
    "mass_assignment": _whole_probe("web.mass_assignment"),
    "ssti_stored": _whole_probe("web.ssti_stored"),
    "deserialization": _whole_probe("web.deserialization"),
    "race_condition": _whole_probe("web.race_condition"),
    "role_self_promote": _whole_probe("web.role_self_promote"),
    "spa leaked-url follow-up": _leaked_url_follow_up,
    "cve_poc_primitives": _cve_registration_primitive,
}


async def _run_under(engagement: dict, run, **ctx_fields) -> None:
    with engagement_context(engagement):
        async with client_session() as session:
            await run(ProbeContext(session=session, base=engagement["target"], **ctx_fields))


@pytest.mark.asyncio
@pytest.mark.parametrize("probe", sorted(_REGISTERS_BY_HAND))
async def test_a_hand_registering_probe_sends_no_signup_when_the_gate_says_no(probe, programs, shop):
    base, state = shop
    run = _REGISTERS_BY_HAND[probe]

    await _run_under(_program_row(base), run)
    assert state.signups() == []

    await _run_under(_program_row(base, auto_auth=True), run)
    assert state.signups(), "control: with auto-auth this probe registers, so the check above is not vacuous"


@pytest.mark.asyncio
async def test_mass_assignment_signs_up_on_no_endpoint_whatever_its_path(programs, shop):
    base, state = shop
    run = _whole_probe("web.mass_assignment")
    endpoints = ("/api/Users/", "/api/profile")

    await _run_under(_program_row(base), run, candidate_endpoints=endpoints)
    assert state.requests == []

    await _run_under(_program_row(base, auto_auth=True), run, candidate_endpoints=endpoints)
    assert state.posts_to("/api/Users/") >= 1
    assert state.posts_to("/api/profile") >= 1


@pytest.mark.asyncio
async def test_provided_credentials_log_in_without_signing_up(programs, shop):
    """The agent-loop handler passes credentials through; logging in creates nothing."""
    from engine.probes.auth.runner import acquire_test_auth

    base, state = shop
    state.accounts["operator@example.com"] = 7

    with engagement_context(_program_row(base)):
        async with client_session() as session:
            auth = await acquire_test_auth(session, base, email="operator@example.com", password="operator-pw")

    assert auth is not None and auth["email"] == "operator@example.com"
    assert state.signups() == []
    assert not [p for m, p, _ in state.requests if m == "POST" and p in REGISTER_PATHS]


# ─── Said once ────────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_the_refusal_is_logged_once_per_scan(programs, shop, caplog):
    from engine.probes.auth.runner import acquire_test_auth

    base, state = shop

    def refusals() -> list[str]:
        return [r.getMessage() for r in caplog.records if "signs up no account" in r.getMessage()]

    with caplog.at_level(logging.INFO):
        with engagement_context(_program_row(base)):
            async with client_session() as session:
                assert await acquire_test_auth(session, base) is None
                assert await acquire_test_auth(session, base) is None
                await _coupon_forging(ProbeContext(session=session, base=base))
        assert len(refusals()) == 1, refusals()
        assert "acme" in refusals()[0] and "auto-auth" in refusals()[0]

        with engagement_context(_program_row(base)):
            async with client_session() as session:
                assert await acquire_test_auth(session, base) is None
        assert len(refusals()) == 2, "the next scan says it again"

        with engagement_context(_program_row(base, auto_auth=True)):
            async with client_session() as session:
                assert await acquire_test_auth(session, base) is not None
        assert len(refusals()) == 2

    assert len(state.signups()) == 1


# ─── The dry run says which it will be ────────────────────────────────────


def _accounts_line(plan_text: str) -> str:
    lines = [ln.strip() for ln in plan_text.splitlines() if ln.strip().startswith("accounts")]
    assert len(lines) == 1, plan_text
    return lines[0]


def test_the_dry_run_states_whether_accounts_will_be_created(programs, monkeypatch):
    profile = load_profile("acme")
    without = _accounts_line(ScanPlan(profile=profile, hosts=["127.0.0.1"], estimated_requests=10).render())
    with_it = _accounts_line(
        ScanPlan(profile=profile, hosts=["127.0.0.1"], estimated_requests=10, auto_auth=True).render()
    )

    assert "signs up no account" in without
    assert "signs up throwaway test accounts" in with_it

    monkeypatch.setenv("PTAI_AUTO_AUTH", "1")
    from_env = _accounts_line(ScanPlan(profile=profile, hosts=["127.0.0.1"], estimated_requests=10).render())
    assert from_env == with_it, "the line follows the flag the scan reads, not the argument alone"


@pytest.mark.asyncio
async def test_the_mcp_dry_run_states_whether_accounts_will_be_created(mcp, shop):
    base, state = shop

    without = await mcp.start_engagement(target=base, program="acme", dry_run=True)
    with_it = await mcp.start_engagement(target=base, program="acme", dry_run=True, auto_auth=True)

    assert "signs up no account" in _accounts_line(without["plan"])
    assert "signs up throwaway test accounts" in _accounts_line(with_it["plan"])
    assert state.requests == []


def test_the_cli_dry_run_states_whether_accounts_will_be_created(programs, tmp_path, monkeypatch):
    from cli.main import app

    monkeypatch.setenv("PTAI_DB_PATH", str(tmp_path / "f.db"))
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("COLUMNS", "200")
    monkeypatch.chdir(tmp_path)
    args = ["start", "http://127.0.0.1:1", "--program", "acme", "--dry-run"]

    without = CliRunner().invoke(app, args)
    with_it = CliRunner().invoke(app, [*args, "--auto-auth"])

    assert without.exit_code == 0, without.output
    assert with_it.exit_code == 0, with_it.output
    assert "signs up no account" in _accounts_line(without.output)
    assert "signs up throwaway test accounts" in _accounts_line(with_it.output)


# ─── Every oracle that asks for a session of its own ──────────────────────


def _recipes(base: str) -> dict[str, dict]:
    return {
        "differential": {"victim_url": base + "/rest/basket/1", "id_field": "id", "expect_id": "1"},
        "sqli_boolean_blind": {"url_template": base + "/rest/products/search?q={payload}"},
        "stored_ssti": {"store_url": base + "/profile", "read_url": base + "/profile", "store_param": "bio"},
        "stored_xss": {"store_url": base + "/api/Feedbacks/", "read_url": base + "/api/Feedbacks/"},
        "xxe": {"url": base + "/file-upload", "xml_payload": "<?xml version='1.0'?><a/>", "marker": "root:x:0"},
        "type_confusion": {"url": base + "/api/BasketItems", "param": "quantity", "bad_value": "1e9"},
        "mass_assignment": {
            "user_template": base + "/api/Users/{id}",
            "collection_url": base + "/api/Users/",
            "field": "role",
            "value": "admin",
            "method": "put",
        },
        "sequential_idor": {"url_template": base + "/rest/basket/{id}", "ids": [1, 2, 3]},
        "race_condition": {"url": base + "/rest/basket/1/coupon/x", "payload": {"code": "x"}},
    }


@pytest.mark.asyncio
@pytest.mark.parametrize("oracle", sorted(_recipes("")))
async def test_an_oracle_denied_a_session_abstains_without_signing_up(oracle, programs, shop):
    from engine.oracles import build_oracle_from_finding
    from engine.verifier import Verifier

    base, state = shop
    finding = {"id": "f-1", "target": base, "verification_recipe": {"oracle": oracle, **_recipes(base)[oracle]}}

    with engagement_context(_program_row(base)):
        async with client_session() as session:
            built = build_oracle_from_finding(finding, session, "normal")
            assert built is not None, "the recipe did not build, so this proves nothing"
            receipt = await Verifier().verify_candidate(engagement_id="eng-acme", finding_id="f-1", oracle=built)

    assert receipt.verdict.value == "candidate"
    assert state.signups() == []
