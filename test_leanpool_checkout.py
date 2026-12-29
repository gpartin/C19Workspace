import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import leanpool_checkout as guard


class SharedCheckoutTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.state = self.base / "state"
        patcher = patch.object(guard, "state_dir", return_value=self.state)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.pool = self.make_pool("pool")
        self.other = self.make_pool("other")

    def make_pool(self, name):
        root = self.base / name
        root.mkdir()
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        subprocess.run(["git", "-C", str(root), "remote", "add", "origin",
                        "https://github.com/LeanPool/lean-pool.git"], check=True)
        (root / "lakefile.toml").write_text("")
        (root / "LeanPool").mkdir()
        return root.resolve()

    def test_unconfigured_and_wrong_checkout_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "No shared"):
            guard.configured_pool(self.pool)
        guard.configure(self.pool)
        self.assertEqual(guard.configured_pool(), self.pool)
        self.assertEqual(guard.configure(self.pool), self.pool)
        with self.assertRaisesRegex(ValueError, "Alternate"):
            guard.configured_pool(self.other)
        with self.assertRaisesRegex(ValueError, "already configured"):
            guard.configure(self.other)

    def test_cross_process_exclusive_and_release(self):
        guard.configure(self.pool)
        # Real independent process on both Windows and Linux.
        code = ("import pathlib, sys; import leanpool_checkout as g; "
                "g.state_dir=lambda:pathlib.Path(sys.argv[1]); "
                "root=g.configured_pool(); "
                "lease=g.lease(root); lease.__enter__(); lease.__exit__(None,None,None)")
        argv = [sys.executable, "-c", code, str(self.state)]
        env = dict(os.environ)
        env.pop(guard.LEASE_ENV, None)
        with guard.lease(self.pool):
            blocked = subprocess.run(argv, env=env, capture_output=True, text=True)
            self.assertNotEqual(blocked.returncode, 0)
            self.assertIn("checkout is busy", blocked.stderr)
        succeeded = subprocess.run(argv, env=env, capture_output=True, text=True)
        self.assertEqual(succeeded.returncode, 0, succeeded.stderr)

    def test_nested_lease_only_while_owner_is_alive(self):
        guard.configure(self.pool)
        with guard.lease(self.pool) as token:
            with patch.dict(os.environ, {guard.LEASE_ENV: token}):
                with guard.lease(self.pool) as nested:
                    self.assertEqual(nested, token)
        with patch.dict(os.environ, {guard.LEASE_ENV: token}):
            with self.assertRaisesRegex(ValueError, "Stale or invalid"):
                with guard.lease(self.pool):
                    pass

    def test_exception_releases_lock(self):
        guard.configure(self.pool)
        with self.assertRaisesRegex(RuntimeError, "test"):
            with guard.lease(self.pool):
                raise RuntimeError("test")
        with guard.lease(self.pool):
            pass

    def test_missing_cache_rejects_before_lake(self):
        (self.pool / "lake-manifest.json").write_text(json.dumps(
            {"packages": [{"type": "git", "name": "mathlib", "rev": "123"}]}))
        with self.assertRaisesRegex(ValueError, "Shared dependency mathlib missing"):
            guard.verify_cache(self.pool)


if __name__ == "__main__":
    unittest.main()
