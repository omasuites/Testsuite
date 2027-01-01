@pending
Feature: bootc lifecycle on composefs
  Upgrade, rollback and rebase are proven with OVMF firmware boot, never direct-kernel boot.
  Pending until a second real digest exists to upgrade to.

  Background:
    Given the VM is booted and reachable over SSH

  Scenario: Deployment is settled and composefs-backed
    When I run "bootc status --format=json"
    Then the command succeeds
    And the output is valid JSON

  Scenario: Upgrade stages a new deployment
    When I run "bootc upgrade"
    Then the command succeeds

  Scenario: Update check runs without staging
    When I run "bootc upgrade --check"
    Then the command succeeds

  Scenario: Rollback queues the previous deployment
    When I run "bootc rollback"
    Then the command succeeds

  Scenario: Rebase switches image reference
    When I run "bootc switch --help"
    Then the command succeeds

  # Update-failure handling (a failed update leaves the booted deployment untouched) also needs steps.
  # Needs dedicated steps before the @pending tag can be dropped:
  #   - wait for the deployment to settle before mutating state (settled-deployment barrier)
  #   - capture the active digest, reboot, and assert active == staged (upgrade)
  #   - reboot again and assert active == original digest (rollback)
  #   - write a sentinel in /etc, upgrade, assert it survives and the digest changed
  #   - rebase between variants/channels where supported
  # Reboot handling needs a VM.reboot() helper in tests/shared/qemu.py.
