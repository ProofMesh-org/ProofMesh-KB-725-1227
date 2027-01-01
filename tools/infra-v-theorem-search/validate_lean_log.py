#!/usr/bin/env python3
"""Check that Lean printed every retrieved declaration and only allowed axioms."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


AXIOM_LINE = re.compile(r"'([^']+)' depends on axioms:\s*\[([^\]]*)\]")
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
ANSI_ESCAPE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")


def checked_type(output: str, name: str) -> str | None:
    match = re.search(rf"(?m)^\s*{re.escape(name)}\s*:\s*(\S.*)$", output)
    return " ".join(match.group(1).split()) if match else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--search", required=True)
    parser.add_argument("--log", required=True)
    args = parser.parse_args()
    try:
        rows = [json.loads(line) for line in Path(args.search).read_text(encoding="utf-8").splitlines() if line.strip()]
        output = ANSI_ESCAPE.sub("", Path(args.log).read_text(encoding="utf-8"))
        if not rows:
            raise ValueError("search result is empty; no Lean declarations can be verified")
        if re.search(r"(?im)\berror\s*:", output):
            raise ValueError("Lean log contains an error diagnostic")
        expected = list(dict.fromkeys(row["name"] for row in rows))
        missing_checks = [name for name in expected if checked_type(output, name) is None]
        if missing_checks:
            raise ValueError(f"Lean output omitted #check declarations: {missing_checks}")
        for name in expected:
            row = next(row for row in rows if row["name"] == name)
            indexed_signature = row.get("signature")
            actual_type = checked_type(output, name)
            if isinstance(indexed_signature, str) and actual_type != " ".join(indexed_signature.split()):
                raise ValueError(
                    f"{name} #check type differs from index: index={indexed_signature!r}, lean={actual_type!r}"
                )
        entries = AXIOM_LINE.findall(output)
        names = [name for name, _ in entries]
        if set(names) != set(expected) or len(names) != len(expected):
            raise ValueError(f"axiom output declarations differ: expected {expected}, saw {names}")
        for name, raw_axioms in entries:
            axioms = {axiom.strip() for axiom in raw_axioms.split(",") if axiom.strip()}
            unexpected = axioms - ALLOWED_AXIOMS
            if unexpected:
                raise ValueError(f"{name} uses unexpected axioms: {sorted(unexpected)}")
            row = next(row for row in rows if row["name"] == name)
            if row.get("axioms") is not None and axioms != set(row["axioms"]):
                raise ValueError(f"{name} axioms differ from index: index={row['axioms']}, lean={sorted(axioms)}")
        print(f"Lean #check and axiom output verified for {len(expected)} retrieved declaration(s).")
    except (KeyError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Lean log validation error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
