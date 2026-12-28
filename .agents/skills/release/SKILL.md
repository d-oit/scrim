---
name: release
description: >
  Prepare and publish Scrim releases. Use for semver, tags, release pull
  requests, release artifacts, or GitHub Releases.
license: MIT
---

# Release

Scrim releases are Cargo manifest releases with x86_64 Linux/Nix artifacts.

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
- When `scrim/Cargo.lock` changes, update `cargoHash` in `nix/package.nix`; CI reports the
  new hash on a fixed-output mismatch.

## Publish

Release jobs must prove:

1. The payload commit matches the resolved SHA.
2. `git status --porcelain` is empty.
3. `v<manifest version>` equals the tag.
4. The Linux binary is x86-64 and passes the smoke test.
5. The Nix package builds and reports `--version`.
6. `SHA256SUMS` is generated inside the asset directory so entries are bare
   filenames, and every published asset is listed and verified before publication.
7. The remote tag is re-resolved immediately before publication
   (`scripts/publish_release.sh`), and its peeled commit still equals the
   resolved SHA; missing, moved, or unresolved tags abort the release.

The GitHub Release is created only after those checks pass. Release notes are
auto-generated on the GitHub Release via `--generate-notes` in
`scripts/publish_release.sh`; no curated notes file is maintained.

Residual race: a tag can still move between the re-resolution and release
creation. Configure a repository ruleset targeting `v*` (Settings > Rules >
Rulesets) that restricts tag creation, updates, and deletion to trusted
maintainers. Review any bypass actors carefully. The workflow gate cannot close
that race on its own.
