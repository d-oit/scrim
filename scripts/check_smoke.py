#!/usr/bin/env python3
import subprocess
import sys


def run(argv):
    subprocess.run(argv, check=True)


def main():
    run(
        [
            "cargo",
            "build",
            "--release",
            "--locked",
            "--manifest-path",
            "scrim/Cargo.toml",
        ]
    )
    run(["python3", "nix/smoke.py", "scrim/target/release/scrim"])


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        raise SystemExit(exc.returncode)
