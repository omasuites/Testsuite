"""Weekly report of what changed in projectbluefin/testsuite.

Produces the raw delta (commits, files grouped by area) plus a triage template. The take/skip
judgement per candidate is a human (or reviewing agent) step: upstream has no LICENSE, so
reports describe designs only and anything adopted is reimplemented clean.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys

UPSTREAM = "projectbluefin/testsuite"
SNAPSHOT = "143ce4e"  # upstream head at the 2027-01-01 research snapshot
# Head covered by the first report (issue #8 comment). Reports start here.
FIRST_REPORT_HEAD = "4075a2f"
MARKER = "upstream-head:"

AREAS = (
    ("Suites and scenarios", re.compile(r"(^|/)features/|\.feature$")),
    ("Workflows and gating", re.compile(r"^\.github/")),
    ("Harness", re.compile(r"^(tests/|scripts/|Justfile|pyproject|requirements)")),
    ("Docs", re.compile(r"\.md$|^docs/")),
)


def classify(path: str) -> str:
    for name, pattern in AREAS:
        if pattern.search(path):
            return name
    return "Other"


def last_reported_head(issue_bodies: list[str]) -> str | None:
    """Newest-first issue bodies; returns the sha recorded in the first one that has a marker."""
    for body in issue_bodies:
        match = re.search(rf"{re.escape(MARKER)}\s*([0-9a-f]{{7,40}})", body)
        if match:
            return match.group(1)
    return None


def render(compare: dict, base: str) -> str:
    head = compare["commits"][-1]["sha"] if compare.get("commits") else base
    lines = [f"Upstream: https://github.com/{UPSTREAM}", f"Range: `{base}`..`{head[:7]}`", ""]
    if not compare.get("commits"):
        return "\n".join(
            lines + ["No upstream changes since the last report.", "", f"{MARKER} {base}"]
        )
    lines += [f"## Commits ({len(compare['commits'])})", ""]
    for c in compare["commits"]:
        subject = c["commit"]["message"].splitlines()[0]
        lines.append(f"- [`{c['sha'][:7]}`]({c['html_url']}) {subject}")
    grouped: dict[str, list[str]] = {}
    for f in compare.get("files", []):
        grouped.setdefault(classify(f["filename"]), []).append(f"{f['status']} `{f['filename']}`")
    lines += ["", "## Changed files by area", ""]
    for name, _ in (*AREAS, ("Other", None)):
        if name in grouped:
            lines += [f"### {name}", *[f"- {item}" for item in grouped[name]], ""]
    lines += [
        "## Triage",
        "",
        "For each candidate: **take** / **adapt** (Arch, Hyprland, composefs) / **skip** "
        "(GNOME-specific), and a proposed issue. Designs only: no copied code, feature files "
        "or workflow YAML.",
        "",
        "| Candidate | Call | Why | Proposed issue |",
        "|---|---|---|---|",
        "| | | | |",
        "",
        f"{MARKER} {head}",
    ]
    return "\n".join(lines)


def fetch_compare(base: str) -> dict:
    out = subprocess.run(
        ["gh", "api", f"repos/{UPSTREAM}/compare/{base}...HEAD"],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(out.stdout)


def main(argv: list[str]) -> int:
    base = argv[1] if len(argv) > 1 else FIRST_REPORT_HEAD
    print(render(fetch_compare(base), base))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
