#!/usr/bin/env bash
set -euo pipefail

root="${DO_HARNESS_ROOT:?DO_HARNESS_ROOT required}"
printf 'v8Version and nix build validation\n' >"$root/nix.txt"
printf 'README badge needs no Nix package fixture\n' >"$root/negative.txt"
