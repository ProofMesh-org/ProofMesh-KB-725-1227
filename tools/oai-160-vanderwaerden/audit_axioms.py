#!/usr/bin/env python3
"""Fail closed if the pinned challenge or Lean axiom audit drifts."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parent
UPSTREAM = ROOT / ".lake/openai-math/lean"
CHALLENGE = UPSTREAM / "ComparatorChallenges/QuantitativeVanDerWaerden.json"
SOLUTION_MODULE = "OAI.Combinatorics.ProgressionColoring.Main"
EXPECTED_THEOREM = "OAI.QuantitativeVanDerWaerden.uniform_lower_bound"


def fail(message: str) -> None:
    raise SystemExit(message)


def main() -> None:
    if len(sys.argv) != 2:
        fail("usage: audit_axioms.py AXIOMS_LOG")

    config = json.loads(CHALLENGE.read_text(encoding="utf-8"))
    if config.get("solution_module") != SOLUTION_MODULE:
        fail(f"unexpected solution_module: {config.get('solution_module')!r}")
    theorem_names = config.get("theorem_names")
    if theorem_names != [EXPECTED_THEOREM]:
        fail(f"unexpected theorem_names: {theorem_names!r}")
    if config.get("definition_names") != []:
        fail(f"unexpected definition_names: {config.get('definition_names')!r}")
    permitted = set(config.get("permitted_axioms", []))
    if not permitted:
        fail("challenge permitted_axioms is empty or missing")

    wrapper = (ROOT / "VanDerWaerden.lean").read_text(encoding="utf-8")
    if not re.search(rf"^import\s+{re.escape(SOLUTION_MODULE)}\s*$", wrapper, re.M):
        fail(f"VanDerWaerden.lean does not import {SOLUTION_MODULE}")

    check_source = (ROOT / "Check.lean").read_text(encoding="utf-8")
    printed = re.findall(r"^#print axioms\s+([^\s]+)\s*$", check_source, re.M)
    if Counter(printed) != Counter(theorem_names):
        fail(f"Check.lean #print axioms list differs from challenge: {printed!r}")

    output = Path(sys.argv[1]).read_text(encoding="utf-8")
    pattern = re.compile(r"^'([^']+)' depends on axioms: \[([^\]]*)\]$", re.M)
    matches = pattern.findall(output)
    if Counter(name for name, _ in matches) != Counter(theorem_names):
        fail(f"Lean axiom output missing, duplicated, or unexpected: {[n for n, _ in matches]!r}")

    for name, raw_axioms in matches:
        axioms = {part.strip() for part in raw_axioms.split(",") if part.strip()}
        extra = axioms - permitted
        if extra:
            fail(f"{name} uses unpermitted axioms: {sorted(extra)}")
        print(f"{name}: allowed axiom set {sorted(axioms)}")


if __name__ == "__main__":
    main()
