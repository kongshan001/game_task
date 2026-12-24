"""A POST-then-302 login must be able to satisfy a success_marker.

Punch 33. `_login_form_post` builds its client with `follow_redirects=False`
and `_assert_success` then tests `success_marker in resp.text`. The common
login shape is POST credentials, 302 to a landing page, and a 302 has an empty
body -- so any marker the operator picks from the page they see after logging
in can never match. The marker branch also returned before the
`success_status` branch, so `success_status=302` could not rescue it.

Measured 2026-10-12 against TaskFlow: `marker=''` authenticated, while
`marker='Logout'` raised AuthError at both `success_status=None` and `302`.

Why 2971 green tests missed it: every marker fixture in
`tests/test_auth_session.py` returns `httpx.Response(200, text=...)`. Nothing
returned a 302 with an empty body, which is the shape real logins use.

This matters more for bug bounty than for labs: a bounty target's interesting
surface is behind a login, and an auth failure here silently costs every
authenticated finding in the scan.
"""

from __future__ import annotations

import httpx
import pytest

from engine.auth_session import AuthError, WebAuthenticator


def _transport(handler):
    return httpx.MockTransport(handler)


def _redirect_login_app(marker_on_landing: str = "Logout"):
    """POST /login -> 302 /dashboard, and /dashboard carries the marker."""

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/login" and request.method == "POST":
            return httpx.Response(
                302,
                headers={
                    "Location": "/dashboard",
                    "Set-Cookie": "session=abc123; Path=/",
                },
                text="",
            )
        if request.url.path == "/dashboard":
            return httpx.Response(200, text=f"<html>Welcome. {marker_on_landing}</html>")
        return httpx.Response(404, text="")

    return handler


@pytest.mark.asyncio
async def test_marker_on_the_landing_page_authenticates_through_a_302():
    auth = WebAuthenticator(
        flow="form_post",
        login_url="https://target.test/login",
        username="u",
        password="p",
        success_marker="Logout",
    )
    async with httpx.AsyncClient(
        transport=_transport(_redirect_login_app()), follow_redirects=False
    ) as client:
        session = await auth.login(client=client)

    assert session.cookies.get("session") == "abc123"


@pytest.mark.asyncio
async def test_a_wrong_marker_still_fails_through_a_302():
    """Following the redirect must not turn the check into a rubber stamp."""
    auth = WebAuthenticator(
        flow="form_post",
        login_url="https://target.test/login",
        username="u",
        password="p",
        success_marker="NotOnThatPage",
    )
    async with httpx.AsyncClient(
        transport=_transport(_redirect_login_app()), follow_redirects=False
    ) as client:
        with pytest.raises(AuthError):
            await auth.login(client=client)


@pytest.mark.asyncio
async def test_success_status_302_is_honoured_alongside_a_marker():
    """Both constraints set means both are checked, not just the first."""
    auth = WebAuthenticator(
        flow="form_post",
        login_url="https://target.test/login",
        username="u",
        password="p",
        success_marker="Logout",
        success_status=302,
    )
    async with httpx.AsyncClient(
        transport=_transport(_redirect_login_app()), follow_redirects=False
    ) as client:
        session = await auth.login(client=client)

    assert session.cookies.get("session") == "abc123"


@pytest.mark.asyncio
async def test_marker_in_a_direct_200_still_works():
    """The shape the old tests covered must keep working."""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            headers={"Set-Cookie": "session=xyz; Path=/"},
            text="<html>Logout</html>",
        )

    auth = WebAuthenticator(
        flow="form_post",
        login_url="https://target.test/login",
        username="u",
        password="p",
        success_marker="Logout",
    )
    async with httpx.AsyncClient(
        transport=_transport(handler), follow_redirects=False
    ) as client:
        session = await auth.login(client=client)

    assert session.cookies.get("session") == "xyz"


@pytest.mark.asyncio
async def test_redirect_to_another_host_is_not_followed():
    """Following a login redirect must not walk off the target.

    strict_scope cannot help here: this is httpx inside the authenticator, not
    the probe chokepoint. An open redirect on a login endpoint would otherwise
    send the operator's credentials' landing fetch to someone else's host.
    """

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/login":
            return httpx.Response(
                302,
                headers={
                    "Location": "https://evil.test/collect",
                    "Set-Cookie": "session=abc; Path=/",
                },
                text="",
            )
        if request.url.host == "evil.test":
            raise AssertionError("followed a cross-host login redirect")
        return httpx.Response(404, text="")

    auth = WebAuthenticator(
        flow="form_post",
        login_url="https://target.test/login",
        username="u",
        password="p",
        success_marker="Logout",
    )
    async with httpx.AsyncClient(
        transport=_transport(handler), follow_redirects=False
    ) as client:
        with pytest.raises(AuthError):
            await auth.login(client=client)
