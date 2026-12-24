"""Bug-bounty automation helpers.

Phase 1: import a program's scope (HackerOne / Bugcrowd / Intigriti /
YesWeHack / a generic allow/deny list) into a ScopeEnforcer so an engagement
is bounded to exactly what the program authorizes — in-scope assets allowed,
out-of-scope assets excluded (exclusions win). See engine.bounty.scope_import.
"""

from engine.bounty.scope_import import ImportedScope, import_scope
from engine.bounty.submission import build_engagement_submissions, build_submission

__all__ = [
    "ImportedScope",
    "import_scope",
    "build_submission",
    "build_engagement_submissions",
]
