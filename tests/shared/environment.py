"""behave hooks shared by every suite (each suite's environment.py re-exports these).

Configuration comes from the environment, set by `just e2e`:
    TESTSUITE_DISK          path to the provisioned disk image
    TESTSUITE_KEY           path to the SSH private key injected at install time
    TESTSUITE_SSH_PORT      host port forwarded to guest :22 (default 2222)
    TESTSUITE_DESKTOP_USER  user owning the Hyprland session (default "user")
    TESTSUITE_ARTIFACTS     where serial log and screenshots land (default artifacts/)
    TESTSUITE_OVMF_CODE     override firmware path
"""

from __future__ import annotations

import os
from pathlib import Path

from shared import tags as taxonomy
from shared.qemu import VM, VMConfig, find_firmware
from shared.ssh import SSHClient


def before_all(context):
    disk = os.environ.get("TESTSUITE_DISK")
    key = os.environ.get("TESTSUITE_KEY")
    if not disk or not key:
        # Blocked is blocked: fail loudly instead of skipping into a fake green.
        raise RuntimeError(
            "TESTSUITE_DISK and TESTSUITE_KEY are required. Provision a disk first: "
            "`just provision <image>`. Without a bootable image this suite is blocked."
        )
    artifacts = Path(os.environ.get("TESTSUITE_ARTIFACTS", "artifacts"))
    artifacts.mkdir(parents=True, exist_ok=True)
    port = int(os.environ.get("TESTSUITE_SSH_PORT", "2222"))
    cfg = VMConfig(
        disk=Path(disk),
        ovmf_code=find_firmware(override=os.environ.get("TESTSUITE_OVMF_CODE")),
        ovmf_vars=artifacts / "OVMF_VARS.fd",
        serial_log=artifacts / "serial.log",
        ssh_port=port,
        kvm=os.path.exists("/dev/kvm"),
    )
    context.artifacts = artifacts
    context.desktop_user = os.environ.get("TESTSUITE_DESKTOP_USER", "user")
    context.ssh = SSHClient("127.0.0.1", port, Path(key))
    context.vm = VM(cfg)
    context.vm.start()
    context.ssh.wait_until_reachable()


def before_scenario(context, scenario):
    if taxonomy.is_excluded(scenario.effective_tags):
        scenario.skip(reason="excluded by tag")


def after_all(context):
    vm = getattr(context, "vm", None)
    if vm:
        vm.stop()
