#!/usr/bin/env python3
"""Validate a U deps.jsonl against its explicit lock inputs and W records."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
VALID_STATUS = {"candidate", "verified", "failed", "blocked", "untested"}


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise SystemExit(f"{path}:{line_number}: invalid JSON: {exc}") from exc
        if not isinstance(row, dict):
            raise SystemExit(f"{path}:{line_number}: expected a JSON object")
        rows.append(row)
    return rows


def file_hash(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def manifest_mathlib_revision(path: Path) -> str:
    manifest = json.loads(path.read_text(encoding="utf-8"))
    matches = [p.get("rev") for p in manifest.get("packages", []) if p.get("name") == "mathlib"]
    if len(matches) != 1 or not isinstance(matches[0], str):
        raise SystemExit(f"{path}: expected exactly one pinned mathlib package")
    return matches[0]


def normalized_lean_version(value: str) -> str:
    value = value.strip()
    if value.startswith("leanprover/lean4:v"):
        return value.removeprefix("leanprover/lean4:v")
    return value.removeprefix("v")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deps", required=True, type=Path, help="U's deps.jsonl path")
    parser.add_argument("--u-manifest", required=True, type=Path, help="U's lake-manifest.json")
    parser.add_argument("--u-toolchain", required=True, type=Path, help="U's lean-toolchain")
    parser.add_argument("--module", required=True, action="append", help="module to match; repeatable")
    args = parser.parse_args()

    w_rows = read_jsonl(ROOT / "joint.jsonl")
    w_by_module = {row.get("module"): row for row in w_rows}
    if len(w_by_module) != len(w_rows):
        raise SystemExit("W joint.jsonl has duplicate module records")
    u_rows = read_jsonl(args.deps)
    u_by_key: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
    for row in u_rows:
        key = (row.get("repo"), row.get("revision"), row.get("module"))
        u_by_key.setdefault(key, []).append(row)

    u_mathlib = manifest_mathlib_revision(args.u_manifest)
    u_lean = args.u_toolchain.read_text(encoding="utf-8").strip()
    u_manifest_hash = file_hash(args.u_manifest)
    w_manifest = ROOT / "lake-manifest.json"
    w_mathlib = manifest_mathlib_revision(w_manifest)
    w_lean = (ROOT / "lean-toolchain").read_text(encoding="utf-8").strip()
    w_manifest_hash = file_hash(w_manifest)

    for module in args.module:
        w = w_by_module.get(module)
        if w is None:
            raise SystemExit(f"module is not present in W's fixed-source records: {module}")
        key = (w.get("repo"), w.get("revision"), module)
        matches = u_by_key.get(key, [])
        if len(matches) != 1:
            raise SystemExit(f"U must have exactly one row for {key}; found {len(matches)}")
        u = matches[0]
        if u.get("schema_version") != 1 or u.get("status") not in VALID_STATUS:
            raise SystemExit(f"U row has an unsupported schema_version or status: {key}")
        if not isinstance(u.get("checks"), list):
            raise SystemExit(f"U row is missing checks[]: {key}")
        if not isinstance(u.get("imports"), list) or not all(isinstance(x, str) for x in u["imports"]):
            raise SystemExit(f"U row has invalid imports[]: {key}")
        for field in ("source_hash", "lean_version", "mathlib_revision", "manifest_hash"):
            if not isinstance(u.get(field), str):
                raise SystemExit(f"U row has unknown {field}; null is not compatibility evidence: {key}")
        if u["source_hash"] != w.get("source_hash"):
            raise SystemExit(f"source hash differs between U and W for {key}")
        if u["imports"] != w.get("imports"):
            raise SystemExit(f"direct imports differ between U and W for {key}")
        same_u_toolchain = (
            normalized_lean_version(u["lean_version"]) == normalized_lean_version(u_lean)
        )
        if not same_u_toolchain or u["mathlib_revision"] != u_mathlib:
            raise SystemExit(f"U row environment disagrees with the supplied U lock files: {key}")
        if u["manifest_hash"] != u_manifest_hash:
            raise SystemExit(f"U row manifest_hash does not match --u-manifest: {key}")

        exact_environment = (
            normalized_lean_version(u_lean) == normalized_lean_version(w_lean)
            and u_mathlib == w_mathlib
            and u_manifest_hash == w_manifest_hash
        )
        label = "exact full environment match" if exact_environment else "different full environment group"
        print(
            f"{module}: U status={u['status']}; {label}; "
            f"Lean {u_lean}; Mathlib {u_mathlib}; manifest {u_manifest_hash}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
