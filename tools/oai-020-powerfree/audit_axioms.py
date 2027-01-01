#!/usr/bin/env python3
"""Check the pinned Comparator theorem list and its permitted Lean axioms."""

import json
import re
import subprocess
import sys
from pathlib import Path

UPSTREAM_SHA = "a2bbc6fd79ca59f967fa6599169d1e688ca75185"
CONFIG_PATH = "lean/ComparatorChallenges/PowerFreeValues.json"


def fail(message: str) -> None:
    raise SystemExit(f"axiom audit failed: {message}")


log_path = Path(sys.argv[1] if len(sys.argv) > 1 else "axioms.log")
check_path = Path(sys.argv[2] if len(sys.argv) > 2 else "Check.lean")
config_text = subprocess.check_output(
    ["git", "-C", ".lake/openai-math", "show", f"{UPSTREAM_SHA}:{CONFIG_PATH}"],
    text=True,
)
config = json.loads(config_text)
expected = set(config["theorem_names"])
allowed = set(config["permitted_axioms"])
check_source = check_path.read_text()

checked = set(re.findall(r"(?m)^#check\s+([\w.]+)\s*$", check_source))
printed = set(re.findall(r"(?m)^#print axioms\s+([\w.]+)\s*$", check_source))
if checked != expected:
    fail(f"#check targets {sorted(checked)} do not match configured theorems {sorted(expected)}")
if printed != expected:
    fail(f"#print axioms targets {sorted(printed)} do not match configured theorems {sorted(expected)}")

output = log_path.read_text()
matches = re.findall(
    r"(?m)^'([^']+)' depends on axioms:\s*\[([^\]]*)\]", output
)
seen: dict[str, set[str]] = {}
for name, raw_axioms in matches:
    if name in seen:
        fail(f"duplicate axiom output for {name}")
    axioms = {item.strip() for item in raw_axioms.split(",") if item.strip()}
    seen[name] = axioms

if set(seen) != expected:
    fail(f"reported declarations {sorted(seen)} do not match {sorted(expected)}")
for name, axioms in seen.items():
    extra = axioms - allowed
    if extra:
        fail(f"{name} uses unpermitted axioms {sorted(extra)}")

print(f"axiom audit passed for {len(expected)} configured theorem(s): {', '.join(sorted(expected))}")
