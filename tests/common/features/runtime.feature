@pending
Feature: Common layer runtime
  The Common repo owns the build-time validator and COPY contract. This suite proves the
  configs land and work in a booted image. Pending until a bootable image digest exists.

  Background:
    Given the VM is booted and reachable over SSH

  Scenario: Root filesystem is read-only
    When I run "findmnt -no OPTIONS / | tr , '\n' | grep -qx ro"
    Then the command succeeds

  Scenario: Root is backed by composefs
    When I run "findmnt -no FSTYPE /"
    Then the command succeeds
    And the output contains "overlay"

  Scenario: Pacman database is sane
    When I run "pacman -Dk"
    Then the command succeeds

  Scenario: Skel configs landed
    When I run "test -d /etc/skel/.config"
    Then the command succeeds

  Scenario: Hyprland config parses
    When I run "hyprctl -j configerrors" as the desktop user
    Then the command succeeds
    And the output is valid JSON

  Scenario: Core services are up
    When I run "systemctl is-system-running --wait"
    Then the command succeeds

  Scenario: nftables rules are loaded
    When I run "nft list ruleset"
    Then the command succeeds
    And the output contains "table"

  Scenario: ujust recipes are listed
    When I run "ujust --list"
    Then the command succeeds

  Scenario: uupd is configured
    When I run "systemctl cat uupd.timer"
    Then the command succeeds

  Scenario: Running image digest is signed
    When I resolve the running image digest
    Then cosign verifies the running image

  # Still missing: versioned setup hooks ran and user edits are not overwritten.
  # The hook mechanism is not defined in Common yet, so there is nothing honest to assert.
