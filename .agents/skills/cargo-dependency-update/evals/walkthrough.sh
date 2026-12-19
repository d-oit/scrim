#!/usr/bin/env bash
set -euo pipefail

root="${DO_HARNESS_ROOT:?DO_HARNESS_ROOT required}"
printf 'v8 manifest, build dependency, lock, and nix archive synchronization\n' >"$root/dependency.txt"
printf 'snapshot PNG needs no Cargo dependency fixture\n' >"$root/negative.txt"
