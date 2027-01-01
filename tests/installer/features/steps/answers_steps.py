import os

from behave import then
from shared import install_answers


@then("the installed system matches the install answers")
def step_matches_answers(context):
    path = os.environ.get("TESTSUITE_INSTALL_ANSWERS")
    assert path, "TESTSUITE_INSTALL_ANSWERS is not set; the Installer must provide the answers"
    mismatches = []
    for key, command, expected in install_answers.plan(install_answers.load(path)):
        r = context.ssh.run(command)
        actual = r.stdout.strip()
        if not r.ok or actual != expected:
            mismatches.append(f"{key}: expected {expected!r}, got {actual!r}")
    assert not mismatches, "; ".join(mismatches)
