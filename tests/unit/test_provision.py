from pathlib import Path

from shared import provision


def test_install_uses_composefs_backend_from_inside_image():
    argv = provision.install_argv("ghcr.io/x/y:1", Path("/b"))
    assert argv[:2] == ["podman", "run"]
    assert "--composefs-backend" in argv
    assert argv.index("ghcr.io/x/y:1") < argv.index("bootc")
    assert "--root-ssh-authorized-keys" in argv


def test_keygen_has_no_passphrase():
    argv = provision.keygen_argv(Path("k"))
    assert argv[argv.index("-N") + 1] == ""


def test_usage_error():
    assert provision.main(["x"]) == 2
