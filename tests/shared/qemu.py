"""QEMU/OVMF VM lifecycle. Always UEFI firmware boot, never direct-kernel."""

from __future__ import annotations

import os
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

OVMF_CODE_CANDIDATES = (
    "/usr/share/OVMF/OVMF_CODE_4M.fd",
    "/usr/share/OVMF/OVMF_CODE.fd",
    "/usr/share/edk2/ovmf/OVMF_CODE.fd",
    "/usr/share/edk2/x64/OVMF_CODE.4m.fd",
    "/usr/share/qemu/OVMF_CODE.fd",
)
OVMF_VARS_CANDIDATES = (
    "/usr/share/OVMF/OVMF_VARS_4M.fd",
    "/usr/share/OVMF/OVMF_VARS.fd",
    "/usr/share/edk2/ovmf/OVMF_VARS.fd",
    "/usr/share/edk2/x64/OVMF_VARS.4m.fd",
    "/usr/share/qemu/OVMF_VARS.fd",
)


def find_firmware(candidates=OVMF_CODE_CANDIDATES, override: str | None = None) -> Path:
    if override:
        path = Path(override)
        if not path.is_file():
            raise FileNotFoundError(f"firmware override not found: {path}")
        return path
    for candidate in candidates:
        if Path(candidate).is_file():
            return Path(candidate)
    raise FileNotFoundError(f"no OVMF firmware found; looked in {', '.join(candidates)}")


@dataclass
class VMConfig:
    disk: Path
    ovmf_code: Path
    ovmf_vars: Path
    serial_log: Path
    ssh_port: int = 2222
    memory_mb: int = 4096
    cpus: int = 2
    kvm: bool = True
    display: str = "none"


def build_argv(cfg: VMConfig) -> list[str]:
    """Build the qemu command line. Pure so it can be unit tested."""
    argv = ["qemu-system-x86_64", "-machine", "q35"]
    argv += ["-enable-kvm", "-cpu", "host"] if cfg.kvm else ["-cpu", "max"]
    argv += ["-smp", str(cfg.cpus), "-m", str(cfg.memory_mb)]
    argv += [
        "-drive", f"if=pflash,format=raw,readonly=on,file={cfg.ovmf_code}",
        "-drive", f"if=pflash,format=raw,file={cfg.ovmf_vars}",
        "-drive", f"file={cfg.disk},if=virtio,format=raw",
        "-netdev", f"user,id=net0,hostfwd=tcp:127.0.0.1:{cfg.ssh_port}-:22",
        "-device", "virtio-net-pci,netdev=net0",
        # virtio-gpu gives aquamarine/Hyprland a DRM device to start on.
        "-device", "virtio-vga",
        "-display", cfg.display,
        "-serial", f"file:{cfg.serial_log}",
        "-rtc", "base=utc",
    ]  # fmt: skip
    return argv


@dataclass
class VM:
    cfg: VMConfig
    proc: subprocess.Popen | None = field(default=None, init=False)

    def start(self) -> None:
        if not shutil.which("qemu-system-x86_64"):
            raise RuntimeError("qemu-system-x86_64 not installed")
        if not self.cfg.ovmf_vars.exists():
            vars_template = find_firmware(
                OVMF_VARS_CANDIDATES, os.environ.get("TESTSUITE_OVMF_VARS")
            )
            shutil.copyfile(vars_template, self.cfg.ovmf_vars)
        self.cfg.serial_log.parent.mkdir(parents=True, exist_ok=True)
        self.proc = subprocess.Popen(build_argv(self.cfg), stdout=subprocess.DEVNULL)

    def alive(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def stop(self) -> None:
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                self.proc.kill()
