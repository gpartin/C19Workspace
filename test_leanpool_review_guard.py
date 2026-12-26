import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from leanpool_review_guard import changed_existing, check


class ReviewGuardTest(unittest.TestCase):
    def setUp(self):
        git_config = patch.dict(os.environ, {"GIT_CONFIG_COUNT": "0"})
        git_config.start()
        self.addCleanup(git_config.stop)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.git("init", "-q")
        (self.root / "LeanPool").mkdir()
        self.file = self.root / "LeanPool" / "Proof.lean"
        self.file.write_text("theorem reviewed : True := trivial\n", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-qm", "accepted")
        self.base = self.git("rev-parse", "HEAD").strip()

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-C", str(self.root), "-c", "user.name=Test",
             "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false",
             *args], text=True
        )

    def test_new_work_does_not_require_review(self):
        (self.root / "LeanPool" / "New.lean").write_text("example : True := trivial\n")
        check(self.root, self.base, None)

    def test_rewrite_requires_exact_receipt_and_preserves_file(self):
        self.file.write_text("theorem reviewed : True := by trivial\n")
        _, changes = changed_existing(self.root, self.base)
        self.assertEqual(changes, {"LeanPool/Proof.lean": "M"})
        with self.assertRaisesRegex(ValueError, "Review existing"):
            check(self.root, self.base, None)
        receipt = self.root / "review.json"
        receipt.write_text(json.dumps({"base": self.base, "changes": {
            "LeanPool/Proof.lean": "Same statement; only the tactic proof was changed."
        }}))
        check(self.root, self.base, receipt)
        self.assertIn("by trivial", self.file.read_text())

    def test_delete_requires_review(self):
        self.file.unlink()
        with self.assertRaisesRegex(ValueError, "D LeanPool/Proof.lean"):
            check(self.root, self.base, None)


if __name__ == "__main__":
    unittest.main()
