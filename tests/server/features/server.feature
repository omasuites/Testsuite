@future
Feature: Server image
  SSH-only, no GUI. @future: the Server image has no bootable digest yet.
  These stubs are never counted as coverage.

  Background:
    Given the VM is booted and reachable over SSH

  Scenario: System is running
    When I run "systemctl is-system-running --wait"
    Then the command succeeds

  Scenario: nftables rules are loaded
    When I run "nft list ruleset"
    Then the command succeeds

  Scenario: Docker is active
    When I run "systemctl is-active docker"
    Then the command succeeds

  Scenario: Compose plugin is installed
    When I run "docker compose version"
    Then the command succeeds

  Scenario: SSH is key-only
    When I run "sshd -T"
    Then the command succeeds
    And the output contains "passwordauthentication no"

  # Agent layer, update and rollback scenarios are added once the Server image defines them.
