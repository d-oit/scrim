#!/usr/bin/env bash
set -euo pipefail

root="${DO_HARNESS_ROOT:?DO_HARNESS_ROOT required}"
printf 'visible, hidden, JavaScript, eval, and session assertions\n' >"$root/smoke.txt"
printf 'logo edit needs no smoke fixture\n' >"$root/negative.txt"
