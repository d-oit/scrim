#!/usr/bin/env bash
set -euo pipefail

root="${DO_HARNESS_ROOT:?DO_HARNESS_ROOT required}"
python3 -m py_compile "$root/.agents/skills/skill-eval/scripts/eval_skills.py"
test -f "$root/.agents/skills/skill-eval/SKILL.md"
printf 'PASS skill-eval: structure and evaluator compiled\n' >"$root/evaluator.txt"
printf 'prose request needs no skill eval\n' >"$root/negative.txt"
printf 'prose request needs no skill eval\n' >"$root/negative.txt"
