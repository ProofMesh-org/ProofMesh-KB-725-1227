#!/usr/bin/env python3
import json
import re
from pathlib import Path


CONFIG = Path(".lake/openai-math/lean/ComparatorChallenges/ErdosReciprocal.json")
CHECK = Path("Check.lean")
LOG = Path("axioms.log")
EXPECTED_MODULE = "OAI.Combinatorics.Progressions.Main"
DOWNSTREAM_THEOREM = "primes_have_arbitrary_length_AP"


def fail(message: str) -> None:
    raise SystemExit(message)


config = json.loads(CONFIG.read_text())
if config.get("solution_module") != EXPECTED_MODULE:
    fail(f"unexpected solution_module: {config.get('solution_module')!r}")
theorems = config.get("theorem_names")
if theorems != ["OAI.Erdos3.manuscriptReciprocalProgressionTheorem"]:
    fail(f"unexpected theorem_names: {theorems!r}")
if config.get("definition_names") != []:
    fail(f"unexpected definition_names: {config.get('definition_names')!r}")

printed = re.findall(r"^#print axioms\s+([^\s]+)\s*$", CHECK.read_text(), re.MULTILINE)
expected_printed = theorems + [DOWNSTREAM_THEOREM]
if printed != expected_printed:
    fail(f"#print axioms declarations {printed!r} do not match expected declarations {expected_printed!r}")

pattern = re.compile(r"'([^']+)'\s+depends on axioms:\s*\[([^\]]*)\]", re.MULTILINE)
seen = {}
for name, raw in pattern.findall(LOG.read_text()):
    if name in seen:
        fail(f"duplicate axiom report for {name}")
    seen[name] = {item.strip() for item in raw.split(",") if item.strip()}

if set(seen) != set(expected_printed):
    fail(f"missing or unexpected axiom reports: {sorted(set(expected_printed) ^ set(seen))}")

allowed = set(config.get("permitted_axioms", []))
for theorem, axioms in seen.items():
    extra = axioms - allowed
    if extra:
        fail(f"{theorem}: disallowed axioms {sorted(extra)}; allowed set is {sorted(allowed)}")
for theorem in expected_printed:
    print(f"Axiom audit passed: {theorem} uses only the Comparator-allowed axioms {sorted(seen[theorem])}")
