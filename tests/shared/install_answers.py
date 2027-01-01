"""Compare an installed system with the answers the installer was given.

TESTSUITE_INSTALL_ANSWERS points to a JSON file. Recognised keys (all optional, but the file
must contain at least one):
    {"user": "edward", "timezone": "Europe/Amsterdam", "locale": "en_US.UTF-8", "keymap": "us"}
The file format is this suite's own contract. The Installer repo must emit it alongside the
disk artifact; adjust here if it settles on something else.
"""

from __future__ import annotations

import json
import shlex
from pathlib import Path

CHECKS = {
    "user": lambda v: f"getent passwd {shlex.quote(v)} | cut -d: -f1",
    "timezone": lambda _: "timedatectl show -p Timezone --value",
    "locale": lambda _: "sh -c '. /etc/locale.conf && echo $LANG'",
    "keymap": lambda _: "localectl status | awk '/VC Keymap/ {print $3}'",
}


def load(path: str | Path) -> dict[str, str]:
    data = json.loads(Path(path).read_text())
    unknown = set(data) - set(CHECKS)
    if unknown:
        raise ValueError(f"unknown answer keys: {sorted(unknown)}")
    if not data:
        raise ValueError("answers file is empty; nothing would be checked")
    return data


def plan(answers: dict[str, str]) -> list[tuple[str, str, str]]:
    """(key, command to run in the guest, expected stdout)."""
    return [(key, CHECKS[key](value), value) for key, value in answers.items()]
