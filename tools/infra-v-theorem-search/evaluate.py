#!/usr/bin/env python3
"""Run the checked-in bilingual search cases and emit a compact report."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from search import read_annotations, read_jsonl, search_records


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", required=True)
    parser.add_argument("--annotations", required=True)
    parser.add_argument("--cases", required=True)
    parser.add_argument("--report", help="write Markdown report; default stdout")
    args = parser.parse_args()
    try:
        records = read_jsonl(args.index, index=True)
        annotations = read_annotations(args.annotations)
        cases = read_jsonl(args.cases)
        positives = [case for case in cases if case.get("kind") == "positive"]
        negatives = [case for case in cases if case.get("kind") == "negative"]
        if not positives or not negatives:
            raise ValueError("benchmark must contain positive and negative cases")

        rows: list[tuple[dict, list[dict], list[dict]]] = []
        failures: list[str] = []
        top1_hits = 0
        top5_hits = 0
        false_positives = 0
        for case in cases:
            if not isinstance(case.get("query"), str):
                raise ValueError(f"{case.get('id', '<unknown>')}: query must be a string")
            found, blocked = search_records(records, annotations, case["query"], 5)
            names = [row["name"] for row in found]
            if case["kind"] == "positive":
                expected = set(case.get("expected_names", []))
                top1 = bool(names and names[0] in expected)
                top5 = bool(expected.intersection(names[:5]))
                top1_hits += int(top1)
                top5_hits += int(top5)
                if not top1:
                    failures.append(f"{case['id']}: top-1 {names[:1]} missed {sorted(expected)}")
                if not top5:
                    failures.append(f"{case['id']}: top-5 missed {sorted(expected)}")
            elif case["kind"] == "negative":
                top1 = top5 = False
                if found:
                    false_positives += 1
                    failures.append(f"{case['id']}: expected empty, got {names[:5]}")
                if case.get("expected_guard"):
                    guard_names = {entry["intent"] for entry in blocked}
                    if case["expected_guard"] not in guard_names:
                        failures.append(
                            f"{case['id']}: expected scope guard {case['expected_guard']}, got {sorted(guard_names)}"
                        )
            else:
                raise ValueError(f"{case.get('id', '<unknown>')}: kind must be positive or negative")
            rows.append((case, found, blocked))

        lines = [
            "# Theorem search benchmark",
            "",
            f"Candidate rows: {len(records)}; positive queries: {len(positives)}; negative queries: {len(negatives)}.",
            f"Positive Top-1: {top1_hits}/{len(positives)}; positive Top-5: {top5_hits}/{len(positives)}; negative false positives: {false_positives}/{len(negatives)}.",
            "",
            "| ID | Query | Kind | Top-1 | Top-5 | Returned candidates / filtered scope |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        for case, found, blocked in rows:
            names = ", ".join(row["name"] for row in found[:5]) or "∅"
            filtered = ", ".join(f"{entry['name']} ({entry['intent']})" for entry in blocked) or "none"
            if case["kind"] == "positive":
                expected = set(case.get("expected_names", []))
                top1 = bool(found and found[0]["name"] in expected)
                top5 = bool(expected.intersection(row["name"] for row in found[:5]))
                top1_text, top5_text = ("yes" if top1 else "no"), ("yes" if top5 else "no")
            else:
                top1_text = top5_text = "n/a"
            query = case["query"].replace("|", "\\|")
            lines.append(
                f"| {case['id']} | {query} | {case['kind']} | {top1_text} | {top5_text} | {names}; guarded: {filtered} |"
            )
        lines.extend(["", "## Failures", ""])
        if failures:
            lines.extend(f"- {failure}" for failure in failures)
        else:
            lines.append("None.")
        report = "\n".join(lines) + "\n"
        if args.report:
            with Path(args.report).open("x", encoding="utf-8") as stream:
                stream.write(report)
        else:
            sys.stdout.write(report)
    except (OSError, ValueError) as exc:
        print(f"benchmark error: {exc}", file=sys.stderr)
        return 2
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
