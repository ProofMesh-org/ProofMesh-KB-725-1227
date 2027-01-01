#!/usr/bin/env python3
import re
import sys
from pathlib import Path

expected = {
    "OAI.Ostmann.inverseGoldbach",
    "OAI.Ostmann.twoInfiniteSummandsImpossible",
    "OAI.Ostmann.main",
}
allowed = {"propext", "Classical.choice", "Quot.sound"}
try:
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
except (IndexError, OSError) as error:
    sys.exit(f"cannot read axiom log: {error}")
reports = re.findall(r"'([^']+)' depends on axioms: \[([^\]]*)\]", text)
if len(reports) != 3 or {name for name, _ in reports} != expected:
    sys.exit(f"expected exactly these three axiom reports, got {[name for name, _ in reports]}")
bad = {
    name: {axiom.strip() for axiom in axioms.split(",") if axiom.strip()} - allowed
    for name, axioms in reports
}
bad = {name: axioms for name, axioms in bad.items() if axioms}
if bad:
    sys.exit(f"disallowed axioms: {bad}")
print("All three Ostmann theorems use only the permitted axioms.")
