"""Host-side cosign verification of the digest the guest is running.

Environment (set by the calling workflow):
    TESTSUITE_COSIGN_IDENTITY_REGEXP + TESTSUITE_COSIGN_OIDC_ISSUER   keyless
    TESTSUITE_COSIGN_KEY                                              key-based
Nothing configured is an error, never a pass.
"""

from __future__ import annotations

import re


def pinned_ref(image: str, digest: str) -> str:
    """repo[:tag] + sha256:... -> repo@sha256:... (tag dropped; ports in the host are kept)."""
    name = image.split("@", 1)[0]
    name = re.sub(r":[^/:]+$", "", name)
    return f"{name}@{digest}"


def verify_argv(ref: str, env: dict[str, str]) -> list[str]:
    key = env.get("TESTSUITE_COSIGN_KEY")
    identity = env.get("TESTSUITE_COSIGN_IDENTITY_REGEXP")
    issuer = env.get("TESTSUITE_COSIGN_OIDC_ISSUER")
    if key:
        return ["cosign", "verify", "--key", key, ref]
    if identity and issuer:
        return [
            "cosign", "verify",
            "--certificate-identity-regexp", identity,
            "--certificate-oidc-issuer", issuer,
            ref,
        ]  # fmt: skip
    raise RuntimeError(
        "cosign is not configured: set TESTSUITE_COSIGN_KEY, or "
        "TESTSUITE_COSIGN_IDENTITY_REGEXP and TESTSUITE_COSIGN_OIDC_ISSUER"
    )
