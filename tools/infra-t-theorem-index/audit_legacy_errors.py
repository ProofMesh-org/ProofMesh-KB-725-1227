#!/usr/bin/env python3
"""Classify the original full-scan errors against a later source scan.

This audit keeps every original JSONL row and adds evidence. It never removes
an error from the indexer's current errors file; ``classification`` is only an
attribution aid for reviewing the earlier report.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable


INDEXER_PATH = Path(__file__).resolve().with_name("indexer.py")
INDEXER_SPEC = importlib.util.spec_from_file_location("audit_source_indexer", INDEXER_PATH)
indexer = importlib.util.module_from_spec(INDEXER_SPEC)
assert INDEXER_SPEC and INDEXER_SPEC.loader
INDEXER_SPEC.loader.exec_module(indexer)
PLANE = "OAI.Geometry.PlaneColoring"

GENERATED_IMPORTS = {
    "OAI.Geometry.PlaneColoring.Band.CertificateData": {
        "driver": "relation_modules.py", "family": "band", "kind": "relation",
    },
    "OAI.Geometry.PlaneColoring.Sixfold.Cut.Jobs": {
        "driver": "relation_modules.py", "family": "cut", "kind": "relation",
    },
    "OAI.Geometry.PlaneColoring.Parity.Verified.Jobs": {
        "driver": "finite_modules.py", "family": "parity", "kind": "finite",
        "setup_module": "OAI.Geometry.PlaneColoring.Parity.Verified.Setup",
    },
    "OAI.Geometry.PlaneColoring.Pipes.CertRaw.Jobs": {
        "driver": "finite_modules.py", "family": "pipe-squares", "kind": "finite",
        "setup_module": "OAI.Geometry.PlaneColoring.Pipes.CertRaw.Setup",
    },
    "OAI.Geometry.PlaneColoring.Sixfold.TileVerified.Jobs": {
        "driver": "finite_modules.py", "family": "tiles", "kind": "finite",
        "setup_module": "OAI.Geometry.PlaneColoring.Sixfold.TileVerified.Setup",
    },
}


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{line_number}: expected an object")
            rows.append(value)
    return rows


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True,
                                    separators=(",", ":")) + "\n")


def file_sha256(path: Path) -> str | None:
    try:
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()
    except OSError:
        return None


def source_line(root: Path, relative: str, needle: str) -> tuple[int | None, str | None]:
    path = root / relative
    try:
        with path.open(encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, 1):
                if needle in line:
                    return line_number, line.rstrip("\n")
    except (OSError, UnicodeDecodeError):
        pass
    return None, None


def line_containing(root: Path, relative: str, needle: str) -> dict[str, Any]:
    line_number, raw = source_line(root, relative, needle)
    if line_number is None or raw is None:
        raise ValueError(f"pinned generator evidence missing: {relative} contains {needle!r}")
    return {"path": relative, "line": line_number, "text": raw,
            "sha256": file_sha256(root / relative)}


def source_import_closure(root: Path, entry: str,
                          cache: dict[str, tuple[set[str], set[str], dict[str, str | None]]]
                          ) -> tuple[set[str], set[str], dict[str, str | None]]:
    if entry in cache:
        return cache[entry]
    predecessor: dict[str, str | None] = {entry: None}
    missing: set[str] = set()
    pending = [entry]
    while pending:
        module = pending.pop()
        path = root / (module.replace(".", "/") + ".lean")
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            missing.add(module)
            continue
        imports = indexer.source_imports(indexer.strip_comments_and_strings(text))
        for imported in imports:
            imported_path = root / (imported.replace(".", "/") + ".lean")
            if imported_path.is_file():
                if imported not in predecessor:
                    predecessor[imported] = module
                    pending.append(imported)
            elif imported.startswith("OAI."):
                missing.add(imported)
    cache[entry] = (set(predecessor), missing, predecessor)
    return cache[entry]


def source_import_path(predecessor: dict[str, str | None], target: str) -> list[str]:
    if target not in predecessor:
        return []
    path = [target]
    current = target
    while predecessor[current] is not None:
        current = str(predecessor[current])
        path.append(current)
    return list(reversed(path))


def source_import_line(root: Path, importer: str, target: str) -> dict[str, Any]:
    relative = importer.replace(".", "/") + ".lean"
    source_path = root / relative
    text = source_path.read_text(encoding="utf-8")
    for line_number, line in enumerate(text.splitlines(), 1):
        imports = indexer.source_imports(indexer.strip_comments_and_strings(line))
        if target in imports:
            return {"importer": importer, "module": target, "source_path": relative,
                    "line": line_number, "raw_import_line": line,
                    "source_sha256": file_sha256(source_path)}
    raise ValueError(f"source import edge missing from {importer} to {target}")


def current_error_keys(rows: list[dict[str, Any]]) -> set[tuple[str, str, str, str]]:
    return {(str(row.get("kind") or ""), str(row.get("name") or ""),
             str(row.get("file") or ""), str(row.get("config") or "")) for row in rows}


def classify(args: argparse.Namespace) -> int:
    source_root = Path(args.source_root).resolve()
    lock_data = json.loads(INDEXER_PATH.with_name("source.lock.json").read_text(encoding="utf-8"))
    locked = lock_data["upstream"]
    if (args.repo, args.revision) != (locked["repo"], locked["revision"]):
        raise ValueError("audit repo/revision must match tools/infra-t-theorem-index/source.lock.json")
    baseline = read_jsonl(Path(args.baseline))
    current_errors = read_jsonl(Path(args.current_errors)) if args.current_errors else []
    coverage_sha256: str | None = None
    source_input_fingerprint: str | None = None
    if args.coverage:
        coverage_path = Path(args.coverage)
        if Path(args.candidates).resolve().parent != coverage_path.resolve().parent:
            raise ValueError("candidates and coverage must come from the same scan output directory")
        if args.current_errors and Path(args.current_errors).resolve().parent != coverage_path.resolve().parent:
            raise ValueError("current errors and coverage must come from the same scan output directory")
        coverage = json.loads(coverage_path.read_text(encoding="utf-8"))
        if (coverage.get("repo"), coverage.get("revision")) != (args.repo, args.revision):
            raise ValueError("coverage repo/revision does not match audit inputs")
        coverage_sha256 = file_sha256(coverage_path)
        source_input_fingerprint = coverage.get("input_fingerprint")
    current_errors_sha256 = file_sha256(Path(args.current_errors)) if args.current_errors else None
    error_keys = current_error_keys(current_errors)
    current_import_errors = {(str(row.get("kind") or ""), str(row.get("module") or ""),
                              str(row.get("imported_by") or "")) for row in current_errors}
    metadata = [row for row in baseline if row.get("kind") != "missing_import_module"]
    names = {str(row.get("name")) for row in metadata if row.get("name")}
    shorts = {name.rsplit(".", 1)[-1] for name in names}
    formal_paths: dict[str, set[str]] = defaultdict(set)
    for row in metadata:
        if row.get("file") and row.get("name"):
            formal_paths[str(row["name"])].add(str(row["file"]))
    paths_by_short: dict[str, set[str]] = defaultdict(set)
    for name in names:
        paths_by_short[name.rsplit(".", 1)[-1]].update(formal_paths.get(name, set()))

    exact: dict[str, list[dict[str, Any]]] = defaultdict(list)
    same_short_expected: dict[str, list[dict[str, Any]]] = defaultdict(list)
    same_short_elsewhere: dict[str, list[dict[str, Any]]] = defaultdict(list)
    candidate_source_hashes: dict[str, str | None] = {}
    with Path(args.candidates).open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("repo") != args.repo or row.get("revision") != args.revision:
                raise ValueError(f"{args.candidates}:{line_number}: candidate repo/revision does not match audit")
            name = row.get("name")
            short = row.get("short_name")
            if name in names:
                exact[str(name)].append(row)
            if short in shorts:
                if row.get("source_path") in paths_by_short.get(str(short), set()):
                    same_short_expected[str(short)].append(row)
                elif len(same_short_elsewhere[str(short)]) < 20:
                    same_short_elsewhere[str(short)].append(row)
            if name in names or short in shorts:
                source_path = str(row.get("source_path") or "")
                if source_path not in candidate_source_hashes:
                    candidate_source_hashes[source_path] = file_sha256(source_root / source_path)
                if not row.get("source_hash") or row.get("source_hash") != candidate_source_hashes[source_path]:
                    raise ValueError(f"candidate source hash mismatch for {source_path}")

    output: list[dict[str, Any]] = []
    closure_cache: dict[str, tuple[set[str], set[str], dict[str, str | None]]] = {}
    for baseline_line, original in enumerate(baseline, 1):
        row = dict(original)
        row["baseline_line"] = baseline_line
        row["audit_repo"] = args.repo
        row["audit_revision"] = args.revision
        row["audit_coverage_sha256"] = coverage_sha256
        row["audit_source_input_fingerprint"] = source_input_fingerprint
        row["audit_current_errors_sha256"] = current_errors_sha256
        kind = str(row.get("kind") or "")
        if kind == "missing_import_module":
            module = str(row.get("module") or "")
            importer = str(row.get("imported_by") or "")
            import_path = importer.replace(".", "/") + ".lean"
            line_number, raw_line = source_line(source_root, import_path, module)
            driver_info = GENERATED_IMPORTS.get(module)
            evidence: dict[str, Any] = {
                "importer_path": import_path,
                "importer_sha256": file_sha256(source_root / import_path),
                "import_line_number": line_number,
                "raw_import_line": raw_line,
                "expected_path_exists": (source_root / str(row.get("expected_path") or "")).is_file(),
                "module_segments": module.split("."),
                "contains_digits": bool(re.search(r"\d", module)),
                "contains_backslash": "\\" in module,
                "contains_non_ascii": not module.isascii(),
            }
            if raw_line is None or line_number is None:
                raise ValueError(f"original import line missing for {importer}: {module}")
            if driver_info:
                if evidence["expected_path_exists"]:
                    raise ValueError(f"baseline missing import exists in the audited source tree: {row.get('expected_path')}")
                driver_name = str(driver_info["driver"])
                family = str(driver_info["family"])
                driver_path = f"scripts/plane-coloring/driver/{driver_name}"
                driver_rule = line_containing(source_root, driver_path, f'"{family}"')
                module_helper = line_containing(source_root, "scripts/plane-coloring/driver/modules.py",
                                                "path = source.joinpath(*parts).with_suffix")
                driver_dispatch = line_containing(source_root, "scripts/plane-coloring/build.py",
                                                  f"from driver.{driver_name.removesuffix('.py')} import generate")
                build_dispatch = line_containing(source_root, "scripts/plane-coloring/build.py",
                                                 'generate(family, build / "certs", result / "lean")')
                build_readme = line_containing(source_root, "scripts/plane-coloring/README.md",
                                               "these files under `.lake/build/plane-coloring`.")
                build_target = line_containing(source_root, "scripts/plane-coloring/README.md",
                                               "`lake build planeColoringCertificates`.")
                clean_rule = line_containing(source_root, "scripts/plane-coloring/README.md",
                                             "A `lake clean` removes the generated sources")
                ignore_rule = line_containing(source_root, ".gitignore", ".lake/")
                if driver_info["kind"] == "relation":
                    module_template = line_containing(source_root, driver_path,
                                                      'namespace = f"{PLANE}.{suffix}"')
                    output_template = line_containing(source_root, driver_path,
                                                      'check(namespace, [equations], "scalar")')
                    setup_evidence = {"applicable": False,
                                      "reason": "relation driver emits the mapped top-level module directly"}
                else:
                    module_template = line_containing(source_root, driver_path,
                                                      'namespace = f"{PLANE}.{namespace}"')
                    output_template = line_containing(source_root, driver_path,
                                                      'write_module(source, f"{namespace}.Jobs", imports or [setup])')
                    setup_module = str(driver_info["setup_module"])
                    setup_path = setup_module.replace(".", "/") + ".lean"
                    setup_evidence = {"applicable": True, "module": setup_module,
                                      "source": line_containing(source_root, setup_path,
                                                                "#finite_model_setup")}
                generated_relative_path = module.replace(".", "/") + ".lean"
                evidence.update({
                    "generator_class": "generated_build_output",
                    "generator_driver_rule": driver_rule,
                    "module_name_template": module_template,
                    "output_module_template": output_template,
                    "output_module": module,
                    "output_module_relative_path": generated_relative_path,
                    "module_to_path_rule": module_helper,
                    "build_driver_dispatch": driver_dispatch,
                    "setup_evidence": setup_evidence,
                    "generator_output_directory": ".lake/build/plane-coloring",
                    "build_dispatch": build_dispatch,
                    "build_readme": build_readme,
                    "build_target": build_target,
                    "cleanup_rule": clean_rule,
                    "ignored_generated_tree": ignore_rule,
                })
                row["classification"] = "generated_output_expected"
            else:
                evidence["generator_class"] = "unclassified_missing_import"
                row["classification"] = "unresolved_missing_import"
            row["evidence"] = evidence
            row["current_error_persisted"] = (kind, module, importer) in current_import_errors
            output.append(row)
            continue

        name = str(row.get("name") or "")
        file_value = str(row.get("file") or "")
        expected_paths = {file_value} if file_value else set(formal_paths.get(name, set()))
        solution_module = str(row.get("solution_module") or "")
        solution_path = solution_module.replace(".", "/") + ".lean" if solution_module else None
        outside = bool(file_value and not file_value.startswith("OAI/"))
        matches = exact.get(name, [])
        expected_matches = [item for item in matches if item.get("source_path") in expected_paths]
        solution_module = str(row.get("solution_module") or "")
        if solution_module:
            reachable_modules, missing_entry_modules, predecessor = source_import_closure(
                source_root, solution_module, closure_cache)
            reachable_matches = [item for item in matches if item.get("module") in reachable_modules]
        else:
            reachable_modules, missing_entry_modules, predecessor, reachable_matches = set(), set(), {}, []
        if reachable_matches:
            import_path = source_import_path(predecessor, str(reachable_matches[0]["module"]))
            import_edges = [source_import_line(source_root, importer, target)
                            for importer, target in zip(import_path, import_path[1:])]
        else:
            import_path, import_edges = [], []
        if outside:
            classification = "outside_oai_index_scope"
        elif expected_matches:
            classification = "scanner_miss_recovered_in_referenced_source"
        elif matches and not expected_paths:
            classification = ("scanner_miss_recovered_and_solution_entry_reaches_definition"
                              if reachable_matches else "exact_name_not_reachable_from_solution_entry")
        elif matches:
            classification = "exact_name_found_in_different_source"
        else:
            expected_short_matches = [item for short in (name.rsplit(".", 1)[-1],)
                                      for item in same_short_expected.get(short, [])
                                      if item.get("source_path") in expected_paths]
            if expected_short_matches:
                classification = "metadata_full_name_mismatch_in_referenced_source"
            elif expected_paths and all(not (source_root / path).is_file() for path in expected_paths):
                classification = "metadata_references_missing_source_path"
            else:
                classification = "unresolved_oai_metadata_reference"

        evidence: dict[str, Any] = {
            "expected_source_paths": sorted(expected_paths),
            "solution_module_entry_path": solution_path,
            "solution_module_entry_exists": bool(solution_path and (source_root / solution_path).is_file()),
            "solution_entry_reaches_candidate_definition": bool(reachable_matches),
            "solution_entry_import_path": import_path,
            "solution_entry_import_edges": import_edges,
            "solution_entry_closure_module_count": len(reachable_modules),
            "missing_oai_import_count_in_solution_closure": len(missing_entry_modules),
            "missing_oai_import_sample_in_solution_closure": sorted(missing_entry_modules)[:20],
            "expected_source_sha256": {path: file_sha256(source_root / path)
                                       for path in sorted(expected_paths)},
            "exact_candidates": [{key: item.get(key) for key in
                                  ("name", "module", "source_path", "line", "source_hash")}
                                 for item in matches[:20]],
            "same_short_candidates_in_expected_paths": [
                {key: item.get(key) for key in ("name", "module", "source_path", "line", "source_hash")}
                for short in (name.rsplit(".", 1)[-1],)
                for item in same_short_expected.get(short, []) if item.get("source_path") in expected_paths
            ][:20],
            "same_short_candidates_elsewhere": [
                {key: item.get(key) for key in ("name", "module", "source_path", "line", "source_hash")}
                for short in (name.rsplit(".", 1)[-1],)
                for item in same_short_elsewhere.get(short, [])
            ][:20],
        }
        if outside:
            evidence["outside_scope_source_exists"] = (source_root / file_value).is_file()
        row["classification"] = classification
        row["evidence"] = evidence
        row["current_error_persisted"] = (kind, name, file_value, str(row.get("config") or "")) in error_keys
        output.append(row)

    write_jsonl(Path(args.output), output)
    counts: dict[str, int] = defaultdict(int)
    for row in output:
        counts[str(row["classification"])] += 1
    print(json.dumps({"records": len(output), "classifications": dict(sorted(counts.items())),
                      "output": str(Path(args.output).resolve())}, ensure_ascii=False, sort_keys=True))
    return 0


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--baseline", required=True, help="the original full-scan errors.jsonl")
    result.add_argument("--candidates", required=True, help="the later full-scan candidates.jsonl")
    result.add_argument("--source-root", required=True, help="lean/ directory at the pinned revision")
    result.add_argument("--current-errors", help="the later full-scan errors.jsonl")
    result.add_argument("--coverage", help="the later full-scan coverage.json, checked against repo/revision")
    result.add_argument("--repo", default="openai/math", help="repository identity for the audit evidence")
    result.add_argument("--revision", required=True, help="complete source commit SHA")
    result.add_argument("--output", required=True, help="classification JSONL output")
    result.set_defaults(func=classify)
    return result


if __name__ == "__main__":
    parsed = parser().parse_args()
    raise SystemExit(parsed.func(parsed))
