"""Keep the shared submission gate aligned with LeanPool's CI checks."""

from contextlib import nullcontext
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import leanpool_precheck


class PrecheckTests(unittest.TestCase):
    def setUp(self):
        for name, replacement in (("configured_pool", lambda root: root),
                                  ("lease", lambda *_: nullcontext()),
                                  ("verify_cache", lambda _: None),
                                  ("check_reviewed_base", lambda *_: None)):
            mock = patch.object(leanpool_precheck, name, side_effect=replacement)
            mock.start()
            self.addCleanup(mock.stop)

    def test_shared_projects_require_combined_imports(self) -> None:
        root = Path("LeanPool")
        for project in ("C19Core", "LatticeDiracDerivation"):
            with self.subTest(project=project), patch.object(leanpool_precheck, "run") as run:
                run.side_effect = (None, subprocess.CalledProcessError(1, "lean"))
                with self.assertRaises(subprocess.CalledProcessError):
                    leanpool_precheck.check_public_imports(root, project)
                self.assertEqual(run.call_args_list[0].args, (
                    root, "lake", "build", "LeanPool.C19Core.Imports",
                    "LeanPool.LatticeDiracDerivation.Imports", "LeanPool.C19Maxwell.Carrier",
                ))
                run.assert_called_with(root, "lake", "env", "lean",
                                       str(leanpool_precheck.COMBINED_IMPORT_TEST))

    def test_checks_challenge_pair_and_full_quality(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            (root / "lakefile.toml").write_text("")
            (root / ".git").mkdir()
            project = root / "LeanPool" / "Example"
            project.mkdir(parents=True)
            (project / "Proof.lean").write_text("")
            pairs = [project / name for name in ("Challenge.lean", "Submission.lean")]
            for path in pairs:
                path.write_bytes(b"module\r\n")
            commands: list[tuple[str, ...]] = []

            def record(_root: Path, *args: str) -> None:
                if "lean_pool.challenges" in args:
                    self.assertTrue(all(path.read_bytes() == b"module\n" for path in pairs))
                commands.append(args)

            with patch.object(leanpool_precheck, "run", side_effect=record), patch.object(
                sys, "argv", ["leanpool_precheck.py", "--pool", str(root), "--project", "Example"]
            ):
                self.assertEqual(leanpool_precheck.main(), 0)

            self.assertIn(
                (sys.executable, "-m", "lean_pool.challenges", "--repo", str(root),
                 "--project", "Example"), commands
            )
            self.assertIn(
                (sys.executable, "-m", "lean_pool.quality", "--repo", str(root),
                 "--static-only"),
                commands,
            )
            self.assertTrue(all(path.read_bytes() == b"module\r\n" for path in pairs))

    def test_full_pool_builds_before_full_quality(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            (root / "lakefile.toml").write_text("")
            (root / ".git").mkdir()
            project = root / "LeanPool" / "Example"
            project.mkdir(parents=True)
            (project / "Proof.lean").write_text("")
            for name in ("Challenge.lean", "Submission.lean"):
                (project / name).write_text("")
            commands: list[tuple[str, ...]] = []
            with patch.object(leanpool_precheck, "run", side_effect=lambda _, *args: commands.append(args)), \
                 patch.object(sys, "argv", ["leanpool_precheck.py", "--pool", str(root),
                                           "--project", "Example", "--full-pool"]):
                self.assertEqual(leanpool_precheck.main(), 0)
            self.assertLess(commands.index(("lake", "build", "LeanPool")), commands.index(
                (sys.executable, "-m", "lean_pool.validation_cache", "quality", "--repo", str(root))
            ))


if __name__ == "__main__":
    unittest.main()
