from pathlib import Path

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
