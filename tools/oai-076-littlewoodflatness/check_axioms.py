#!/usr/bin/env python3
"""Require both pinned OAI theorem axiom reports and reject unapproved axioms."""

import json
import re
import sys
from pathlib import Path


EXPECTED_CONFIGS = {
    "AsymptoticallyMinimalLittlewood.json": {
        "challenge_module": "ComparatorChallenges.AsymptoticallyMinimalLittlewood",
        "solution_module": "OAI.Analysis.Littlewood.Main",
        "theorem_names": ["OAI.AsymptoticallyMinimalLittlewood.main"],
        "definition_names": [],
        "permitted_axioms": ["propext", "Quot.sound", "Classical.choice"],
        "enable_nanoda": False,
    },
    "LittlewoodFiniteFlatness.json": {
        "challenge_module": "ComparatorChallenges.LittlewoodFiniteFlatness",
        "solution_module": "OAI.Analysis.Littlewood.FiniteFlatness",
        "theorem_names": ["OAI.AsymptoticallyMinimalLittlewoodFiniteFlatness.main"],
        "definition_names": [],
        "permitted_axioms": ["propext", "Quot.sound", "Classical.choice"],
        "enable_nanoda": False,
    },
}
EXPECTED = {
    theorem: set(config["permitted_axioms"])
    for config in EXPECTED_CONFIGS.values()
    for theorem in config["theorem_names"]
}
REPORT = re.compile(r"^'(?P<name>[^']+)' depends on axioms: \[(?P<axioms>[^]]*)\]$")


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("usage: check_axioms.py AXIOM_LOG")
    for filename, expected in EXPECTED_CONFIGS.items():
        config = json.loads(
            (Path("comparator-configs") / filename).read_text(encoding="utf-8")
        )
        if config != expected:
            raise SystemExit(f"Comparator snapshot mismatch: {filename}")
    output = Path(sys.argv[1]).read_text(encoding="utf-8")
    seen: dict[str, set[str]] = {}
    for line in output.splitlines():
        match = REPORT.fullmatch(line.strip())
        if match is None:
            continue
        name = match.group("name")
        axioms = {item.strip() for item in match.group("axioms").split(",") if item.strip()}
        if name in seen:
            raise SystemExit(f"duplicate axiom report for {name}")
        seen[name] = axioms

    missing = set(EXPECTED) - set(seen)
    extra = set(seen) - set(EXPECTED)
    if missing or extra:
        raise SystemExit(f"axiom report mismatch; missing={sorted(missing)}, extra={sorted(extra)}")
    for name, allowed in EXPECTED.items():
        unexpected = seen[name] - allowed
        if unexpected:
            raise SystemExit(f"{name} has unapproved axioms: {sorted(unexpected)}")
    print("AXIOMS_OK", "; ".join(f"{name}: {sorted(seen[name])}" for name in EXPECTED))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
