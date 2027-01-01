import json
from datetime import date

from shared import accounting

TODAY = date(2027, 1, 15)
QUARANTINE = ["quarantine", "issue:o/r/1", "since:2027-01-01", "expires:2027-01-31"]


def _write(tmp_path, scenarios, feature_tags=()):
    elements = [
        {
            "type": "scenario",
            "name": name,
            "status": status,
            "tags": list(tags),
            "steps": [{"result": {"duration": 0.5}}, {"result": {"duration": 1.0}}],
        }
        for name, status, tags in scenarios
    ]
    path = tmp_path / "r.json"
    path.write_text(json.dumps([{"name": "F", "tags": list(feature_tags), "elements": elements}]))
    return path


def test_all_passed_is_green(tmp_path):
    s = accounting.load(_write(tmp_path, [("a", "passed", []), ("b", "passed", [])]))
    assert s.ok and s.passed == 2


def test_empty_run_is_red(tmp_path):
    s = accounting.load(_write(tmp_path, []))
    assert not s.ok
    assert "no scenarios" in s.problems()[0]


def test_all_skipped_is_red(tmp_path):
    s = accounting.load(_write(tmp_path, [("a", "skipped", []), ("b", "untested", [])]))
    assert not s.ok
    assert "all-skipped" in s.problems()[0]


def test_failure_is_red_even_with_passes(tmp_path):
    s = accounting.load(_write(tmp_path, [("a", "passed", []), ("b", "failed", [])]))
    assert not s.ok and s.failed == 1


def test_quarantined_failure_is_tolerated(tmp_path):
    s = accounting.load(_write(tmp_path, [("a", "passed", []), ("b", "failed", QUARANTINE)]), TODAY)
    assert s.ok and s.tolerated_failures == 1 and s.failed == 0


def test_informational_failure_is_tolerated(tmp_path):
    s = accounting.load(_write(tmp_path, [("a", "passed", []), ("b", "failed", ["informational"])]))
    assert s.ok


def test_excluded_scenarios_never_count_as_coverage(tmp_path):
    s = accounting.load(_write(tmp_path, [("a", "passed", ["pending"])]))
    assert s.passed == 0 and not s.ok


def test_feature_tags_are_inherited(tmp_path):
    s = accounting.load(
        _write(tmp_path, [("a", "passed", []), ("b", "failed", [])], feature_tags=QUARANTINE),
        TODAY,
    )
    assert s.ok


def test_duration_sums_steps(tmp_path):
    s = accounting.load(_write(tmp_path, [("a", "passed", [])]))
    assert s.scenarios[0].duration == 1.5


def test_main_exit_codes(tmp_path):
    good = _write(tmp_path, [("a", "passed", [])])
    assert accounting.main(["x", str(good)]) == 0
    bad = _write(tmp_path, [("a", "skipped", [])])
    assert accounting.main(["x", str(bad)]) == 1
    assert accounting.main(["x", str(tmp_path / "missing.json")]) == 1
    assert accounting.main(["x"]) == 2


def test_markdown_states_verdict(tmp_path):
    ok = accounting.render_markdown(accounting.load(_write(tmp_path, [("a", "passed", [])])))
    assert "GREEN" in ok
    red = accounting.render_markdown(accounting.load(_write(tmp_path, [("a", "failed", [])])))
    assert "RED" in red
