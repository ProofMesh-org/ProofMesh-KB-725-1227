import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("audit.py")
SPEC = importlib.util.spec_from_file_location("infra_u_audit", MODULE_PATH)
audit = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = audit
SPEC.loader.exec_module(audit)


SHA = "a" * 40


def fixture_project(project_id: str, source_roots: list, entry: str = "Demo.Main", *, eligible: bool = False) -> dict:
    return {
        "id": project_id,
        "label": project_id,
        "snapshot_state": "pr_snapshot",
        "snapshot_revision": "fixture",
        "source_repo": "fixture/demo",
        "entry_module": entry,
        "configs": [],
        "source_roots": source_roots,
        "boundaries": {},
        "nodes": {},
        "edges": [],
        "gaps": [],
        "cycles": [],
        "paths": {},
        "root_modules": [],
        "lean_version": "4.34.1",
        "mathlib_revision": SHA,
        "manifest_hash": SHA,
        "lakefile_hash": SHA,
        "manifest_error": None,
        "environment": {
            "environment_fingerprint": "known-fixture-env" if eligible else None,
            "environment_eligible": eligible,
            "environment_blockers": [] if eligible else ["fixture environment intentionally unknown"],
            "toolchain_repository_revision": SHA,
            "target_platform": "linux/x86_64/ubuntu-22.04" if eligible else None,
            "analysis_platform": "test-host",
            "build_options_hash": SHA if eligible else None,
        },
    }


class ImportGraphTests(unittest.TestCase):
    def make_sources(self, files: dict[str, str]) -> tuple[tempfile.TemporaryDirectory, audit.SourceRoot]:
        tmp = tempfile.TemporaryDirectory()
        root = Path(tmp.name)
        for relative, content in files.items():
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        return tmp, audit.SourceRoot("fixture", root, "fixture/demo", "fixture", "fixture", module_prefixes=("Demo",))

    def test_diamond_counts_bottom_once_and_lists_all_reverse_importers(self):
        tmp, root = self.make_sources({
            "Demo/Main.lean": "module\npublic import Demo.Left Demo.Right\nnamespace Demo\nend Demo\n",
            "Demo/Left.lean": "import Demo.Base\n",
            "Demo/Right.lean": "import Demo.Base\n",
            "Demo/Base.lean": "/- outer /- nested -/ comment -/\nnamespace Demo\nend Demo\n",
        })
        self.addCleanup(tmp.cleanup)
        project = fixture_project("diamond", [root])
        audit.parse_project_graph(project)
        report = audit.summarize([project], [], {"repo": "fixture/demo", "revision": "fixture"}, "fixture")
        self.assertEqual(len(project["nodes"]), 4)
        base = [n for n in project["nodes"].values() if n["module"] == "Demo.Base"]
        self.assertEqual(len(base), 1)
        self.assertEqual(base[0]["status"], "candidate")
        self.assertEqual({x["module"] for x in base[0]["reverse_importers"]}, {"Demo.Left", "Demo.Right"})
        self.assertEqual(report["projects"][0]["global_exclusive_count"], 4)
        main = next(n for n in project["nodes"].values() if n["module"] == "Demo.Main")
        self.assertEqual(main["imports"], ["Demo.Left", "Demo.Right"])
        self.assertEqual([t["visibility"] for t in main["import_targets"]], ["public", "public"])
        self.assertEqual(sum(edge["to"].endswith("|Demo.Base") for edge in project["edges"]), 2)

    def test_missing_import_retains_entry_path_and_returns_gap(self):
        tmp, root = self.make_sources({"Demo/Main.lean": "import Missing.Package.Module\n"})
        self.addCleanup(tmp.cleanup)
        project = fixture_project("missing", [root])
        audit.parse_project_graph(project)
        self.assertEqual(len(project["gaps"]), 1)
        self.assertEqual(project["gaps"][0]["path"], ["Demo.Main", "Missing.Package.Module"])
        self.assertIn("no source file", project["gaps"][0]["reason"])

    def test_cycle_marks_cycle_and_ancestors_incomplete(self):
        tmp, root = self.make_sources({
            "Demo/Main.lean": "import Demo.A\n",
            "Demo/A.lean": "import Demo.B\n",
            "Demo/B.lean": "import Demo.A\n",
        })
        self.addCleanup(tmp.cleanup)
        project = fixture_project("cycle", [root], eligible=True)
        audit.parse_project_graph(project)
        self.assertEqual(len(project["cycles"]), 1)
        self.assertTrue(project["cycles"][0][0].endswith("|Demo.A"))
        self.assertTrue(project["cycles"][0][-1].endswith("|Demo.A"))
        self.assertTrue(all(not node["closure_complete"] for node in project["nodes"].values()))
        self.assertTrue(all(node["input_fingerprint"] is None for node in project["nodes"].values()))

    def test_bare_import_is_a_parse_failure(self):
        tmp, root = self.make_sources({"Demo/Main.lean": "import\n"})
        self.addCleanup(tmp.cleanup)
        project = fixture_project("malformed", [root])
        audit.parse_project_graph(project)
        node = next(iter(project["nodes"].values()))
        self.assertEqual(node["status"], "failed")
        self.assertFalse(node["closure_complete"])
        self.assertIn("no module name", project["gaps"][0]["reason"])

    def test_same_name_different_source_is_ambiguous(self):
        first_tmp, first = self.make_sources({
            "Demo/Main.lean": "import Demo.Shared\n",
            "Demo/Shared.lean": "def value : Nat := 1\n",
        })
        second_tmp, second = self.make_sources({"Demo/Shared.lean": "def value : Nat := 2\n"})
        self.addCleanup(first_tmp.cleanup)
        self.addCleanup(second_tmp.cleanup)
        first.repo = "fixture/first"
        second.repo = "fixture/second"
        project = fixture_project("collision", [first, second])
        audit.parse_project_graph(project)
        conflict = next(g for g in project["gaps"] if g["import_module"] == "Demo.Shared")
        self.assertEqual(conflict["reason"], "same module name has multiple source identities")
        self.assertEqual({x["repo"] for x in conflict["candidates"]}, {"fixture/first", "fixture/second"})

    def test_two_jacobsthal_configs_keep_rows_and_deduplicate_solution_module(self):
        tmp, root = self.make_sources({"Demo/Main.lean": "import Demo.Base\n", "Demo/Base.lean": "def value : Nat := 1\n"})
        self.addCleanup(tmp.cleanup)
        project = fixture_project("jacobsthal", [root])
        audit.parse_project_graph(project)
        configs = [
            {"id": "Jacobsthal", "repo": "fixture/demo", "revision": "fixture", "module": "Demo.Base", "solution_module": "Demo.Base", "challenge_module": "ComparatorChallenges.Jacobsthal", "source_hash": "1", "source_path": "lean/ComparatorChallenges/Jacobsthal.json"},
            {"id": "JacobsthalImproved", "repo": "fixture/demo", "revision": "fixture", "module": "Demo.Base", "solution_module": "Demo.Base", "challenge_module": "ComparatorChallenges.JacobsthalImproved", "source_hash": "2", "source_path": "lean/ComparatorChallenges/JacobsthalImproved.json"},
        ]
        report = audit.summarize([project], configs, {"repo": "fixture/demo", "revision": "fixture"}, "fixture")
        self.assertEqual(report["configuration_count"], 2)
        self.assertEqual(report["projects"][0]["configuration_count"], 2)
        self.assertEqual(len([n for n in project["nodes"].values() if n["module"] == "Demo.Base"]), 1)
        self.assertEqual(project["nodes"][next(k for k, n in project["nodes"].items() if n["module"] == "Demo.Base")]["configuration_ids"], ["Jacobsthal", "JacobsthalImproved"])

    def test_known_exact_environment_can_be_candidate(self):
        tmp, root = self.make_sources({"Demo/Main.lean": "def value : Nat := 1\n"})
        self.addCleanup(tmp.cleanup)
        projects = [fixture_project("known-a", [root], eligible=True), fixture_project("known-b", [root], eligible=True)]
        for project in projects:
            audit.parse_project_graph(project)
        report = audit.summarize(projects, [], {"repo": "fixture/demo", "revision": "fixture"}, "fixture")
        self.assertEqual(report["reuse"]["candidate_module_reuse_count"], 1)
        self.assertEqual(report["reuse"]["module_classifications"][0]["category"], "reusable_candidate")

    def test_environment_key_uses_target_inputs_and_excludes_analysis_host(self):
        base = {
            "environment_eligible": True,
            "environment_blockers": [],
            "analysis_platform": "host-a",
            "lean_version": "4.34.1",
            "toolchain_repository_revision": "a" * 40,
            "mathlib_revision": "b" * 40,
            "manifest_hash": "c" * 64,
            "build_options_hash": "d" * 64,
            "target_platform": "linux/x86_64/ubuntu-22.04",
        }
        moved_host = {**base, "analysis_platform": "host-b/arm64"}
        other_lean_input = {**base, "toolchain_repository_revision": "e" * 40}
        self.assertEqual(audit.environment_key(base), audit.environment_key(moved_host))
        self.assertNotEqual(audit.environment_key(base), audit.environment_key(other_lean_input))

    def test_identical_unknown_environment_is_never_candidate(self):
        tmp, root = self.make_sources({"Demo/Main.lean": "def value : Nat := 1\n"})
        self.addCleanup(tmp.cleanup)
        projects = [fixture_project("unknown-a", [root]), fixture_project("unknown-b", [root])]
        for project in projects:
            audit.parse_project_graph(project)
        report = audit.summarize(projects, [], {"repo": "fixture/demo", "revision": "fixture"}, "fixture")
        self.assertEqual(report["reuse"]["candidate_module_reuse_count"], 0)
        self.assertEqual(report["reuse"]["module_classifications"][0]["category"], "environment_unknown")
        self.assertIsNone(projects[0]["environment"]["environment_fingerprint"])

    def test_different_nonempty_transitive_fingerprints_are_blocked(self):
        tmp, root = self.make_sources({"Demo/Main.lean": "def value : Nat := 1\n"})
        self.addCleanup(tmp.cleanup)
        projects = [fixture_project("input-a", [root], eligible=True), fixture_project("input-b", [root], eligible=True)]
        for project in projects:
            audit.parse_project_graph(project)
        for project, val in zip(projects, ("left-input", "right-input")):
            next(iter(project["nodes"].values()))["input_fingerprint"] = val
        report = audit.summarize(projects, [], {"repo": "fixture/demo", "revision": "fixture"}, "fixture")
        classification = report["reuse"]["module_classifications"][0]
        self.assertEqual(classification["category"], "same_source_environment_blocked")
        self.assertIn("transitive input fingerprints differ", classification["blockers"])

    def test_same_source_different_toolchain_is_not_reuse(self):
        tmp, root = self.make_sources({"Demo/Main.lean": "def value : Nat := 1\n"})
        self.addCleanup(tmp.cleanup)
        projects = []
        for project_id, lean_version in (("lean434", "4.34.1"), ("lean435", "4.35.0")):
            project = fixture_project(project_id, [root], eligible=True)
            project["lean_version"] = lean_version
            project["environment"]["environment_fingerprint"] = project_id
            audit.parse_project_graph(project)
            projects.append(project)
        report = audit.summarize(projects, [], {"repo": "fixture/demo", "revision": "fixture"}, "fixture")
        categories = [x["category"] for x in report["reuse"]["module_classifications"]]
        self.assertIn("same_source_different_toolchain", categories)
        self.assertEqual(report["reuse"]["candidate_module_reuse_count"], 0)

    def test_jsonl_writer_keeps_unknown_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "deps.jsonl"
            row = {"schema_version": 1, "repo": "fixture/demo", "revision": "fixture", "module": "Demo.Main", "status": "candidate", "checks": [], "imports": [], "source_hash": None, "lean_version": None, "mathlib_revision": None, "manifest_hash": None, "future_extension": {"opaque": True}}
            audit.write_jsonl(path, [row])
            parsed = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(parsed["future_extension"], {"opaque": True})


class AnalyzerCliTests(unittest.TestCase):
    def make_git_fixture(self, *, missing_import: bool = False, config_dir: bool = True, invalid_manifest: bool = False) -> tuple[tempfile.TemporaryDirectory, Path, dict, str]:
        tmp = tempfile.TemporaryDirectory()
        root = Path(tmp.name) / "repo"
        root.mkdir()
        project_dir = root / "tools" / "demo"
        wrapper = project_dir / "Demo" / "Main.lean"
        wrapper.parent.mkdir(parents=True)
        wrapper.write_text("import Demo.Missing\n" if missing_import else "import Demo.Base\n", encoding="utf-8")
        (wrapper.parent / "Base.lean").write_text("def value : Nat := 1\n", encoding="utf-8")
        project_dir.joinpath("lean-toolchain").write_text("leanprover/lean4:v4.34.1\n", encoding="utf-8")
        manifest = {"version": "1.2.0", "packagesDir": ".lake/packages", "packages": [{"type": "git", "url": "https://github.com/leanprover-community/mathlib4.git", "rev": SHA, "name": "mathlib"}]}
        project_dir.joinpath("lake-manifest.json").write_text("not valid json\n" if invalid_manifest else json.dumps(manifest), encoding="utf-8")
        project_dir.joinpath("lakefile.toml").write_text("name = \"demo\"\n\n[[lean_lib]]\nname = \"Demo\"\n", encoding="utf-8")
        (root / ".github" / "workflows").mkdir(parents=True)
        (root / ".github" / "workflows" / "demo.yml").write_text("name: demo\njobs:\n  check:\n    runs-on: ubuntu-22.04\n", encoding="utf-8")
        lean_root = root / "lean"
        if config_dir:
            config_dir_path = lean_root / "ComparatorChallenges"
            config_dir_path.mkdir(parents=True)
            (config_dir_path / "Demo.json").write_text(json.dumps({"challenge_module": "Demo.Goal", "solution_module": "Demo.Base"}), encoding="utf-8")
        lean_root.mkdir(exist_ok=True)
        (lean_root / "lean-toolchain").write_text("leanprover/lean4:v4.34.1\n", encoding="utf-8")
        (lean_root / "lake-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        subprocess.run(["git", "-C", str(root), "add", "."], check=True)
        subprocess.run(["git", "-C", str(root), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "fixture"], check=True)
        checkout = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], check=True, text=True, capture_output=True).stdout.strip()
        spec = {
            "schema_version": 1,
            "fixture": True,
            "inventory_cutoff_utc": "fixture",
            "upstream": {"repo": "fixture/demo", "revision": "fixture", "checkout_revision": checkout, "root_alias": "repo", "module_root": "lean", "license": "fixture"},
            "projects": [{
                "id": "fixture-demo", "label": "fixture Demo", "snapshot_state": "pr_snapshot",
                "snapshot_root": "repo", "snapshot_revision": "fixture", "checkout_revision": checkout,
                "fixture": True, "project_path": "tools/demo", "entry_module": "Demo.Main", "source_repo": "fixture/demo",
                "toolchain_repository_revision": SHA, "workflow_path": ".github/workflows/demo.yml",
            }],
        }
        spec_path = Path(tmp.name) / "projects.json"
        spec_path.write_text(json.dumps(spec), encoding="utf-8")
        return tmp, root, spec, checkout

    def call_cli(self, root: Path, spec_path: Path, out: Path, *flags: str) -> subprocess.CompletedProcess:
        return subprocess.run([
            sys.executable, str(MODULE_PATH), "analyze", "--spec", str(spec_path), "--root", f"repo={root}",
            "--out", str(out), *flags,
        ], text=True, capture_output=True)

    def test_cli_real_entry_positive_fixture_and_v1_rows(self):
        tmp, root, spec, _ = self.make_git_fixture()
        self.addCleanup(tmp.cleanup)
        out = Path(tmp.name) / "out"
        result = self.call_cli(root, Path(tmp.name) / "projects.json", out, "--allow-fixture")
        self.assertEqual(result.returncode, 0, result.stderr)
        for filename in ("deps.jsonl", "gaps.jsonl", "configurations.jsonl", "edges.jsonl"):
            self.assertTrue((out / filename).is_file())
        dep = json.loads((out / "deps.jsonl").read_text().splitlines()[0])
        self.assertEqual((dep["repo"], dep["revision"]), ("fixture/demo", "fixture"))
        self.assertEqual(dep["status"], "candidate")
        config = json.loads((out / "configurations.jsonl").read_text().splitlines()[0])
        self.assertEqual((config["repo"], config["revision"]), ("fixture/demo", "fixture"))

    def test_cli_wrong_checkout_revision_fails(self):
        tmp, root, spec, _ = self.make_git_fixture()
        self.addCleanup(tmp.cleanup)
        spec["projects"][0]["checkout_revision"] = "b" * 40
        spec_path = Path(tmp.name) / "wrong.json"
        spec_path.write_text(json.dumps(spec), encoding="utf-8")
        result = self.call_cli(root, spec_path, Path(tmp.name) / "out", "--allow-fixture")
        self.assertEqual(result.returncode, 2)
        self.assertTrue("conflicting frozen revisions" in result.stderr or "does not match frozen revision" in result.stderr)

    def test_cli_invalid_manifest_fails(self):
        tmp, root, _, _ = self.make_git_fixture(invalid_manifest=True)
        self.addCleanup(tmp.cleanup)
        result = self.call_cli(root, Path(tmp.name) / "projects.json", Path(tmp.name) / "out", "--allow-fixture")
        self.assertEqual(result.returncode, 2)
        self.assertIn("invalid Lake manifest", result.stderr)

    def test_cli_dirty_checkout_fails(self):
        tmp, root, _, _ = self.make_git_fixture()
        self.addCleanup(tmp.cleanup)
        (root / "tools" / "demo" / "Demo" / "Main.lean").write_text("def changed : Nat := 0\n", encoding="utf-8")
        result = self.call_cli(root, Path(tmp.name) / "projects.json", Path(tmp.name) / "out", "--allow-fixture")
        self.assertEqual(result.returncode, 2)
        self.assertIn("dirty checkout", result.stderr)

    def test_cli_strict_returns_nonzero_for_missing_import(self):
        tmp, root, _, _ = self.make_git_fixture(missing_import=True)
        self.addCleanup(tmp.cleanup)
        result = self.call_cli(root, Path(tmp.name) / "projects.json", Path(tmp.name) / "out", "--allow-fixture", "--strict")
        self.assertEqual(result.returncode, 2)
        self.assertIn("no source file", (Path(tmp.name) / "out" / "gaps.jsonl").read_text())

    def test_cli_missing_upstream_config_directory_is_error(self):
        tmp, root, _, _ = self.make_git_fixture(config_dir=False)
        self.addCleanup(tmp.cleanup)
        result = self.call_cli(root, Path(tmp.name) / "projects.json", Path(tmp.name) / "out", "--allow-fixture")
        self.assertEqual(result.returncode, 2)
        self.assertIn("configuration directory missing", result.stderr)


if __name__ == "__main__":
    unittest.main()
