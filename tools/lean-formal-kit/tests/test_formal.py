"""The workflow fixtures below never create a review in the distributed sample."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from board import Board
import formal
import kernel


class BoardTests(unittest.TestCase):
    def setUp(self):
        temp = self.enterContext(tempfile.TemporaryDirectory())
        self.root = Path(temp) / "demo"
        self.out = Path(temp) / "out"
        formal.initialize(self.root)

    def review(self, target, *, reviewer="reviewer", verdict="pass"):
        board = Board(self.root)
        r = formal.check(board, target)["review"]
        r.update(reviewer=reviewer, verdict=verdict,
                 evidence={k: "Synthetic test only" for k in r["evidence"]})
        formal.audit(board, r)
        return r

    def edit_plan(self, edit):
        plan = self.root / "plan.json"
        data = json.loads(plan.read_text())
        edit(data)
        plan.write_text(json.dumps(data))

    def test_graph_and_scope(self):
        board = Board(self.root)
        self.assertEqual(board.scope("core"), ["Step"])
        self.assertIn({"cards": ["Base", "Step"], "shared": ["tag:展开定义"]}, board.edges)
        self.edit_plan(lambda p: p["cards"][1].update(uses=["Step"]))
        board = Board(self.root)
        self.assertEqual(board.frontier["Value"], ["Base"])
        self.assertEqual(board.cards["Value"]["uses"], ["Step", "Base"])

    def test_duplicate_or_cyclic_cards(self):
        self.edit_plan(lambda p: p["cards"][0].update(uses=["Value"]))
        with self.assertRaises(ValueError):
            Board(self.root)
        self.edit_plan(lambda p: p["cards"][0].update(uses=["Missing"]))
        with self.assertRaises(ValueError):
            Board(self.root)
        self.edit_plan(lambda p: p["cards"][0].update(id="../Value"))
        with self.assertRaises(ValueError):
            Board(self.root)

    @patch("kernel.compile_source", return_value={})
    def test_spec_review_is_required_and_versioned(self, _):
        b = Board(self.root)
        with self.assertRaises(ValueError):
            formal.check(b, "Base")
        with self.assertRaises(ValueError):
            self.review("spec", reviewer="writer")
        old = self.review("spec")
        (self.root / "paper.md").write_text((self.root / "paper.md").read_text() + "Revision")
        with self.assertRaises(ValueError):
            formal.audit(Board(self.root), old)

    @patch("kernel.compile_source", return_value={})
    def test_conditional_proof_is_never_accepted(self, _):
        self.review("spec")
        b = Board(self.root)
        self.assertEqual(b.status()["draft"], ["Value"])
        self.assertEqual(formal.check(b, "Value", True)["status"], "conditional_only")
        self.assertNotIn("Value", b.state["builds"])
        with self.assertRaises(ValueError):
            formal.check(b, "Value")

    @patch("kernel.compile_source", return_value={})
    def test_claim_conflict_and_release(self, _):
        self.review("spec")
        b = Board(self.root)
        formal.claim(b, "Base", "writer", False, False)
        with self.assertRaises(ValueError):
            formal.claim(Board(self.root), "Base", "writer", False, False)
        with self.assertRaises(ValueError):
            formal.claim(Board(self.root), "Base", "other", False, True)
        formal.claim(b, "Base", "writer", False, True)

    @patch("kernel.compile_source", return_value={})
    def test_downstream_invalidation(self, _):
        for key in ("spec", "Base", "Step", "Value", "full"):
            self.review(key)
        (self.root / "proofs/Base.lean").write_text("exact rfl\n")
        b = Board(self.root)
        self.assertTrue(b.approved("Step"))
        self.assertFalse(any(b.approved(k) for k in ["Base", "Value", "full"]))
        with self.assertRaises(ValueError):
            formal.bundle(b, self.out)

    @patch("kernel.compile_source", return_value={})
    def test_failed_review_and_core_cannot_export(self, _):
        self.review("spec")
        self.review("Step")
        self.review("core")
        self.review("Base", verdict="fail")
        b = Board(self.root)
        self.assertEqual(b.status()["status"]["Base"], "hold")
        self.assertTrue(b.approved("core"))
        with self.assertRaises(ValueError):
            formal.bundle(b, self.out)

    @patch("kernel.compile_source", return_value={})
    def test_invalid_persisted_review_cannot_export(self, _):
        for key in ("spec", "Base", "Step", "Value", "full"):
            self.review(key)
        for change in ({"reviewer": "writer"}, {"evidence": {}}, {"target": "Step"}):
            b = Board(self.root)
            b.state["reviews"]["Base"].update(change)
            self.assertFalse(b.approved("full"))
            with self.assertRaises(ValueError):
                formal.bundle(b, self.out)

    @patch("kernel.compile_source", return_value={})
    def test_hold_requires_new_check(self, _):
        old = self.review("spec", verdict="fail")
        with self.assertRaises(ValueError):
            formal.audit(Board(self.root), dict(old, verdict="pass"))
        self.review("spec")
        self.assertTrue(Board(self.root).approved("spec"))

    @patch("kernel.compile_source", return_value={})
    def test_quoted_local_paths_are_not_exportable(self, _):
        (self.root / "Definitions.lean").write_text('def note : String := "/demo/local/sample"')
        for key in ("spec", "Base", "Step", "Value", "full"):
            self.review(key)
        with self.assertRaisesRegex(ValueError, "private information"):
            formal.bundle(Board(self.root), self.out)
        self.assertFalse(self.out.exists())

    @patch("kernel.compile_source", return_value={})
    def test_cannot_verify_changed_manifest_or_source(self, _):
        for key in ("spec", "Base", "Step", "Value", "full"):
            self.review(key)
        formal.bundle(Board(self.root), self.out)
        manifest = self.out / "manifest.json"
        content = json.loads(manifest.read_text())
        manifest.write_text(json.dumps(dict(content, declarations={"unexpected": []})))
        with self.assertRaisesRegex(ValueError, "declarations"):
            formal.verify(self.out)
        manifest.write_text(json.dumps(content))
        (self.out / "Result.lean").write_text("changed")
        with self.assertRaisesRegex(ValueError, "contract"):
            formal.verify(self.out)

    def test_blocks_unsafe_input_and_unlisted_axiom(self):
        for text in ("sorry", "admit", "axiom bad : False", "native_decide", "#eval 3",
                     "run_cmd return ()", "set_option debug.skipKernelTC true"):
            with self.assertRaises(ValueError):
                kernel.guard(text)
        with self.assertRaises(ValueError):
            kernel.validate_report([["Formal.Base", []], ["Helper", ["sorryAx"]]], ["Formal.Base"])
        with self.assertRaises(ValueError):
            kernel.validate_report([], ["Formal.Base"])

    @unittest.skipUnless(os.environ.get("TEST_LEAN") == "1", "Enable with TEST_LEAN=1")
    def test_real_kernel_and_clean_export(self):
        self.review("spec")
        formal.check(Board(self.root), "Value", True)
        for key in ("Step", "Base", "Value", "core", "full"):
            self.review(key)
        formal.bundle(Board(self.root), self.out)
        self.assertEqual(sorted(p.name for p in self.out.iterdir()), ["Result.lean", "lean-toolchain", "manifest.json"])
        source = (self.out / "Result.lean").read_bytes()
        self.assertNotIn(b"Draft_", source)
        data = json.loads((self.out / "manifest.json").read_text())
        self.assertEqual(data["source_sha256"], sha256(source).hexdigest())
        self.assertEqual(sorted(data["declarations"]), ["Formal.Base", "Formal.Step", "Formal.Value", "Formal.twice"])
        self.assertEqual(formal.verify(self.out)["status"], "recompiled")
        subprocess.run([os.environ.get("LEAN", "lean"), "Result.lean"], cwd=self.out, check=True,
                       capture_output=True, timeout=300)
        (self.root / "proofs/Base.lean").write_text("exact False.elim (by rfl)\n")
        with self.assertRaises(ValueError):
            formal.check(Board(self.root), "Base")
