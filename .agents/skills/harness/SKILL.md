---
name: harness
description: >
  Scrim feedforward and feedback workflow. Use for repository setup, coding
  tasks, sensor failures, release work, or completion verification.
license: MIT
---

# Harness

Agent output is trustworthy only when a deterministic sensor verifies it.

## Before work

Fetch the remote and compare it with local `HEAD`:

```sh
.agents/skills/harness/scripts/latest-main.sh --read-only
```

If it reports a dirty or diverged checkout, stop and preserve existing work.

## Sensor loop

1. Inspect the affected files.
2. Make a scoped change.
3. Run the smallest relevant sensor:
   - Rust format: `cargo fmt --manifest-path scrim/Cargo.toml -- --check`
   - Rust tests: `cargo test --locked --manifest-path scrim/Cargo.toml`
   - macOS release build: `cargo build --release --manifest-path scrim/Cargo.toml`
   - Nix build: `nix build -L --no-update-lock-file .#scrim`
   - Workflow syntax: `actionlint` and `yamllint -c .yamllint.yml .github/workflows`
4. Read the full failure, fix the root cause, and rerun the same sensor.
5. Re-run after unrelated changes only when the affected surface could change.

## Completion

Do not report success unless every required sensor has exited zero.
An empty test suite or a workflow that ran no relevant step is not evidence.
Address every pre-existing issue, failure, warning, skip, stale evidence, and
security finding before completion. Do not classify a finding as unrelated;
fix the root cause or report the exact unresolved blocker and sensor output.
Report the commands, outcomes, and remaining limitations.

## Skill evaluation

For reusable workflow changes, add `evals/evals.json` and
`evals/walkthrough.sh`, then run:

```sh
python3 .agents/skills/skill-eval/scripts/eval_skills.py --skill <name>
```
