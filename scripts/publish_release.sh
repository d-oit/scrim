#!/bin/sh
# Release publication gate: verifies the complete asset manifest,
# re-resolves the release tag against origin, and only then publishes.
#
# Usage: publish_release.sh TAG EXPECTED_SHA DIST_DIR
set -eu

tag="${1:?usage: publish_release.sh TAG EXPECTED_SHA DIST_DIR}"
expected_sha="${2:?usage: publish_release.sh TAG EXPECTED_SHA DIST_DIR}"
dist_dir="${3:?usage: publish_release.sh TAG EXPECTED_SHA DIST_DIR}"

case "$tag" in
  v*) ;;
  *) echo "FAIL: tag '$tag' does not match the release format v*" >&2; exit 1 ;;
esac

# Only regular files are accepted: gh release create uploads every dist entry.
if find "$dist_dir" -mindepth 1 -maxdepth 1 ! -type f -print -quit | grep -q .; then
  echo "FAIL: dist contains a non-file entry" >&2
  exit 1
fi

# Verify that the manifest lists exactly the files that will be published,
# excluding the manifest itself. sha256sum then verifies every listed file.
(
  cd "$dist_dir"
  test -s SHA256SUMS
  manifest_files="$(cut -c 67- SHA256SUMS | LC_ALL=C sort)"
  actual_files="$(find . -mindepth 1 -maxdepth 1 -type f ! -name SHA256SUMS -printf '%f\n' | LC_ALL=C sort)"
  test -n "$actual_files"
  if [ "$manifest_files" != "$actual_files" ]; then
    echo "FAIL: SHA256SUMS does not cover exactly the release assets" >&2
    exit 1
  fi
  sha256sum --check SHA256SUMS
)

# Re-resolve the tag from the origin remote immediately before publication.
if ! git fetch --force origin "refs/tags/${tag}:refs/tags/${tag}" 2>/dev/null; then
  echo "FAIL: tag '$tag' is missing from the origin remote" >&2
  exit 1
fi
peeled_sha="$(git rev-parse "refs/tags/${tag}^{commit}")"
if [ "$peeled_sha" != "$expected_sha" ]; then
  echo "FAIL: tag '$tag' points to $peeled_sha, expected $expected_sha" >&2
  exit 1
fi

# A repository ruleset targeting v* must restrict tag creation, updates and
# deletion to trusted maintainers to reduce the remaining publication race.
exec gh release create "$tag" "$dist_dir"/* --generate-notes --verify-tag
