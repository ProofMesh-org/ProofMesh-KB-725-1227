#!/usr/bin/env python3
"""Offline Lean task board. Run python3 formal.py --help for the command list."""
import argparse
from hashlib import sha256
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import kernel
from board import Board, SPECIAL, decode, identifiers, locked, principal, questions, read, validate_review

EXAMPLE = Path(__file__).resolve().parent / "example"


def initialize(root):
    root.mkdir(parents=True, exist_ok=False)
    (root / "proofs").mkdir()
    for file in ["paper.md", "plan.json", "Definitions.lean",
                 "proofs/Step.lean", "proofs/Base.lean", "proofs/Value.lean"]:
        shutil.copyfile(EXAMPLE / file, root / file)
    return {"created": str(root), "next": "check spec"}


def sample_review(target, binding):
    return {"target": target, "binding": binding, "reviewer": "", "verdict": "",
            "evidence": {k: "" for k in questions(target)}}


def check(board, target, draft=False):
    if target not in board.cards and target not in SPECIAL:
        raise ValueError("Unknown target")
    if draft:
        if target not in board.cards or board.cards[target]["role"] != "proof" or not board.approved("spec"):
            raise ValueError("Drafts require an approved interface and a proof card")
        ids = [target]
    else:
        board.require_ready(target)
        ids = board.scope(target)
    source = kernel.render(board, ids, spec=target == "spec", draft=draft)
    prefix = "Contract_" if target == "spec" else "Draft_" if draft else ""
    inventory = kernel.compile_source(source, ["Formal." + prefix + k for k in ids],
                                      libraries=bool(board.lock))
    if draft:
        return {"status": "conditional_only", "kernel": inventory}
    binding = board.binding(target)
    # Never accept a build if its inputs were changed during compilation.
    latest = Board(board.root)
    if binding != latest.binding(target):
        raise ValueError("Inputs changed while compiling")
    board.state["builds"][target] = binding
    board.save()
    return {"status": "checked", "kernel": inventory, "review": sample_review(target, binding)}


def audit(board, report):
    validate_review(report, board.authors)
    target = report["target"]
    board.require_ready(target)
    binding = board.binding(target)
    if report["binding"] != binding or board.state["builds"].get(target) != binding:
        raise ValueError("Missing or obsolete build for this review")
    claims = board.state["claims"]
    if target == "spec" and claims:
        raise ValueError("Resolve outstanding claims before changing the interface")
    if target in claims and claims[target]["spec"] != board.spec:
        raise ValueError("Outstanding claim belongs to a different specification")
    if report["verdict"] == "pass":
        claims.pop(target, None)
    else:
        # A failed review may not be replaced by a PASS against the same stale check.
        board.state["builds"].pop(target, None)
    board.state["reviews"][target] = report
    board.save()
    return {"target": target, "status": "accepted" if report["verdict"] == "pass" else "hold"}


def claim(board, target, by, draft, release):
    principal(by)
    claims = board.state["claims"]
    if target not in board.cards and not release:
        raise ValueError("Claim a single card")
    if release:
        if target not in claims or claims[target]["by"] != by:
            raise ValueError("Not the recorded owner")
        del claims[target]
    else:
        if by not in board.authors or target in claims or board.approved(target):
            raise ValueError("Check author list and existing claims")
        if draft:
            if target not in board.status()["draft"]:
                raise ValueError("Not eligible for conditional work")
        else:
            board.require_ready(target)
        claims[target] = {"by": by, "spec": board.spec, "draft": draft}
    board.save()
    return {"claims": claims}


def bundle(board, output):
    # Regenerate from the approved inputs. Never copy a working tree.
    if not board.approved("full") or board.state["claims"]:
        raise ValueError("A reviewed full assembly with no open claims is required")
    if output.exists() or output.is_symlink() or output.resolve().is_relative_to(board.root.resolve()):
        raise ValueError("Use a new destination outside the project")
    source = kernel.render(board, board.order)
    if kernel.PRIVATE.search(source):
        raise ValueError("Potential private information in Lean source; review before exporting")
    result = check(board, "full")
    manifest = {
        "scope": "full",
        "source_sha256": sha256(source.encode()).hexdigest(),
        "lean": kernel.VERSION,
        "targets": board.order,
        "declarations": result["kernel"],
        "library_manifest_sha256": board.lock,
    }
    metadata = json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    if kernel.PRIVATE.search(metadata):
        raise ValueError("Potential private information in export metadata")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        stage = Path(tmp) / "package"
        stage.mkdir()
        (stage / "Result.lean").write_bytes(source.encode())
        (stage / "lean-toolchain").write_bytes(("leanprover/lean4:v" + kernel.VERSION + "\n").encode())
        (stage / "manifest.json").write_bytes(metadata.encode())
        os.rename(stage, output)
    return {"status": "local_candidate", "source_sha256": manifest["source_sha256"]}


def verify(root):
    """Recompile a source-reviewed candidate without any project state or implicit output."""
    if {p.name for p in root.iterdir()} != {"Result.lean", "manifest.json", "lean-toolchain"}:
        raise ValueError("Expected the three candidate files only")
    if read(root / "lean-toolchain") != "leanprover/lean4:v" + kernel.VERSION + "\n":
        raise ValueError("Unexpected candidate toolchain")
    source = read(root / "Result.lean")
    metadata = read(root / "manifest.json")
    data = decode(metadata)
    if (not isinstance(data, dict) or set(data) != {"scope", "lean", "source_sha256", "targets",
                                                  "declarations", "library_manifest_sha256"}
            or data["scope"] != "full" or data["lean"] != kernel.VERSION
            or data["source_sha256"] != sha256(source.encode()).hexdigest()
            or not source.endswith(kernel.REPORT) or kernel.PRIVATE.search(source + metadata)):
        raise ValueError("Candidate content or metadata does not match the export contract")
    targets = data["targets"]
    if (not identifiers(targets) or not targets
            or targets != re.findall(r"^theorem ([A-Z][A-Za-z0-9]{0,47}) : ", source, re.M)):
        raise ValueError("Candidate target list does not match generated theorems")
    lock = data["library_manifest_sha256"]
    imports = re.findall(r"^import (.+)$", source, re.M)
    if (imports[:1] != ["Lean"] or bool(imports[1:]) != (lock is not None)
            or not all(re.fullmatch(r"Mathlib(?:\.[A-Za-z][A-Za-z0-9_]*)*", name) for name in imports[1:])
            or lock is not None and (not isinstance(lock, str) or not re.fullmatch("[a-f0-9]{64}", lock))):
        raise ValueError("Candidate dependency information is inconsistent")
    inventory = kernel.compile_source(source, ["Formal." + k for k in targets], libraries=bool(lock))
    if inventory != data["declarations"]:
        raise ValueError("Recompiled declarations or axioms differ from the manifest")
    return {"status": "recompiled", "scope": "full", "source_sha256": data["source_sha256"]}


def execute(args):
    root = args.project
    if args.action == "init":
        return initialize(root)
    if not root.is_dir() or root.is_symlink():
        raise ValueError("Expected an existing project directory")
    if args.action == "verify":
        return verify(root)
    with locked(root):
        board = Board(root)
        if args.action == "queue":
            return board.status()
        if args.action == "check":
            return check(board, args.target, args.draft)
        if args.action == "audit":
            return audit(board, decode(read(args.file)))
        if args.action == "bundle":
            return bundle(board, args.destination)
        return claim(board, args.target, args.by, args.draft, args.action == "release")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("project", type=Path)
    commands = p.add_subparsers(dest="action", required=True)
    commands.add_parser("init", help="Create a new project using the original sample")
    commands.add_parser("verify", help="Recompile a trusted three-file candidate and compare with its manifest")
    commands.add_parser("queue", help="Show gate status, ready cards and conditional candidates")
    for action in ("check", "claim", "release"):
        sub = commands.add_parser(action, help={"check": "Compile spec, one card, core or full",
            "claim": "Reserve a card", "release": "Return a card"}[action])
        sub.add_argument("target")
        if action != "check":
            sub.add_argument("--by", required=True)
        if action != "release":
            sub.add_argument("--draft", action="store_true", help="Only a conditional proof")
        else:
            sub.set_defaults(draft=False)
    commands.add_parser("audit", help="Record a separate review").add_argument("file", type=Path)
    commands.add_parser("bundle", help="Produce a local proof candidate").add_argument("destination", type=Path)
    args = p.parse_args()
    try:
        data = execute(args)
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 1 if data.get("status") == "hold" else 0
    except (ValueError, KeyError, TypeError, OSError, subprocess.TimeoutExpired) as exc:
        print("HOLD:", str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
