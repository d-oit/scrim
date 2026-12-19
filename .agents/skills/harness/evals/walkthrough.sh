#!/usr/bin/env bash
set -euo pipefail

root="${DO_HARNESS_ROOT:?DO_HARNESS_ROOT required}"
repo="$root/repo"
mkdir -p "$repo"
cd "$repo"
git init -q -b main
git config user.email eval@example.com
git config user.name Eval
echo fixture >README.md
git add README.md
git commit -q -m "test: initial fixture"
git remote add origin .
git update-ref refs/remotes/origin/main HEAD
cd "$repo"
"$root/.agents/skills/harness/scripts/latest-main.sh" --read-only >"$root/freshness.txt"
test -z "$(git status --porcelain)" || exit 1
printf 'init_skill not invoked\n' >"$root/negative.txt"
