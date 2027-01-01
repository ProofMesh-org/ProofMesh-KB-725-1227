"""Cross-check s237-v1 JSON files, without invoking the search program."""
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("exact_s237", ROOT / "verify.py")
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


def inspect(file):
    match = re.fullmatch(r"([1-9][0-9]*)-(real|integer)\.json", file.name)
    if not match:
        return None
    if file.stat().st_size > 32 * 1024 * 1024:
        raise ValueError("unexpectedly large fixture")
    raw = file.read_bytes()
    doc = v.parse(raw)
    result = v.verify(doc, int(match[1]), match[2], 10_000_000)
    result["input_sha256"] = hashlib.sha256(raw).hexdigest()
    result["file"] = file.name
    if result["status"] == "proved":
        result["den"] = doc["den"]
        # These are in-memory corruptions of the freshly read JSON only.
        missing = dict(doc, weights=doc["weights"][:-1])
        false_mode = dict(doc, mode="integer" if match[2] == "real" else "real")
        false_first = dict(doc, D=doc["D"] + 1)
        negated = dict(doc, dual=[[d, -a] for d, a in doc["dual"]])
        surrogates = [missing, false_mode, false_first, negated]
        if doc["den"] != 1:
            # Check the type rule independently of the requested mode.
            try:
                v.verify(dict(doc, mode="integer"))
            except v.Rejected:
                pass
            else:
                raise ValueError("den>1 incorrectly accepted as integer")
    else:
        surrogates = [dict(doc, D=1), dict(doc, weights=[])]
    for bad in surrogates:
        try:
            v.verify(bad, int(match[1]), match[2], 10_000_000)
        except v.Rejected:
            continue
        raise ValueError("bad mutation accepted for " + file.name)
    result["mutation_checks"] = len(surrogates) + int(doc.get("den", 1) != 1)
    return result


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "search_any"
    rows = [r for r in map(inspect, sorted(folder.glob("*.json"))) if r is not None]
    if not rows:
        raise SystemExit("No N-mode.json certificates found")
    print(json.dumps({"checked": len(rows), "rejected": sum(r["mutation_checks"] for r in rows),
                      "results": rows}, indent=2))
