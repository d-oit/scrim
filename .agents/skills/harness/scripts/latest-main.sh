#!/usr/bin/env sh
set -eu

read_only=false
root=

for arg in "$@"; do
  case "$arg" in
    --read-only) read_only=true ;;
    --root) shift; root=${1:-} ;;
    --root=*) root=${arg#*=} ;;
    *) echo "usage: latest-main.sh [--read-only] [--root DIR]" >&2; exit 2 ;;
  esac
done

if [ -n "$root" ]; then
  cd "$root"
fi

if [ ! -d .git ]; then
  echo "not a git checkout" >&2
  exit 2
fi

git rev-parse --verify HEAD >/dev/null 2>&1 || exit 2
local_head=$(git rev-parse HEAD)
if [ "$read_only" = true ]; then
  advertised=$(git ls-remote origin refs/heads/main | awk 'NF { print $1 }')
else
  git fetch origin main
  advertised=$(git rev-parse refs/remotes/origin/main)
fi

test -n "$advertised" || { echo "could not resolve origin/main" >&2; exit 2; }
printf 'local=%s\norigin/main=%s\n' "$local_head" "$advertised"

if [ "$read_only" = false ] && [ "$local_head" = "$advertised" ]; then
  exit 0
fi
if [ "$read_only" = false ] && [ "$(git branch --show-current)" = main ]; then
  test -z "$(git status --porcelain)" || {
    echo "main is dirty; refusing to fast-forward" >&2
    exit 1
  }
  git merge --ff-only origin/main
fi
