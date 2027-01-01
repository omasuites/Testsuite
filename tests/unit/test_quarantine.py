import json
from datetime import date

from shared import accounting, quarantine

TODAY = date(2027, 1, 15)
GOOD = ["quarantine", "issue:omasuites/Images/12", "since:2027-01-01", "expires:2027-01-31"]


def test_valid_entry_has_no_problems():
    assert quarantine.parse(GOOD).problems(TODAY) == []


def test_missing_fields_reported():
    problems = quarantine.parse(["quarantine"]).problems(TODAY)
    assert len(problems) == 3


def test_bad_issue_format():
    e = quarantine.parse(["issue:12", "since:2027-01-01", "expires:2027-01-10"])
    assert any("@issue" in p for p in e.problems(TODAY))


def test_expired():
    e = quarantine.parse(GOOD)
    assert any("expired" in p for p in e.problems(date(2027, 2, 1)))


def test_window_too_long():
    e = quarantine.parse(["issue:a/b/1", "since:2027-01-01", "expires:2027-03-01"])
    assert any("window" in p for p in e.problems(TODAY))


def test_invalid_date_counts_as_missing():
    e = quarantine.parse(["issue:a/b/1", "since:nope", "expires:2027-01-10"])
    assert any("@since" in p for p in e.problems(TODAY))


def test_age():
    assert quarantine.parse(GOOD).age_days(TODAY) == 14


def _results(tmp_path, tags, status="failed"):
    elements = [
        {"type": "scenario", "name": "ok", "status": "passed", "tags": [], "steps": []},
        {"type": "scenario", "name": "q", "status": status, "tags": tags, "steps": []},
    ]
    p = tmp_path / "r.json"
    p.write_text(json.dumps([{"name": "F", "tags": [], "elements": elements}]))
    return p


def test_valid_quarantine_failure_is_green_and_reported(tmp_path):
    s = accounting.load(_results(tmp_path, GOOD), today=TODAY)
    assert s.ok
    md = accounting.render_markdown(s)
    assert "Quarantined: 1, oldest 14 day(s)" in md


def test_expired_quarantine_turns_run_red_even_when_scenario_passes(tmp_path):
    s = accounting.load(_results(tmp_path, GOOD, status="passed"), today=date(2027, 2, 1))
    assert not s.ok
    assert any("expired" in p for p in s.problems())


def test_quarantine_without_issue_is_red(tmp_path):
    s = accounting.load(_results(tmp_path, ["quarantine"]), today=TODAY)
    assert not s.ok


def test_excluded_tags_not_counted_as_quarantine(tmp_path):
    s = accounting.load(_results(tmp_path, ["quarantine", "future"]), today=TODAY)
    assert s.quarantined == []


def test_timing_listed(tmp_path):
    p = tmp_path / "t.json"
    p.write_text(
        json.dumps(
            [
                {
                    "name": "F",
                    "elements": [
                        {
                            "type": "scenario",
                            "name": "slow",
                            "status": "passed",
                            "tags": [],
                            "steps": [{"result": {"duration": 9.0}}],
                        }
                    ],
                }
            ]
        )
    )
    assert "9.0s F: slow" in accounting.render_markdown(accounting.load(p, today=TODAY))
