#!/usr/bin/env python3
"""Offline deterministic search over T's schema-v1 declaration JSONL."""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any, Iterable


STATUSES = {"candidate", "verified", "failed", "blocked", "untested"}
HEX_SHA = re.compile(r"^[0-9a-f]{40}$")
SYMBOLS = {
    "∀": " forall ",
    "∃": " exists ",
    "≤": " leq ",
    "≥": " geq ",
    "≠": " neq ",
    "∈": " in ",
    "∣": " divides ",
    "ℕ": " naturals ",
    "ℤ": " integers ",
    "ℝ": " reals ",
    "²": " squared ",
    "∞": " infinity ",
    "∆": " symmetric_difference ",
    "→": " to ",
}
WORD_RE = re.compile(r"[a-z0-9]+|[\u3400-\u4dbf\u4e00-\u9fff]+")
CJK_RE = re.compile(r"^[\u3400-\u4dbf\u4e00-\u9fff]+$")

# Small transparent synonym groups supplement, but never replace, per-record aliases.
SYNONYM_GROUPS = (
    ("coprime", "relatively prime", "互素", "互质"),
    ("quadratic", "second degree", "二次", "平方级"),
    ("iterated logarithm", "iterated-log", "log log", "loglog", "迭代对数", "双重对数"),
    ("upper bound", "bound", "上界", "界"),
    ("sumset", "sum set", "加法集", "和集"),
)


def normalize(text: str) -> str:
    value = text.casefold()
    for symbol, replacement in SYMBOLS.items():
        value = value.replace(symbol, replacement)
    value = value.replace("^2", " squared ")
    return unicodedata.normalize("NFKC", value)


def compact(text: str) -> str:
    return "".join(ch for ch in normalize(text) if ch.isalnum())


def exact_text(text: str) -> str:
    """Normalize Unicode form while preserving Lean identifier case and punctuation."""
    return unicodedata.normalize("NFKC", text).strip()


def module_prefix_match(query: str, module: str) -> bool:
    prefix = exact_text(query).rstrip(".")
    candidate = exact_text(module)
    return bool(prefix) and (candidate == prefix or candidate.startswith(prefix + "."))


def looks_like_lean_identifier(text: str) -> bool:
    return bool(
        re.fullmatch(r"[A-Za-z_][A-Za-z0-9_']*(?:\.[A-Za-z_][A-Za-z0-9_']*)+", text.strip())
        or re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*'", text.strip())
    )


def tokens(text: str) -> set[str]:
    result: set[str] = set()
    for match in WORD_RE.findall(normalize(text)):
        if CJK_RE.match(match):
            result.update(match)
            result.update(match[i : i + 2] for i in range(max(0, len(match) - 1)))
        else:
            result.add(match)
    for group in SYNONYM_GROUPS:
        if any(compact(term) in compact(text) for term in group):
            for term in group:
                for match in WORD_RE.findall(normalize(term)):
                    if CJK_RE.match(match):
                        result.update(match)
                        result.update(match[i : i + 2] for i in range(max(0, len(match) - 1)))
                    else:
                        result.add(match)
    return {token for token in result if token}


def _error(path: Path | str, line: int, message: str) -> ValueError:
    return ValueError(f"{path}:{line}: {message}")


def read_jsonl(path: str, *, index: bool = False) -> list[dict[str, Any]]:
    if path == "-":
        source: Iterable[str] = sys.stdin
    else:
        try:
            source = Path(path).open("r", encoding="utf-8")
        except OSError as exc:
            raise ValueError(f"cannot read {path}: {exc}") from exc

    rows: list[dict[str, Any]] = []
    keys: dict[tuple[str, str, str], dict[str, Any]] = {}
    try:
        for line_no, raw in enumerate(source, 1):
            if not raw.strip():
                continue
            try:
                row = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise _error(path, line_no, f"invalid JSON: {exc.msg}") from exc
            if not isinstance(row, dict):
                raise _error(path, line_no, "each JSONL row must be an object")
            if index:
                validate_index_row(row, path, line_no)
                key = (row["repo"], row["revision"], row["name"])
                previous = keys.get(key)
                if previous is not None:
                    if previous != row:
                        raise _error(
                            path,
                            line_no,
                            "conflicting duplicate repo/revision/name key "
                            f"{key!r}; reconcile the T index before searching",
                        )
                    continue
                keys[key] = row
            rows.append(row)
    finally:
        if path != "-":
            source.close()  # type: ignore[union-attr]
    return rows


def validate_index_row(row: dict[str, Any], path: str, line_no: int) -> None:
    required = (
        "schema_version",
        "repo",
        "revision",
        "module",
        "status",
        "checks",
        "name",
        "import_module",
        "signature",
        "source_path",
        "families",
        "axioms",
    )
    missing = [key for key in required if key not in row]
    if missing:
        raise _error(path, line_no, f"missing schema-v1 fields: {', '.join(missing)}")
    if (
        not isinstance(row["schema_version"], int)
        or isinstance(row["schema_version"], bool)
        or row["schema_version"] != 1
    ):
        raise _error(path, line_no, "schema_version must be integer 1")
    for key in ("repo", "revision", "module", "name", "import_module", "source_path"):
        if not isinstance(row[key], str) or not row[key]:
            raise _error(path, line_no, f"{key} must be a non-empty string")
    if row["repo"] == "fixture/demo":
        if row["revision"] != "fixture":
            raise _error(path, line_no, "fixture/demo rows must use revision 'fixture'")
        if row["status"] == "verified":
            raise _error(path, line_no, "fixture/demo rows cannot be marked verified")
    elif row["revision"] == "fixture" or not HEX_SHA.fullmatch(row["revision"]):
        raise _error(path, line_no, "non-fixture revisions must be full 40-character SHAs")
    if row["status"] not in STATUSES:
        raise _error(path, line_no, f"unsupported status {row['status']!r}")
    if not isinstance(row["checks"], list):
        raise _error(path, line_no, "checks must be an array")
    if row["status"] == "verified" and not row["checks"]:
        raise _error(path, line_no, "verified rows must include concrete checks and evidence")
    if row["signature"] is not None and not isinstance(row["signature"], str):
        raise _error(path, line_no, "signature must be a string or null")
    if not isinstance(row["families"], list) or any(
        not isinstance(family, str) or not re.fullmatch(r"\d{3}", family)
        for family in row["families"]
    ):
        raise _error(path, line_no, "families must be an array of three-digit strings")
    if row["axioms"] is not None and (
        not isinstance(row["axioms"], list)
        or any(not isinstance(axiom, str) for axiom in row["axioms"])
    ):
        raise _error(path, line_no, "axioms must be an array of strings or null")


def record_key(row: dict[str, Any]) -> tuple[str, str, str]:
    return (row["repo"], row["revision"], row["name"])


def read_annotations(path: str | None) -> dict[tuple[str, str, str], dict[str, Any]]:
    if path is None:
        return {}
    rows = read_jsonl(path)
    result: dict[tuple[str, str, str], dict[str, Any]] = {}
    for line_no, row in enumerate(rows, 1):
        if not all(isinstance(row.get(k), str) and row[k] for k in ("repo", "revision", "name")):
            raise _error(path, line_no, "annotations require repo, revision, and name strings")
        key = record_key(row)
        if key in result:
            raise _error(path, line_no, f"duplicate annotation key {key!r}")
        if "manual_aliases" in row and (
            not isinstance(row["manual_aliases"], list)
            or any(not isinstance(alias, str) for alias in row["manual_aliases"])
        ):
            raise _error(path, line_no, "manual_aliases must be an array of strings")
        result[key] = row
    return result


def detect_intents(query: str) -> set[str]:
    raw = unicodedata.normalize("NFKC", query).casefold()
    intents: set[str] = set()
    has_universal = any(word in raw for word in ("every", "each", "all even", "每个", "每一", "所有"))
    has_even = "even" in raw or "偶数" in raw
    has_prime = any(word in raw for word in ("prime", "素数", "质数"))
    has_sum = any(
        word in raw
        for word in ("sum", "add", "plus", "p+q", "written as", "expressed as", "two primes", "之和", "相加", "分解", "表示为", "和")
    )
    if has_universal and has_even and has_prime and has_sum:
        intents.add("forward_goldbach")

    fixed_patterns = (
        "fixed offset",
        "one fixed shift",
        "same fixed offset",
        "same offset",
        "same shift",
        "one universal offset",
        "same translation for every start",
        "single offset for all",
        "fixed translation",
        "固定偏移",
        "固定平移",
        "同一偏移",
        "相同偏移",
        "统一偏移",
        "同一个偏移",
        "同一平移",
        "统一平移",
    )
    if any(pattern in raw for pattern in fixed_patterns):
        intents.add("fixed_offset_for_all_starts")
    return intents


def score_record(
    row: dict[str, Any], annotation: dict[str, Any], query: str
) -> tuple[int, float, list[str], list[dict[str, Any]], str] | None:
    query_compact = compact(query)
    name = row["name"]
    module = row["module"]
    import_module = row["import_module"]
    aliases = annotation.get("manual_aliases", [])
    upstream_notes = [
        item.get("text", "") if isinstance(item, dict) else str(item)
        for item in annotation.get("upstream_notes", [])
    ]
    human_gloss = annotation.get("human_gloss", "")

    exact_name = exact_text(query) == exact_text(name)
    module_prefix = module_prefix_match(query, module) or module_prefix_match(query, import_module)
    exact_alias = any(query_compact == compact(alias) for alias in aliases)

    q_tokens = tokens(query)
    fields = {
        "name": tokens(name),
        "module": tokens(module + " " + import_module),
        "manual_alias": tokens(" ".join(aliases)),
        "human_gloss": tokens(human_gloss),
        "upstream_note": tokens(" ".join(upstream_notes)),
        "signature": tokens(row["signature"] or ""),
    }
    weights = {
        "name": 12,
        "module": 9,
        "manual_alias": 7,
        "human_gloss": 4,
        "upstream_note": 2,
        "signature": 1,
    }
    matched: set[str] = set()
    reasons: list[dict[str, Any]] = []
    score = 0
    for field, field_tokens in fields.items():
        hit = sorted(q_tokens & field_tokens)
        if hit:
            score += weights[field] * len(hit)
            matched.update(hit)
            reasons.append({"field": field, "matched_tokens": hit, "weight": weights[field]})
    if exact_name:
        score += 1000
        reasons.insert(0, {"field": "name", "reason": "exact full declaration name", "weight": 1000})
    elif module_prefix:
        score += 500
        reasons.insert(0, {"field": "module", "reason": "exact module or import-module prefix", "weight": 500})
    elif exact_alias:
        score += 400
        reasons.insert(0, {"field": "manual_alias", "reason": "exact curated alias", "weight": 400})

    coverage = (len(matched) / len(q_tokens)) if q_tokens else 0.0
    # Exact identifiers and module prefixes are always useful. A lone keyword is
    # accepted only when it occurs in a declaration name, module, or curated alias.
    strong_hits = fields["name"] | fields["module"] | fields["manual_alias"]
    if not (exact_name or module_prefix or exact_alias):
        if len(q_tokens) == 1 and not (matched & strong_hits):
            return None
        if len(q_tokens) > 1 and (len(matched) < 2 or coverage < 0.18):
            return None
    basis = "exact_name" if exact_name else "module_prefix" if module_prefix else "manual_alias" if exact_alias else "token_overlap"
    return score, coverage, sorted(matched), reasons, basis


def search_records(
    records: list[dict[str, Any]],
    annotations: dict[tuple[str, str, str], dict[str, Any]],
    query: str,
    limit: int = 5,
) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    query_tokens = tokens(query)
    if not query_tokens:
        return [], []
    intents = detect_intents(query)
    exact_keys = {record_key(record) for record in records if exact_text(query) == exact_text(record["name"])}
    module_keys = {
        record_key(record)
        for record in records
        if module_prefix_match(query, record["module"])
        or module_prefix_match(query, record["import_module"])
    }
    restricted_keys = exact_keys or module_keys
    unmatched_identifier = looks_like_lean_identifier(query) and not restricted_keys
    scored: list[tuple[int, float, dict[str, Any], dict[str, Any], list[str], list[dict[str, Any]], str]] = []
    blocked: list[dict[str, str]] = []
    for row in records:
        annotation = annotations.get(record_key(row), {})
        blocked_intents = sorted(intents & set(annotation.get("not_equivalent_intents", [])))
        if blocked_intents:
            blocked.append(
                {
                    "name": row["name"],
                    "intent": ",".join(blocked_intents),
                    "reason": annotation.get(
                        "scope_warning",
                        "upstream statement is explicitly marked as a different mathematical claim",
                    ),
                }
            )
            continue
        if unmatched_identifier:
            continue
        if restricted_keys and record_key(row) not in restricted_keys:
            continue
        scored_row = score_record(row, annotation, query)
        if scored_row is None:
            continue
        score, coverage, matched, reasons, basis = scored_row
        scored.append((score, coverage, row, annotation, matched, reasons, basis))

    scored.sort(key=lambda item: (-item[0], -item[1], item[2]["repo"], item[2]["revision"], item[2]["name"]))
    results: list[dict[str, Any]] = []
    for rank, (score, coverage, row, annotation, matched, reasons, basis) in enumerate(scored[:limit], 1):
        checks = row.get("checks", [])
        downstream_checks = [
            check for check in checks
            if isinstance(check, dict)
            and check.get("step") == "downstream #check"
            and check.get("status") in {"passed", "success", "verified"}
            and isinstance(check.get("evidence"), str)
            and check["evidence"].strip()
        ]
        result = dict(row)
        search_field = "_v_search"
        while search_field in result:
            search_field += "_result"
        result[search_field] = {
            "schema_version": 1,
            "query": query,
            "rank": rank,
            "score": score,
            "coverage": round(coverage, 4),
            "matched_tokens": matched,
            "reasons": reasons,
            "match_basis": basis,
            "proposition_match": "not_assessed_by_lexical_search",
            "type": row.get("signature"),
            "type_analysis": annotation.get("type_analysis"),
            "declaration": (
                f"{row['name']} : {row['signature']}" if row.get("signature") else None
            ),
            "check_candidate": f"import {row['import_module']}\n#check {row['name']}",
            "downstream_compilation": {
                "status": "verified" if downstream_checks else "unknown",
                "checks": downstream_checks,
            },
            "provenance": {
                "human_authored": {
                    key: annotation[key]
                    for key in ("manual_aliases", "human_gloss", "type_analysis", "scope_warning")
                    if key in annotation
                },
                "upstream_source": annotation.get("upstream_notes", []),
                "automatic_inference": {
                    "kind": "deterministic token overlap and exact-field checks",
                    "matched_tokens": matched,
                    "score_is_proof": False,
                },
            },
        }
        results.append(result)
    return results, blocked


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="+", help="Chinese or English mathematical description")
    parser.add_argument("--index", required=True, help="T schema-v1 UTF-8 JSONL path, or - for stdin")
    parser.add_argument("--annotations", help="optional UTF-8 JSONL sidecar keyed by repo/revision/name")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--output", default="-", help="JSONL destination; default is stdout")
    parser.add_argument("--explain-empty", action="store_true", help="write empty-result scope diagnostics to stderr")
    args = parser.parse_args(argv)
    if args.limit < 1:
        parser.error("--limit must be at least 1")
    if args.output != "-":
        output_path = Path(args.output).resolve()
        protected = [Path(args.index).resolve()] if args.index != "-" else []
        if args.annotations:
            protected.append(Path(args.annotations).resolve())
        if output_path in protected:
            parser.error("output path must be separate from the T index and annotations")
    try:
        rows = read_jsonl(args.index, index=True)
        annotations = read_annotations(args.annotations)
        query = " ".join(args.query)
        results, blocked = search_records(rows, annotations, query, args.limit)
        rendered = "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in results)
        if args.output == "-":
            sys.stdout.write(rendered)
        else:
            with Path(args.output).open("x", encoding="utf-8") as stream:
                stream.write(rendered)
        if args.explain_empty and not results:
            if blocked:
                print("No result: scope guard filtered non-equivalent declarations:", file=sys.stderr)
                for item in blocked:
                    print(f"- {item['name']} [{item['intent']}]: {item['reason']}", file=sys.stderr)
            else:
                print("No candidate met the deterministic minimum-match threshold.", file=sys.stderr)
    except (OSError, ValueError) as exc:
        print(f"search error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
