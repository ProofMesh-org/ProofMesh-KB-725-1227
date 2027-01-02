"""Offline regression tests for the legacy KB shard validator."""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kb" / "scripts"))
import validate_kb  # noqa: E402


def entry(cid: str, **changes: object) -> dict:
    return {
        "schema_version": 1,
        "canonical_id": cid,
        "kind": "attempt",
        "status": "draft",
        "supersedes": None,
        "dependency_tier": "unconditional",
        "depends_on": [],
        "dataset_split": "explore",
        "evidence_level": "metadata",
        "created_at": "2026-12-01T00:00:00Z",
        "author": "test",
        "author_self_check": {"passed": True, "command": "test", "notes": ""},
        "independent_review": None,
        "summary": "Synthetic validator fixture",
        "evidence_refs": [],
        **changes,
    }


class ValidateShardTests(unittest.TestCase):
    def test_nested_enums_match_entry_schema(self) -> None:
        schema_path = Path(__file__).resolve().parents[1] / "kb" / "schemas" / "entry.schema.json"
        props = json.loads(schema_path.read_text(encoding="utf-8"))["properties"]
        verdicts = props["independent_review"]["properties"]["verdict"]["enum"]
        states = props["gap_bounds"]["properties"]["state"]["enum"]
        review = {"reviewer": "peer", "reviewed_at": "2026-12-02T00:00:00Z", "notes": ""}
        base = entry("test:gap", kind="gap")
        for verdict in verdicts:
            for bounds in [{}] + [{"state": value} for value in states]:
                with self.subTest(verdict=verdict, bounds=bounds):
                    row = {**base, "independent_review": {**review, "verdict": verdict}, "gap_bounds": bounds}
                    self.assertEqual(validate_kb.validate_entry_object("shard", "reviewed.d", row), [])

        for bad in (None, [], {}, False, 1, "unknown"):
            with self.subTest(bad=bad):
                row = {**base, "independent_review": {**review, "verdict": bad}, "gap_bounds": {"state": bad}}
                errors = validate_kb.validate_entry_object("shard", "reviewed.d", row)
                self.assertTrue(any("independent_review.verdict" in err for err in errors), errors)
                self.assertTrue(any("gap_bounds.state" in err for err in errors), errors)

    def test_container_values_report_each_invalid_enum(self) -> None:
        for bucket, kind in (("auto_data.d", "attempt"), ("reviewed.d", "gap")):
            valid = entry("test:base", kind=kind)
            self.assertEqual(validate_kb.validate_entry_object("shard", bucket, valid), [])
            for field in ("kind", "status", "dataset_split", "evidence_level", "dependency_tier", "n0_kind"):
                for value in ([], {}):
                    with self.subTest(bucket=bucket, field=field, value=value):
                        update = {"gap_bounds": {field: value}} if field == "n0_kind" else {field: value}
                        errors = validate_kb.validate_entry_object("shard", bucket, {**valid, **update})
                        self.assertTrue(any(field in err for err in errors), errors)

    def test_invalid_tier_does_not_hide_other_reference_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "snapshots").mkdir()
            snapshot = {
                "schema_version": 1, "source_id": "test", "repo": "example/test",
                "commit": "1" * 40, "license": "MIT", "slot_id": "v4.36.0_mathlib-12345678",
                "mathlib_rev": "12345678" + "0" * 32,
                "files": [{"path": "sample.txt", "blob_sha": "2" * 40}],
            }
            (root / "snapshots" / "test.json").write_bytes(json.dumps(snapshot).encode())
            (root / "entries" / "reviewed.d").mkdir(parents=True)
            bucket = root / "entries" / "auto_data.d"
            bucket.mkdir()
            for row in (
                entry("test:invalid", dependency_tier={}),
                entry("test:strong", dependency_tier="conjectural"),
                entry("test:node", depends_on=["test:invalid", "test:strong", "test:missing"]),
            ):
                raw = json.dumps(row).encode()
                digest = hashlib.sha256(raw).hexdigest()[:8]
                (bucket / f"2026-12-01-{digest}-sample.json").write_bytes(raw)

            errors = validate_kb.validate_kb(root)
            self.assertEqual(len(errors), 3, errors)
            for expected in ("invalid dependency_tier", "dependency_tier downgrade", "dangling depends_on"):
                self.assertTrue(any(expected in err for err in errors), errors)
