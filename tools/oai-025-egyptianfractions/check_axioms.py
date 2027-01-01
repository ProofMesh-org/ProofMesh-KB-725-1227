#!/usr/bin/env python3
"""Check that Check.lean audits exactly the configured theorem set and axioms."""

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
UPSTREAM = ROOT / ".lake/openai-math/lean/ComparatorChallenges"
CONFIGS = (
    UPSTREAM / "EgyptianFractions.json",
    UPSTREAM / "ShortEgyptianFractions.json",
)
CHECK_FILE = ROOT / "Check.lean"
AXIOMS_LOG = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "axioms.log"

expected = {}
for config_path in CONFIGS:
    config = json.loads(config_path.read_text())
    if config.get("definition_names") != []:
        raise SystemExit(f"unexpected definition audit entries in {config_path.name}")
    allowed = set(config["permitted_axioms"])
    for name in config["theorem_names"]:
        if name in expected:
            raise SystemExit(f"duplicate theorem in Comparator configs: {name}")
        expected[name] = allowed

check_source = CHECK_FILE.read_text()
checked_names = re.findall(r"^#check ([A-Za-z0-9_.]+)\s*$", check_source, re.M)
printed_names = re.findall(r"^#print axioms ([A-Za-z0-9_.]+)\s*$", check_source, re.M)
if len(checked_names) != len(set(checked_names)) or set(checked_names) != set(expected):
    raise SystemExit(
        "Check.lean #check set differs from Comparator configs: "
        f"missing={sorted(set(expected) - set(checked_names))}, "
        f"extra={sorted(set(checked_names) - set(expected))}"
    )
if len(printed_names) != len(set(printed_names)) or set(printed_names) != set(expected):
    raise SystemExit(
        "Check.lean #print axioms set differs from Comparator configs: "
        f"missing={sorted(set(expected) - set(printed_names))}, "
        f"extra={sorted(set(printed_names) - set(expected))}"
    )

log = AXIOMS_LOG.read_text()
matches = re.findall(
    r"'([^']+)' depends on axioms:\s*\[([^\]]*)\]", log, re.S
)
seen = {}
for name, raw_axioms in matches:
    if name in seen:
        raise SystemExit(f"duplicate #print axioms output for {name}")
    seen[name] = {axiom.strip() for axiom in raw_axioms.split(",") if axiom.strip()}

if set(seen) != set(expected):
    raise SystemExit(
        "Lean axiom output differs from Comparator configs: "
        f"missing={sorted(set(expected) - set(seen))}, "
        f"extra={sorted(set(seen) - set(expected))}"
    )

for name, axioms in seen.items():
    extra = axioms - expected[name]
    if extra:
        raise SystemExit(f"{name} uses unpermitted axioms: {sorted(extra)}")

print(f"Axiom audit passed for {len(seen)} configured theorems.")
