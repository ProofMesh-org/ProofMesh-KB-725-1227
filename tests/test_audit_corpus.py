"""Run with Bench contracts/bench-1227 on PYTHONPATH for live and Lean audits."""

import contextlib
import io
import os
import shlex
import sys
import tempfile
import unittest
from pathlib import Path

KB = Path(__file__).resolve().parents[1] / "kb/v3"
sys.path.insert(0, str(KB / "tools"))
import audit_corpus as audit


class TargetReplayTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        source = b"theorem fixedZero : (0 : Nat) = 0 := rfl"
        (self.root / "fixed.lean").write_bytes(source)
        path = "kb/v3/fixed.lean"
        sha = audit.digest(source)
        self.receipt = dict(status="kernel_checked", exit_code=0, declaration="fixedZero",
                            source_path=path, source_sha256=sha, target_matched=True, axioms=[],
                            stdout="'fixedZero' does not depend on any axioms", stderr="")
        self.doc = dict(id="fixed", trust_state="verified", conditionality="conditional",
                        artifact_paths=[path], artifact_hashes={path: sha},
                        review={"lean_receipt": self.receipt})

    def test_new_proof_requires_bound_type_source_and_literal_true(self):
        with self.assertRaisesRegex(ValueError, "missing target_statement"):
            audit.check_live_artifacts(self.root, self.doc, None)
        self.receipt["target_statement"] = self.doc["target_statement"] = "(0 : Nat) = 0"
        for changes in (dict(target_matched=1), dict(target_statement="False"),
                        dict(source_path="other.lean"), dict(source_sha256="0" * 64)):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                altered = dict(self.doc, review={"lean_receipt": self.receipt | changes})
                audit.check_live_artifacts(self.root, altered, None)

    @unittest.skipUnless(os.environ.get("LEAN_COMMAND"), "LEAN_COMMAND is not configured")
    def test_lean_replays_target_despite_positive_receipt(self):
        lean = shlex.split(os.environ["LEAN_COMMAND"])[0]
        self.receipt["target_statement"] = self.doc["target_statement"] = "(0 : Nat) = 0"
        audit.check_live_artifacts(self.root, self.doc, lean)
        self.receipt["target_statement"] = self.doc["target_statement"] = "∀ n : Nat, n = 0"
        with self.assertRaisesRegex(ValueError, "target_type_mismatch"):
            audit.check_live_artifacts(self.root, self.doc, lean)

    def test_live_audit_lists_legacy_proofs(self):
        with contextlib.redirect_stderr(io.StringIO()) as warnings:
            audit.audit(KB)
        self.assertIn("WARNING: 8 legacy proofs", warnings.getvalue())
        for key in audit.LEGACY_PROOFS:
            self.assertIn(key, warnings.getvalue())
