---
name: github-actions-workflow
description: >
  Add or maintain Scrim GitHub Actions for builds, smoke tests, Nix,
  releases, permissions, action pins, script injection, or artifact publishing.
license: MIT
compatibility: Requires GitHub Actions knowledge and actionlint where available.
---

# GitHub Actions Workflow

## Invariants

- Default workflow permissions should be read-only.
- Elevate permissions only on the exact publish job.
- Pin external actions to immutable full commit SHAs when repository policy requires
  reproducibility.
- Pass untrusted event data through environment variables, not shell interpolation.
- Use `pull_request` for untrusted source and never run privileged checkout flows
  against untrusted forks.
- Use exact commit SHAs as payload checkouts for releases.
- A release tag must match the Cargo manifest version.
- Release artifacts must be built from a clean worktree.

## Workflow types

- `build.yml`: macOS arm64 build, smoke test, package checksum, and artifacts.
- `nix.yml`: Linux flake evaluation and packaged CLI install check.
- `auto-release.yml`: derive and propose releases from green main.
- `release.yml`: preflight, build, tag, and publish immutable assets.

## Validation

```sh
python3 - <<'PY'
import pathlib
import yaml
for path in pathlib.Path(".github").glob("**/*.yml"):
    yaml.safe_load(path.read_text())
PY
```

Run `actionlint` and `yamllint` when installed. On workflow edits, verify
least privilege, exact payload commits, clean checkout assertions, tag/version
matching, artifact names, and the publish trigger.
