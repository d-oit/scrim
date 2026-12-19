#!/usr/bin/env bash
set -euo pipefail

root="${DO_HARNESS_ROOT:?DO_HARNESS_ROOT required}"
printf 'permissions, least privilege, immutable payload, clean checkout, and tag checks\n' >"$root/workflow.txt"
printf 'Rust source needs no workflow fixture\n' >"$root/negative.txt"
