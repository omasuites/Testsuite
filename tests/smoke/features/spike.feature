Feature: Harness spike - booted image reaches a Hyprland desktop
  Proves the provisioning chain end to end: greetd, a Hyprland session,
  hyprctl IPC and a grim screenshot, all driven over SSH.

  Background:
    Given the VM is booted and reachable over SSH

  Scenario: greetd is running
    When I run "systemctl is-active greetd"
    Then the command succeeds

  Scenario: Hyprland IPC answers
    When I run "hyprctl -j version" as the desktop user
    Then the command succeeds
    And the output is valid JSON

  Scenario: A screenshot can be captured
    Then I save a screenshot as "spike"
