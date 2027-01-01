from pathlib import Path

import pytest
from shared import qemu


def _cfg(**kw):
    base = dict(
        disk=Path("d.img"), ovmf_code=Path("code.fd"), ovmf_vars=Path("vars.fd"),
        serial_log=Path("serial.log"),
    )  # fmt: skip
    return qemu.VMConfig(**{**base, **kw})


def test_boots_via_ovmf_not_direct_kernel():
    argv = qemu.build_argv(_cfg())
    assert "-kernel" not in argv
    assert "if=pflash,format=raw,readonly=on,file=code.fd" in argv
    assert "if=pflash,format=raw,file=vars.fd" in argv


def test_has_gpu_for_hyprland():
    assert "virtio-vga" in qemu.build_argv(_cfg())


def test_forwards_ssh_port():
    argv = qemu.build_argv(_cfg(ssh_port=2299))
    assert any("hostfwd=tcp:127.0.0.1:2299-:22" in a for a in argv)


def test_serial_goes_to_file():
    assert "file:serial.log" in qemu.build_argv(_cfg())


def test_kvm_toggle():
    assert "-enable-kvm" in qemu.build_argv(_cfg(kvm=True))
    assert "-enable-kvm" not in qemu.build_argv(_cfg(kvm=False))


def test_find_firmware_override(tmp_path):
    f = tmp_path / "x.fd"
    f.write_text("")
    assert qemu.find_firmware(override=str(f)) == f


def test_find_firmware_missing_override(tmp_path):
    with pytest.raises(FileNotFoundError):
        qemu.find_firmware(override=str(tmp_path / "nope"))


def test_find_firmware_none_found():
    with pytest.raises(FileNotFoundError):
        qemu.find_firmware(("/nonexistent/a", "/nonexistent/b"))
