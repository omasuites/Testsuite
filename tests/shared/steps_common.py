"""Generic SSH steps. Suites import these via `from shared.steps_common import *`."""

import json

from behave import given, then, when


@given("the VM is booted and reachable over SSH")
def step_booted(context):
    assert context.vm.alive(), "QEMU process is not running"
    assert context.ssh.run("true").ok, "SSH not reachable"


@when('I run "{command}"')
def step_run(context, command):
    context.result = context.ssh.run(command)


@when('I run "{command}" as the desktop user')
def step_run_desktop(context, command):
    context.result = context.ssh.run_as(context.desktop_user, command)


@then("the command succeeds")
def step_succeeds(context):
    r = context.result
    assert r.ok, f"exit {r.returncode}: {r.stderr.strip() or r.stdout.strip()}"


@then("the command fails")
def step_fails(context):
    assert not context.result.ok, "expected failure but command succeeded"


@then('the output contains "{text}"')
def step_output_contains(context, text):
    assert text in context.result.stdout, f"{text!r} not in output: {context.result.stdout!r}"


@then("the output is valid JSON")
def step_output_json(context):
    try:
        context.json = json.loads(context.result.stdout)
    except ValueError as exc:
        raise AssertionError(f"output is not JSON: {exc}") from exc


@then('I save a screenshot as "{name}"')
def step_screenshot(context, name):
    remote = f"/tmp/{name}.png"
    r = context.ssh.run_as(context.desktop_user, f"grim {remote}")
    assert r.ok, f"grim failed: {r.stderr.strip()}"
    assert context.ssh.copy_from(remote, context.artifacts / f"{name}.png"), "scp failed"
