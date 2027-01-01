import json

import pytest
from shared import bootc

DOC = {
    "status": {
        "booted": {
            "image": {
                "image": {"image": "ghcr.io/o/i:stable", "transport": "registry"},
                "imageDigest": "sha256:aaa",
            },
            "composefs": {},
        },
        "staged": {
            "image": {"image": {"image": "ghcr.io/o/i:stable"}, "imageDigest": "sha256:bbb"},
            "ostree": {},
        },
        "rollback": None,
    }
}


def test_parse_full_status():
    s = bootc.parse_status(json.dumps(DOC))
    assert s.booted.digest == "sha256:aaa"
    assert s.booted.image == "ghcr.io/o/i:stable"
    assert s.booted.backend == "composefs"
    assert s.staged.digest == "sha256:bbb" and s.staged.backend == "ostree"
    assert s.rollback is None


def test_no_staged():
    doc = {"status": {"booted": DOC["status"]["booted"], "staged": None}}
    assert bootc.parse_status(json.dumps(doc)).staged is None


@pytest.mark.parametrize("text", ["not json", "{}", "[]", '{"status": null}'])
def test_rejects_garbage(text):
    with pytest.raises(ValueError):
        bootc.parse_status(text)
