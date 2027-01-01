from shared import upstream_report as ur

COMPARE = {
    "commits": [
        {"sha": "a" * 40, "html_url": "http://x/a", "commit": {"message": "feat: one\n\nbody"}},
        {"sha": "b" * 40, "html_url": "http://x/b", "commit": {"message": "fix: two"}},
    ],
    "files": [
        {"filename": "tests/foo/features/x.feature", "status": "added"},
        {"filename": ".github/workflows/e2e.yml", "status": "modified"},
        {"filename": "tests/shared/ssh.py", "status": "modified"},
        {"filename": "README.md", "status": "modified"},
        {"filename": "LICENSE", "status": "added"},
    ],
}


def test_classify():
    assert ur.classify("tests/foo/features/x.feature") == "Suites and scenarios"
    assert ur.classify(".github/workflows/e2e.yml") == "Workflows and gating"
    assert ur.classify("tests/shared/ssh.py") == "Harness"
    assert ur.classify("README.md") == "Docs"
    assert ur.classify("LICENSE") == "Other"


def test_render_lists_commits_areas_and_records_head():
    body = ur.render(COMPARE, "143ce4e")
    assert "feat: one" in body and "body" not in body
    for area in ("Suites and scenarios", "Workflows and gating", "Harness", "Docs", "Other"):
        assert f"### {area}" in body
    assert f"{ur.MARKER} {'b' * 40}" in body
    assert "Triage" in body


def test_render_no_changes_keeps_base():
    body = ur.render({"commits": [], "files": []}, "143ce4e")
    assert "No upstream changes" in body
    assert f"{ur.MARKER} 143ce4e" in body


def test_last_reported_head_uses_newest_first():
    bodies = ["no marker", f"x\n{ur.MARKER} {'c' * 40}", f"{ur.MARKER} {'d' * 40}"]
    assert ur.last_reported_head(bodies) == "c" * 40


def test_last_reported_head_none():
    assert ur.last_reported_head(["nothing"]) is None
