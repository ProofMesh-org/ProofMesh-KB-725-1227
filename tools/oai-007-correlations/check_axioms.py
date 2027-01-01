"""Check the Lean report against both pinned Comparator configurations."""
import json
import re
from pathlib import Path

configs = Path(".lake/openai-math/lean/ComparatorChallenges")
expected = {
    "OrdinaryElliott": (
        "OAI.NumberTheory.OrdinaryCorrelations.Elliott.Main",
        {"OAI.OrdinaryCorrelations.binary_corrected_elliott"},
    ),
    "OrdinaryTwoPointCorrelations": (
        "OAI.NumberTheory.TwoPointCorrelations.FinalMain",
        {
            "OAI.OrdinaryTwoPointCorrelations.liouville_log_saving",
            "OAI.OrdinaryTwoPointCorrelations.binary_corrected_elliott",
            "OAI.OrdinaryTwoPointCorrelations.affine_corrected_elliott",
        },
    ),
}
baseline = {"propext", "Classical.choice", "Quot.sound"}
allowed = {}
for name, (solution_module, theorem_names) in expected.items():
    config = json.loads((configs / f"{name}.json").read_text())
    if config["solution_module"] != solution_module:
        raise SystemExit(f"{name}: unexpected solution module {config['solution_module']}")
    if set(config["theorem_names"]) != theorem_names:
        raise SystemExit(f"{name}: theorem_names differ from the required four-result scope")
    if config["definition_names"]:
        raise SystemExit(f"{name}: unexpected required definitions {config['definition_names']}")
    permitted = set(config["permitted_axioms"])
    if not permitted <= baseline:
        raise SystemExit(f"{name}: unsupported permitted axioms {permitted - baseline}")
    for theorem in theorem_names:
        allowed[theorem] = permitted

report = Path(".lake/axioms.log").read_text()
seen = set()
reports = re.findall(r"'([^']+)' depends on axioms: \[([^\]]*)\]", report)
for name, axioms in reports:
    if name not in allowed:
        raise SystemExit(f"Unexpected theorem in axiom report: {name}")
    extra = {a.strip() for a in axioms.split(",") if a.strip()} - allowed[name]
    if extra:
        raise SystemExit(f"{name}: unexpected axioms {extra}")
    seen.add(name)
if len(reports) != 4 or seen != set(allowed):
    raise SystemExit(f"Expected four reports, saw {seen}, missing {allowed.keys() - seen}")
print("Verified four configured theorem statements and their allowed axioms.")
