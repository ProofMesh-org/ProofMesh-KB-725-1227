#!/usr/bin/env python3
"""Write the W-side JSONL evidence rows from the fixed upstream checkout."""

from __future__ import annotations

import hashlib
import argparse
import json
import os
import re
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parent
UPSTREAM = ROOT / ".lake/openai-math"
REVISION = "a2bbc6fd79ca59f967fa6599169d1e688ca75185"
EXPECTED = {
    "OAI.NumberTheory.Jacobsthal.Main": {
        "path": "lean/OAI/NumberTheory/Jacobsthal/Main.lean",
        "challenges": [
            "lean/ComparatorChallenges/Jacobsthal.json",
            "lean/ComparatorChallenges/JacobsthalImproved.json",
        ],
    },
    "OAI.NumberTheory.Ostmann.Main": {
        "path": "lean/OAI/NumberTheory/Ostmann/Main.lean",
        "challenges": ["lean/ComparatorChallenges/OstmannPrimes.json"],
    },
}
EXPECTED_SMOKE = {
    "OAI.NumberTheory.Jacobsthal.Conclusions.JacobsthalFinite": {
        "path": "lean/OAI/NumberTheory/Jacobsthal/Conclusions/JacobsthalFinite.lean",
        "baseline_log": "jacobsthal-small-build.log",
    },
    "OAI.NumberTheory.Ostmann.FiniteCRT": {
        "path": "lean/OAI/NumberTheory/Ostmann/FiniteCRT.lean",
        "baseline_log": "ostmann-small-build.log",
    },
}
EXPECTED_MIXED = {
    "OAI.NumberTheory.Jacobsthal.Main": {
        "path": "lean/OAI/NumberTheory/Jacobsthal/Main.lean",
        "challenges": [
            "lean/ComparatorChallenges/Jacobsthal.json",
            "lean/ComparatorChallenges/JacobsthalImproved.json",
        ],
        "baseline_log": "jacobsthal-main-build.log",
        "example_log": "jacobsthal-main-example.log",
        "axiom": "OAI.Erdos970.Erdos970Final.erdos_970_quadratic",
    },
    "OAI.NumberTheory.Ostmann.FiniteCRT": {
        "path": "lean/OAI/NumberTheory/Ostmann/FiniteCRT.lean",
        "baseline_log": "ostmann-finitecrt-build.log",
        "example_log": "ostmann-finitecrt-example.log",
        "axiom": "OAI.Ostmann.shifted_difference_coprime",
    },
}
CHECKS = [
    ("baseline-jacobsthal-build.log", None),
    ("baseline-jacobsthal-example.log", ["OAI.Erdos970.Erdos970Final.erdos_970_quadratic"]),
    ("baseline-ostmann-build.log", None),
    ("baseline-ostmann-example.log", ["OAI.Ostmann.main"]),
    (
        "joint-forward-build.log",
        None,
    ),
    (
        "joint-forward-example.log",
        ["OAI.Erdos970.Erdos970Final.erdos_970_quadratic", "OAI.Ostmann.main"],
    ),
    (
        "joint-reverse-example.log",
        ["OAI.Erdos970.Erdos970Final.erdos_970_quadratic", "OAI.Ostmann.main"],
    ),
]
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def direct_imports(source: str) -> list[str]:
    return re.findall(r"^import\s+([A-Za-z0-9_.]+)\s*$", source, flags=re.MULTILINE)


def inspect_log(path: Path, expected: list[str] | None) -> float:
    if not path.is_file():
        raise SystemExit(f"missing current-run log: {path}")
    output = path.read_text(encoding="utf-8")
    elapsed = re.search(r"^ELAPSED_SECONDS=([0-9]+(?:\.[0-9]+)?)$", output, re.MULTILINE)
    if elapsed is None:
        raise SystemExit(f"log is missing its successful-run timing record: {path}")
    success_markers = re.findall(r"^RUN_STATUS=success$", output, re.MULTILINE)
    lines = output.splitlines()
    if len(success_markers) != 1 or not lines or lines[-1] != "RUN_STATUS=success":
        raise SystemExit(f"log is missing its unique final post-success marker: {path}")
    if expected is not None:
        if "sorryAx" in output:
            raise SystemExit(f"forbidden sorryAx found in {path}")
        entries = re.findall(r"'([^']+)' depends on axioms:\s*\[([^\]]*)\]", output)
        names = [name for name, _ in entries]
        if set(names) != set(expected) or len(names) != len(expected):
            raise SystemExit(f"{path}: expected axiom output for {expected}, got {names}")
        for name, raw_axioms in entries:
            axioms = {axiom.strip() for axiom in raw_axioms.split(",") if axiom.strip()}
            extra = axioms - ALLOWED_AXIOMS
            if extra:
                raise SystemExit(f"{path}: {name} uses disallowed axioms {sorted(extra)}")
    return float(elapsed.group(1))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--logs-dir", type=Path, default=ROOT / "run-logs")
    parser.add_argument("--output", type=Path, default=ROOT / "run-logs/joint.jsonl")
    parser.add_argument(
        "--candidate",
        action="store_true",
        help="write source/lock records with candidate status and no build claims",
    )
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="write evidence for the smaller JacobsthalFinite/FiniteCRT joint replay",
    )
    parser.add_argument(
        "--mixed-main-finitecrt",
        action="store_true",
        help="write evidence for Jacobsthal.Main + Ostmann.FiniteCRT in both import orders",
    )
    args = parser.parse_args()
    modes = sum((args.candidate, args.smoke, args.mixed_main_finitecrt))
    if modes > 1:
        raise SystemExit("--candidate, --smoke, and --mixed-main-finitecrt are mutually exclusive")

    # Do not leave an older verified artifact behind when this invocation fails.
    args.output.unlink(missing_ok=True)

    # Refuse to mark anything verified unless all evidence logs were emitted in this run.
    timings = {}
    if not args.candidate:
        if args.smoke:
            required_logs = [
                ("jacobsthal-small-build.log", None),
                ("ostmann-small-build.log", None),
                (
                    "joint-forward.log",
                    [
                        "OAI.Erdos970.NumberTheoryLean.JacobsthalFinite.exists_offset_one",
                        "OAI.Ostmann.shifted_difference_coprime",
                    ],
                ),
                (
                    "joint-reverse.log",
                    [
                        "OAI.Erdos970.NumberTheoryLean.JacobsthalFinite.exists_offset_one",
                        "OAI.Ostmann.shifted_difference_coprime",
                    ],
                ),
            ]
        elif args.mixed_main_finitecrt:
            required_logs = []
            for details in EXPECTED_MIXED.values():
                required_logs.extend(
                    [
                        (details["baseline_log"], None),
                        (details["example_log"], [details["axiom"]]),
                    ]
                )
            mixed_axioms = [details["axiom"] for details in EXPECTED_MIXED.values()]
            required_logs.extend(
                [
                    ("joint-forward.log", mixed_axioms),
                    ("joint-reverse.log", mixed_axioms),
                ]
            )
        else:
            required_logs = CHECKS
        for name, expected in required_logs:
            timings[name] = inspect_log(args.logs_dir / name, expected)

    actual_revision = subprocess.check_output(
        ["git", "-C", str(UPSTREAM), "rev-parse", "HEAD"], text=True
    ).strip()
    if actual_revision != REVISION:
        raise SystemExit(f"wrong openai/math revision: {actual_revision}")
    manifest_path = ROOT / "lake-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    mathlib = next(p for p in manifest["packages"] if p["name"] == "mathlib")
    if mathlib["rev"] != "d13f23b723b8a846827a245b89c10fc7d3f11612":
        raise SystemExit("root manifest does not pin the expected Mathlib revision")
    lean_version = (ROOT / "lean-toolchain").read_text(encoding="utf-8").strip()

    records = []
    selected = (
        EXPECTED_MIXED
        if args.mixed_main_finitecrt
        else EXPECTED_SMOKE if args.smoke else EXPECTED
    )
    for module, details in selected.items():
        source_path = UPSTREAM / details["path"]
        source_text = source_path.read_text(encoding="utf-8")
        challenge_configs = []
        for relative in details.get("challenges", []):
            config_path = UPSTREAM / relative
            config = json.loads(config_path.read_text(encoding="utf-8"))
            if config["solution_module"] != module:
                raise SystemExit(
                    f"{relative} points to {config['solution_module']}, expected proof module {module}"
                )
            challenge_configs.append(
                {"path": relative, "challenge_module": config["challenge_module"]}
            )
        if args.candidate:
            status, checks, group = "candidate", [], "openai-math-jacobsthal-ostmann"
        elif args.smoke:
            baseline_log = details["baseline_log"]
            status, group = "verified", "openai-math-jacobsthalfinite-finitecrt-smoke"
            checks = [
                {
                    "step": "standalone_build",
                    "passed": True,
                    "elapsed_seconds": timings[baseline_log],
                    "log": baseline_log,
                },
                {
                    "step": "joint_forward_import_examples_and_axioms",
                    "passed": True,
                    "elapsed_seconds": timings["joint-forward.log"],
                    "log": "joint-forward.log",
                    "axioms_allowed": sorted(ALLOWED_AXIOMS),
                },
                {
                    "step": "joint_reverse_import_examples_and_axioms",
                    "passed": True,
                    "elapsed_seconds": timings["joint-reverse.log"],
                    "log": "joint-reverse.log",
                    "axioms_allowed": sorted(ALLOWED_AXIOMS),
                },
            ]
        elif args.mixed_main_finitecrt:
            status, group = "verified", "openai-math-jacobsthal-main-finitecrt-mixed"
            checks = [
                {
                    "step": "standalone_build",
                    "passed": True,
                    "elapsed_seconds": timings[details["baseline_log"]],
                    "log": details["baseline_log"],
                },
                {
                    "step": "standalone_downstream_example_and_axioms",
                    "passed": True,
                    "elapsed_seconds": timings[details["example_log"]],
                    "log": details["example_log"],
                    "axioms_allowed": sorted(ALLOWED_AXIOMS),
                },
                {
                    "step": "joint_forward_import_examples_and_axioms",
                    "passed": True,
                    "elapsed_seconds": timings["joint-forward.log"],
                    "log": "joint-forward.log",
                    "axioms_allowed": sorted(ALLOWED_AXIOMS),
                },
                {
                    "step": "joint_reverse_import_examples_and_axioms",
                    "passed": True,
                    "elapsed_seconds": timings["joint-reverse.log"],
                    "log": "joint-reverse.log",
                    "axioms_allowed": sorted(ALLOWED_AXIOMS),
                },
            ]
        else:
            baseline_name = (
                "baseline-jacobsthal" if "Jacobsthal" in module else "baseline-ostmann"
            )
            status, group = "verified", "openai-math-jacobsthal-ostmann"
            checks = [
                {
                    "step": "standalone_build",
                    "passed": True,
                    "elapsed_seconds": timings[f"{baseline_name}-build.log"],
                    "log": f"{baseline_name}-build.log",
                },
                {
                    "step": "standalone_downstream_example_and_axioms",
                    "passed": True,
                    "elapsed_seconds": timings[f"{baseline_name}-example.log"],
                    "log": f"{baseline_name}-example.log",
                    "axioms_allowed": sorted(ALLOWED_AXIOMS),
                },
                {
                    "step": "joint_forward_import_examples_and_axioms",
                    "passed": True,
                    "elapsed_seconds": timings["joint-forward-example.log"],
                    "log": "joint-forward-example.log",
                    "axioms_allowed": sorted(ALLOWED_AXIOMS),
                },
                {
                    "step": "joint_reverse_import_examples_and_axioms",
                    "passed": True,
                    "elapsed_seconds": timings["joint-reverse-example.log"],
                    "log": "joint-reverse-example.log",
                    "axioms_allowed": sorted(ALLOWED_AXIOMS),
                },
            ]
        records.append(
            {
                "schema_version": 1,
                "repo": "openai/math",
                "revision": actual_revision,
                "module": module,
                "status": status,
                "checks": checks,
                "imports": direct_imports(source_text),
                "source_hash": sha256(source_path),
                "lean_version": lean_version,
                "mathlib_revision": mathlib["rev"],
                "manifest_hash": sha256(manifest_path),
                "source_path": details["path"],
                "joint_group": group,
                "challenge_configs": challenge_configs,
            }
        )
    modules = [record["module"] for record in records]
    if len(modules) != len(set(modules)):
        raise SystemExit(f"duplicate module records would be emitted: {modules}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.output.with_suffix(args.output.suffix + ".tmp")
    temporary.write_text(
        "".join(
            json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n"
            for record in records
        ),
        encoding="utf-8",
    )
    os.replace(temporary, args.output)
    print(f"wrote {len(records)} fixed-source records to {args.output}")


if __name__ == "__main__":
    main()
