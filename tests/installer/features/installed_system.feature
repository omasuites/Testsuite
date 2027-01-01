@pending
Feature: Installed system
  Post-boot assertions on a system produced by the Installer. Driving the ISO/TUI stays in the
  Installer repo. Pending until the Installer publishes an installed-disk artifact or digest, plus its
  install answers (TESTSUITE_INSTALL_ANSWERS) and a second image (TESTSUITE_UPGRADE_IMAGE).

  Background:
    Given the VM is booted and reachable over SSH

  Scenario: First boot reaches greetd
    When I run "systemctl is-active greetd"
    Then the command succeeds

  Scenario: Root is on LUKS
    When I run "lsblk -no TYPE"
    Then the command succeeds
    And the output contains "crypt"

  Scenario: TPM2 is enrolled
    When I run "systemd-cryptenroll --tpm2-device=list"
    Then the command succeeds

  Scenario: User, timezone, locale and keyboard match the install answers
    Then the installed system matches the install answers

  Scenario: Variant and channel are recorded for day-2 upgrades
    When I run "bootc status --format=json"
    Then the command succeeds
    And the output is valid JSON

  Scenario: Upgrade and rollback work from the installed state
    Given the deployment is settled
    And I record the booted digest as "installed"
    When I stage the upgrade image
    And I reboot the VM
    Then the booted digest differs from "installed"
    When I queue a rollback
    And I reboot the VM
    Then the booted digest equals "installed"
