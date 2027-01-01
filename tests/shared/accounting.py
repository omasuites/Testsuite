"""Result accounting over behave's JSON output.

Rules (honest red):
* A run with no passed scenarios is red, so an all-skipped suite never passes.
* Any failed scenario is red unless it carries a tolerated tag.
* Excluded-tag scenarios are reported but never counted as coverage.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from shared import quarantine
from shared import tags as taxonomy


@dataclass(frozen=True)
class Scenario:
    feature: str
    name: str
    status: str
    tags: frozenset[str]
    duration: float = 0.0

    @property
    def tolerated(self) -> bool:
        return taxonomy.is_tolerated(self.tags)

    @property
    def excluded(self) -> bool:
        return taxonomy.is_excluded(self.tags)


@dataclass
class Summary:
    scenarios: list[Scenario] = field(default_factory=list)
    today: date = field(default_factory=date.today)

    @property
    def quarantined(self) -> list[tuple[Scenario, quarantine.Entry]]:
        return [
            (s, quarantine.parse(s.tags))
            for s in self.scenarios
            if taxonomy.QUARANTINE in s.tags and not s.excluded
        ]

    def quarantine_problems(self) -> list[str]:
        out = []
        for scenario, entry in self.quarantined:
            out += [f"quarantine {scenario.name!r}: {p}" for p in entry.problems(self.today)]
        return out

    def oldest_quarantine_days(self) -> int | None:
        ages = [e.age_days(self.today) for _, e in self.quarantined if e.since]
        return max(ages) if ages else None

    def _count(self, status: str, *, tolerated: bool | None = None) -> int:
        return sum(
            1
            for s in self.scenarios
            if s.status == status
            and not s.excluded
            and (tolerated is None or s.tolerated == tolerated)
        )

    @property
    def passed(self) -> int:
        return self._count("passed")

    @property
    def failed(self) -> int:
        """Failures that block the verdict."""
        return self._count("failed", tolerated=False)

    @property
    def tolerated_failures(self) -> int:
        return self._count("failed", tolerated=True)

    @property
    def skipped(self) -> int:
        return sum(1 for s in self.scenarios if s.status in ("skipped", "untested") or s.excluded)

    def problems(self) -> list[str]:
        out = []
        if not self.scenarios:
            out.append("no scenarios were executed")
        elif self.passed == 0:
            out.append("no scenario passed (all-skipped is not a pass)")
        if self.failed:
            out.append(f"{self.failed} scenario(s) failed")
        return out + self.quarantine_problems()

    @property
    def ok(self) -> bool:
        return not self.problems()


def load(path: str | Path, today: date | None = None) -> Summary:
    """Parse behave's JSON formatter output."""
    data = json.loads(Path(path).read_text())
    scenarios = []
    for feature in data:
        ftags = taxonomy.normalize(feature.get("tags", []))
        for element in feature.get("elements", []):
            if element.get("type") != "scenario":
                continue
            steps = element.get("steps", [])
            duration = sum(float(s.get("result", {}).get("duration", 0.0)) for s in steps)
            scenarios.append(
                Scenario(
                    feature=feature.get("name", ""),
                    name=element.get("name", ""),
                    status=element.get("status", "untested"),
                    tags=frozenset(ftags | taxonomy.normalize(element.get("tags", []))),
                    duration=duration,
                )
            )
    return Summary(scenarios, today or date.today())


def render_markdown(summary: Summary) -> str:
    lines = [
        "| passed | failed | tolerated failures | skipped/excluded |",
        "|---|---|---|---|",
        f"| {summary.passed} | {summary.failed} | {summary.tolerated_failures} "
        f"| {summary.skipped} |",
        "",
    ]
    oldest = summary.oldest_quarantine_days()
    lines.append(
        f"Quarantined: {len(summary.quarantined)}"
        + (f", oldest {oldest} day(s)" if oldest is not None else "")
    )
    lines.append("")
    if summary.problems():
        lines += [f"**RED**: {p}" for p in summary.problems()]
    else:
        lines.append("**GREEN**")
    slowest = sorted(
        (s for s in summary.scenarios if not s.excluded), key=lambda s: s.duration, reverse=True
    )[:5]
    if slowest:
        lines += ["", "Slowest scenarios:", ""]
        lines += [f"- {s.duration:.1f}s {s.feature}: {s.name}" for s in slowest]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: python -m shared.accounting <behave-results.json>", file=sys.stderr)
        return 2
    try:
        summary = load(argv[1])
    except (OSError, ValueError) as exc:
        print(f"cannot read results: {exc}", file=sys.stderr)
        return 1
    print(render_markdown(summary))
    return 0 if summary.ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
