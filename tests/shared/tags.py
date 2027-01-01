"""Tag taxonomy shared by every suite.

Excluded (never run, never counted as coverage):
    @future            stub for a capability that does not exist yet
    @pending           written, waiting on a prerequisite (e.g. a bootable digest)
    @hardware_blocked  needs hardware the CI runners do not have

Run, but failures do not block the verdict:
    @quarantine        known-bad, tracked by a linked issue (see quarantine policy)
    @informational     recorded for visibility, not a gate
"""

FUTURE = "future"
PENDING = "pending"
HARDWARE_BLOCKED = "hardware_blocked"
QUARANTINE = "quarantine"
INFORMATIONAL = "informational"

EXCLUDED = frozenset({FUTURE, PENDING, HARDWARE_BLOCKED})
TOLERATED = frozenset({QUARANTINE, INFORMATIONAL})
ALL = EXCLUDED | TOLERATED


def normalize(tags):
    """Strip a leading '@' so tags compare the same however behave hands them over."""
    return {t.lstrip("@") for t in tags}


def is_excluded(tags) -> bool:
    return bool(normalize(tags) & EXCLUDED)


def is_tolerated(tags) -> bool:
    return bool(normalize(tags) & TOLERATED)
