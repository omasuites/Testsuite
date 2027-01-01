"""Turn an OCI image into a bootable disk.

The install runs from inside the image under podman, as bootc expects:
`bootc install to-disk --composefs-backend`. Argument builders are pure so the
exact invocation is unit tested; executing them needs root + podman + loop devices.

UNVERIFIED against a real image: no bootable omasuites digest exists yet, so the
exact bootc flags here are the documented ones and must be confirmed by the spike.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def keygen_argv(key: Path) -> list[str]:
    return ["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "testsuite", "-f", str(key)]


def pull_argv(image: str) -> list[str]:
    return ["podman", "pull", image]


def install_argv(image: str, build_dir: Path) -> list[str]:
    """podman run ... bootc install to-disk --composefs-backend --via-loopback."""
    return [
        "podman", "run", "--rm", "--privileged", "--pid=host",
        "--security-opt", "label=type:unconfined_t",
        "-v", "/dev:/dev",
        "-v", "/var/lib/containers:/var/lib/containers",
        "-v", f"{build_dir}:/work",
        image,
        "bootc", "install", "to-disk",
        "--composefs-backend",
        "--via-loopback",
        "--generic-image",
        "--filesystem", "ext4",
        "--root-ssh-authorized-keys", "/work/id_ed25519.pub",
        "/work/disk.img",
    ]  # fmt: skip


def provision(image: str, build_dir: Path, disk_size: str = "20G") -> Path:
    build_dir.mkdir(parents=True, exist_ok=True)
    key = build_dir / "id_ed25519"
    if not key.exists():
        subprocess.run(keygen_argv(key), check=True)
    subprocess.run(pull_argv(image), check=True)
    disk = build_dir / "disk.img"
    # --via-loopback needs an existing sparse file of the target size.
    subprocess.run(["truncate", "-s", disk_size, str(disk)], check=True)
    subprocess.run(install_argv(image, build_dir.resolve()), check=True)
    return disk


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: python -m shared.provision <image> [build-dir]", file=sys.stderr)
        return 2
    build_dir = Path(argv[2]) if len(argv) > 2 else Path("build")
    provision(argv[1], build_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
