import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("release_version.py")
SPEC = importlib.util.spec_from_file_location("release_version", SCRIPT)
release_version = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(release_version)


class ReleaseVersionTests(unittest.TestCase):
    def test_breaking_commit_wins(self):
        bump, subjects = release_version.bump_for(
            ["feat: add browser", "fix!: remove old API"]
        )
        self.assertEqual(bump, "major")
        self.assertEqual(len(subjects), 2)

    def test_feature_is_minor(self):
        bump, _ = release_version.bump_for(["feat(browser): add forms"])
        self.assertEqual(bump, "minor")

    def test_fix_is_patch(self):
        bump, _ = release_version.bump_for(["fix: reject invalid proxies"])
        self.assertEqual(bump, "patch")

    def test_next_version(self):
        self.assertEqual(release_version.next_version((1, 2, 3), "major"), (2, 0, 0))
        self.assertEqual(release_version.next_version((1, 2, 3), "minor"), (1, 3, 0))
        self.assertEqual(release_version.next_version((1, 2, 3), "patch"), (1, 2, 4))


if __name__ == "__main__":
    unittest.main()
