"""Run with Bench contracts/bench-1227 on PYTHONPATH for live and Lean audits."""

import contextlib
import io
import json
import os
import shlex
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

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
        for kind in ("conditional", "unconditional"):
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, "target_type_mismatch"):
                audit.check_live_artifacts(self.root, dict(self.doc, conditionality=kind), lean)

    def test_forbidden_constructs_are_checked_in_code_only(self):
        target = "(0 : Nat) = 0"
        receipt = dict(self.receipt, target_statement=target)
        source = b"/- No native_decide /- or sorry -/ -/\ntheorem fixedZero : (0 : Nat) = 0 := "
        audit.check_proof(receipt, source + b"rfl", None, target=target)
        for proof in (b"by native_decide", b"by sorry"):
            with self.subTest(proof=proof), self.assertRaisesRegex(ValueError, "forbidden proof"):
                audit.check_proof(receipt, source + proof, None, target=target)

    def test_live_audit_lists_legacy_proofs(self):
        with contextlib.redirect_stderr(io.StringIO()) as warnings:
            audit.audit(KB)
        missing = {}
        for path in audit.published_files(KB):
            if path.suffix != ".json":
                continue
            doc = json.loads(path.read_bytes())
            if doc["trust_state"] == "verified" and not doc.get("target_statement"):
                self.assertIn(path, audit.seed_paths(KB))
                source, = doc["artifact_paths"]
                missing[doc["id"]] = audit.digest((KB.parent.parent / source).read_bytes())
        self.assertEqual(len(missing), 8)
        self.assertEqual(missing, audit.LEGACY_PROOFS)
        self.assertEqual(warnings.getvalue(), "WARNING: 8 legacy proofs without target_statement "
                         "require manual review: " + ", ".join(sorted(missing)) + "\n")

    def test_rehashed_seed_edit_cannot_inherit_the_target_exception(self):
        root = shutil.copytree(KB, self.root / "kb/v3")
        key = "lemma-parseval-four"
        path = root / "lemmas" / (key + ".json")
        doc = json.loads(path.read_bytes())
        name, = doc["artifact_paths"]
        source = self.root / name
        source.write_bytes(source.read_bytes() + b"\n-- revised\n")
        # Even a consistent card and receipt cannot extend the pinned exception.
        sha = audit.digest(source.read_bytes())
        doc["artifact_hashes"][name] = doc["lean_verification"]["source_sha256"] = sha
        path.write_text(json.dumps(doc), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, f"missing target_statement at {key}"):
            audit.audit(root, seed_only=True)


class HostPublicationTests(unittest.TestCase):
    def test_host_review_without_kernel_evidence_is_still_reviewed(self):
        import handoff

        item = handoff.handoff_from_dict(dict(
            goal="Collect references", findings="Found one", assumptions=[], author_id="alice",
            barriers="Unverified", evidence=["Reference 1"], next_steps=["Check"]))
        doc = item.to_dict(entry_id="reading", category="references")
        doc.update(pm_delivery_receipt={"author_id": "alice"}, trust_state="reviewed",
                   verification_status="reviewed",
                   review=dict(author_id="alice", reviewer_id="bob", decision="accepted"))
        audit.check_promotion(doc)
        with self.assertRaisesRegex(ValueError, "Host-bound"):
            audit.check_promotion(dict(doc, trust_state="verified", verification_status="verified"))

    @unittest.skipUnless(os.environ.get("LEAN_COMMAND"), "LEAN_COMMAND is not configured")
    def test_host_verified_leaf_is_not_a_public_offline_proof(self):
        import handoff

        with tempfile.TemporaryDirectory() as td:
            root = shutil.copytree(KB, Path(td) / "kb/v3")
            item = handoff.handoff_from_dict(dict(
                delivery_kind="leaf_proof", proof_body="by intro P h; exact h",
                goal="Use the supplied hypothesis", findings="Identity", assumptions=["P"],
                conditionality="conditional", author_id="alice", barriers="Requires P",
                evidence=["Host leaf"], next_steps=["Review independently"]))
            content, _, _ = item.to_pm_delivery_content(entry_id="host-leaf", category="lemmas")
            receipt = dict(project_id="project", work_id="work", delivery_id="delivery", version=3,
                           author_id="alice", content_sha256=audit.digest(content.encode()),
                           bench_id="lean4-proof", manifest_version=1, request_id="request", lease_epoch=2)
            item.save_draft(root, "host-leaf", category="lemmas",
                            delivery_receipt=dict(receipt, work_version=3))

            # Only the Host transport is simulated. Bench assembles and verifies the frozen leaf.
            pm = Mock(dry_run=False)
            pm.get_delivery.return_value = dict(receipt, content=content, kind="leaf_proof",
                                                verification_status="verified", outcome="passed")
            pm.get_work.return_value = dict(
                receipt, work_version=3, verification_status="verified", kind="theorem_node",
                manifest=dict(bench_id="lean4-proof", version=1,
                              delivery_kinds={"leaf_proof": {"auto_verify_capability": "lean4:l1"}}),
                spec=dict(frozen_statement="theorem identityLeaf : ∀ P : Prop, P → P", imports=[]))
            pm.review_delivery.return_value = dict(delivery_id="delivery", version=3, reviewer_id="bob",
                                                   review_status="accepted")
            result = handoff.review_pm_handoff(
                pm, root, "host-leaf", project_id="project", delivery_id="delivery", version=3,
                decision="accepted", note="Checked the frozen leaf", reviewer_id="bob", author_id="alice",
                statement_false=False, sync_knowledge=False, lean_command=shlex.split(os.environ["LEAN_COMMAND"]))
            path = Path(result["promoted_path"])
            doc = json.loads(path.read_bytes())
            self.assertEqual(doc["trust_state"], "verified")
            kernel = doc["review"]["lean_receipt"]
            for key in ("content_sha256", "delivery_id", "version"):
                self.assertEqual(kernel[key], receipt[key])
            self.assertNotIn("source_path", kernel)
            with self.assertRaisesRegex(ValueError, "Host-bound.*host-leaf"):
                audit.audit(root)
            # Merely asserting an offline target match cannot grant public verification.
            kernel["target_matched"] = True
            with self.assertRaisesRegex(ValueError, "Host-bound"):
                audit.check_promotion(doc)
            self.assertEqual(json.loads(path.read_bytes())["trust_state"], "verified")
