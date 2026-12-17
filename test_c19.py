import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import c19


class Registry(unittest.TestCase):
    def test_registry(self):
        c19.validate()
        self.assertEqual(len(c19.PROJECTS), len({c19.source(n) for n in c19.PROJECTS}))

    def test_reject_unsafe_project_names(self):
        for n in ("../bad", "Lean/Bad", "LeanMetricDerivation", "C19Core", ""):
            with self.assertRaises(ValueError):
                c19.scaffold(n, True)

    def test_bad_dependency_cannot_be_linked(self):
        with TemporaryDirectory() as tmp, patch.object(c19, "ROOT", Path(tmp)), \
                patch.object(c19, "check_pin"):
            p = c19.source("C19Core")
            p.mkdir(parents=True)
            (p / "lean-toolchain").write_text(c19.LOCK["lean"])
            for dep in ("mathlib", "LeanGaugeDerivation", "../bad"):
                data = {"packages": [{"name": dep, "rev": "0"*40, "type": "git"}]}
                (p / "lake-manifest.json").write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    c19.link("C19Core")
                self.assertFalse((p / ".lake").exists())

    def test_existing_override_untouched(self):
        with TemporaryDirectory() as tmp, patch.object(c19, "ROOT", Path(tmp)), \
                patch.object(c19, "overrides", return_value={"packages": []}):
            f = c19.source("C19Core") / ".lake/package-overrides.json"
            f.parent.mkdir(parents=True)
            f.write_text("{}")
            with self.assertRaises(ValueError):
                c19.link("C19Core")
            self.assertEqual(f.read_text(), "{}")


if __name__ == "__main__":
    unittest.main()
