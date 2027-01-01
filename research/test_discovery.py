import gzip
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from research import compiler, index, sources, relevance
from research.cli import before, changes
from research.parse import parse


class DiscoveryTests(unittest.TestCase):
    def test_experimental_public_coverage_preserves_unregistered_owner_guard(self):
        from research.cli import main
        from contextlib import redirect_stdout
        from io import StringIO
        with TemporaryDirectory() as tmp:
            inventory = Path(tmp) / "repositories.json"
            rows = [dict(name="C19DeterministicRuntime", language="Lean", fork=False, private=False)]
            inventory.write_text(json.dumps(rows), encoding="utf8")
            with redirect_stdout(StringIO()) as stdout:
                main(["coverage", "--inventory", str(inventory)])
            self.assertIn("Missing owner repositories: none", stdout.getvalue())
            rows.append(dict(name="UnregisteredPublicLean", language="Lean", fork=False, private=False))
            inventory.write_text(json.dumps(rows), encoding="utf8")
            with redirect_stdout(StringIO()) as stdout, self.assertRaises(SystemExit) as exc:
                main(["coverage", "--inventory", str(inventory)])
            self.assertEqual(exc.exception.code, 1)
            self.assertIn("UnregisteredPublicLean", stdout.getvalue())

    def test_experimental_source_only_discovery_and_no_compiled_inspection(self):
        name = "C19DeterministicRuntime"
        spec = sources.PROJECTS[name]
        files = {"lean-toolchain": spec["toolchain"], "Proof.lean": "theorem prepared_response : True := by trivial"}
        with patch.object(index, "PROJECTS", {name: spec}), patch.dict(index.BOOK, {"needs": [], "historical_results": []}), \
                patch.object(index, "snapshot", return_value=(spec["commit"], files, set())), \
                patch.object(index, "link", side_effect=lambda *args: "https://example.test/exact"), \
                patch.object(compiler, "overlay") as overlay:
            for mode in ("local", "public", "pinned"):
                d = index.build(mode)
                self.assertEqual(d["projects"][name]["lane"], "experimental")
                self.assertIn("Experimental software", d["projects"][name]["scope"])
                self.assertEqual(d["projects"][name]["lean"], spec["toolchain"])
                self.assertEqual(d["rows"][0]["status"], "source")
            overlay.assert_not_called()
        with patch.object(compiler, "checkout") as checkout, patch.object(compiler.subprocess, "run") as run:
            with self.assertRaisesRegex(ValueError, "indexed as data only"):
                compiler.collect(name)
            with patch.dict(compiler.EXTRAS, {"RuntimeBranch": {"owner": name}}):
                with self.assertRaisesRegex(ValueError, "indexed as data only"):
                    compiler.collect("RuntimeBranch")
            checkout.assert_not_called()
            run.assert_not_called()

    def test_redshift_companion_respects_action_scope(self):
        project = "LeanRedShiftDerivation"
        self.assertIn("Historical", index.action(project, "Bridge/ClockBridge.lean"))
        for module in ("Axial", "Train", "Reading", "Release", "Arrival"):
            tag = index.action(project, f"Bridge/{module}405.lean")
            self.assertTrue(tag.startswith("v40.5 axial"))

    @patch.dict(sources.os.environ, GITHUB_ACTIONS="true", RUNNER_OS="Linux")
    def test_fetch_retry_is_bounded_and_read_errors_are_immediate(self):
        err = subprocess.CalledProcessError(1, "git")
        with patch.object(sources.time, "sleep"), patch.object(subprocess, "check_output") as call:
            call.side_effect = [err, b"ok"]
            self.assertEqual(sources.git(Path("owner"), "fetch", "origin"), b"ok")
            self.assertIn("http.lowSpeedTime=45", call.call_args.args[0])
            self.assertEqual(call.call_args.args[0][:4], ["timeout", "--kill-after=5s", "60s", "git"])
            call.reset_mock()
            call.side_effect = err
            with self.assertRaises(subprocess.CalledProcessError):
                sources.git(Path("owner"), "fetch", "origin")
            self.assertEqual(call.call_count, 3)
            call.reset_mock()
            with self.assertRaises(subprocess.CalledProcessError):
                sources.git(Path("owner"), "ls-tree", "HEAD")
            self.assertEqual(call.call_count, 1)

    def test_review_and_public_register(self):
        from research.inventory import render
        self.assertEqual(render(), (index.BASE / "RESEARCH_QUESTIONS.md").read_text(encoding="utf8"))
        self.assertEqual(set(index.BOOK["review"]), set(sources.PROJECTS))

    def test_reviewed_results_match_owner_and_pin(self):
        from research.inventory import render
        text = render()
        by_id = {q["id"]: q for q in index.BOOK["needs"]}
        for key, result in index.BOOK["reviewed_results"].items():
            name = by_id[key]["project"]
            pin = index.BOOK["review"][name]["rev"]
            registry = json.loads((index.BASE / "projects.json").read_text(encoding="utf8"))
            allowed = [sources.PROJECTS[name]["commit"], *registry["dependency_pins"].get(name, [])]
            self.assertIn(pin, allowed)
            self.assertIn(f"/{name}/blob/{pin}/{result['path']}#L{result['line']}", text)
            decl, scope, limit = index.APPLICATIONS[key]
            self.assertIn(f"[`{decl}`]", text)
            self.assertIn(scope, text)
            self.assertIn(limit, text)

    def test_push_revision_and_baseline(self):
        from research import push
        with self.assertRaises(ValueError):
            push.revision("C19Core", "--unexpected")
        self.assertEqual(push.baseline("C19Core", "0"*40), {"rows": []})
        with patch.object(push, "revision"), patch.object(push, "snapshot",
                return_value=("a"*40, {"A.lean": "theorem exampleA : True := by trivial"}, set())):
            snapshot = push.baseline("C19Core", "a"*40)
            self.assertEqual(snapshot["rows"][0]["key"], "C19Core/A.lean#exampleA")

    def test_namespaces_comments_strings_context(self):
        imports, rows = parse('''import A
public import B
namespace A
noncomputable section
variable {x : Nat}
/- theorem fake /- end -/ -/
def s := r#"lemma fake2 : Prop"#
/-- A real statement. -/
@[simp] private theorem t (h : x = 1) :
    x = 1 := by exact h
end
end A
namespace B
lemma u : True := by sorry
end B''')
        self.assertEqual(imports, ["A", "B"])
        self.assertEqual([r["name"] for r in rows], ["A.s", "A.t", "B.u"])
        self.assertIn("variable", rows[1]["context"])
        self.assertTrue(rows[1]["private"])
        self.assertFalse(rows[1]["placeholder"])
        self.assertTrue(rows[2]["placeholder"])
        self.assertEqual(rows[1]["summary"], "A real statement.")
        self.assertNotIn("exact h", rows[1]["signature"])
        self.assertEqual(rows[2]["context"], "")

    def test_nested_delimiter(self):
        _, rows = parse("theorem w (x : Nat := 2) : x = x := by rfl")
        self.assertEqual(rows[0]["signature"], "theorem w (x : Nat := 2) : x = x")

    def test_actual_git_snapshot_without_checkout_changes(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp)
            def git(*args):
                return subprocess.check_output(["git", "-C", str(p), *args]).decode().strip()
            git("init", "-q")
            f = p / "Test.lean"
            f.write_text("theorem first : True := by trivial\n")
            git("add", "Test.lean")
            git("-c", "user.name=Local Test", "-c", "user.email=test@example.invalid",
                "-c", "commit.gpgsign=false", "commit", "-qm", "fixture")
            rev = git("rev-parse", "HEAD")
            f.write_text("theorem next : True := by trivial\n")
            (p / "More.lean").write_text("import Test")
            (p / ".lake").mkdir()
            (p / ".lake/cache.lean").write_text("invalid")
            with patch.object(sources, "checkout", return_value=p), \
                    patch.dict(sources.PROJECTS, {"Test": {"commit": rev}}):
                _, pinned, _ = sources.snapshot("Test", "pinned")
                _, local, dirty = sources.snapshot("Test", "local")
            self.assertIn("first", pinned["Test.lean"])
            self.assertIn("next", local["Test.lean"])
            self.assertEqual(dirty, {"Test.lean", "More.lean"})
            self.assertEqual(len(local), 2)
            self.assertEqual(git("rev-parse", "HEAD"), rev)

    def test_digest_invalidation(self):
        with TemporaryDirectory() as tmp, patch.object(compiler, "LOCAL", Path(tmp)):
            p = Path(tmp) / "objects"
            p.mkdir()
            files = {"A.lean": "lemma x : True := trivial"}
            (p / "A.json").write_text(json.dumps({"digest": compiler.digest(files),
                "modules": {"A": "A.lean"}, "entries": [["A", "x", "True", [], []]]}))
            self.assertTrue(compiler.overlay("A", files))
            self.assertFalse(compiler.overlay("A", {"A.lean": "changed"}))

    def test_owner_mismatch_and_ambiguous_matches(self):
        with self.assertRaises(ValueError):
            index.validate_needs([dict(id="Q", project="Bad", question="goal",
                source="README.md", gap="missing", topics=["gravity"])], {})

    def test_multirepo_alerts_and_preflight(self):
        projects = {n: {"commit": "a"*40, "lane": "shared"}
                    for n in ("LeanLensingDerivation", "LeanDarkMatterDerivation")}
        need = dict(id="Q", project="LeanDarkMatterDerivation", question="lasting bending",
                    source="README.md", gap="Need a common history", topics=["deflection", "persistence"])
        data = {
            "LeanLensingDerivation": {"Proof.lean": "namespace P\ntheorem old : True := by trivial\nend P"},
            "LeanDarkMatterDerivation": {"README.md": "goal",
                "Goal.lean": "import Proof\nnamespace D\nlemma test : True := P.old\nend D"}}
        def fake(n, mode):
            return "a"*40, dict(data[n]), set()
        with patch.object(index, "PROJECTS", projects), patch.object(index, "EXTRAS", {}), \
                patch.dict(index.BOOK, {"needs": [need], "historical_results": []}), patch.object(index, "snapshot", fake):
            old = index.build("public")
            data["LeanLensingDerivation"]["Proof.lean"] += "\ntheorem inwardSurvival : True := by trivial"
            current = index.build("public", old)
            self.assertIn("inwardSurvival", changes(current))
            with patch.object(index, "snapshot", lambda n, m, *args: fake(n, m)):
                prior = {"rows": [r for r in old["rows"] if r["project"] == "LeanLensingDerivation"]}
                pushed = index.build("public", prior, pushed=("LeanLensingDerivation", "a"*40))
                self.assertEqual([r["name"] for r in pushed["rows"] if r["change"]], ["inwardSurvival"])
                self.assertFalse(pushed["removed"])
            self.assertIn("Need a common history", before(current, need["project"], "Q"))
            self.assertEqual(current["projects"][need["project"]]["imports"], ["LeanLensingDerivation"])
            rows = current["rows"]
            self.assertEqual([rows[i]["name"] for i in rows[0]["uses"]], ["P.old"])
            self.assertEqual(len(current["duplicates"]), 0)
            self.assertEqual(json.loads(gzip.decompress(index.encode(current))), current)
            replay = index.build("public", current)
            self.assertFalse(replay["needs"][0]["alerts"])
            data["LeanLensingDerivation"]["Proof.lean"] = "theorem z : True := by trivial"
            self.assertTrue(index.build("public", current)["removed"])

    def test_hypotheses_and_conclusions_are_distinct(self):
        statement = "theorem t {G : Type} (h : ∀ (a : G), Input a) : Output G"
        lhs, rhs = relevance.split_type(statement)
        self.assertIn("Input", lhs)
        self.assertEqual(rhs.strip(), "Output G")
        req = relevance.intent("Is the reservoir bounded?", "")
        candidate = relevance.features("transport", "", "theorem transport (h : Slack) : Reservoir ≤ cap", "", "")
        assumption = relevance.features("transport", "", "theorem transport (h : Reservoir ≤ cap) : Slack", "", "")
        result, why = relevance.relevance(candidate, req, {})
        self.assertGreater(result, relevance.relevance(assumption, req, {})[0])
        self.assertTrue(any(r.startswith("result ") for r in why))

    def test_unrelated_search_terms_and_gap(self):
        rows = []
        for i, name in enumerate(["base", "extension"]):
            sig = ["theorem base : Flow", "theorem extension : Flux ≤ aperture"][i]
            row = dict(id=i, name=name, summary="", signature=sig, module="Test", file="Test.lean",
                       private=False, project="C19Core", kind="theorem", context="", tokens="", placeholder=False)
            index.annotate(row, None)
            rows.append(row)
        weights = relevance.weights(rows)
        self.assertEqual(index.rank(rows, "Flow", idf=weights)[0]["id"], 0)
        self.assertEqual(index.rank(rows, "measuring", gap="bounded aperture flux", idf=weights)[0]["id"], 1)
        self.assertFalse(index.rank(rows, "thermometer", idf=weights))
        self.assertEqual(index.rank(rows, "base", idf=weights)[0]["id"], 0)

    def test_review_cannot_hide_changes_or_leak_into_public(self):
        row = dict(id=0, name="tool", key="k", project="C19Core", kind="theorem",
                   private=False, status="object", fingerprint="first")
        need = dict(project="LeanGravityDerivation", id="A", prior=[])
        with TemporaryDirectory() as tmp, patch.object(index, "LOCAL", Path(tmp)):
            folder = Path(tmp)/"question-review"
            folder.mkdir()
            (folder/"review-keyed.json").write_text('{"A":["P",["k"],"test"]}')
            (folder/"evidence.json").write_text('{"k":{"fingerprint":"first"}}')
            index.reviewed_results("local", [row], [need])
            self.assertEqual(need["reviewed"], [0])
            index.reviewed_results("public", [row], [need])
            self.assertFalse(need["reviewed"])
            row["fingerprint"]="changed"
            index.reviewed_results("local", [row], [need])
            self.assertFalse(need["reviewed"])

    def test_owner_application_requires_visible_declaration(self):
        need = dict(project="LeanSchrodingerDerivation", id="SCH-ERROR", prior=[])
        row = dict(id=0, name="SchrodingerPackets.bandBound", key="b", project=need["project"],
                   kind="theorem", private=False, status="check axioms")
        index.reviewed_results("public", [row], [need])
        self.assertNotIn("application", need)
        row["status"]="object"
        index.reviewed_results("local", [row], [need])
        self.assertEqual(need["application"]["id"], 0)
        self.assertEqual(need["prior"], [0])

    def test_local_followup_preserves_published_result(self):
        def row(i, name):
            return dict(id=i, name=name, key=name, project="Example", kind="theorem",
                        private=False, status="object")
        old, new = row(0, "Example.old"), row(1, "Example.new")
        with TemporaryDirectory() as d, patch.object(index, "LOCAL", Path(d)), \
                patch.object(index, "APPLICATIONS", {"Q": [old["name"], "old", "limit"]}):
            (Path(d) / "extra-applications.json").write_text(json.dumps({
                "Q": [new["name"], "new", "restricted"]}))
            for mode, rows, expect in [
                ("public", [old, new], False), ("pinned", [old, new], False),
                ("local", [old], False), ("local", [old, dict(new, private=True)], False),
                ("local", [old, dict(new, status="check axioms")], False),
                ("local", [old, dict(new, project="Other")], False),
                ("local", [old, new], True),
            ]:
                need = dict(project="Example", id="Q", prior=[0])
                index.reviewed_results(mode, rows, [need])
                self.assertEqual(need["application"]["id"], 0)
                self.assertEqual(need["prior"], [1, 0] if expect else [0])
                self.assertEqual("local_followup" in need, expect)
                if expect:
                    self.assertEqual(need["local_followup"]["limit"], "restricted")

    def test_only_local_review_can_link_local_application(self):
        row = dict(id=4, name="Example.step", key="s", project="Example",
                   kind="theorem", private=False, status="object")
        with TemporaryDirectory() as d, patch.object(index, "LOCAL", Path(d)):
            (Path(d) / "extra-applications.json").write_text(json.dumps({
                "PRIVATE": ["Example.step", "local equivalence", "finite"]}))
            for mode in ("public", "pinned", "local"):
                need = dict(project="Example", id="PRIVATE", prior=[])
                index.reviewed_results(mode, [row], [need])
                self.assertEqual("application" in need, mode == "local")
            self.assertEqual(need["application"]["id"], 4)

    def test_aliases_and_limits(self):
        self.assertIn("gravity", index.topics("1/r"))
        self.assertIn("deflection", index.topics("inwardHeading"))
        self.assertIn("depression", index.topics("chi dent"))
        self.assertIn("deflection", index.topics("light bending"))

    def test_forbidden_axioms_and_private_results(self):
        _, rows = parse("private lemma t : True := by trivial\nlemma u : True := by trivial")
        for i, r in enumerate(rows):
            r.update(module="M", project="C19Core", file="M.lean", id=i)
            index.annotate(r, ("True", ["sorryAx"] if i else [], []))
        self.assertEqual(rows[1]["status"], "check axioms")
        self.assertFalse(index.rank(rows, "True", proofs=True))

    def test_last_new_item_and_no_match_on_replay(self):
        row = dict(name="Detector.inwardSurvival", signature="theorem inwardSurvival : True",
                   summary="Detector response", id=0, description="source", kind="theorem",
                   project="LeanLensingDerivation", private=False, status="source", hints=[],
                   topics=["persistence", "deflection"], fingerprint="sample", change="new")
        self.assertTrue(index.rank([row], "sustained bending", ["persistence", "deflection"],
                                   external=True, proofs=True, only_changed=True))
        row["change"] = ""
        self.assertFalse(index.rank([row], "sustained bending", ["persistence", "deflection"],
                                    external=True, proofs=True, only_changed=True))

    def test_bridge_module_and_pin(self):
        self.assertTrue(sources.eligible("Bridge/lake-manifest.json"))
        projects = {name: {"commit":"a"*40, "lane":"shared"}
                    for name in ("C19Core", "LeanKleinGordonDerivation")}
        pin = {"name":"C19Core", "rev":"a"*40}
        def snapshot(name, mode):
            files = {} if name == "C19Core" else {
                "Bridge/lake-manifest.json":json.dumps({"packages":[pin]}),
                "Bridge/KGBridge.lean":"namespace KGBridge\ntheorem lifted : True := by trivial\nend KGBridge"}
            return "a"*40, files, set()
        with patch.object(index, "PROJECTS", projects), patch.object(index, "snapshot", snapshot), \
                patch.dict(index.BOOK, {"needs": [], "historical_results": []}):
            d = index.build("public")
            self.assertEqual(d["rows"][0]["module"], "KGBridge")
            self.assertTrue(d["projects"]["LeanKleinGordonDerivation"]["handoffs"][0]["match"])
            pin["rev"] = "main"
            with self.assertRaisesRegex(ValueError, "Invalid downstream pin"):
                index.build("public")

    def test_snapshot_separation_and_extra_pins(self):
        projects = {n: {"commit": "a"*40, "lane": "shared"}
                    for n in ("LeanLensingDerivation", "LeanDarkMatterDerivation")}
        visited = []
        def fake(n, mode):
            visited.append(n)
            self.assertEqual(mode, "public")
            return "a"*40, ({"V3/verify.py": '(lens, "' + 'b'*40 + '", "M")',
                            "V3/One.lean": "theorem visible : True := by trivial"}
                           if n == "LeanDarkMatterDerivation" else {}), set()
        with patch.object(index, "PROJECTS", projects), patch.object(index, "snapshot", fake), \
                patch.dict(index.EXTRAS, {"Unreleased": {"owner": "LeanLensingDerivation"}}), \
                patch.dict(index.BOOK, {"needs": [], "historical_results": []}), patch.object(compiler, "overlay") as overlay:
            public = index.build("public")
            self.assertNotIn("Unreleased", visited)
            self.assertNotIn("file://", json.dumps(public))
            self.assertFalse(public["projects"]["LeanDarkMatterDerivation"]["handoffs"][0]["match"])
            overlay.assert_not_called()

    def test_single_goal_index_preserves_fresh_validation_and_reports(self):
        from contextlib import redirect_stdout, redirect_stderr
        from io import StringIO
        from research import cli
        import leanpool_checkout
        from copy import deepcopy
        target, provider = "LeanKleinGordonDerivation", "C19Core"
        pin = "a"*40
        projects = {n: {"commit": pin, "lane": "shared"} for n in (target, provider)}
        need = dict(id="TEST-Q", project=target, question="wave packet convergence",
                    source="README.md", gap="Need finite packet stability", topics=["waves"],
                    known=["priorWavePacket"])
        unrelated = dict(need, id="OTHER-Q", known=["priorWavePacket"])
        data = {target: {"README.md": "question", "lean-toolchain": "lean-v1",
                         "Bridge/lake-manifest.json": json.dumps({"packages": [{"name": provider, "rev": pin}]}),
                         "lake-manifest.json": json.dumps({"packages": [{"name": provider, "rev": pin}]}),
                         "Goal.lean": "import Waves\ntheorem priorWavePacket : True := by trivial\ntheorem followupWavePacket : True := by trivial"},
                provider: {"lean-toolchain": "lean-v2", "Waves.lean": "/-- Finite wave packet convergence and stability. -/\ntheorem wave_packet_convergence_finite_stability : True := by trivial\ntheorem wavePacketCounterexample : True := by trivial\nprivate theorem privateWavePacket : True := by trivial"}}
        published = deepcopy(data)
        calls = []
        def snap(n, mode):
            calls.append((n, mode))
            corpus = published if mode == "public" else data
            dirty = {"Waves.lean"} if n == provider and corpus[n] != published[n] else set()
            return pin, dict(corpus[n]), dirty
        with TemporaryDirectory() as tmp, patch.object(index, "PROJECTS", projects), \
                patch.object(index, "EXTRAS", {}), patch.object(cli, "PROJECTS", projects), \
                patch.object(cli, "EXTRAS", {}), patch.dict(index.BOOK, {"needs": [need, unrelated], "historical_results": []}), \
                patch.object(index, "snapshot", snap), patch.object(compiler, "overlay", return_value={}), \
                patch.object(index, "LOCAL", Path(tmp)/"local"), patch.object(cli, "LOCAL", Path(tmp)/"local"), \
                patch.object(cli, "BASE", Path(tmp)/"Workspace"), \
                patch.object(leanpool_checkout, "configured_pool", side_effect=ValueError("fixture: external source unavailable")), \
                patch.object(index, "link", side_effect=lambda n, sha, file, dirty=False: ("file:///held/" if dirty else "https://example.test/") + n + "/" + file), \
                patch.object(index, "APPLICATIONS", {"TEST-Q": ["priorWavePacket", "reviewed native scope", "published limit"]}):
            workspace = Path(tmp)/"Workspace"
            workspace.mkdir()
            (workspace/"projects.json").write_text(json.dumps({"projects": projects, "mathlib": pin}))
            local = Path(tmp)/"local"
            local.mkdir()
            (local/"extra-applications.json").write_text(json.dumps({"TEST-Q": ["followupWavePacket", "local follow-up", "local scope limit"]}))
            public = index.build("public")
            index.publish(local/"public.json.gz", index.encode(public))
            self.assertNotIn("local scope limit", json.dumps(public))
            provider_row = next(r for r in public["rows"] if r["name"] == "wave_packet_convergence_finite_stability")
            review = local/"question-review"
            review.mkdir()
            (review/"review-keyed.json").write_text(json.dumps({"TEST-Q": ["review", [provider_row["key"]], "exact"]}))
            (review/"evidence.json").write_text(json.dumps({provider_row["key"]: {"fingerprint": provider_row["fingerprint"]}}))
            data[provider]["Waves.lean"] += "\ntheorem dirtyWavePacket : True := by trivial"
            full = index.build("local")
            calls.clear()
            with patch.object(index, "rank", wraps=index.rank) as ranked:
                reduced = index.build("local", before_only=True)
                ranked.assert_not_called()
            self.assertEqual(calls, [(n,"local") for n in sorted(projects)])
            for n in full["needs"]:
                del n["matches"], n["alerts"]
            self.assertEqual(full, reduced)
            self.assertEqual(reduced["needs"][0]["reviewed"], [provider_row["id"]])
            self.assertEqual(reduced["projects"][provider]["dirty"], ["Waves.lean"])
            for goal in ("TEST-Q", "wave packet convergence"):
                with patch.object(cli, "rank", wraps=cli.rank) as ranked:
                    result = cli.before(reduced, target, goal, 8)
                    self.assertEqual(ranked.call_count, 2)
                self.assertEqual(result, cli.before(full, target, goal, 8))
                self.assertIn("different Lean toolchain", result)
                self.assertIn("unreleased checkout", result)
                self.assertNotIn("privateWavePacket", result)
                self.assertIn("wavePacketCounterexample", result)
                # Exercise real CLI routing and the actual public-source cross-check.
                calls.clear()
                with redirect_stdout(StringIO()):
                    cli.main(["before", target, goal])
                report_path = local/"preflight"/(target+".md")
                actual=report_path.read_bytes()
                self.assertEqual(calls, [(n,"local") for n in sorted(projects)])
                self.assertIn(b"Public source cross-check",actual)
                self.assertNotIn(b"dirtyWavePacket", actual.split(b"Public source cross-check")[1])
                with patch.object(index, "build", side_effect=lambda mode, **kw: full), redirect_stdout(StringIO()):
                    cli.main(["before",target,goal])
                self.assertEqual(actual,report_path.read_bytes())
            # Changing the reviewed proof invalidates its local evidence in both paths.
            data[provider]["Waves.lean"] = data[provider]["Waves.lean"].replace(
                "wave_packet_convergence_finite_stability : True := by trivial",
                "wave_packet_convergence_finite_stability : True := by exact True.intro")
            for fast in (False, True):
                self.assertFalse(index.build(before_only=fast)["needs"][0]["reviewed"])
            self.assertFalse(index.build("public")["needs"][0]["reviewed"])
            # Freshness guard must reject cached, public, and pinned preflight.
            for args in (["--cached"],["--mode","public"],["--mode","pinned"]):
                with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                    cli.main(["before",target,"TEST-Q",*args])
            for kwargs in ({"mode":"public"},{"mode":"pinned"},{"previous":{}},{"pushed":(provider,pin)}):
                with self.assertRaisesRegex(ValueError,"fresh local"):
                    index.build(before_only=True,**kwargs)
            # A bad unrelated catalog item or companion pin remains fatal even if
            # the requested goal would not display it.
            unrelated["known"]=["missingKnown"]
            for fast in (False,True):
                with self.assertRaisesRegex(ValueError,"Missing or ambiguous prior result"):
                    index.build(before_only=fast)
            unrelated["known"]=["priorWavePacket"]
            data[target]["Bridge/lake-manifest.json"]=json.dumps({"packages":[{"name":provider,"rev":"main"}]})
            for fast in (False,True):
                with self.assertRaisesRegex(ValueError,"Invalid downstream pin"):
                    index.build(before_only=fast)
            data[target]["Bridge/lake-manifest.json"]=published[target]["Bridge/lake-manifest.json"]
            unregistered=Path(tmp)/"Experiments"/"UnknownRepository"
            unregistered.mkdir(parents=True)
            (unregistered/"lean-toolchain").write_text("lean-v1")
            with redirect_stderr(StringIO()) as err, self.assertRaises(SystemExit) as ex:
                cli.main(["before",target,"TEST-Q"])
            self.assertEqual(ex.exception.code,2)
            self.assertIn("Missing projects in registry: UnknownRepository",err.getvalue())

    def test_historical_zitterbewegung_routes_verified_owner_without_claiming_pool_acceptance(self):
        from research import cli
        from contextlib import redirect_stdout
        from io import StringIO
        for query in ("Zitterbewegung", "derive zitterbug", "DIRAC-022", "DIRAC-024", "Trembling motion"):
            entries = index.historical_results(query)
            self.assertEqual([e["id"] for e in entries], ["DIRAC-ZITTERBEWEGUNG"])
            self.assertEqual(len(entries[0]["sources"]), 4)
            snapshot = dict(mode="local", projects={}, needs=[], rows=[])
            report = cli.before(snapshot, "NEW", query)
            self.assertIn("fdf2d84c7f28ab6b6233ba13f0c22e3b92569047/LeanDirac/Dirac022.lean#L365", report)
            self.assertIn("45e9d4cfc86c7697a433573d3f8b672a9abe4793/LeanDirac/Dirac024.lean#L260", report)
            self.assertIn("current LeanPool acceptance not yet verified", report)
            self.assertIn("rather than derive from scratch", report)
            self.assertIn("No matching declaration in this checkout snapshot", report)
            self.assertIn("e9790fb49bdc4075f1af374918e24476be59d853/LeanDirac/Zitterbewegung.lean#L88", report)
            self.assertIn("actions/runs/53165205455", report)
            self.assertIn("Verified current owner evidence (not LeanPool acceptance)", report)
            self.assertIn("LeanDirac/ZitterProjectiveCycle.lean#L44", report)
            self.assertNotIn("Unclassified goal", report)
            with patch.object(cli, "load", return_value=snapshot), redirect_stdout(StringIO()) as result:
                cli.main(["search", query, "--cached"])
            self.assertIn("Zitterbewegung", result.getvalue())
            self.assertIn("historical exact proof run", result.getvalue())
        self.assertFalse(index.historical_results("zitterbugged unrelated"))
        self.assertFalse(index.historical_results("gravitational lensing"))
        bad = dict(index.historical_results()[0])
        bad["sources"] = [dict(bad["sources"][0], rev="main")]
        with patch.dict(index.BOOK, {"historical_results": [bad]}):
            with self.assertRaisesRegex(ValueError, "Invalid historical source"):
                index.historical_results("zitterbug")

    def test_historical_dirac_restoration_routes_verified_owner_without_pool_acceptance(self):
        cases = {
            "phase harmony": ("DIRAC-PHASE-HARMONY", "c4b7a9c4b46dbf0ab0f199cc02bdef2f5e3bcf36", "44433415506"),
            "DIRAC-023": ("DIRAC-PHASE-HARMONY", "c4b7a9c4b46dbf0ab0f199cc02bdef2f5e3bcf36", "44433415506"),
            "longitudinal velocity variance": ("DIRAC-LONGITUDINAL-VARIANCE", "54ce7925832a1596adbbff6e1b65ac613c9dca96", "44447621484"),
            "DIRAC-025": ("DIRAC-LONGITUDINAL-VARIANCE", "54ce7925832a1596adbbff6e1b65ac613c9dca96", "44447621484"),
            "Thomas-Wigner rotation": ("DIRAC-THOMAS-WIGNER", "867004142ada3eec464d5bd3088d7313fdad1613", "44458942089"),
            "DIRAC-028": ("DIRAC-THOMAS-WIGNER", "867004142ada3eec464d5bd3088d7313fdad1613", "44458942089"),
            "coherent spatial transport": ("DIRAC-FINITE-PACKET-TRANSPORT", "5cc58423edf7697a9a60df6aac32bb28f9508427", "44968932489"),
            "DIRAC-020": ("DIRAC-FINITE-PACKET-TRANSPORT", "5cc58423edf7697a9a60df6aac32bb28f9508427", "44968932489"),
        }
        snapshot = dict(mode="local", projects={}, needs=[], rows=[])
        for goal, (name, revision, run) in cases.items():
            entries = index.historical_results(goal)
            self.assertEqual([e["id"] for e in entries], [name])
            report = before(snapshot, "NEW", goal)
            self.assertIn(revision, report)
            self.assertIn("actions/runs/" + run, report)
            self.assertIn("not automatically a current v40.5 or accepted LeanPool result", report)
            self.assertIn("Required next step", report)
            self.assertIn("Verified current owner evidence (not LeanPool acceptance)", report)
            self.assertIn("current LeanPool acceptance not yet verified", report)
            self.assertNotIn("Unclassified goal", report)
        thomas = before(snapshot, "NEW", "Thomas-Wigner")
        self.assertIn("github.com/gpartin/LeanLorentzInvariance/blob/912b5d8e186a1c8c1bc644643b2ea4b439b9c597/LeanLorentz/ThomasWigner.lean#L408", thomas)
        self.assertIn("github.com/gpartin/LeanLorentzInvariance/actions/runs/53166502650", thomas)
        self.assertNotIn("github.com/gpartin/LeanDiracDerivation/blob/912b5d8e", thomas)
        self.assertIn("abstract frames are not native action dynamics on every finite group", before(snapshot, "NEW", "DIRAC-020"))
        self.assertFalse(index.historical_results("ordinary finite periodic lattices"))

    def test_global_projected_impulse_curated_scope(self):
        name = "LightDeflection.Dynamic.Flyby.GlobalImpulse.globalImpulse"
        fact = index.BOOK["facts"][name]
        self.assertIn("deflection", index.topics("global projected impulse balance"))
        self.assertIn("deflection", index.topics("causal support projected impulse"))
        self.assertIn("telescopes the exact native transfer law", fact[0])
        self.assertIn("not total mechanical momentum", fact[1])
        self.assertIn("physical scattering-angle", fact[1])
        self.assertFalse(index.historical_results("global projected impulse balance"))

    def test_checkout_aliases_do_not_imply_duplicates(self):
        rows = [dict(name="theorem", id=i, kind="theorem", context="", project=n,
                     signature="theorem same : 123456789012345 = 123456789012345")
                for i, n in enumerate(["A", "B"])]
        self.assertEqual(index.duplicates(rows), [[0, 1]])
        with patch.dict(index.EXTRAS, {"B": {"owner": "A"}}):
            self.assertFalse(index.duplicates(rows))


if __name__ == "__main__":
    unittest.main()
