from __future__ import annotations

import json
import re
import sys
from pathlib import Path

root = Path(__file__).parent
allowed_decls: dict[str, set[str]] = {}
config_theorems: set[str] = set()
config_solutions: set[str] = set()
for path in sorted((root / "config").glob("*.json")):
    data = json.loads(path.read_text())
    if data.get("definition_names") != []:
        raise SystemExit(f"{path.name}: unexpected definition_names")
    config_solutions.add(data["solution_module"])
    permitted = set(data["permitted_axioms"])
    for name in data["theorem_names"]:
        if name in allowed_decls:
            raise SystemExit(f"duplicate configured theorem: {name}")
        config_theorems.add(name)
        allowed_decls[name] = permitted

expected_solutions = {
    "OAI.NumberTheory.TotientAsymptotic.UnconditionalMain",
    "OAI.NumberTheory.TotientAsymptotic.Main",
}
if config_solutions != expected_solutions:
    raise SystemExit(f"Comparator solution_module mismatch: {sorted(config_solutions)}")

check_text = (root / "Check.lean").read_text()
checked = re.findall(r"^#check\s+([^\s]+)\s*$", check_text, re.M)
printed = re.findall(r"^#print axioms\s+([^\s]+)\s*$", check_text, re.M)
if len(checked) != 5 or set(checked) != config_theorems:
    raise SystemExit(f"Check.lean #check list differs from Comparator snapshots: {checked}")
if len(printed) != 5 or set(printed) != config_theorems:
    raise SystemExit(f"Check.lean theorem list differs from Comparator snapshots: {printed}")

output = Path(sys.argv[1] if len(sys.argv) > 1 else "axioms.log").read_text()
pattern = re.compile(r"'([^']+)' depends on axioms: \[([^\]]*)\]")
found: dict[str, set[str]] = {}
for name, raw_axioms in pattern.findall(output):
    if name in found:
        raise SystemExit(f"duplicate axiom output for {name}")
    axioms = {item.strip() for item in raw_axioms.split(",") if item.strip()}
    found[name] = axioms

if set(found) != config_theorems:
    raise SystemExit(f"missing/extra axiom output: {sorted(set(found) ^ config_theorems)}")
for name, axioms in sorted(found.items()):
    extra = axioms - allowed_decls[name]
    if extra:
        raise SystemExit(f"{name}: unpermitted axioms {sorted(extra)}")
    print(f"OK {name}: {', '.join(sorted(axioms)) or '(none)'}")
