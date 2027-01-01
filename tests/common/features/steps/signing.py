import os
import subprocess

from behave import then, when
from shared import bootc, cosign


@when("I resolve the running image digest")
def step_resolve(context):
    r = context.ssh.run("bootc status --format=json")
    assert r.ok, f"bootc status failed: {r.stderr.strip()}"
    booted = bootc.parse_status(r.stdout).booted
    assert booted and booted.image and booted.digest, "bootc reports no booted image digest"
    context.image_ref = cosign.pinned_ref(booted.image, booted.digest)


@then("cosign verifies the running image")
def step_verify(context):
    argv = cosign.verify_argv(context.image_ref, dict(os.environ))
    proc = subprocess.run(argv, capture_output=True, text=True, check=False)
    assert proc.returncode == 0, f"cosign verify failed for {context.image_ref}: {proc.stderr}"
