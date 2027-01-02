#!/usr/bin/env python3
"""Require exactly the configured theorem names and permitted Lean axioms."""

import json
import re
import sys
from pathlib import Path


config = json.loads(Path("PrimeGaps.json").read_text())
expected = set(config["theorem_names"])
allowed = set(config["permitted_axioms"])
check = Path("Check.lean").read_text()
printed = {
    line.removeprefix("#print axioms ").strip()
    for line in check.splitlines()
    if line.startswith("#print axioms ")
}
if printed != expected:
    sys.exit(f"Check.lean axiom targets differ from PrimeGaps.json: {printed ^ expected}")

output = Path("axioms.log").read_text()
matches = re.findall(
    r"'([^']+)' depends on axioms:\s*\[([^\]]*)\]", output, flags=re.DOTALL
)
seen = {}
for name, deps in matches:
    if name in seen:
        sys.exit(f"duplicate axiom report for {name}")
    actual = {axiom.strip() for axiom in deps.split(",") if axiom.strip()}
    extra = actual - allowed
    if extra:
        sys.exit(f"{name} uses unpermitted axioms: {sorted(extra)}")
    seen[name] = actual

if set(seen) != expected or len(matches) != len(expected):
    sys.exit(f"missing or unexpected axiom reports: {set(seen) ^ expected}")

for name in sorted(seen):
    print(f"{name}: {', '.join(sorted(seen[name])) or '(none)'}")
