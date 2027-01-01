@pending
Feature: Desktop smoke
  A desktop image boots, logs in and the shell is up.
  Pending until a bootable image digest exists. Semantic IPC assertions, no GUI clicking.

  Background:
    Given the VM is booted and reachable over SSH

  Scenario: Login session is started by greetd
    When I run "loginctl list-sessions --no-legend"
    Then the command succeeds
    And the output contains "user"

  Scenario: Hyprland reports a monitor
    When I run "hyprctl -j monitors" as the desktop user
    Then the command succeeds
    And the output is valid JSON

  Scenario: Bar process is running
    When I run "pgrep -x quickshell" as the desktop user
    Then the command succeeds

  # Marker path is a placeholder until the desktop contract defines it.
  Scenario: Desktop contract runtime markers are present
    When I run "test -d /usr/share/omasuites/contract"
    Then the command succeeds

  Scenario: Hyprland portal is available
    When I run "systemctl --user is-active xdg-desktop-portal-hyprland" as the desktop user
    Then the command succeeds

  Scenario: Polkit is active
    When I run "systemctl is-active polkit"
    Then the command succeeds

  Scenario: Flatpak remotes are configured
    When I run "flatpak remotes --columns=name"
    Then the command succeeds
    And the output contains "flathub"

  Scenario: Flatpak preinstalls are present
    When I run "flatpak list --app --columns=application"
    Then the command succeeds

  Scenario: Homebrew preinstalls are sane
    When I run "brew list --formula" as the desktop user
    Then the command succeeds

  Scenario: Screenshot artifact is captured
    Then I save a screenshot as "desktop"
