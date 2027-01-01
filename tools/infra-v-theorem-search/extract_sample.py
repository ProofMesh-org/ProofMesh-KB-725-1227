#!/usr/bin/env python3
"""Re-extract the small real-source index from the pinned openai/math checkout."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


UPSTREAM_REVISION = "a2bbc6fd79ca59f967fa6599169d1e688ca75185"
REPO = "openai/math"
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
AXIOM_LINE = re.compile(r"'([^']+)' depends on axioms:\s*\[([^\]]*)\]")
ANSI_ESCAPE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
FAMILIES = {
    "OAI.Erdos970.Erdos970Final.erdos_970_quadratic": ["021"],
    "OAI.Erdos970.Erdos970Final.erdos_970_iterated_log": ["021"],
    "OAI.Ostmann.inverseGoldbach": ["013"],
}
SIGNATURE_ALIASES = {
    "OAI.Erdos970.Erdos970Final.erdos_970_quadratic": "OAI.Erdos970.NumberTheoryLean.Targets.JacobsthalQuadratic",
    "OAI.Erdos970.Erdos970Final.erdos_970_iterated_log": "OAI.Erdos970.NumberTheoryLean.Targets.JacobsthalIteratedLog",
    "OAI.Ostmann.inverseGoldbach": "OAI.Ostmann.InverseGoldbach",
}
SOURCE_SIGNATURES = {
    "OAI.Erdos970.Erdos970Final.erdos_970_quadratic": "NumberTheoryLean.Targets.JacobsthalQuadratic",
    "OAI.Erdos970.Erdos970Final.erdos_970_iterated_log": "NumberTheoryLean.Targets.JacobsthalIteratedLog",
    "OAI.Ostmann.inverseGoldbach": "InverseGoldbach",
}
CONFIG_TARGETS = (
    (
        "lean/ComparatorChallenges/Jacobsthal.json",
        "OAI.Erdos970.Erdos970Final.erdos_970_quadratic",
        "lean/OAI/NumberTheory/Jacobsthal/Conclusions/QuadraticBound.lean",
    ),
    (
        "lean/ComparatorChallenges/JacobsthalImproved.json",
        "OAI.Erdos970.Erdos970Final.erdos_970_iterated_log",
        "lean/OAI/NumberTheory/Jacobsthal/Conclusions/IteratedLogBound.lean",
    ),
    (
        "lean/ComparatorChallenges/OstmannComplete.json",
        "OAI.Ostmann.inverseGoldbach",
        "lean/OAI/NumberTheory/Ostmann/Complete.lean",
    ),
)


def git_revision(root: Path) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "HEAD"],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def resolve_signature(raw: str, namespace: str) -> str:
    signature = " ".join(raw.split())
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.']*", signature) and not signature.startswith(("OAI.", "_root_.")):
        return f"{namespace}.{signature}"
    return signature


def find_declaration(root: Path, full_name: str, source_rel: str) -> tuple[str, str, str]:
    declaration = full_name.rsplit(".", 1)[-1]
    source = root / source_rel
    text = source.read_text(encoding="utf-8")
    lines = text.splitlines()
    namespaces: list[str] = []
    matches: list[tuple[str, str, str]] = []
    for line_no, line in enumerate(lines):
        namespace_match = re.match(r"^\s*namespace\s+([A-Za-z_][A-Za-z0-9_.']*)\s*(?:--.*)?$", line)
        if namespace_match:
            namespaces.append(namespace_match.group(1))
            continue
        end_match = re.match(r"^\s*end(?:\s+([A-Za-z_][A-Za-z0-9_.']*))?\s*(?:--.*)?$", line)
        if end_match:
            if namespaces:
                namespaces.pop()
            continue
        theorem_match = re.match(
            rf"^\s*(?:theorem|lemma)\s+{re.escape(declaration)}\b\s*:\s*(.*)$", line
        )
        if not theorem_match:
            continue
        current_namespace = ".".join(namespaces)
        qualified_name = f"{current_namespace}.{declaration}" if current_namespace else declaration
        if qualified_name != full_name:
            continue
        header = theorem_match.group(1)
        cursor = line_no
        while ":=" not in header and cursor + 1 < len(lines):
            cursor += 1
            header += " " + lines[cursor].strip()
        if ":=" not in header:
            raise ValueError(f"unterminated theorem signature for {full_name} in {source}")
        raw_signature = header.split(":=", 1)[0].strip()
        expected_source_type = SOURCE_SIGNATURES.get(full_name)
        if expected_source_type is not None and " ".join(raw_signature.split()) != expected_source_type:
            raise ValueError(
                f"source type for {full_name} changed: expected {expected_source_type!r}, "
                f"got {raw_signature!r}"
            )
        source_path = source.relative_to(root).as_posix()
        module = source.relative_to(root / "lean").with_suffix("").as_posix().replace("/", ".")
        signature = SIGNATURE_ALIASES.get(full_name, resolve_signature(raw_signature, current_namespace))
        matches.append((source_path, module, signature))
    if len(matches) != 1:
        raise ValueError(f"expected one upstream proof declaration for {full_name}; found {len(matches)}")
    return matches[0]


def read_lean_evidence(path: Path | None) -> dict[str, list[str]]:
    if path is None:
        return {}
    text = ANSI_ESCAPE.sub("", path.read_text(encoding="utf-8"))
    if re.search(r"(?im)\berror\s*:", text):
        raise ValueError(f"Lean log contains an error diagnostic: {path}")
    result: dict[str, list[str]] = {}
    for name, raw_axioms in AXIOM_LINE.findall(text):
        axioms = sorted({axiom.strip() for axiom in raw_axioms.split(",") if axiom.strip()})
        unexpected = set(axioms) - ALLOWED_AXIOMS
        if unexpected:
            raise ValueError(f"{name} uses unexpected axioms in {path}: {sorted(unexpected)}")
        check_match = re.search(rf"(?m)^\s*{re.escape(name)}\s*:\s*(\S.*)$", text)
        if not check_match:
            raise ValueError(f"axiom output exists without an independent #check line for {name}")
        actual_type = " ".join(check_match.group(1).split())
        expected_type = SIGNATURE_ALIASES.get(name)
        if expected_type is not None and actual_type != expected_type:
            raise ValueError(
                f"Lean #check type for {name} differs from source: expected {expected_type!r}, got {actual_type!r}"
            )
        result[name] = axioms
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", required=True, help="local openai/math checkout at the fixed revision")
    parser.add_argument("--output", required=True, help="new JSONL path; existing files are refused")
    parser.add_argument("--lean-log", help="optional output from #check/#print axioms to mark checked rows")
    args = parser.parse_args()
    try:
        root = Path(args.repo_root).resolve()
        if git_revision(root) != UPSTREAM_REVISION:
            raise ValueError(f"expected openai/math {UPSTREAM_REVISION}, got {git_revision(root)}")
        license_path = root / "lean" / "LICENSE"
        if "Apache License" not in license_path.read_text(encoding="utf-8"):
            raise ValueError("pinned lean/LICENSE does not identify Apache License")
        evidence = read_lean_evidence(Path(args.lean_log) if args.lean_log else None)
        rows: list[dict[str, Any]] = []
        for config_rel, target, source_rel in CONFIG_TARGETS:
            config = json.loads((root / config_rel).read_text(encoding="utf-8"))
            if target not in config.get("theorem_names", []):
                raise ValueError(f"{config_rel} does not name expected theorem {target}")
            source_path, module, signature = find_declaration(root, target, source_rel)
            checked_axioms = evidence.get(target)
            checks: list[dict[str, str]] = []
            status = "untested"
            axioms: list[str] | None = None
            if checked_axioms is not None:
                status = "verified"
                axioms = checked_axioms
                checks = [
                    {
                        "step": "downstream #check",
                        "status": "passed",
                        "evidence": f"{target} printed a Lean type in {args.lean_log}",
                    },
                    {
                        "step": "#print axioms",
                        "status": "passed",
                        "evidence": f"Lean reported {', '.join(checked_axioms)} in {args.lean_log}",
                    },
                ]
            rows.append(
                {
                    "schema_version": 1,
                    "repo": REPO,
                    "revision": UPSTREAM_REVISION,
                    "module": module,
                    "status": status,
                    "checks": checks,
                    "name": target,
                    "import_module": config["solution_module"],
                    "signature": signature,
                    "source_path": source_path,
                    "families": FAMILIES[target],
                    "axioms": axioms,
                }
            )
        with Path(args.output).open("x", encoding="utf-8") as stream:
            for row in rows:
                stream.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
        print(f"extracted {len(rows)} declarations from openai/math {UPSTREAM_REVISION}")
    except (OSError, subprocess.CalledProcessError, ValueError, json.JSONDecodeError) as exc:
        print(f"sample extraction error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
