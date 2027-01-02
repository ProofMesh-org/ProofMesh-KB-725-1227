import json
from pathlib import Path


config = json.loads(Path(".lake/FourierLLogL.json").read_text())
expected_names = config["theorem_names"]
allowed_axioms = set(config["permitted_axioms"])
if config["solution_module"] != "OAI.Analysis.FourierLLogL.PaperMain":
    raise SystemExit(f"unexpected solution module: {config['solution_module']}")
if expected_names != ["OAI.FourierLLogL.paperMain"]:
    raise SystemExit(f"unexpected theorem list: {expected_names}")

check_source = Path("Check.lean").read_text()
printed_names = [
    line.removeprefix("#print axioms ").strip()
    for line in check_source.splitlines()
    if line.startswith("#print axioms ")
]
if printed_names != expected_names:
    raise SystemExit(f"Check.lean declarations {printed_names} do not match config {expected_names}")

lines = Path("check.log").read_text().splitlines()
matches = []
index = 0
while index < len(lines):
    line = lines[index]
    if "depends on axioms:" not in line:
        index += 1
        continue
    before, tail = line.split("depends on axioms:", 1)
    quoted = before.split("'")
    if len(quoted) < 3:
        raise SystemExit(f"cannot read declaration name from Lean output: {line}")
    name = quoted[1]
    while "]" not in tail and index + 1 < len(lines):
        index += 1
        tail += " " + lines[index]
    if "[" not in tail or "]" not in tail:
        raise SystemExit(f"unterminated axiom list for {name}")
    raw_axioms = tail.split("[", 1)[1].split("]", 1)[0]
    matches.append((name, raw_axioms))
    index += 1

seen = [name for name, _ in matches]
if seen != expected_names:
    raise SystemExit(f"Lean axiom output {seen} does not match config {expected_names}")

for name, raw_axioms in matches:
    actual = {axiom.strip() for axiom in raw_axioms.split(",") if axiom.strip()}
    extra = actual - allowed_axioms
    if extra:
        raise SystemExit(f"{name}: disallowed axioms {sorted(extra)}; allowed {sorted(allowed_axioms)}")
    print(f"{name}: axioms subset check passed: {sorted(actual)}")
