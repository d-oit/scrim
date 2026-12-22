#!/bin/sh
# Release publication gate: verifies the downloaded archive checksums,
# re-resolves the release tag against the origin remote, and only then
# hands off to the publisher. Fails on missing, moved, or unresolved tags,
# for both lightweight and annotated tags (peeled with ^{commit}).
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

# Verify the downloaded archive against SHA256SUMS from inside the asset
# directory, matching how users verify after downloading into one directory.
(
  cd "$dist_dir"
  sha256sum --check SHA256SUMS
)

# Re-resolve the tag from the origin remote immediately before publication.
# If the tag moved or was deleted after the build jobs resolved it, the
# published source would differ from the tested archive, so fail instead.
if ! git fetch --force origin "refs/tags/${tag}:refs/tags/${tag}" 2>/dev/null; then
  echo "FAIL: tag '${tag}' is missing from the origin remote" >&2
  exit 1
fi
peeled_sha="$(git rev-parse "refs/tags/${tag}^{commit}")"
if [ -z "$peeled_sha" ]; then
  echo "FAIL: tag '${tag}' could not be peeled to a commit" >&2
  exit 1
fi
if [ "$peeled_sha" != "$expected_sha" ]; then
  echo "FAIL: tag '${tag}' points to ${peeled_sha}, expected ${expected_sha}" >&2
  exit 1
fi

# Residual race: the tag can still move between this check and the release
# creation. A GitHub tag protection rule for v* (Settings > Tags) restricting
# pushes to maintainers closes that window; nothing in-repo can close it.
exec gh release create "$tag" "$dist_dir"/* --generate-notes --verify-tag
