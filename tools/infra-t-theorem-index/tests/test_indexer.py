from __future__ import annotations

import importlib.util
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("theorem_indexer", ROOT / "indexer.py")
indexer = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(indexer)


FIXTURE_ROOT = ROOT / "tests" / "fixture" / "lean"


class SourceScanTests(unittest.TestCase):
    def test_comments_strings_multiline_namespaces_and_visibility(self) -> None:
        source = '''
-- theorem False.comment : False
/- theorem False.block : False
   /- def False.nested : Nat := 0 -/
-/
namespace Alpha
theorem same
    (n : Nat) : n = n := by rfl
theorem endpointDoesNotCloseNamespace : True := by
  let endpointValue := 1
  trivial
theorem afterEndpoint : True := by trivial
private theorem hidden : True := by trivial
def text := "theorem Also.fake : False"
end Alpha
namespace Beta
theorem same : True := by trivial
end Beta
namespace Gamma
noncomputable section
@[simp] public theorem tagged : True := by trivial
theorem Nested.dotted : True := by trivial
theorem polymorphic.{u, v} {α : Sort u} {β : Sort v} : α → β → β := fun _ b => b
end
theorem afterSection : True := by trivial
end Gamma
namespace Delta
section
namespace Nested.Inner
theorem beforePartialEnd : True := by trivial
end Inner
theorem afterPartialEnd : True := by trivial
end
end Delta
namespace Epsilon
namespace Outer.Inner
theorem beforeFullEnd : True := by trivial
end Outer.Inner
theorem afterFullEnd : True := by trivial
theorem _root_.absoluteName : True := by trivial
end Epsilon
namespace Zeta
section outer
section inner
namespace Nested.Deep
theorem nestedScope : True := by trivial
end Nested.Deep
end inner
end outer
theorem afterNestedScopes : True := by trivial
end Zeta
'''
        rows, imports = indexer.scan_source_text(source, "Demo.File", "OAI/Demo/File.lean", "0" * 64)
        named = {row["name"]: row for row in rows if row["name"]}
        self.assertEqual(set(named), {
            "Alpha.same", "Alpha.endpointDoesNotCloseNamespace", "Alpha.afterEndpoint",
            "Alpha.text", "Beta.same", "Gamma.tagged",
            "Gamma.Nested.dotted", "Gamma.polymorphic", "Gamma.afterSection",
            "Delta.Nested.Inner.beforePartialEnd", "Delta.Nested.afterPartialEnd",
            "Epsilon.Outer.Inner.beforeFullEnd", "Epsilon.afterFullEnd", "absoluteName",
            "Zeta.Nested.Deep.nestedScope", "Zeta.afterNestedScopes",
        })
        self.assertTrue(named["Alpha.same"]["line"] > 0)
        private = next(row for row in rows if row["short_name"] == "hidden")
        self.assertIsNone(private["name"])
        self.assertEqual(private["visibility"], "private")
        self.assertFalse(any("comment" in str(row.get("short_name")) or "fake" in str(row.get("name")) for row in rows))
        self.assertEqual(imports, [])

    def test_nested_comments_and_import_tokens(self) -> None:
        masked = indexer.strip_comments_and_strings('''
import Demo.Core Demo.More
/- import Fake.Module
   /- def fake := 1 -/
-/
def real := "import Fake.Text"
''')
        self.assertEqual(indexer.source_imports(masked), ["Demo.Core", "Demo.More"])

    def test_tsum_apostrophe_is_not_a_character_literal(self) -> None:
        source = (
            "namespace Alpha\n"
            "theorem total : True := by\n  let _sum := ∑' n, n\n  trivial\n"
            "theorem afterTsum : True := by trivial\n"
            "end Alpha\n"
        )
        masked = indexer.strip_comments_and_strings(source)
        self.assertIn("∑' n, n", masked)
        self.assertIn("theorem total", masked)
        self.assertNotIn("'x'", indexer.strip_comments_and_strings("def ch := 'x'\n"))
        rows, _ = indexer.scan_source_text(source, "Demo.Tsum", "OAI/Demo/Tsum.lean", "0" * 64)
        self.assertEqual({row["name"] for row in rows}, {"Alpha.total", "Alpha.afterTsum"})


class OutputTests(unittest.TestCase):
    def test_no_cache_does_not_read_or_write_local_state(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            temp_root = Path(temp) / "lean"
            (temp_root / "OAI").mkdir(parents=True)
            (temp_root / "OAI" / "Entry.lean").write_text(
                "namespace OAI.Demo\npublic theorem one : True := by trivial\nend OAI.Demo\n",
                encoding="utf-8")
            out = Path(temp) / "out"
            args = indexer.parser().parse_args([
                "scan", "--source-root", str(temp_root), "--output-dir", str(out),
                "--repo", "fixture/demo", "--revision", "fixture", "--no-cache",
            ])
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(indexer.run_scan(args), 0)
            coverage = json.loads((out / "coverage.json").read_text(encoding="utf-8"))
            self.assertFalse(coverage["incremental_cache_enabled"])
            self.assertEqual(coverage["incremental_cache_hits"], 0)
            self.assertFalse((out / ".cache.json").exists())
            rows = indexer.read_jsonl(out / "candidates.jsonl")
            self.assertEqual([row["name"] for row in rows], ["OAI.Demo.one"])

    def test_repeat_is_deterministic_and_deleted_inputs_are_removed(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            temp_root = Path(temp) / "lean"
            (temp_root / "OAI").mkdir(parents=True)
            (temp_root / "docs").mkdir()
            (temp_root / "ComparatorChallenges").mkdir()
            (temp_root / "OAI" / "A.lean").write_text("namespace A\ntheorem one : True := by trivial\nend A\n", encoding="utf-8")
            (temp_root / "OAI" / "B.lean").write_text("namespace B\ntheorem two : True := by trivial\nend B\n", encoding="utf-8")
            (temp_root / "formalization.yaml").write_text("version: v1\n", encoding="utf-8")
            out = Path(temp) / "out"

            def scan() -> None:
                ns = indexer.parser().parse_args(["scan", "--source-root", str(temp_root), "--output-dir", str(out),
                                                  "--repo", "fixture/demo", "--revision", "fixture"])
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(indexer.run_scan(ns), 0)

            scan()
            first = (out / "candidates.jsonl").read_text(encoding="utf-8")
            scan()
            second = (out / "candidates.jsonl").read_text(encoding="utf-8")
            self.assertEqual(first, second)
            self.assertEqual(json.loads((out / "coverage.json").read_text(encoding="utf-8"))["incremental_cache_hits"], 2)
            state_path = out / ".cache.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            state["repo"] = "openai/math"
            state_path.write_text(json.dumps(state), encoding="utf-8")
            scan()
            self.assertEqual(json.loads((out / "coverage.json").read_text(encoding="utf-8"))["incremental_cache_hits"], 0)
            (temp_root / "OAI" / "B.lean").unlink()
            scan()
            rows = indexer.read_jsonl(out / "candidates.jsonl")
            self.assertEqual([row["name"] for row in rows], ["A.one"])
            self.assertFalse(any(row.get("source_path") == "OAI/B.lean" for row in rows))

    def test_missing_module_and_missing_oai_import_are_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            temp_root = Path(temp) / "lean"
            (temp_root / "OAI").mkdir(parents=True)
            (temp_root / "OAI" / "Entry.lean").write_text("import OAI.NotPresent\n", encoding="utf-8")
            out = Path(temp) / "out"
            args = indexer.parser().parse_args([
                "scan", "--source-root", str(temp_root), "--output-dir", str(out),
                "--repo", "fixture/demo", "--revision", "fixture", "--module", "OAI.Entry",
            ])
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(indexer.run_scan(args), 1)
            errors = indexer.read_jsonl(out / "errors.jsonl")
            self.assertTrue(any(row["kind"] == "missing_import_module" and row["module"] == "OAI.NotPresent"
                                for row in errors), errors)

            missing_args = indexer.parser().parse_args([
                "scan", "--source-root", str(temp_root), "--output-dir", str(out),
                "--repo", "fixture/demo", "--revision", "fixture", "--module", "OAI.Absent",
            ])
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(indexer.run_scan(missing_args), 1)
            errors = indexer.read_jsonl(out / "errors.jsonl")
            self.assertTrue(any(row["kind"] == "missing_module" and row["module"] == "OAI.Absent"
                                for row in errors), errors)

    def test_exact_name_requests_report_partial_misses_and_private_names(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            temp_root = Path(temp) / "lean"
            (temp_root / "OAI").mkdir(parents=True)
            (temp_root / "OAI" / "Entry.lean").write_text(
                "namespace Demo\ntheorem visible : True := by trivial\n"
                "private theorem hidden : True := by trivial\nend Demo\n", encoding="utf-8")
            project = Path(temp) / "project"
            project.mkdir()
            out = Path(temp) / "out"
            args = indexer.parser().parse_args([
                "scan", "--source-root", str(temp_root), "--output-dir", str(out),
                "--repo", "fixture/demo", "--revision", "fixture", "--module", "OAI.Entry",
                "--name", "Demo.visible", "--name", "missing", "--name", "Demo.hidden",
                "--mode", "exact", "--project-dir", str(project),
            ])
            result = ({"Demo.visible": {"name": "Demo.visible", "module": "OAI.Entry",
                                        "signature": "True", "axioms": []}}, [], "loaded", 0)
            with patch.object(indexer, "exact_probe", return_value=result), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(indexer.run_scan(args), 1)
            errors = indexer.read_jsonl(out / "errors.jsonl")
            self.assertTrue(any(row["kind"] == "requested_name_not_found" and row["name"] == "missing"
                                for row in errors), errors)
            self.assertTrue(any(row["kind"] == "private_name_not_exported" and
                                row["requested_name"] == "Demo.hidden" for row in errors), errors)
            coverage = json.loads((out / "coverage.json").read_text(encoding="utf-8"))
            self.assertEqual(coverage["exact_requested_names"], 3)
            self.assertEqual(coverage["exact_unmatched_name_requests"], 2)
            self.assertAlmostEqual(coverage["exact_declaration_coverage"], 1 / 3)

    def test_query_streams_and_prefers_exact_record_for_same_identity(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            index_path = Path(temp) / "index.jsonl"
            candidates_path = Path(temp) / "candidates.jsonl"
            indexed = {"repo": "fixture/demo", "revision": "fixture", "module": "OAI.Entry",
                     "name": "Demo.one", "import_module": "OAI.Entry", "source_path": "OAI/Entry.lean",
                     "status": "candidate", "extra": "preserved"}
            candidate = {**indexed, "extra": "candidate copy"}
            other = {**candidate, "name": "Demo.two", "source_path": "OAI/Other.lean"}
            index_path.write_text(indexer.json_line(indexed) + "\n", encoding="utf-8")
            candidates_path.write_text(indexer.json_line(candidate) + "\n" + indexer.json_line(other) + "\n",
                                       encoding="utf-8")
            args = indexer.parser().parse_args([
                "query", "--index", str(index_path), "--candidates", str(candidates_path), "--name", "one",
            ])
            output = io.StringIO()
            with patch.object(indexer, "read_jsonl", side_effect=AssertionError("query must stream")), \
                 contextlib.redirect_stdout(output):
                self.assertEqual(indexer.run_query(args), 0)
            rows = [json.loads(line) for line in output.getvalue().splitlines()]
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["status"], "candidate")
            self.assertEqual(rows[0]["extra"], "preserved")

    def test_challenge_and_docs_map_to_shared_entry(self) -> None:
        configs, _, errors = indexer.load_metadata(FIXTURE_ROOT)
        self.assertFalse([row for row in errors if row["kind"] != "metadata_summary"])
        self.assertEqual(configs["ComparatorChallenges/First.json"]["solution_module"], "OAI.Demo.Main")
        self.assertEqual(configs["ComparatorChallenges/First.json"]["_families"], ["021"])
        self.assertEqual(configs["ComparatorChallenges/Second.json"]["_families"], ["021"])


if __name__ == "__main__":
    unittest.main()
