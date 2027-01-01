"""Quarantine policy.

A quarantined scenario must say why and for how long:

    @quarantine @issue:omasuites/Images/12 @since:2027-01-01 @expires:2027-01-31

Rules: issue, since and expires are required; expires is at most MAX_DAYS after since;
an expired quarantine turns the run red. Failures of a valid quarantine do not block.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date

MAX_DAYS = 30
_ISSUE = re.compile(r"^[\w.-]+/[\w.-]+/\d+$")


def _value(tags, key: str) -> str | None:
    prefix = f"{key}:"
    for tag in tags:
        tag = tag.lstrip("@")
        if tag.startswith(prefix):
            return tag[len(prefix) :]
    return None


def _date(text: str | None) -> date | None:
    try:
        return date.fromisoformat(text) if text else None
    except ValueError:
        return None


@dataclass(frozen=True)
class Entry:
    issue: str | None
    since: date | None
    expires: date | None

    def problems(self, today: date) -> list[str]:
        out = []
        if not self.issue or not _ISSUE.match(self.issue):
            out.append("needs @issue:<owner>/<repo>/<number>")
        if not self.since:
            out.append("needs @since:YYYY-MM-DD")
        if not self.expires:
            out.append("needs @expires:YYYY-MM-DD")
        if self.since and self.expires:
            if (self.expires - self.since).days > MAX_DAYS:
                out.append(f"window exceeds {MAX_DAYS} days")
            if self.expires < self.since:
                out.append("expires before since")
        if self.expires and today > self.expires:
            out.append(f"expired on {self.expires}")
        return out

    def age_days(self, today: date) -> int:
        return (today - self.since).days if self.since else 0


def parse(tags) -> Entry:
    return Entry(
        _value(tags, "issue"),
        _date(_value(tags, "since")),
        _date(_value(tags, "expires")),
    )
