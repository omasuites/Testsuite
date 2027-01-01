import json

import pytest
from shared import install_answers as ia


def test_plan_maps_each_key_to_a_command():
    plan = ia.plan({"timezone": "Europe/Amsterdam", "user": "edward"})
    assert ("timezone", "timedatectl show -p Timezone --value", "Europe/Amsterdam") in plan
    assert any(k == "user" and "getent passwd edward" in c for k, c, _ in plan)


def test_user_is_shell_quoted():
    ((_, command, _),) = ia.plan({"user": "a; rm -rf /"})
    assert "'a; rm -rf /'" in command


def test_load_rejects_unknown_and_empty(tmp_path):
    p = tmp_path / "a.json"
    p.write_text(json.dumps({"shoe_size": "9"}))
    with pytest.raises(ValueError, match="unknown"):
        ia.load(p)
    p.write_text("{}")
    with pytest.raises(ValueError, match="empty"):
        ia.load(p)


def test_load_ok(tmp_path):
    p = tmp_path / "a.json"
    p.write_text(json.dumps({"locale": "en_US.UTF-8"}))
    assert ia.load(p) == {"locale": "en_US.UTF-8"}
