#!/usr/bin/env python3
"""Require exactly the expected declarations and an explicit axiom allowlist."""

from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path


ALLOWED = {"propext", "Classical.choice", "Quot.sound"}


def main() -> int:
    if len(sys.argv) < 3:
        raise SystemExit("usage: check_axioms.py LOG EXPECTED_DECLARATION [EXPECTED_DECLARATION ...]")
    log_path = Path(sys.argv[1])
    expected = set(sys.argv[2:])
    output = log_path.read_text(encoding="utf-8")
    if (
        len(re.findall(r"^RUN_STATUS=success$", output, re.MULTILINE)) != 1
        or not output.splitlines()
        or output.splitlines()[-1] != "RUN_STATUS=success"
    ):
        raise SystemExit(f"{log_path}: missing unique final post-success marker")
    if "sorryAx" in output:
        raise SystemExit(f"{log_path}: forbidden sorryAx appeared in Lean output")
    entries = re.findall(r"'([^']+)' depends on axioms:\s*\[([^\]]*)\]", output)
    counts = Counter(name for name, _ in entries)
    if set(counts) != expected:
        raise SystemExit(
            f"{log_path}: declarations differ: missing={sorted(expected - set(counts))}, "
            f"extra={sorted(set(counts) - expected)}"
        )
    duplicates = {name: count for name, count in counts.items() if count != 1}
    if duplicates:
        raise SystemExit(f"{log_path}: repeated axiom results: {duplicates}")
    for name, raw_axioms in entries:
        axioms = {axiom.strip() for axiom in raw_axioms.split(",") if axiom.strip()}
        extra = axioms - ALLOWED
        if extra:
            raise SystemExit(f"{log_path}: {name} uses disallowed axioms: {sorted(extra)}")
    print(f"{log_path}: checked {len(entries)} declarations against {sorted(ALLOWED)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
