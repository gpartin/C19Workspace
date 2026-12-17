"""Negative controls for the migration checker and the pinned inventory."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import compare


class ComparisonTests(unittest.TestCase):
    def test_coverage(self):
        old = set(compare.modules("old33") + compare.modules("old35"))
        current = set(compare.modules("current"))
        self.assertEqual((len(old), len(current)), (239, 281))
        with (compare.HERE / "migration.csv").open(encoding="utf8") as f:
            items = list(csv.DictReader(f))
        self.assertEqual(len(items), 2978)
        self.assertEqual(sum(r["kind"] == "theorem" for r in items), 1784)
        for r in items:
            self.assertIn(r["before_module"], old)
            self.assertIn(r["after_module"], current)
        with (compare.HERE / "repeated.csv").open(encoding="utf8") as f:
            groups = list(csv.DictReader(f))
        self.assertEqual(len({r["normalized_fragment"] for r in groups}), 46)

    def test_reject_missing_module_and_bad_foundation(self):
        with TemporaryDirectory() as d, patch.object(compare, "modules", return_value=["M"]):
            p = Path(d) / "current.jsonl"
            p.write_text("")
            with self.assertRaises(ValueError):
                compare.read(p.parent, "current")
            for kind, axioms in (("theorem", ["sorryAx"]), ("definition", ["untrusted"]),
                                 ("axiom", [])):
                p.write_text('["M"]\n' + json.dumps(
                    ["M", "x", kind, [], "t", axioms, "false", "t"]))
                with self.assertRaises(ValueError):
                    compare.read(p.parent, "current")

    def test_different_premise_or_name(self):
        a = ["A.v", "theorem", [], "P", [], "false", "P"]
        for index, value in [(0, "B.v"), (1, "definition"), (3, "Q -> P"), (5, "true")]:
            b = a.copy()
            b[index] = value
            self.assertNotEqual(compare.fingerprint(a), compare.fingerprint(b))
        self.assertEqual(compare.normalize("_private.Old.Path.0.X.y"), "_private.X.y")
        self.assertNotEqual(compare.normalize("_private.Old.Path.0.X.y"),
                            compare.normalize("_private.New.Path.0.Z.y"))

    def test_public_names_are_exact(self):
        name = compare.EXPOSED[0]
        self.assertEqual(compare.published("_private.X.0." + name), name)
        self.assertEqual(compare.published('c"_private.X.0.' + name + '"['), 'c"' + name + '"[')
        for other in (name + "b", name + ".x", "Elsewhere.W"):
            self.assertNotEqual(compare.published("_private.X.0." + other), other)

    def test_ambiguous_short_name(self):
        with self.assertRaises(ValueError):
            compare.select({"M": [("A.f",), ("B.f",)]}, "M", "f")


if __name__ == "__main__":
    unittest.main()
