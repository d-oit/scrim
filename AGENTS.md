# AGENTS.md - Scrim Coding Workflow

## Operating rules

- Start every new work request from a clean, current view of `origin/main`.
- Never reset, rebase, stash, or discard an existing branch without explicit approval.
- For ongoing PR work, keep the existing branch and update its base with a merge or rebase only when appropriate.
- Use scoped changes and the smallest applicable checks.
- Never claim success from an unrun or vacuous check. An exit code and actual test output are required.
- Keep build state out of the worktree, update the Cargo lockfile, and leave unrelated files untouched.
- Address every pre-existing issue, failing sensor, warning, skipped check, stale evidence, and security finding before declaring work complete.
- Do not dismiss a problem as unrelated or outside scope; investigate and resolve the root cause or record a concrete blocking constraint with the exact command and exit code.

## Workflow

1. **Freshness**
   - Run `git fetch origin main`.
   - On a clean `main`, fast-forward with `git merge --ff-only origin/main`.
   - Otherwise, report the local and advertised SHA and continue read-only; do not reset diverged or dirty state.
   - The bootstrap script at `.agents/skills/harness/scripts/latest-main.sh --read-only` is available when no harness CLI is installed.

2. **Inspect**
   - Read the relevant Rust, workflow, and documentation files before editing.
   - Use `.agents/skills/harness` to map the task to a sensor.
   - Load only the additional skill whose frontmatter matches the task.

3. **Change**
   - Make the smallest complete implementation.
   - Preserve existing Rust, shell, YAML, and Nix conventions.
   - Add a focused regression test for a behavioral bug.
   - Conventional commits are required: `feat:`, `fix:`, `perf:`, `refactor:`, `docs:`, `test:`, `chore:`, `build:`, `ci:`, and `BREAKING CHANGE:` or `!`.

4. **Verify**
   - Format Rust: `cargo fmt --manifest-path scrim/Cargo.toml -- --check`
   - Build and test: `cargo test --locked --manifest-path scrim/Cargo.toml`
   - Platform smoke: use the existing Nix workflow commands (`nix.yml`) when available.
   - Workflow changes: run `actionlint` and `yamllint` when installed.
   - Confirm `git status --short` and report exactly what ran.

## Release policy

- `.github/workflows/auto-release.yml` derives semver from conventional commits since the latest `v*` tag.
- A breaking commit increments major, `feat` increments minor, and `fix` or `perf` increments patch.
- A release proposal opens only after the main-branch gate is green and at least three release-worthy commits exist, unless a maintainer forces it.
- Release bumps update `scrim/Cargo.toml` and `scrim/Cargo.lock`, but do not push directly to `main`. Release notes are auto-generated on the GitHub Release (`--generate-notes` in `scripts/publish_release.sh`).
- `.github/workflows/release.yml` builds from an exact commit, requires a clean tree and matching manifest/tag versions, creates immutable release assets, and publishes after preflight.
- Never repair a red `main` failure by pushing a guessed fix directly; propose it in a PR.

## Skills

- `.agents/skills/harness/SKILL.md`: freshness, change, feedback, and completion protocol.
- `.agents/skills/release/SKILL.md`: semver derivation and release operations.
- `.agents/skills/skill-creator/SKILL.md`: scaffold and maintain repository skills.
- `.agents/skills/skill-eval/SKILL.md`: hermetically evaluate repository skills.
- `.agents/skills/rust-browser-engine/SKILL.md`: DOM/CSS, JavaScript engines, sessions, network, and rendering.
- `.agents/skills/scrim-smoke-test/SKILL.md`: local-page browser and Linux smoke checks.
- `.agents/skills/nix-package/SKILL.md`: flake evaluation and Nix package maintenance.
- `.agents/skills/github-actions-workflow/SKILL.md`: build, release, permissions, and workflow security.
- `.agents/skills/cargo-dependency-update/SKILL.md`: Cargo manifest, lockfile, and native dependency updates.
