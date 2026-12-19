#!/usr/bin/env bash
set -euo pipefail

root="${DO_HARNESS_ROOT:?DO_HARNESS_ROOT required}"
printf 'QuickJS and V8 engine fixtures\n' >"$root/engine.txt"
printf 'general rename needs no engine fixture\n' >"$root/negative.txt"
