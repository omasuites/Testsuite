"""SSH command execution against the test VM."""

from __future__ import annotations

import shlex
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

SSH_OPTIONS = (
    "-o", "StrictHostKeyChecking=no",
    "-o", "UserKnownHostsFile=/dev/null",
    "-o", "LogLevel=ERROR",
    "-o", "BatchMode=yes",
    "-o", "ConnectTimeout=5",
)  # fmt: skip


@dataclass(frozen=True)
class Result:
    argv: tuple[str, ...]
    returncode: int
    stdout: str
    stderr: str

    @property
    def ok(self) -> bool:
        return self.returncode == 0


@dataclass(frozen=True)
class SSHClient:
    host: str
    port: int
    key: Path
    user: str = "root"

    def argv(self, command: str) -> list[str]:
        return [
            "ssh", *SSH_OPTIONS,
            "-i", str(self.key),
            "-p", str(self.port),
            f"{self.user}@{self.host}",
            command,
        ]  # fmt: skip

    def run(self, command: str, timeout: float = 60) -> Result:
        argv = self.argv(command)
        try:
            proc = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            return Result(tuple(argv), 124, exc.stdout or "", f"timed out after {timeout}s")
        return Result(tuple(argv), proc.returncode, proc.stdout, proc.stderr)

    @staticmethod
    def as_user_command(user: str, command: str) -> str:
        """Shell snippet running `command` as `user` with their runtime dir set."""
        return (
            f"uid=$(id -u {shlex.quote(user)}) && "
            f"sig=$(ls -t /run/user/$uid/hypr 2>/dev/null | head -1) && "
            f"runuser -u {shlex.quote(user)} -- env XDG_RUNTIME_DIR=/run/user/$uid "
            f"WAYLAND_DISPLAY=wayland-1 HYPRLAND_INSTANCE_SIGNATURE=$sig "
            f"sh -c {shlex.quote(command)}"
        )

    def run_as(self, user: str, command: str, timeout: float = 60) -> Result:
        return self.run(self.as_user_command(user, command), timeout)

    def copy_from(self, remote: str, local: Path) -> bool:
        argv = [
            "scp", *SSH_OPTIONS, "-i", str(self.key), "-P", str(self.port),
            f"{self.user}@{self.host}:{remote}", str(local),
        ]  # fmt: skip
        return subprocess.run(argv, capture_output=True).returncode == 0

    def boot_id(self) -> str | None:
        r = self.run("cat /proc/sys/kernel/random/boot_id", timeout=15)
        return r.stdout.strip() if r.ok and r.stdout.strip() else None

    def reboot(self, timeout: float = 600, interval: float = 5) -> str:
        """Reboot the guest and return the new boot id once SSH answers from a new boot."""
        before = self.boot_id()
        if before is None:
            raise RuntimeError("cannot read boot id before reboot")
        self.run("systemctl reboot", timeout=15)  # the connection usually drops
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            time.sleep(interval)
            after = self.boot_id()
            if after and after != before:
                return after
        raise TimeoutError(f"guest did not come back from a new boot within {timeout}s")

    def wait_until_reachable(self, timeout: float = 300, interval: float = 5) -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.run("true", timeout=interval + 5).ok:
                return
            time.sleep(interval)
        raise TimeoutError(f"SSH on {self.host}:{self.port} not reachable after {timeout}s")
