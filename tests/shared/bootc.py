"""Parse `bootc status --format=json`.

Shape follows bootc's BootcHost schema (status.booted/staged/rollback, each with
image.imageDigest). Unverified against the composefs backend: the backend marker
(`ostree` vs `composefs` key under a deployment) must be confirmed on a real image.
"""

from __future__ import annotations

import json
from dataclasses import dataclass


@dataclass(frozen=True)
class Deployment:
    image: str | None
    digest: str | None
    backend: str | None


@dataclass(frozen=True)
class Status:
    booted: Deployment | None
    staged: Deployment | None
    rollback: Deployment | None


def _deployment(raw: dict | None) -> Deployment | None:
    if not raw:
        return None
    image = raw.get("image") or {}
    ref = (image.get("image") or {}).get("image")
    backend = next((k for k in ("composefs", "ostree") if k in raw), None)
    return Deployment(ref, image.get("imageDigest"), backend)


def parse_status(text: str) -> Status:
    try:
        status = json.loads(text)["status"]
    except (ValueError, KeyError, TypeError) as exc:
        raise ValueError(f"not a bootc status document: {exc}") from exc
    if not isinstance(status, dict):
        raise ValueError("not a bootc status document: status is not an object")
    return Status(
        _deployment(status.get("booted")),
        _deployment(status.get("staged")),
        _deployment(status.get("rollback")),
    )
