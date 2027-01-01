import pytest
from shared import cosign


@pytest.mark.parametrize(
    ("image", "expected"),
    [
        ("ghcr.io/o/i:stable", "ghcr.io/o/i@sha256:x"),
        ("ghcr.io/o/i", "ghcr.io/o/i@sha256:x"),
        ("localhost:5000/o/i:tag", "localhost:5000/o/i@sha256:x"),
        ("localhost:5000/o/i", "localhost:5000/o/i@sha256:x"),
        ("ghcr.io/o/i@sha256:old", "ghcr.io/o/i@sha256:x"),
    ],
)
def test_pinned_ref(image, expected):
    assert cosign.pinned_ref(image, "sha256:x") == expected


def test_keyless_argv():
    argv = cosign.verify_argv("r@sha256:x", {
        "TESTSUITE_COSIGN_IDENTITY_REGEXP": "^https://github.com/o/",
        "TESTSUITE_COSIGN_OIDC_ISSUER": "https://token.actions.githubusercontent.com",
    })  # fmt: skip
    assert argv[:2] == ["cosign", "verify"] and argv[-1] == "r@sha256:x"
    assert "--certificate-identity-regexp" in argv


def test_key_argv():
    assert cosign.verify_argv("r", {"TESTSUITE_COSIGN_KEY": "k.pub"})[2:4] == ["--key", "k.pub"]


def test_unconfigured_is_an_error_not_a_pass():
    with pytest.raises(RuntimeError):
        cosign.verify_argv("r", {})
    with pytest.raises(RuntimeError):
        cosign.verify_argv("r", {"TESTSUITE_COSIGN_IDENTITY_REGEXP": "x"})
