#!/usr/bin/env python3
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).with_name("publish_release.sh")


def run(cmd, cwd, env=None, check=True):
    return subprocess.run(
        cmd,
        cwd=cwd,
        env=env,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=check,
    )


class Repo:
    """A commit source repo plus a bare remote, like origin on a runner."""

    def __init__(self, root):
        self.root = root
        self.remote = root / "origin.git"
        self.work = root / "work"
        self.remote.mkdir()
        run(["git", "init", "--bare", "--initial-branch=main", str(self.remote)], root)
        run(["git", "clone", str(self.remote), str(self.work)], root)
        run(["git", "config", "user.email", "test@example.com"], self.work)
        run(["git", "config", "user.name", "test"], self.work)
        self.counter = 0

    def commit(self, name):
        self.counter += 1
        name = f"{name}-{self.counter}"
        (self.work / name).write_text(name)
        run(["git", "add", name], self.work)
        run(["git", "commit", "-m", f"add {name}"], self.work)
        run(["git", "push", "origin", "main"], self.work)
        return run(["git", "rev-parse", "HEAD"], self.work).stdout.strip()

    def tag(self, name, sha, annotated=False):
        if annotated:
            run(["git", "tag", "-a", name, "-m", name, sha], self.work)
        else:
            run(["git", "tag", name, sha], self.work)
        run(["git", "push", "origin", f"refs/tags/{name}"], self.work)

    def move_tag(self, name, sha):
        run(["git", "tag", "-f", name, sha], self.work)
        run(["git", "push", "--force", "origin", f"refs/tags/{name}"], self.work)

    def delete_tag(self, name):
        run(["git", "tag", "-d", name], self.work, check=False)
        run(["git", "push", "origin", "--delete", f"refs/tags/{name}"], self.work)


def make_dist(root, corrupt=False, extra_asset=False):
    dist = root / "dist"
    if dist.exists():
        shutil.rmtree(dist)
    dist.mkdir()
    archive = "scrim-0.1.1-macos-arm64.tar.gz"
    (dist / archive).write_bytes(b"scrim payload\n")
    sums = run(["shasum", "-a", "256", archive], dist).stdout
    (dist / "SHA256SUMS").write_text(sums)
    if corrupt:
        (dist / archive).write_bytes(b"tampered payload\n")
    if extra_asset:
        (dist / "unexpected.txt").write_text("not covered by the manifest\n")
    return dist


class PublishReleaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)
        self.repo = Repo(self.root)
        self.downloads = self.root / "downloads"
        self.downloads.mkdir()
        self.gh_log = self.root / "gh.log"
        self.bin = self.root / "bin"
        self.bin.mkdir()
        stub = self.bin / "gh"
        stub.write_text(
            "#!/bin/sh\n"
            f'printf "%s\\n" "$@" >> "{self.gh_log}"\n'
            "exit 0\n"
        )
        stub.chmod(0o755)
        self.env = {**os.environ, "PATH": f"{self.bin}:{os.environ['PATH']}"}

    def publish(self, dist):
        return run(
            ["bash", str(SCRIPT), "v0.1.1", self.sha, str(dist)],
            self.repo.work,
            env=self.env,
            check=False,
        )

    def assert_published(self):
        self.assertTrue(self.gh_log.exists(), "the stub publisher should have been invoked")

    def assert_not_published(self, proc):
        self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertFalse(self.gh_log.exists(), "publication must not have run")

    def test_lightweight_tag_unchanged_publishes(self):
        self.sha = self.repo.commit("a")
        self.repo.tag("v0.1.1", self.sha)
        proc = self.publish(make_dist(self.root))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assert_published()
        log = self.gh_log.read_text().split()
        self.assertIn("release", log)
        self.assertIn("create", log)
        self.assertIn("--verify-tag", log)

    def test_annotated_tag_unchanged_publishes(self):
        self.sha = self.repo.commit("a")
        self.repo.tag("v0.1.1", self.sha, annotated=True)
        proc = self.publish(make_dist(self.root))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assert_published()

    def test_moved_tag_prevents_publication(self):
        self.sha = self.repo.commit("a")
        for annotated in (False, True):
            with self.subTest(annotated=annotated):
                if self.gh_log.exists():
                    self.gh_log.unlink()
                self.repo.tag("v0.1.1", self.sha, annotated=annotated)
                other = self.repo.commit("b")
                self.repo.move_tag("v0.1.1", other)
                proc = self.publish(make_dist(self.root))
                self.assert_not_published(proc)
                self.assertIn("expected", proc.stderr)
                self.repo.delete_tag("v0.1.1")

    def test_deleted_tag_prevents_publication(self):
        self.sha = self.repo.commit("a")
        self.repo.tag("v0.1.1", self.sha)
        self.repo.delete_tag("v0.1.1")
        proc = self.publish(make_dist(self.root))
        self.assert_not_published(proc)
        self.assertIn("missing", proc.stderr)

    def test_checksums_verify_in_empty_download_directory(self):
        self.sha = self.repo.commit("a")
        self.repo.tag("v0.1.1", self.sha)
        dist = make_dist(self.root)
        for path in dist.iterdir():
            shutil.copy2(path, self.downloads / path.name)
        proc = run(
            ["bash", str(SCRIPT), "v0.1.1", self.sha, str(self.downloads)],
            self.repo.work,
            env=self.env,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assert_published()

    def test_modified_archive_fails_checksum(self):
        self.sha = self.repo.commit("a")
        self.repo.tag("v0.1.1", self.sha)
        proc = self.publish(make_dist(self.root, corrupt=True))
        self.assert_not_published(proc)
        self.assertIn("FAILED", proc.stdout + proc.stderr)

    def test_unlisted_asset_prevents_publication(self):
        self.sha = self.repo.commit("a")
        self.repo.tag("v0.1.1", self.sha)
        proc = self.publish(make_dist(self.root, extra_asset=True))
        self.assert_not_published(proc)
        self.assertIn("does not cover exactly", proc.stderr)

    def test_non_release_tag_name_rejected(self):
        self.sha = self.repo.commit("a")
        self.repo.tag("v0.1.1", self.sha)
        proc = run(
            ["bash", str(SCRIPT), "0.1.1", self.sha, str(make_dist(self.root))],
            self.repo.work,
            env=self.env,
            check=False,
        )
        self.assert_not_published(proc)
        self.assertIn("v*", proc.stderr)


if __name__ == "__main__":
    unittest.main()
