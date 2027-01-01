from pathlib import Path

import pytest
from shared.ssh import SSHClient


def _client():
    return SSHClient("127.0.0.1", 2222, Path("k"))


def test_argv_is_key_only_and_non_interactive():
    argv = _client().argv("true")
    assert "BatchMode=yes" in argv
    assert argv[-2:] == ["root@127.0.0.1", "true"]
    assert "-i" in argv and "2222" in argv


def test_run_as_quotes_user_and_command():
    inner = SSHClient.as_user_command("us er", "echo 'a b'")
    assert "'us er'" in inner
    assert "XDG_RUNTIME_DIR=/run/user/$uid" in inner
    assert "HYPRLAND_INSTANCE_SIGNATURE=$sig" in inner


def test_unreachable_host_reports_failure():
    c = SSHClient("127.0.0.1", 1, Path("/nonexistent"))
    assert not c.run("true", timeout=10).ok


class _FakeSSH(SSHClient):
    """Returns scripted boot ids; `systemctl reboot` is a no-op."""

    def __init__(self, ids):
        super().__init__("127.0.0.1", 1, Path("k"))
        object.__setattr__(self, "_ids", list(ids))

    def run(self, command, timeout=60):
        from shared.ssh import Result

        if "boot_id" in command:
            ids = self._ids
            value = ids.pop(0) if len(ids) > 1 else ids[0]
            if value is None:
                return Result((), 255, "", "down")
            return Result((), 0, value + "\n", "")
        return Result((), 255, "", "")


def test_reboot_waits_for_new_boot_id():
    ssh = _FakeSSH(["old", None, "old", "new"])
    assert ssh.reboot(timeout=5, interval=0) == "new"


def test_reboot_times_out_when_boot_id_never_changes():
    ssh = _FakeSSH(["old"])
    with pytest.raises(TimeoutError):
        ssh.reboot(timeout=0.05, interval=0.01)
