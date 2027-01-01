from __future__ import annotations

import copy
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import search  # noqa: E402
import check_from_search  # noqa: E402
import extract_sample  # noqa: E402
import validate_lean_log  # noqa: E402


class SearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.index_path = ROOT / "examples" / "index.jsonl"
        cls.annotation_path = ROOT / "examples" / "annotations.jsonl"
        cls.rows = search.read_jsonl(str(cls.index_path), index=True)
        cls.annotations = search.read_annotations(str(cls.annotation_path))

    def test_exact_name_is_exact_and_cross_version_rows_survive(self) -> None:
        row = self.rows[0]
        duplicate_name = copy.deepcopy(row)
        duplicate_name["repo"] = "another/math"
        duplicate_name["revision"] = "b" * 40
        records = [row, duplicate_name]
        found, _ = search.search_records(records, {}, row["name"])
        self.assertEqual({item["repo"] for item in found}, {"openai/math", "another/math"})
        found, _ = search.search_records(self.rows, self.annotations, row["name"] + "'")
        self.assertEqual(found, [])
        found, _ = search.search_records(self.rows, self.annotations, row["name"].lower())
        self.assertEqual(found, [])

    def test_short_module_prefix_and_single_keyword(self) -> None:
        found, _ = search.search_records(self.rows, self.annotations, "OAI")
        self.assertEqual(len(found), 3)
        found, _ = search.search_records(self.rows, self.annotations, "Jacobsthal")
        self.assertEqual({item["name"] for item in found}, {self.rows[0]["name"], self.rows[1]["name"]})

    def test_zero_token_query_returns_no_candidates(self) -> None:
        found, blocked = search.search_records(self.rows, self.annotations, "???")
        self.assertEqual(found, [])
        self.assertEqual(blocked, [])

    def test_module_prefix_filters_by_full_record_key(self) -> None:
        other_version = copy.deepcopy(self.rows[0])
        other_version["revision"] = "c" * 40
        other_version["module"] = "OAI.NumberTheory.Other"
        other_version["import_module"] = "OAI.NumberTheory.Other"
        found, _ = search.search_records([self.rows[0], other_version], {}, "OAI.NumberTheory.Jacobsthal")
        self.assertEqual([(item["repo"], item["revision"]) for item in found], [(self.rows[0]["repo"], self.rows[0]["revision"])])
        found, _ = search.search_records([self.rows[0], other_version], {}, self.rows[0]["name"])
        self.assertEqual({item["revision"] for item in found}, {self.rows[0]["revision"], other_version["revision"]})

    def test_fixed_and_variable_offset_quantifiers_are_distinguished(self) -> None:
        fixed, fixed_guard = search.search_records(
            self.rows, self.annotations, "one fixed offset works for every signed starting point"
        )
        variable, _ = search.search_records(
            self.rows, self.annotations, "variable offset chosen for each modulus and signed start"
        )
        self.assertEqual(fixed, [])
        self.assertTrue(any(item["intent"] == "fixed_offset_for_all_starts" for item in fixed_guard))
        self.assertEqual({item["name"] for item in variable}, {self.rows[0]["name"], self.rows[1]["name"]})

    def test_forward_goldbach_does_not_return_inverse_goldbach(self) -> None:
        found, blocked = search.search_records(
            self.rows, self.annotations, "每个大偶数是两个素数之和"
        )
        self.assertEqual(found, [])
        self.assertIn(self.rows[2]["name"], {item["name"] for item in blocked})

    def test_unknown_fields_are_preserved_and_missing_analysis_is_unknown(self) -> None:
        row = copy.deepcopy(self.rows[0])
        row["type"] = "opaque upstream type field"
        row["declaration"] = "opaque upstream declaration field"
        found, _ = search.search_records([row], {}, row["name"])
        self.assertEqual(found[0]["type"], "opaque upstream type field")
        self.assertEqual(found[0]["declaration"], "opaque upstream declaration field")
        self.assertIsNone(found[0]["_v_search"]["type_analysis"])
        self.assertEqual(found[0]["_v_search"]["type"], row["signature"])

    def test_search_extension_does_not_overwrite_unknown_extension_field(self) -> None:
        row = copy.deepcopy(self.rows[0])
        row["_v_search"] = {"owner_field": "keep"}
        found, _ = search.search_records([row], {}, row["name"])
        self.assertEqual(found[0]["_v_search"], {"owner_field": "keep"})
        self.assertIn("_v_search_result", found[0])

    def test_downstream_status_requires_success_and_evidence(self) -> None:
        row = copy.deepcopy(self.rows[0])
        row["status"] = "verified"
        row["checks"] = [{"step": "downstream #check", "status": "failed", "evidence": "error"}]
        found, _ = search.search_records([row], {}, row["name"])
        self.assertEqual(found[0]["_v_search"]["downstream_compilation"]["status"], "unknown")
        row["checks"] = [{"step": "downstream #check", "status": "passed", "evidence": "Lean printed declaration"}]
        found, _ = search.search_records([row], {}, row["name"])
        self.assertEqual(found[0]["_v_search"]["downstream_compilation"]["status"], "verified")

    def test_schema_rejects_float_version_and_verified_fixture(self) -> None:
        row = copy.deepcopy(self.rows[0])
        row["schema_version"] = 1.0
        with self.assertRaises(ValueError):
            search.validate_index_row(row, "sample", 1)
        row = copy.deepcopy(self.rows[0])
        row.update(repo="fixture/demo", revision="fixture", status="verified", checks=[{"step": "x"}])
        with self.assertRaises(ValueError):
            search.validate_index_row(row, "sample", 1)

    def test_search_output_refuses_existing_hardlink(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            source = temp / "index.jsonl"
            source.write_bytes(self.index_path.read_bytes())
            alias = temp / "index-hardlink.jsonl"
            os.link(source, alias)
            original = source.read_bytes()
            result = search.main(
                ["Jacobsthal", "--index", str(source), "--output", str(alias)]
            )
            self.assertEqual(result, 2)
            self.assertEqual(source.read_bytes(), original)
            self.assertEqual(alias.read_bytes(), original)

    def test_stdin_output_cannot_overwrite_existing_index_path(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "index.jsonl"
            path.write_bytes(self.index_path.read_bytes())
            original = path.read_bytes()
            with patch("sys.stdin", io.StringIO(original.decode("utf-8"))):
                result = search.main(["Jacobsthal", "--index", "-", "--output", str(path)])
            self.assertEqual(result, 2)
            self.assertEqual(path.read_bytes(), original)

    def test_check_generator_rejects_mixed_versions_for_same_name(self) -> None:
        first = copy.deepcopy(self.rows[0])
        second = copy.deepcopy(first)
        second["revision"] = "d" * 40
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            search_path = temp / "search.jsonl"
            output_path = temp / "Check.generated.lean"
            search_path.write_text(
                json.dumps(first, ensure_ascii=False) + "\n" + json.dumps(second, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            with patch("sys.argv", ["check_from_search.py", "--search", str(search_path), "--output", str(output_path)]):
                result = check_from_search.main()
            self.assertEqual(result, 2)
            self.assertFalse(output_path.exists())

    def test_lean_log_requires_a_real_check_line_and_nonempty_search(self) -> None:
        row = copy.deepcopy(self.rows[0])
        row["axioms"] = ["propext", "Classical.choice", "Quot.sound"]
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            search_path = temp / "search.jsonl"
            log_path = temp / "lean.log"
            search_path.write_text(json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8")
            log_path.write_text(
                f"'{row['name']}' depends on axioms: [propext, Classical.choice, Quot.sound]\n",
                encoding="utf-8",
            )
            with patch("sys.argv", ["validate_lean_log.py", "--search", str(search_path), "--log", str(log_path)]):
                self.assertEqual(validate_lean_log.main(), 2)
            log_path.write_text(
                f"{row['name']} : Nat\n"
                f"'{row['name']}' depends on axioms: [propext, Classical.choice, Quot.sound]\n",
                encoding="utf-8",
            )
            with patch("sys.argv", ["validate_lean_log.py", "--search", str(search_path), "--log", str(log_path)]):
                self.assertEqual(validate_lean_log.main(), 2)
            log_path.write_text(
                f"{row['name']} : {row['signature']}\n"
                f"'{row['name']}' depends on axioms: [propext, Classical.choice, Quot.sound]\n",
                encoding="utf-8",
            )
            with patch("sys.argv", ["validate_lean_log.py", "--search", str(search_path), "--log", str(log_path)]):
                self.assertEqual(validate_lean_log.main(), 0)
            log_path.write_text(
                f"{row['name']} : {row['signature']}\nerror: unknown identifier\n"
                f"'{row['name']}' depends on axioms: [propext, Classical.choice, Quot.sound]\n",
                encoding="utf-8",
            )
            with patch("sys.argv", ["validate_lean_log.py", "--search", str(search_path), "--log", str(log_path)]):
                self.assertEqual(validate_lean_log.main(), 2)
            search_path.write_text("", encoding="utf-8")
            log_path.write_text("", encoding="utf-8")
            with patch("sys.argv", ["validate_lean_log.py", "--search", str(search_path), "--log", str(log_path)]):
                self.assertEqual(validate_lean_log.main(), 2)

    def test_upstream_extractor_checks_the_pinned_source_type(self) -> None:
        full_name = "OAI.Erdos970.Erdos970Final.erdos_970_quadratic"
        source_rel = "lean/OAI/NumberTheory/Jacobsthal/Conclusions/QuadraticBound.lean"
        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / source_rel
            source.parent.mkdir(parents=True)
            source.write_text(
                "namespace OAI\nnamespace Erdos970\nnamespace Erdos970Final\n"
                "theorem erdos_970_quadratic : NumberTheoryLean.Targets.JacobsthalQuadratic := by\n"
                "  trivial\nend Erdos970Final\nend Erdos970\nend OAI\n",
                encoding="utf-8",
            )
            self.assertEqual(
                extract_sample.find_declaration(Path(temp_dir), full_name, source_rel),
                (
                    source_rel,
                    "OAI.NumberTheory.Jacobsthal.Conclusions.QuadraticBound",
                    "OAI.Erdos970.NumberTheoryLean.Targets.JacobsthalQuadratic",
                ),
            )
            source.write_text(
                source.read_text(encoding="utf-8").replace(
                    "NumberTheoryLean.Targets.JacobsthalQuadratic", "NumberTheoryLean.Targets.Wrong"
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "source type .* changed"):
                extract_sample.find_declaration(Path(temp_dir), full_name, source_rel)

    def test_upstream_extractor_does_not_verify_bad_lean_log(self) -> None:
        name = "OAI.Erdos970.Erdos970Final.erdos_970_quadratic"
        with tempfile.TemporaryDirectory() as temp_dir:
            log = Path(temp_dir) / "lean.log"
            log.write_text(
                f"{name} : Nat\n'{name}' depends on axioms: [propext]\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "#check type .* differs from source"):
                extract_sample.read_lean_evidence(log)
            log.write_text(
                f"{name} : {extract_sample.SIGNATURE_ALIASES[name]}\nerror: unknown identifier\n"
                f"'{name}' depends on axioms: [propext]\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "Lean log contains an error diagnostic"):
                extract_sample.read_lean_evidence(log)


if __name__ == "__main__":
    unittest.main()
