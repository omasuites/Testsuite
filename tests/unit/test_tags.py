from shared import tags


def test_normalize_strips_at():
    assert tags.normalize(["@pending", "smoke"]) == {"pending", "smoke"}


def test_excluded_and_tolerated_are_disjoint():
    assert not tags.EXCLUDED & tags.TOLERATED


def test_is_excluded():
    assert tags.is_excluded(["@future"])
    assert tags.is_excluded(["pending"])
    assert tags.is_excluded(["hardware_blocked"])
    assert not tags.is_excluded(["quarantine"])


def test_is_tolerated():
    assert tags.is_tolerated(["@quarantine"])
    assert tags.is_tolerated(["informational"])
    assert not tags.is_tolerated(["pending"])
