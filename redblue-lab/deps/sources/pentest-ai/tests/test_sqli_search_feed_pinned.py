"""The /api/search SQLi does not depend on blind discovery.

Recorded on 2026-10-15 as a bounty-mode gap: "bounty mode misses SQL injection
on /api/search". It was not. The run that missed it (engagement 9539e0b7) had
probe_budget=3000, which declines sqli_fuzz at 745 requests; bounty mode with
no budget found it in all five honeypot runs on 2026-10-22. Its feed is
sqli_fuzz's always-probed list, which needs no crawl and no wordlist, so
turning blind discovery off cannot remove it. This pins that.
"""

from __future__ import annotations

from types import SimpleNamespace

from engine.probes.web.sqli_fuzz import _TOTAL_CAP, _candidate_query_endpoints


def _crawl(**kw):
    return SimpleNamespace(
        forms=kw.get("forms", []),
        api_paths=set(kw.get("api_paths", ())),
        discovered_paths=set(kw.get("discovered_paths", ())),
    )


def test_api_search_is_probed_with_no_crawl_at_all():
    """Bounty mode: no wordlist discovery, and nothing else found either."""
    templates = [t for t, _ in _candidate_query_endpoints(_crawl())]
    assert "/api/search?q={payload}" in templates


def test_api_search_survives_the_cap_when_discovery_floods_every_source():
    crowded = _crawl(
        forms=[{"method": "get", "action": f"/f{i}", "fields": ["q", "s", "term"]} for i in range(20)],
        api_paths={f"/api/search{i}" for i in range(20)},
        discovered_paths={f"/api/items/{i}" for i in range(20)},
    )
    seeded = tuple(f"/api/v{i}/search" for i in range(20))
    result = _candidate_query_endpoints(crowded, seeded)

    assert len(result) == _TOTAL_CAP
    assert "/api/search?q={payload}" in [t for t, _ in result]
