@pending
Feature: Installed system
  Post-boot assertions on a system produced by the Installer. Driving the ISO/TUI stays in the
  Installer repo. Pending until the Installer publishes an installed-disk artifact or digest.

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

  Scenario: Timezone is applied
    When I run "timedatectl show -p Timezone --value"
    Then the command succeeds

  Scenario: Locale is applied
    When I run "localectl status"
    Then the command succeeds

  Scenario: Variant and channel are recorded for day-2 upgrades
    When I run "bootc status --format=json"
    Then the command succeeds
    And the output is valid JSON

  # Needs dedicated steps before the @pending tag can be dropped:
  #   - compare user/locale/timezone/keyboard against the install answers file
  #   - upgrade and rollback from the installed state (shares lifecycle steps)
