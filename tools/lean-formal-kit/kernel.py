"""Render exact contracts, compile from source, inspect every local declaration."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ALLOW = {"propext", "Quot.sound", "Classical.choice"}
VERSION = "4.35.0"
# The filter narrows the input language. It cannot sandbox arbitrary Lean programs.
FORBIDDEN = re.compile(
    r"\b(?:sorry|admit|sorryAx|native_decide|ofReduceBool|ofReduceNat|unsafe|"
    r"implemented_by|extern|axiom|constant|skipKernelTC|opaque|partial|"
    r"run_tac|run_cmd|elab|macro|initialize|builtin_initialize|syntax|"
    r"set_option|import|attribute|register_option|namespace|section|end|"
    r"theorem|lemma|example|instance|deriving|mutual|notation|command_elab)\b|"
    r"#|@\[|--|/-|-/|[\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]"
)
PRIVATE = re.compile(
    r"(?:https?|file|ssh)://|(?:^|[\s\"'«(=])(?:/[^\s/]+/|[A-Za-z]:[\\/]|~/|\.\.[\\/]|\\\\)"
    r"|\b\S+@\S+\.\w+|"
    r"-----BEGIN .*?KEY|\b(?:gh[pousr]_|github_pat_|sk-)[a-zA-Z0-9_-]{10,}|"
    r"\b(?:password|token|api[_-]?key)\s*[:=]", re.I | re.M
)

# This block is generated only by the controller, never supplied by a worker.
REPORT = """
open Lean in
run_cmd do
  let mut items : Array Json := #[]
  for (sym, _) in (← getEnv).constants.map₂.toList do
    let deps ← Lean.collectAxioms sym
    items := items.push (toJson (sym.toString, deps.map (·.toString)))
  logInfo m!"KERNEL_REPORT: {Json.compress (toJson items)}"
"""


def guard(text, *, definitions=False, single=False):
    if not isinstance(text, str) or not text.strip() or FORBIDDEN.search(text):
        raise ValueError("Empty or disallowed Lean input")
    if single and ("\n" in text or "\r" in text or ":=" in text):
        raise ValueError("A target must be one proposition on one line")
    if not definitions and re.search(r"\b(?:def|abbrev|structure|inductive)\b", text):
        raise ValueError("Put shared definitions in Definitions.lean")
    return text.strip()


def render(board, ids, *, spec=False, draft=False):
    lines = ["import Lean"] + ["import " + module for module in board.plan["imports"]]
    lines.extend(["", "namespace Formal", "", board.definitions, ""])
    for key in ids:
        card = board.cards[key]
        goal = card["type"]
        if spec:
            lines.append(f"def Contract_{key} : Prop := ({goal})")
            continue
        # Proof bodies are always checked against the same explicit hypotheses.
        deps = card["uses"]
        binders = "".join(f" (h_{p} : ({board.cards[p]['type']}))" for p in deps)
        if draft:
            lines.append(f"theorem Draft_{key}{binders} : ({goal}) := by")
        else:
            lines.append(f"theorem {key} : ({goal}) := by")
            for parent in deps:
                lines.append(f"  have h_{parent} : ({board.cards[parent]['type']}) := {parent}")
        lines.extend("  " + line for line in board.proof(key).splitlines())
        if not draft:
            lines.append(f"example : ({goal}) := {key}")
        lines.append("")
    lines.append("end Formal")
    return "\n".join(lines) + "\n" + REPORT


def validate_report(items, expected):
    if not isinstance(items, list):
        raise ValueError("Invalid kernel report")
    inventory = {}
    for row in items:
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError("Invalid declaration")
        name, axioms = row
        if not isinstance(name, str) or name in inventory or not isinstance(axioms, list):
            raise ValueError("Duplicate or malformed declaration")
        if not all(isinstance(a, str) and a in ALLOW for a in axioms):
            raise ValueError(f"Unapproved axioms in {name}: {axioms}")
        inventory[name] = sorted(axioms)
    missing = set(expected) - inventory.keys()
    if missing:
        raise ValueError("Missing declarations: " + ", ".join(sorted(missing)))
    return inventory


def compile_source(source, expected, *, libraries=False):
    lean = os.environ.get("LEAN") or shutil.which("lean")
    if not lean or not Path(lean).is_absolute():
        raise ValueError("Set LEAN to the absolute path of an installed Lean executable")
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = "leanprover/lean4:v" + VERSION
    if not libraries:
        env.pop("LEAN_PATH", None)
    elif not all(Path(p).is_absolute() and Path(p).is_dir()
                 for p in env.get("LEAN_PATH", "").split(os.pathsep)):
        raise ValueError("Set LEAN_PATH to the absolute directories of your verified libraries")
    with tempfile.TemporaryDirectory() as temp:
        def invoke(args, text=None):
            return subprocess.run([lean, *args], cwd=temp, env=env, input=text, capture_output=True,
                                  encoding="utf8", timeout=300, check=False)
        version = invoke(["--version"])
        if version.returncode or not version.stdout.startswith("Lean (version " + VERSION + ","):
            raise ValueError("Use a preinstalled Lean " + VERSION + " executable")
        proc = invoke(["--stdin", "--json"], source)
    if proc.returncode:
        raise ValueError("Lean rejected the source.\n" + (proc.stdout + proc.stderr)[-3000:])
    reports = []
    for line in proc.stdout.splitlines():
        entry = json.loads(line)
        data = entry["data"]
        if entry["severity"] in {"error", "warning"}:
            raise ValueError("Lean diagnostic: " + data[:1200])
        if data.startswith("KERNEL_REPORT: "):
            reports.append(json.loads(data.removeprefix("KERNEL_REPORT: ")))
    if len(reports) != 1:
        raise ValueError("Expected exactly one kernel report")
    return validate_report(reports[0], expected)
