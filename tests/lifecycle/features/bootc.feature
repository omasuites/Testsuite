@pending
Feature: bootc lifecycle on composefs
  Upgrade, rollback and rebase are proven with OVMF firmware boot, never direct-kernel boot.
  Pending until a second real digest exists: set TESTSUITE_UPGRADE_IMAGE (and
  TESTSUITE_REBASE_IMAGE for the rebase scenario).

  Background:
    Given the VM is booted and reachable over SSH
    And the deployment is settled

  Scenario: Fresh install is clean and composefs-backed
    Then the booted deployment uses the composefs backend
    And nothing is staged

  Scenario: Upgrade stages, reboots and lands on the staged digest
    Given nothing is staged
    And I record the booted digest as "original"
    When I stage the upgrade image
    Then the staged digest differs from "original"
    And I record the staged digest as "upgrade"
    When I reboot the VM
    Then the booted digest equals "upgrade"

  Scenario: Rollback returns to the original digest
    Given I record the booted digest as "original"
    When I stage the upgrade image
    And I reboot the VM
    And I queue a rollback
    And I reboot the VM
    Then the booted digest equals "original"

  Scenario: /etc survives an upgrade
    Given I record the booted digest as "original"
    When I write the sentinel "kept" to /etc/testsuite-sentinel
    And I stage the upgrade image
    And I reboot the VM
    Then the booted digest differs from "original"
    And /etc/testsuite-sentinel still contains "kept"

  Scenario: A failed update leaves the booted deployment untouched
    Given I record the booted digest as "original"
    When I stage an upgrade that cannot be fetched
    Then nothing is staged after the failed update
    And the booted digest equals "original"

  Scenario: Rebase moves to another variant or channel
    Given I record the booted digest as "original"
    When I stage the rebase image
    And I reboot the VM
    Then the booted digest differs from "original"
