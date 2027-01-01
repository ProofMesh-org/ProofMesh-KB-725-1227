from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("theorem_index_audit", ROOT / "audit_legacy_errors.py")
audit = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(audit)


class LegacyAuditTests(unittest.TestCase):
    def test_retains_import_and_out_of_scope_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "lean"
            (root / "OAI/Geometry/PlaneColoring/Band").mkdir(parents=True)
            (root / "OAI/Geometry/PlaneColoring/Parity/Verified").mkdir(parents=True)
            (root / "ComparatorChallenges/Hodge").mkdir(parents=True)
            (root / "scripts/plane-coloring/driver").mkdir(parents=True)
            (root / "OAI/Geometry/PlaneColoring/Band/Certificate.lean").write_text(
                "public import OAI.Geometry.PlaneColoring.Band.CertificateData\n", encoding="utf-8")
            (root / "OAI/Entry.lean").write_text("import OAI.Target\n", encoding="utf-8")
            target_source = "namespace OAI.Target\ntheorem foo : True := by trivial\nend OAI.Target\n"
            (root / "OAI/Target.lean").write_text(target_source, encoding="utf-8")
            (root / "OAI/Geometry/PlaneColoring/Parity/Verified.lean").write_text(
                "import OAI.Geometry.PlaneColoring.Parity.Verified.Jobs\n", encoding="utf-8")
            (root / "OAI/Geometry/PlaneColoring/Parity/Verified/Setup.lean").write_text(
                "#finite_model_setup Circuit.Rules => Circuit.Query from \\\"FiniteModel/Parity\\\"\n",
                encoding="utf-8")
            (root / "ComparatorChallenges/Hodge/Solution.lean").write_text(
                "theorem HodgeCM.conjecture : True := by trivial\n", encoding="utf-8")
            (root / "scripts/plane-coloring/driver/relation_modules.py").write_text(
                '"band": ("Band.CertificateData", "Band"),\n'
                'namespace = f"{PLANE}.{suffix}"\n'
                'check(namespace, [equations], "scalar")\n', encoding="utf-8")
            (root / "scripts/plane-coloring/driver/modules.py").write_text(
                "path = source.joinpath(*parts).with_suffix(\".lean\")\n", encoding="utf-8")
            (root / "scripts/plane-coloring/driver/finite_modules.py").write_text(
                '"parity": ("Parity", "Parity.Verified"),\n'
                'namespace = f"{PLANE}.{namespace}"\n'
                'setup = f"{namespace}.Setup"\n'
                'write_module(source, f"{namespace}.Jobs", imports or [setup])\n',
                encoding="utf-8")
            (root / "scripts/plane-coloring/build.py").write_text(
                "from driver.relation_modules import generate\n"
                "from driver.finite_modules import generate\n"
                'generate(family, build / "certs", result / "lean")\n', encoding="utf-8")
            (root / "scripts/plane-coloring/README.md").write_text(
                "these files under `.lake/build/plane-coloring`.\n"
                "`lake build planeColoringCertificates`.\n"
                "A `lake clean` removes the generated sources.\n",
                encoding="utf-8")
            (root / ".gitignore").write_text(".lake/\n", encoding="utf-8")

            baseline = Path(temp) / "baseline.jsonl"
            candidates = Path(temp) / "candidates.jsonl"
            current_errors = Path(temp) / "current-errors.jsonl"
            coverage = Path(temp) / "coverage.json"
            output = Path(temp) / "audit.jsonl"
            baseline_rows = [
                {"kind": "config_declaration_not_scanned", "name": "OAI.Target.foo",
                 "solution_module": "OAI.Entry", "config": "ComparatorChallenges/Demo.json"},
                {"kind": "formalization_declaration_not_scanned", "name": "HodgeCM.conjecture",
                 "file": "ComparatorChallenges/Hodge/Solution.lean", "config": None},
                {"kind": "missing_import_module", "module": "OAI.Geometry.PlaneColoring.Band.CertificateData",
                 "imported_by": "OAI.Geometry.PlaneColoring.Band.Certificate",
                 "expected_path": "OAI/Geometry/PlaneColoring/Band/CertificateData.lean"},
                {"kind": "missing_import_module", "module": "OAI.Geometry.PlaneColoring.Parity.Verified.Jobs",
                 "imported_by": "OAI.Geometry.PlaneColoring.Parity.Verified",
                 "expected_path": "OAI/Geometry/PlaneColoring/Parity/Verified/Jobs.lean"},
            ]
            baseline.write_text("".join(json.dumps(row) + "\n" for row in baseline_rows), encoding="utf-8")
            candidate = {"repo": "openai/math", "revision": "a2bbc6fd79ca59f967fa6599169d1e688ca75185",
                         "name": "OAI.Target.foo", "module": "OAI.Target", "import_module": "OAI.Entry",
                         "source_path": "OAI/Target.lean", "source_hash": hashlib.sha256(
                             target_source.encode("utf-8")).hexdigest(), "short_name": "foo"}
            candidates.write_text(json.dumps(candidate) + "\n", encoding="utf-8")
            current_errors.write_text("".join(json.dumps(row) + "\n" for row in baseline_rows), encoding="utf-8")
            coverage.write_text(json.dumps({"repo": "openai/math", "revision":
                "a2bbc6fd79ca59f967fa6599169d1e688ca75185", "input_fingerprint": "input-sha"}),
                encoding="utf-8")
            args = audit.parser().parse_args([
                "--baseline", str(baseline), "--candidates", str(candidates),
                "--source-root", str(root), "--current-errors", str(current_errors),
                "--coverage", str(coverage),
                "--revision", "a2bbc6fd79ca59f967fa6599169d1e688ca75185", "--output", str(output),
            ])
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(audit.classify(args), 0)
            rows = audit.read_jsonl(output)
            outside = next(row for row in rows if row["kind"] == "formalization_declaration_not_scanned")
            self.assertEqual(outside["classification"],
                             "outside_oai_index_scope")
            recovered = next(row for row in rows if row["kind"] == "config_declaration_not_scanned")
            self.assertEqual(recovered["baseline_line"], 1)
            self.assertEqual(recovered["classification"],
                             "scanner_miss_recovered_and_solution_entry_reaches_definition")
            self.assertTrue(recovered["evidence"]["solution_entry_reaches_candidate_definition"])
            self.assertEqual(recovered["evidence"]["solution_entry_import_path"],
                             ["OAI.Entry", "OAI.Target"])
            self.assertEqual(recovered["evidence"]["solution_entry_import_edges"][0]["raw_import_line"],
                             "import OAI.Target")
            self.assertEqual(recovered["audit_source_input_fingerprint"], "input-sha")
            self.assertEqual(recovered["audit_repo"], "openai/math")
            self.assertEqual(recovered["audit_revision"], "a2bbc6fd79ca59f967fa6599169d1e688ca75185")
            self.assertEqual(recovered["audit_coverage_sha256"], audit.file_sha256(coverage))
            self.assertEqual(recovered["audit_current_errors_sha256"], audit.file_sha256(current_errors))
            imported_relation = next(row for row in rows if row.get("module", "").endswith("CertificateData"))
            self.assertEqual(imported_relation["classification"], "generated_output_expected")
            self.assertEqual(imported_relation["evidence"]["raw_import_line"],
                             "public import OAI.Geometry.PlaneColoring.Band.CertificateData")
            self.assertIsNotNone(imported_relation["evidence"]["generator_driver_rule"]["line"])
            self.assertIsNotNone(imported_relation["evidence"]["module_to_path_rule"]["line"])
            self.assertIsNotNone(imported_relation["evidence"]["build_driver_dispatch"]["line"])
            self.assertFalse(imported_relation["evidence"]["expected_path_exists"])
            self.assertFalse(imported_relation["evidence"]["setup_evidence"]["applicable"])
            imported_finite = next(row for row in rows if row.get("module", "").endswith("Verified.Jobs"))
            self.assertIsNotNone(imported_finite["evidence"]["setup_evidence"]["source"]["line"])
            self.assertIsNotNone(imported_finite["evidence"]["build_driver_dispatch"]["line"])
            self.assertTrue(imported_finite["current_error_persisted"])
            coverage.write_text(json.dumps({"repo": "openai/math", "revision": "wrong"}), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(ValueError):
                audit.classify(args)


if __name__ == "__main__":
    unittest.main()
