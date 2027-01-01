"""bootc lifecycle steps. Digests are remembered by name on the behave context.

Environment (suites import this via `from shared.steps_bootc import *`):
    TESTSUITE_UPGRADE_IMAGE  image reference (digest) to upgrade to; the "second digest"
    TESTSUITE_REBASE_IMAGE   image reference of another variant/channel to rebase onto
"""

import os
import time

from behave import given, then, when

from shared import bootc


def _status(context) -> bootc.Status:
    r = context.ssh.run("bootc status --format=json")
    assert r.ok, f"bootc status failed: {r.stderr.strip()}"
    return bootc.parse_status(r.stdout)


def _env(name: str) -> str:
    value = os.environ.get(name)
    assert value, f"{name} is not set; this scenario needs a second image"
    return value


def _digests(context) -> dict:
    if not hasattr(context, "digests"):
        context.digests = {}
    return context.digests


@given("the deployment is settled")
def step_settled(context):
    deadline = time.monotonic() + 300
    while time.monotonic() < deadline:
        r = context.ssh.run("systemctl list-jobs --no-legend")
        if r.ok and not r.stdout.strip():
            return
        time.sleep(5)
    raise AssertionError("systemd jobs still running after 300s; refusing to mutate state")


@given("nothing is staged")
@then("nothing is staged")
def step_nothing_staged(context):
    assert _status(context).staged is None, "a deployment is already staged"


@given('I record the booted digest as "{name}"')
@then('I record the booted digest as "{name}"')
def step_record_booted(context, name):
    booted = _status(context).booted
    assert booted and booted.digest, "no booted digest reported"
    _digests(context)[name] = booted.digest


@then("the booted deployment uses the composefs backend")
def step_composefs(context):
    booted = _status(context).booted
    assert booted and booted.backend == "composefs", f"backend is {booted and booted.backend}"


@when("I stage the upgrade image")
def step_stage_upgrade(context):
    r = context.ssh.run(f"bootc switch {_env('TESTSUITE_UPGRADE_IMAGE')}", timeout=1800)
    assert r.ok, f"bootc switch failed: {r.stderr.strip()}"


@when("I stage the rebase image")
def step_stage_rebase(context):
    r = context.ssh.run(f"bootc switch {_env('TESTSUITE_REBASE_IMAGE')}", timeout=1800)
    assert r.ok, f"bootc switch failed: {r.stderr.strip()}"


@when("I stage an upgrade that cannot be fetched")
def step_stage_bad_upgrade(context):
    context.result = context.ssh.run("bootc switch localhost/does-not-exist:never", timeout=300)


@when("I queue a rollback")
def step_rollback(context):
    r = context.ssh.run("bootc rollback")
    assert r.ok, f"bootc rollback failed: {r.stderr.strip()}"


@when("I reboot the VM")
def step_reboot(context):
    context.ssh.reboot()


@then('the staged digest differs from "{name}"')
def step_staged_differs(context, name):
    staged = _status(context).staged
    assert staged and staged.digest, "nothing is staged"
    assert staged.digest != _digests(context)[name], "staged digest equals the original"


@then('I record the staged digest as "{name}"')
def step_record_staged(context, name):
    staged = _status(context).staged
    assert staged and staged.digest, "nothing is staged"
    _digests(context)[name] = staged.digest


@then('the booted digest equals "{name}"')
def step_booted_equals(context, name):
    booted = _status(context).booted
    assert booted.digest == _digests(context)[name], (
        f"booted {booted.digest}, expected {_digests(context)[name]}"
    )


@then('the booted digest differs from "{name}"')
def step_booted_differs(context, name):
    booted = _status(context).booted
    assert booted.digest != _digests(context)[name], "booted digest did not change"


@then("nothing is staged after the failed update")
def step_failed_update_clean(context):
    assert not context.result.ok, "the bogus update unexpectedly succeeded"
    assert _status(context).staged is None, "a failed update left a staged deployment"


@when('I write the sentinel "{value}" to /etc/testsuite-sentinel')
def step_write_sentinel(context, value):
    r = context.ssh.run(f"echo {value} > /etc/testsuite-sentinel")
    assert r.ok, r.stderr


@then('/etc/testsuite-sentinel still contains "{value}"')
def step_sentinel(context, value):
    r = context.ssh.run("cat /etc/testsuite-sentinel")
    assert r.ok and r.stdout.strip() == value, f"sentinel lost or changed: {r.stdout!r}"
