#!/usr/bin/env python3
"""Generate Lean #check/#print commands from actual JSONL search results."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


LEAN_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_']*(?:\.[A-Za-z_][A-Za-z0-9_']*)*$")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--search", required=True, help="JSONL written by search.py")
    parser.add_argument("--output", required=True, help="new Lean file path; existing paths are refused")
    args = parser.parse_args()
    try:
        rows = []
        versions_by_name: dict[str, tuple[str, str]] = {}
        for line_no, raw in enumerate(Path(args.search).read_text(encoding="utf-8").splitlines(), 1):
            if not raw.strip():
                continue
            try:
                row = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{args.search}:{line_no}: invalid JSON: {exc.msg}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"{args.search}:{line_no}: expected a JSON object")
            if not isinstance(row.get("name"), str) or not LEAN_NAME.fullmatch(row["name"]):
                raise ValueError(f"{args.search}:{line_no}: invalid Lean declaration name")
            if not isinstance(row.get("import_module"), str) or not LEAN_NAME.fullmatch(row["import_module"]):
                raise ValueError(f"{args.search}:{line_no}: invalid Lean import module")
            if not isinstance(row.get("repo"), str) or not isinstance(row.get("revision"), str):
                raise ValueError(f"{args.search}:{line_no}: repo and revision are required")
            version = (row["repo"], row["revision"])
            previous = versions_by_name.get(row["name"])
            if previous is not None and previous != version:
                raise ValueError(
                    f"{args.search}:{line_no}: cannot check the same declaration name from multiple versions: "
                    f"{row['name']} appears in {previous} and {version}"
                )
            versions_by_name[row["name"]] = version
            rows.append(row)
        if not rows:
            raise ValueError("search result is empty; no Lean check file was generated")
        imports = list(dict.fromkeys(row["import_module"] for row in rows))
        declarations = list(dict.fromkeys(row["name"] for row in rows))
        lines = [f"import {module}" for module in imports]
        lines.append("")
        for name in declarations:
            lines.append(f"#check {name}")
            lines.append(f"#print axioms {name}")
        output = Path(args.output)
        with output.open("x", encoding="utf-8") as stream:
            stream.write("\n".join(lines) + "\n")
        print(f"generated {output} from {len(declarations)} retrieved declarations and {len(imports)} import module(s)")
    except (OSError, ValueError) as exc:
        print(f"check generation error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
