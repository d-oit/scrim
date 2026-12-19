---
name: release
description: >
  Prepare and publish Scrim releases. Use for semver, tags, release pull
  requests, release artifacts, or GitHub Releases.
license: MIT
---

# Release

Scrim releases are Cargo manifest releases with macOS Apple Silicon and x86_64
Linux/Nix artifacts.

## Derive

Use the repository script:

```sh
python3 scripts/release_version.py next
python3 scripts/release_version.py bump
python3 scripts/release_version.py set 0.2.0
```

The script reads the latest `v<major>.<minor>.<patch>` tag and conventional commit
subjects since that tag.

## Prepare

- Use `feat:` for minor and `fix:` or `perf:` for patch.
- Use `!` or `BREAKING CHANGE:` for major.
- Open a `release/vX.Y.Z` branch and PR instead of pushing a bump to `main`.
- Update Cargo manifest and lockfile, then verify the exact tag matches both.

## Publish

Release jobs must prove:

1. The payload commit matches the resolved SHA.
2. `git status --porcelain` is empty.
3. `v<manifest version>` equals the tag.
4. The macOS binary is arm64 and passes the smoke test.
5. The Nix package builds and reports `--version`.

The GitHub Release is created only after those artifacts pass.
