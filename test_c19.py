import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import c19


class Registry(unittest.TestCase):
    def test_dark_energy_uses_shared_lock_and_rejects_original_toolchain(self):
        with TemporaryDirectory() as tmp, patch.object(c19, "ROOT", Path(tmp)), \
                patch.object(c19, "check_pin"):
            name = "LeanDarkEnergyDerivation"
            self.assertEqual(c19.PROJECTS[name]["lane"], "shared")
            p = c19.source(name)
            p.mkdir(parents=True)
            dep = dict(name="mathlib", scope="leanprover-community", inherited=False,
                       rev=c19.LOCK["mathlib"], type="git",
                       configFile="lakefile.lean", manifestFile="lake-manifest.json")
            (p / "lake-manifest.json").write_text(json.dumps(dict(version="1.3.0", packages=[dep])))
            (p / "lean-toolchain").write_text("leanprover/lean4:v4.35.0-rc2")
            with self.assertRaises(ValueError):
                c19.overrides(name, Path(tmp))
            (p / "lean-toolchain").write_text(c19.LOCK["lean"])
            linked = c19.overrides(name, Path(tmp))
            self.assertEqual(linked["packages"][0]["dir"], (Path(tmp) / "mathlib").resolve().as_posix())

    def test_pauli_resolves_case_sensitive_owner(self):
        with TemporaryDirectory() as tmp, patch.object(c19, "ROOT", Path(tmp)), \
                patch.object(c19, "check_pin"):
            p = c19.source("LeanPauliDerivation")
            p.mkdir(parents=True)
            (p / "lean-toolchain").write_text(c19.LOCK["lean"])
            owner = "leanheisenbergderivation"
            dep = dict(name="LeanHeisenbergDerivation", scope="", inherited=False,
                       rev=c19.PROJECTS[owner]["commit"], type="git",
                       configFile="lakefile.toml", manifestFile="lake-manifest.json")
            manifest = p / "lake-manifest.json"
            manifest.write_text(json.dumps(dict(version="1.3.0", packages=[dep])))
            linked = c19.overrides("LeanPauliDerivation", Path(tmp))
            self.assertEqual(linked["packages"][0]["dir"], c19.source(owner).as_posix())
            self.assertEqual(linked["packages"][0]["name"], dep["name"])
            dep["rev"] = "0" * 40
            manifest.write_text(json.dumps(dict(version="1.3.0", packages=[dep])))
            with self.assertRaises(ValueError):
                c19.overrides("LeanPauliDerivation", Path(tmp))

    def test_born_resolves_pinned_pauli_dependency(self):
        with TemporaryDirectory() as tmp, patch.object(c19, "ROOT", Path(tmp)), \
                patch.object(c19, "HERE", Path(tmp)), patch.object(c19, "check_pin"):
            p = c19.source("LeanBornRuleDerivation")
            p.mkdir(parents=True)
            (p / "lean-toolchain").write_text(c19.LOCK["lean"])
            rev = "4d6ca526f85882fa2899958dbd1c8ad18bd9f071"
            dep = dict(name="LeanPauliDerivation", scope="", inherited=False,
                       rev=rev, type="git", configFile="lakefile.toml",
                       manifestFile="lake-manifest.json")
            (p / "lake-manifest.json").write_text(json.dumps(
                dict(version="1.3.0", packages=[dep])))
            linked = c19.overrides("LeanBornRuleDerivation", Path(tmp))
            self.assertEqual(linked["packages"][0]["dir"],
                             c19.dependency("LeanPauliDerivation", rev).as_posix())
            self.assertNotEqual(linked["packages"][0]["dir"],
                                c19.source("LeanPauliDerivation").as_posix())

    def test_bell_resolves_pinned_born_dependency(self):
        with TemporaryDirectory() as tmp, patch.object(c19, "ROOT", Path(tmp)), \
                patch.object(c19, "HERE", Path(tmp)), patch.object(c19, "check_pin"):
            p = c19.source("LeanBellDerivation")
            p.mkdir(parents=True)
            (p / "lean-toolchain").write_text(c19.LOCK["lean"])
            rev = "c930649f21c6e2b3b2f2c90aeff3a74fea681242"
            dep = dict(name="LeanBornRuleDerivation", scope="", inherited=False,
                       rev=rev, type="git", configFile="lakefile.toml",
                       manifestFile="lake-manifest.json")
            (p / "lake-manifest.json").write_text(json.dumps(
                dict(version="1.3.0", packages=[dep])))
            linked = c19.overrides("LeanBellDerivation", Path(tmp))
            self.assertEqual(linked["packages"][0]["dir"],
                             c19.dependency("LeanBornRuleDerivation", rev).as_posix())
            self.assertNotEqual(linked["packages"][0]["dir"],
                                c19.source("LeanBornRuleDerivation").as_posix())

    def test_registry(self):
        c19.validate()
        self.assertEqual(len(c19.PROJECTS), len({c19.source(n) for n in c19.PROJECTS}))

    def test_reject_unsafe_project_names(self):
        for n in ("../bad", "Lean/Bad", "LeanMetricDerivation", "C19Core", ""):
            with self.assertRaises(ValueError):
                c19.scaffold(n, True)

    def test_scaffold_creates_only_local_sponsor_metadata_and_preserves_core_pin(self):
        with TemporaryDirectory() as tmp, patch.object(c19, "ROOT", Path(tmp)):
            name = "LeanExampleSponsor"
            project = Path(tmp) / "Derivations" / name
            c19.scaffold(name, True)
            self.assertFalse(project.exists())
            c19.scaffold(name)
            readme = (project / "README.md").read_text(encoding="utf8")
            self.assertEqual(readme.count("https://emergentphysicslab.com/sponsor"), 1)
            self.assertTrue(readme.startswith(f"# {name}"))
            funding = (project / ".github" / "FUNDING.yml").read_bytes()
            self.assertEqual(funding, (c19.HERE / ".github" / "FUNDING.yml").read_bytes())
            for item in (
                    b"github: gpartin", b"ko_fi: emergentphysicslab",
                    b"liberapay: EmergentPhysicsLab", b"https://emergentphysicslab.com/sponsor"):
                self.assertIn(item, funding)
            self.assertEqual((project / (name + ".lean")).read_text(), "import C19Core\n")
            self.assertIn(c19.PROJECTS["C19Core"]["commit"],
                          (project / "lakefile.toml").read_text())
            self.assertEqual((project / "lean-toolchain").read_text().strip(), c19.LOCK["lean"])
            with self.assertRaises(ValueError):
                c19.scaffold(name)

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

    def test_separate_locked_dependencies(self):
        with TemporaryDirectory() as tmp, patch.object(c19, "HERE", Path(tmp)):
            for name, pins in c19.LOCK["dependency_pins"].items():
                current = c19.PROJECTS[name]["commit"]
                self.assertEqual(c19.dependency(name, current), c19.source(name))
                for pin in pins:
                    path = c19.dependency(name, pin)
                    self.assertEqual(path, Path(tmp) / "local/dependencies" / name / pin)
                    self.assertNotEqual(path, c19.source(name))
                with self.assertRaises(ValueError):
                    c19.dependency(name, "0"*40)

    def test_only_the_declared_parent_can_be_a_local_package(self):
        with TemporaryDirectory() as tmp, patch.object(c19, "ROOT", Path(tmp)), \
                patch.object(c19, "check_pin"):
            name = "LeanRedShiftDerivation"
            folder, parent = c19.COMPANIONS[name]
            p = c19.source(name)
            (p / folder).mkdir(parents=True)
            (p / "lean-toolchain").write_text(c19.LOCK["lean"])
            f = p / folder / "lake-manifest.json"
            for dep, directory in [(parent, "../other"), ("mathlib", ".."), (parent, "..")]:
                pkg = dict(name=dep, type="path", dir=directory)
                f.write_text(json.dumps(dict(version="1.3.0", packages=[pkg])))
                if dep == parent and directory == "..":
                    self.assertEqual(c19.overrides(name, p, companion=True)["packages"], [])
                else:
                    with self.assertRaises(ValueError):
                        c19.overrides(name, p, companion=True)

    def test_existing_override_untouched(self):
        with TemporaryDirectory() as tmp, patch.object(c19, "ROOT", Path(tmp)), \
                patch.object(c19, "overrides", return_value={"packages": []}):
            f = c19.source("C19Core") / ".lake/package-overrides.json"
            f.parent.mkdir(parents=True)
            f.write_text("{}")
            with self.assertRaises(ValueError):
                c19.link("C19Core")
            self.assertEqual(f.read_text(), "{}")


class Publication(unittest.TestCase):
    def test_owner_map(self):
        import publication as p
        pairs = json.loads((c19.HERE / "publication.json").read_text())
        self.assertEqual(len(pairs), 9)
        self.assertEqual(len(set(pairs.values())), 9)
        self.assertLessEqual(set(pairs.values()), c19.PROJECTS.keys())
        self.assertEqual(pairs["C19FieldSectors"], "LeanGravityDerivation")
        for path in ("../Test.lean", "/Test.lean", "A/../../Test.lean", "B.json"):
            with self.assertRaises(ValueError):
                p.lean_path(path)

    def test_reconstruction(self):
        import publication as p
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "publication").mkdir()
            raw = b"def x := 1\n"
            (root / "X.lean").write_bytes(raw)
            name = "LeanPool/P/X.lean"
            delta = b"--- a/LeanPool/P/X.lean\n+++ b/LeanPool/P/X.lean\n@@ -1 +1 @@\n-def x := 1\n+def x := 2\n"
            (root / "publication/edition.diff").write_bytes(delta)
            item = dict(file=name, source="X.lean", input=p.digest(raw),
                        output=p.digest(b"def x := 2\n"), role="proof")
            spec = dict(project="P", patch=p.digest(delta), modules=[item])
            for key in ("input", "output"):
                with patch.dict(item, {key: "invalid"}), self.assertRaises(ValueError):
                    p.assemble(root / "bad", [(root, spec)])
            with patch.dict(spec, patch="invalid"), self.assertRaises(ValueError):
                p.assemble(root / "bad", [(root, spec)])
            with self.assertRaises(ValueError):
                p.assemble(root / "bad", [(root, spec)] * 2)
            self.assertFalse((root / "bad").exists())
            p.assemble(root / "ok", [(root, spec)])
            self.assertEqual((root / "ok" / name).read_bytes(), b"def x := 2\n")

    def test_declarations(self):
        import publication_check as pc
        with TemporaryDirectory() as tmp:
            x, y, csv = [Path(tmp) / z for z in ("left", "right", "report")]
            wanted = {"X": ("owner", "project", "digest")}
            term = ["X", "x", "theorem", [], "t", ["propext"], "false", ""]
            rows = [["X"], term]

            def put(file, data):
                file.write_text("".join(json.dumps(z) + "\n" for z in data))

            put(x, rows)
            for invalid in ([], [["X"]], rows + [["X"]], rows + [term]):
                put(y, invalid)
                with self.assertRaises(ValueError):
                    pc.compare(x, y, wanted, csv)
            for i, v in [(2, "axiom"), (3, ["u"]), (4, "other"), (5, ["sorryAx"]),
                         (5, ["Quot.sound"]), (6, "true")]:
                put(y, [["X"], term[:i] + [v] + term[i + 1:]])
                with self.assertRaises(ValueError):
                    pc.compare(x, y, wanted, csv)
            put(y, rows)
            pc.compare(x, y, wanted, csv)
            self.assertIn("equal", csv.read_text())


if __name__ == "__main__":
    unittest.main()
