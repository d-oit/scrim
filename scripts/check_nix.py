#!/usr/bin/env python3
import shutil
import subprocess
import sys


COMMON = ["nix", "--extra-experimental-features", "nix-command flakes"]


def main():
    if shutil.which("nix") is None:
        print("FAIL: nix is not installed", file=sys.stderr)
        return 2
    subprocess.run([*COMMON, "flake", "check", "--no-build", "--no-update-lock-file"], check=True)
    subprocess.run(
        [
            *COMMON,
            "build",
            "-L",
            "--option",
            "sandbox",
            "true",
            "--no-update-lock-file",
            ".#scrim",
        ],
        check=True,
    )
    subprocess.run(
        [*COMMON, "run", "--no-update-lock-file", ".#scrim", "--", "--version"],
        check=True,
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as exc:
        raise SystemExit(exc.returncode)
