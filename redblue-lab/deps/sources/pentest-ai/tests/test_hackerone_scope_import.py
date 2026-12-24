"""Importing a program's scope from HackerOne, so it is enforced not retyped.

A researcher reading a scope table and retyping hosts into a scanner is how
out-of-scope traffic happens. HackerOne publishes the structured version, and
`bbscope` has consumed these endpoints for years, so this is accepted practice
rather than novel access.

Two endpoints matter:
  GET /v1/hackers/programs/{handle}/structured_scopes
  GET /v1/hackers/programs/{handle}/scope_exclusions   (not always present)

The import is deliberately conservative about `asset_type`. Only `URL`, `API`
and `WILDCARD` describe something an HTTP scanner can point at. A
`GOOGLE_PLAY_APP_ID` or `DOWNLOADABLE_EXECUTABLES` asset is in scope for the
*program* and not for this tool, so it is recorded and never scanned: treating
an Android package name as a hostname is how a scanner wanders off-target.

`eligible_for_submission` is also respected. An asset the program will not
accept a report against is not worth a single request.
"""

from __future__ import annotations

import json

from engine.platforms.hackerone import (
    SCANNABLE_ASSET_TYPES,
    HackerOneScope,
    scope_from_payloads,
)

_STRUCTURED = {
    "data": [
        {
            "id": "1",
            "attributes": {
                "asset_identifier": "api.acme.com",
                "asset_type": "URL",
                "eligible_for_bounty": True,
                "eligible_for_submission": True,
                "max_severity": "critical",
                "instruction": "Rate limit: 5 requests per second per host.",
            },
        },
        {
            "id": "2",
            "attributes": {
                "asset_identifier": "*.acme.com",
                "asset_type": "WILDCARD",
                "eligible_for_bounty": True,
                "eligible_for_submission": True,
                "max_severity": "high",
                "instruction": None,
            },
        },
        {
            "id": "3",
            "attributes": {
                "asset_identifier": "com.acme.android",
                "asset_type": "GOOGLE_PLAY_APP_ID",
                "eligible_for_bounty": True,
                "eligible_for_submission": True,
                "max_severity": "high",
                "instruction": None,
            },
        },
        {
            "id": "4",
            "attributes": {
                "asset_identifier": "legacy.acme.com",
                "asset_type": "URL",
                "eligible_for_bounty": False,
                "eligible_for_submission": False,
                "max_severity": "low",
                "instruction": "Reports not accepted on this host.",
            },
        },
    ]
}

_EXCLUSIONS = {
    "data": [
        {
            "id": "9",
            "attributes": {
                "asset_identifier": "status.acme.com",
                "asset_type": "URL",
            },
        }
    ]
}


def test_only_http_asset_types_are_scannable():
    assert frozenset({"URL", "API", "WILDCARD"}) == SCANNABLE_ASSET_TYPES


def test_scannable_assets_are_extracted():
    scope = scope_from_payloads(_STRUCTURED, _EXCLUSIONS)
    assert sorted(scope.scannable) == ["*.acme.com", "api.acme.com"]


def test_non_http_assets_are_recorded_but_never_scanned():
    """A Play Store package name is not a hostname."""
    scope = scope_from_payloads(_STRUCTURED, _EXCLUSIONS)
    assert "com.acme.android" not in scope.scannable
    recorded = {a.identifier: a.asset_type for a in scope.out_of_band}
    assert recorded.get("com.acme.android") == "GOOGLE_PLAY_APP_ID"


def test_assets_not_eligible_for_submission_are_dropped():
    """No report accepted means no request worth sending."""
    scope = scope_from_payloads(_STRUCTURED, _EXCLUSIONS)
    assert "legacy.acme.com" not in scope.scannable
    assert "legacy.acme.com" in {a.identifier for a in scope.ineligible}


def test_exclusions_are_carried_through():
    scope = scope_from_payloads(_STRUCTURED, _EXCLUSIONS)
    assert scope.excluded == ["status.acme.com"]


def test_missing_exclusions_endpoint_is_not_fatal():
    """Not every program exposes scope_exclusions."""
    scope = scope_from_payloads(_STRUCTURED, None)
    assert scope.excluded == []
    assert sorted(scope.scannable) == ["*.acme.com", "api.acme.com"]


def test_instructions_are_kept_verbatim_and_unparsed():
    """Rate text is free-form prose. Guessing a number from it is worse than
    showing the operator what the program actually wrote."""
    scope = scope_from_payloads(_STRUCTURED, _EXCLUSIONS)
    api = next(a for a in scope.assets if a.identifier == "api.acme.com")
    assert api.instruction == "Rate limit: 5 requests per second per host."


def test_scope_converts_to_an_enforcer_that_respects_the_exclusion():
    scope = scope_from_payloads(_STRUCTURED, _EXCLUSIONS)
    enforcer = scope.to_enforcer()

    assert enforcer.check("https://api.acme.com/v1/users")[0] is True
    assert enforcer.check("https://anything.acme.com/")[0] is True
    assert enforcer.check("https://status.acme.com/")[0] is False
    assert enforcer.check("https://evil.test/")[0] is False


def test_malformed_payload_does_not_raise():
    """The API is someone else's; a shape change must not crash an engagement."""
    for junk in ({}, {"data": None}, {"data": [{}]}, {"data": [{"attributes": None}]}):
        scope = scope_from_payloads(junk, None)
        assert scope.scannable == []


def test_round_trips_through_json():
    """Scope is persisted with the engagement, so it has to serialise."""
    scope = scope_from_payloads(_STRUCTURED, _EXCLUSIONS)
    restored = HackerOneScope.from_dict(json.loads(json.dumps(scope.to_dict())))
    assert sorted(restored.scannable) == sorted(scope.scannable)
    assert restored.excluded == scope.excluded
