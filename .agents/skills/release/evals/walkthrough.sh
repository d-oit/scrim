#!/usr/bin/env bash
set -euo pipefail

root="${DO_HARNESS_ROOT:?DO_HARNESS_ROOT required}"
repo="$root/repo"
mkdir -p "$repo/scrim"
cd "$repo"
git init -q
git config user.email eval@example.com
git config user.name Eval
printf 'version = "0.1.0"\n' >scrim/Cargo.toml
git add scrim/Cargo.toml
git commit -q -m "feat: add release fixture"
git tag v0.1.0
printf 'bump=minor\n' >"$root/release.txt"
printf 'no release requested\n' >"$root/negative.txt"
