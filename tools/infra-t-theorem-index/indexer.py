#!/usr/bin/env python3
"""Build a source candidate list and optional Lean-checked declaration index.

The tool intentionally uses only the Python standard library.  Source scans are
heuristic; records only become ``verified`` after a Lean process imports their
module, checks the declaration, and reports its axioms.
"""

from __future__ import annotations

import argparse
import bisect
import hashlib
import inspect
import json
import re
import shlex
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable

UPSTREAM_REPO = "openai/math"
UPSTREAM_REVISION = "a2bbc6fd79ca59f967fa6599169d1e688ca75185"
DECL_KEYWORDS = (
    "theorem|lemma|def|abbrev|opaque|instance|class|structure|inductive|"
    "coinductive|axiom|constant|syntax|macro"
)
DECL_RE = re.compile(
    rf"(?m)^\s*(?:(?:@\[[^\]]*\])\s*)*"
    rf"(?P<mods>(?:(?:private|protected|public|noncomputable|unsafe|partial|scoped)\s+)*)"
    rf"(?P<kind>{DECL_KEYWORDS})\s+"
    rf"(?P<name>(?:«[^»\n]+»|[^\s:(\[\{{]+|\{{[^{{}}]*\}})+)"
)
IDENT_PART = r"(?:[\w$']+|«[^»\n]+»|_root_)"
FULL_IDENT_RE = re.compile(rf"^{IDENT_PART}(?:\.{IDENT_PART})*$", re.UNICODE)
IMPORT_RE = re.compile(r"(?m)^\s*(?:(?:public|meta)\s+)*import\s+([^\n]+)")


def json_line(value: dict[str, Any]) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def source_scanner_fingerprint() -> str:
    objects = (strip_comments_and_strings, namespace_by_line, source_imports, scan_source_text)
    payload = "\n".join(inspect.getsource(obj) for obj in objects)
    payload += "\n" + "\n".join((DECL_RE.pattern, IMPORT_RE.pattern, FULL_IDENT_RE.pattern))
    return sha256(payload.encode("utf-8"))


def iter_jsonl(path: Path) -> Iterable[dict[str, Any]]:
    if not path.exists():
        return
    with path.open("r", encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                value = json.loads(line)
                if isinstance(value, dict):
                    yield value
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_no}: invalid JSONL: {exc}") from exc


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return list(iter_jsonl(path))


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    ordered = sorted(rows, key=lambda row: (str(row.get("module") or ""),
                                            str(row.get("name") or row.get("short_name") or ""),
                                            str(row.get("source_path") or ""),
                                            int(row.get("line") or 0),
                                            str(row.get("import_module") or "")))
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in ordered:
            stream.write(json_line(row) + "\n")


def strip_comments_and_strings(source: str) -> str:
    """Blank comments and strings while preserving newlines and source offsets."""
    out = list(source)
    i, n = 0, len(source)
    block_depth = 0
    in_string = False
    line_comment = False
    escaped = False
    while i < n:
        ch = source[i]
        nxt = source[i + 1] if i + 1 < n else ""
        if line_comment:
            if ch == "\n":
                line_comment = False
            else:
                out[i] = " "
            i += 1
            continue
        if block_depth:
            if ch == "/" and nxt == "-":
                out[i] = out[i + 1] = " "
                block_depth += 1
                i += 2
            elif ch == "-" and nxt == "/":
                out[i] = out[i + 1] = " "
                block_depth -= 1
                i += 2
            else:
                if ch != "\n":
                    out[i] = " "
                i += 1
            continue
        if in_string:
            if ch != "\n":
                out[i] = " "
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            i += 1
            continue
        if ch == "-" and nxt == "-":
            out[i] = out[i + 1] = " "
            line_comment = True
            i += 2
        elif ch == "/" and nxt == "-":
            out[i] = out[i + 1] = " "
            block_depth = 1
            i += 2
        elif ch == '"':
            out[i] = " "
            in_string = True
            i += 1
        elif ch == "'":
            # Lean uses apostrophes both for character literals and for syntax
            # such as `∑'`; only mask a short, closed character literal.
            line_end = source.find("\n", i)
            if line_end < 0:
                line_end = n
            close = next((j for j in range(i + 2, min(line_end, i + 12))
                          if source[j] == "'"), None)
            if close is not None:
                literal = source[i + 1:close]
                if len(literal) == 1 or (literal.startswith("\\") and len(literal) <= 10):
                    for position in range(i, close + 1):
                        out[position] = " "
                    i = close + 1
                    continue
            i += 1
        else:
            i += 1
    return "".join(out)


def namespace_by_line(masked: str) -> list[str]:
    """Compute lexical namespaces while tracking section and dotted-end frames."""
    stack: list[tuple[str, str]] = []
    result: list[str] = []

    def current_namespace() -> str:
        return next((item[1] for item in reversed(stack) if item[0] == "namespace"), "")

    def components(name: str) -> list[str]:
        return [part.group(0) for part in re.finditer(IDENT_PART, name)]

    for line in masked.splitlines():
        match = re.match(r"\s*(?:noncomputable\s+)?(namespace|section|end)\b(?:\s+([^\s;]+))?", line)
        if match:
            kind, label = match.group(1), (match.group(2) or "").strip()
            if kind == "section":
                stack.append(("section", label))
            elif kind == "namespace":
                parts = components(label)
                parent = current_namespace()
                if parts and parts[0] == "_root_":
                    parent = ""
                    parts = parts[1:]
                for part in parts:
                    parent = ".".join(item for item in (parent, part) if item)
                    stack.append(("namespace", parent))
            elif stack:
                if not label:
                    stack.pop()
                else:
                    end_parts = components(label)
                    if end_parts and end_parts[0] == "_root_":
                        end_parts = end_parts[1:]
                    end_name = ".".join(end_parts)
                    target = next((index for index in range(len(stack) - 1, -1, -1)
                                   if (stack[index][0] == "section" and stack[index][1] == label) or
                                   (stack[index][0] == "namespace" and
                                    (stack[index][1] == end_name or
                                     stack[index][1].endswith("." + end_name)))), None)
                    if target is not None:
                        if stack[target][0] == "namespace":
                            target -= len(end_parts) - 1
                        del stack[target:]
                    else:
                        stack.pop()
        result.append(current_namespace())
    return result


def source_imports(masked: str) -> list[str]:
    imports: list[str] = []
    for match in IMPORT_RE.finditer(masked):
        for token in match.group(1).split():
            if token in {"all", "public"}:
                continue
            token = token.strip(",")
            if FULL_IDENT_RE.fullmatch(token):
                imports.append(token)
    return sorted(set(imports))


def scan_source_text(source: str, module: str, source_path: str, content_hash: str) -> tuple[list[dict[str, Any]], list[str]]:
    masked = strip_comments_and_strings(source)
    imports = source_imports(masked)
    namespaces = namespace_by_line(masked)
    line_starts = [0]
    line_starts.extend(index + 1 for index, ch in enumerate(masked) if ch == "\n")
    candidates: list[dict[str, Any]] = []
    for match in DECL_RE.finditer(masked):
        short_name = match.group("name").strip()
        # Universe parameters are part of Lean declaration syntax, not the
        # constant name (for example `theorem foo.{u} ...`).
        short_name = re.sub(r"\.\{[^{}]*\}$", "", short_name)
        line = bisect.bisect_right(line_starts, match.start())
        namespace = namespaces[line - 1] if line - 1 < len(namespaces) else ""
        if not FULL_IDENT_RE.fullmatch(short_name):
            # Preserve uncertain tokens as noncanonical candidates for manual review.
            candidates.append({
                "short_name": short_name,
                "name": None,
                "module": module,
                "source_path": source_path,
                "line": line,
                "namespace_hint": namespace or None,
                "declaration_kind": match.group("kind"),
                "visibility": "uncertain",
                "source_hash": content_hash,
            })
            continue
        name = short_name if not namespace else f"{namespace}.{short_name}"
        if short_name.startswith("_root_."):
            name = short_name[len("_root_."):]
        modifiers = set(match.group("mods").split())
        visibility = "private" if "private" in modifiers else "protected" if "protected" in modifiers else "public"
        if visibility == "private":
            # Lean mangles private declarations with a generated numeric prefix;
            # the lexical spelling is a hint, not a canonical environment name.
            name = None
        candidates.append({
            "short_name": short_name.split(".")[-1],
            "name": name,
            "namespace_hint": namespace or None,
            "module": module,
            "source_path": source_path,
            "line": line,
            "declaration_kind": match.group("kind"),
            "visibility": visibility,
            "source_hash": content_hash,
        })
    return candidates, imports


def parse_formalization(text: str) -> list[dict[str, str | None]]:
    entries: list[dict[str, str | None]] = []
    current: dict[str, str | None] | None = None
    for line in text.splitlines():
        m = re.match(r"^\s*-\s+comparator_config:\s*(.*?)\s*$", line)
        if m:
            if current and current.get("declaration"):
                entries.append(current)
            current = {"comparator_config": unquote_yaml(m.group(1)), "declaration": None, "file": None}
            continue
        m = re.match(r"^\s*-\s+declaration:\s*(.*?)\s*$", line)
        if m:
            if current and current.get("declaration"):
                entries.append(current)
            current = {"comparator_config": None, "declaration": unquote_yaml(m.group(1)), "file": None}
            continue
        if current:
            m = re.match(r"^\s+declaration:\s*(.*?)\s*$", line)
            if m:
                current["declaration"] = unquote_yaml(m.group(1))
                continue
            m = re.match(r"^\s+file:\s*(.*?)\s*$", line)
            if m:
                current["file"] = unquote_yaml(m.group(1))
                entries.append(current)
                current = None
    if current and current.get("declaration"):
        entries.append(current)
    return entries


def unquote_yaml(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def load_metadata(lean_root: Path) -> tuple[dict[str, dict[str, Any]], dict[str, list[dict[str, str | None]]], list[dict[str, Any]]]:
    challenge_root = lean_root / "ComparatorChallenges"
    doc_root = lean_root / "docs"
    formal_path = lean_root / "formalization.yaml"
    configs: dict[str, dict[str, Any]] = {}
    meta_errors: list[dict[str, Any]] = []
    if challenge_root.is_dir():
        for path in sorted(challenge_root.glob("*.json")):
            rel = path.relative_to(lean_root).as_posix()
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    data["_path"] = rel
                    data["_families"] = []
                    configs[rel] = data
            except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
                meta_errors.append({"kind": "challenge_json", "path": rel, "error": str(exc)})

    doc_links: dict[str, set[str]] = defaultdict(set)
    docs_seen = 0
    if doc_root.is_dir():
        for path in sorted(doc_root.glob("*.md")):
            docs_seen += 1
            family = path.stem
            if not re.fullmatch(r"\d{3}", family):
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as exc:
                meta_errors.append({"kind": "doc", "path": path.relative_to(lean_root).as_posix(), "error": str(exc)})
                continue
            for match in re.finditer(r"(?:\.\./)?ComparatorChallenges/([^\s)#]+)\.lean", text):
                doc_links[f"ComparatorChallenges/{match.group(1)}.json"].add(family)
    for config_path, families in doc_links.items():
        if config_path in configs:
            configs[config_path]["_families"] = sorted(families)

    formal_entries: list[dict[str, str | None]] = []
    if formal_path.is_file():
        try:
            formal_entries = parse_formalization(formal_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as exc:
            meta_errors.append({"kind": "formalization_yaml", "path": "formalization.yaml", "error": str(exc)})
    formal_by_decl: dict[str, list[dict[str, str | None]]] = defaultdict(list)
    for entry in formal_entries:
        if entry.get("declaration"):
            formal_by_decl[str(entry["declaration"])].append(entry)
    meta_errors.append({"kind": "metadata_summary", "challenge_configs": len(configs),
                        "docs_seen": docs_seen, "formalization_entries": len(formal_entries)})
    return configs, formal_by_decl, meta_errors


def module_for_path(lean_root: Path, file_path: Path) -> str:
    relative = file_path.relative_to(lean_root).with_suffix("").as_posix()
    return ".".join(relative.split("/"))


def resolve_scope(lean_root: Path, configs: dict[str, dict[str, Any]], module: str | None,
                  config: str | None, directory: str | None) -> tuple[list[Path], dict[str, Any]]:
    all_paths = sorted((lean_root / "OAI").rglob("*.lean")) if (lean_root / "OAI").is_dir() else sorted(lean_root.rglob("*.lean"))
    path_by_module = {module_for_path(lean_root, path): path for path in all_paths}
    selected_modules: set[str] | None = None
    filters: list[dict[str, Any]] = []

    def closure(entry: str) -> set[str]:
        seen: set[str] = set()
        todo = [entry]
        while todo:
            item = todo.pop()
            if item in seen:
                continue
            seen.add(item)
            path = path_by_module.get(item)
            if not path:
                continue
            try:
                imports = source_imports(strip_comments_and_strings(path.read_text(encoding="utf-8")))
            except (OSError, UnicodeDecodeError):
                imports = []
            todo.extend(name for name in imports if name not in seen)
        return seen & path_by_module.keys()

    if directory:
        normalized = directory.strip("/")
        base = lean_root / normalized
        if not base.exists() and not (lean_root / "OAI" / normalized).exists():
            raise ValueError(f"directory scope does not exist under {lean_root}: {directory}")
        if base.exists():
            selected = {module_for_path(lean_root, p) for p in all_paths if p == base or base in p.parents}
        else:
            base = lean_root / "OAI" / normalized
            selected = {module_for_path(lean_root, p) for p in all_paths if p == base or base in p.parents}
        selected_modules = selected
        filters.append({"kind": "directory", "value": normalized})
    if module:
        if module not in path_by_module:
            raise ValueError(f"module source missing: {module} (expected {check_module_path(lean_root, module)})")
        module_closure = closure(module)
        selected_modules = module_closure if selected_modules is None else selected_modules & module_closure
        filters.append({"kind": "module", "value": module, "import_closure_modules": len(module_closure)})
    if config:
        normalized_config = config if config.startswith("ComparatorChallenges/") else f"ComparatorChallenges/{config}"
        if not normalized_config.endswith(".json"):
            normalized_config += ".json"
        data = configs.get(normalized_config)
        if not data:
            raise ValueError(f"challenge config missing: {normalized_config}")
        solution = data.get("solution_module")
        if not isinstance(solution, str) or not solution:
            raise ValueError(f"challenge config has no solution_module: {normalized_config}")
        config_closure = closure(solution)
        selected_modules = config_closure if selected_modules is None else selected_modules & config_closure
        filters.append({"kind": "config", "value": normalized_config, "solution_module": solution,
                        "import_closure_modules": len(config_closure)})
    if selected_modules is None:
        return all_paths, {"kind": "all"}
    selected_paths = [path for path in all_paths if module_for_path(lean_root, path) in selected_modules]
    return selected_paths, {"kind": filters[0]["kind"] if len(filters) == 1 else "intersection", "filters": filters}


def make_metadata_maps(configs: dict[str, dict[str, Any]], formal_by_decl: dict[str, list[dict[str, str | None]]],
                       source_names: set[str]) -> tuple[dict[str, list[str]], dict[str, list[str]], list[dict[str, Any]]]:
    import_modules: dict[str, set[str]] = defaultdict(set)
    families_by_name: dict[str, set[str]] = defaultdict(set)
    unmatched: list[dict[str, Any]] = []
    for config_path, data in configs.items():
        solution = data.get("solution_module")
        names = data.get("theorem_names", []) + data.get("definition_names", [])
        if not isinstance(solution, str):
            unmatched.append({"kind": "missing_solution_module", "config": config_path})
            continue
        for name in names:
            if not isinstance(name, str):
                continue
            import_modules[name].add(solution)
            for family in data.get("_families", []):
                families_by_name[name].add(str(family))
            if name not in source_names:
                unmatched.append({"kind": "config_declaration_not_scanned", "config": config_path,
                                  "solution_module": solution, "name": name})
    for name, entries in formal_by_decl.items():
        for entry in entries:
            config_path = entry.get("comparator_config")
            if config_path:
                normalized = str(config_path)
                if not normalized.startswith("ComparatorChallenges/"):
                    normalized = "ComparatorChallenges/" + normalized
                config = configs.get(normalized)
                if config and isinstance(config.get("solution_module"), str):
                    import_modules[name].add(config["solution_module"])
                    for family in config.get("_families", []):
                        families_by_name[name].add(str(family))
            if name not in source_names:
                unmatched.append({"kind": "formalization_declaration_not_scanned", "name": name,
                                  "file": entry.get("file"), "config": config_path})
    return ({name: sorted(values) for name, values in import_modules.items()},
            {name: sorted(values) for name, values in families_by_name.items()}, unmatched)


def walk_import_closure(root: Path, module: str, imports_by_module: dict[str, list[str]]) -> set[str]:
    seen: set[str] = set()
    todo = [module]
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen.add(name)
        todo.extend(imports_by_module.get(name, []))
    return seen


def check_module_path(lean_root: Path, module: str) -> Path:
    candidates = [lean_root / Path(*module.split(".")).with_suffix(".lean")]
    if module.startswith("OAI."):
        candidates.insert(0, lean_root / "OAI" / Path(*module.removeprefix("OAI.").split(".")).with_suffix(".lean"))
    return next((path for path in candidates if path.is_file()), candidates[0])


LEAN_PROBE_BODY = r'''open Lean Elab Command Meta

def theoremIndexKind (env : Environment) (name : Name) (info : ConstantInfo) : String :=
  match info with
  | .axiomInfo _ => "axiom"
  | .defnInfo _ => if env.isProjectionFn name then "projection" else "definition"
  | .thmInfo _ => "theorem"
  | .opaqueInfo _ => "opaque"
  | .quotInfo _ => "quotient"
  | .inductInfo _ => "inductive"
  | .ctorInfo _ => "constructor"
  | .recInfo _ => "recursor"

def theoremIndexEmit (payload : Json) : CommandElabM Unit :=
  logInfo m!"__THEOREM_INDEX_JSON__{payload.compress}"

def theoremIndexRecord (name : Name) (generated : Bool) : CommandElabM Unit := do
  let env ← getEnv
  match env.find? name with
  | none =>
    theoremIndexEmit <| Json.mkObj [
      ("ok", toJson false), ("name", toJson name.toString), ("error", toJson "declaration not found")]
  | some info =>
    let signature ← liftTermElabM do
      withOptions (fun opts => pp.universes.set (pp.fullNames.set opts true) true) do
        return (← ppExpr info.type).pretty
    let axioms ← liftTermElabM <| collectAxioms name
    let moduleName? := (env.header.moduleNames[·]!) <$> env.getModuleIdxFor? name
    let payload := Json.mkObj [
      ("ok", toJson true),
      ("name", toJson name.toString),
      ("module", toJson (moduleName?.map Name.toString)),
      ("signature", toJson signature),
      ("axioms", toJson (axioms.toList.map Name.toString)),
      ("kind", toJson (theoremIndexKind env name info)),
      ("visibility", toJson (if isPrivateName name then "private" else "public")),
      ("generated", toJson generated)]
    theoremIndexEmit payload

syntax (name := theoremIndexCommand) "#theorem_index " ident : command
syntax (name := theoremIndexGeneratedCommand) "#theorem_index_generated " ident,* : command

elab_rules : command
  | `(#theorem_index $id:ident) => theoremIndexRecord id.getId false
  | `(#theorem_index_generated $mods:ident,*) => do
    let env ← getEnv
    let allowed := mods.getElems.map (fun id => id.getId.toString)
    let names := env.constants.toList.map Prod.fst
    for name in names do
      let some modIdx := env.getModuleIdxFor? name | continue
      let moduleName := env.header.moduleNames[modIdx]!
      if moduleName.toString ∉ allowed then continue
      let some info := env.find? name | continue
      let generated := match info with
        | .ctorInfo _ | .recInfo _ => true
        | .defnInfo _ => env.isProjectionFn name
        | _ => false
      if generated then theoremIndexRecord name true
'''


def exact_probe(project_dir: Path, lean_command: list[str], module: str,
                rows: list[dict[str, Any]], generated_modules: list[str],
                include_generated: bool, timeout: int) -> tuple[dict[str, dict[str, Any]], list[dict[str, Any]], str, int]:
    eligible = [row for row in rows if row.get("name") and row.get("visibility") != "private"]
    if not eligible and not (include_generated and generated_modules):
        return {}, [], "no explicit or generated declarations in selected scope", 0
    script = ["import Lean", f"import {module}", LEAN_PROBE_BODY]
    for row in sorted(eligible, key=lambda item: str(item["name"])):
        script.append(f"#theorem_index {row['name']}")
    if include_generated and generated_modules:
        safe_modules = sorted(set(generated_modules))
        script.append("#theorem_index_generated " + ", ".join(safe_modules))
    with tempfile.TemporaryDirectory(prefix="theorem-index-") as temp:
        script_path = Path(temp) / "IndexProbe.lean"
        script_path.write_text("\n".join(script) + "\n", encoding="utf-8")
        command = [*lean_command, str(script_path)]
        try:
            proc = subprocess.run(command, cwd=project_dir, text=True, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, timeout=timeout, check=False)
        except (OSError, subprocess.TimeoutExpired) as exc:
            return {}, [], str(exc), 124
    output = proc.stdout
    found: dict[str, dict[str, Any]] = {}
    generated: list[dict[str, Any]] = []
    marker = "__THEOREM_INDEX_JSON__"
    for line in output.splitlines():
        index = line.find(marker)
        if index < 0:
            continue
        try:
            item = json.loads(line[index + len(marker):].strip())
        except json.JSONDecodeError:
            continue
        if not item.get("ok"):
            found[str(item.get("name"))] = {"error": item.get("error", "Lean lookup failed")}
        elif item.get("generated"):
            generated.append(item)
        else:
            found[str(item["name"])] = item
    return found, generated, output, proc.returncode


def _record_id(row: dict[str, Any]) -> tuple[str, str, str, str]:
    return (str(row.get("module") or ""), str(row.get("name") or ""),
            str(row.get("source_path") or ""), str(row.get("import_module") or ""))


def run_scan(args: argparse.Namespace) -> int:
    lean_root = Path(args.source_root).resolve()
    if not lean_root.is_dir():
        raise ValueError(f"source root not found: {lean_root}")
    if not re.fullmatch(r"[0-9a-fA-F]{40}", args.revision) and not (args.repo == "fixture/demo" and args.revision == "fixture"):
        raise ValueError("--revision must be a full 40-character Git SHA (fixture/demo may use revision fixture)")
    out = Path(args.output_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    configs, formal_by_decl, metadata_errors = load_metadata(lean_root)
    try:
        paths, scope = resolve_scope(lean_root, configs, args.module, args.config, args.directory)
    except ValueError as exc:
        message = str(exc)
        kind = ("missing_module" if "module source missing" in message else
                "missing_challenge_config" if "challenge config missing" in message else
                "missing_scope" if "scope does not exist" in message else "invalid_scope")
        write_jsonl(out / "errors.jsonl", [{"kind": kind, "module": args.module, "config": args.config,
                                            "directory": args.directory, "error": message}])
        (out / "coverage.json").write_text(json.dumps({"schema_version": 1, "repo": args.repo,
            "revision": args.revision, "scope": {"kind": "failed"}, "files_total": 0,
            "files_scanned": 0, "scan_failures": 0, "exact_modules_loaded": 0,
            "missing_scope_error": message, "errors_file": "errors.jsonl"}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        print(json.dumps({"error": message, "errors_file": str(out / "errors.jsonl")}, ensure_ascii=False))
        return 1
    state_path = out / ".cache.json"
    state: dict[str, Any] = {}
    if not args.no_cache and state_path.exists():
        try:
            state = json.loads(state_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            state = {}
    scanner_fingerprint = source_scanner_fingerprint()
    old_files = state.get("files", {}) if (not args.no_cache and state.get("repo") == args.repo and
                                            state.get("revision") == args.revision and
                                            state.get("scanner_fingerprint") == scanner_fingerprint) else {}
    file_state: dict[str, Any] = {}
    scan_errors = [item for item in metadata_errors if item.get("kind") != "metadata_summary"]
    total_bytes = 0
    source_names: set[str] = set()
    by_short_names: dict[str, set[str]] = defaultdict(set)
    import_map: dict[str, list[str]] = {}
    file_hashes: dict[str, str] = {}
    for path in paths:
        rel = path.relative_to(lean_root).as_posix()
        module_name = module_for_path(lean_root, path)
        try:
            data = path.read_bytes()
            total_bytes += len(data)
            source_hash = sha256(data)
            file_hashes[rel] = source_hash
            cached = old_files.get(rel)
            if cached and cached.get("source_hash") == source_hash:
                candidates = cached.get("candidates", [])
                imports = cached.get("imports", [])
                cache_hit = True
            else:
                source = data.decode("utf-8")
                candidates, imports = scan_source_text(source, module_name, rel, source_hash)
                cache_hit = False
            file_state[rel] = {"source_hash": source_hash, "candidates": candidates, "imports": imports,
                               "cache_hit": cache_hit}
            import_map[module_name] = imports
            for candidate in candidates:
                name = candidate.get("name")
                short_name = candidate.get("short_name")
                if name:
                    source_names.add(str(name))
                    if short_name:
                        by_short_names[str(short_name)].add(str(name))
        except (OSError, UnicodeDecodeError) as exc:
            scan_errors.append({"kind": "scan_failure", "module": module_name,
                                "source_path": rel, "error": str(exc)})
    import_modules, families, unmatched = make_metadata_maps(configs, formal_by_decl, source_names)
    scanned_modules = {module_for_path(lean_root, path) for path in paths}
    if args.config:
        active_config = args.config if args.config.startswith("ComparatorChallenges/") else f"ComparatorChallenges/{args.config}"
        if not active_config.endswith(".json"):
            active_config += ".json"
        unmatched = [item for item in unmatched
                     if item.get("config") == active_config or
                     (item.get("kind") == "formalization_declaration_not_scanned" and
                      item.get("config") == active_config)]
    elif args.module or args.directory:
        unmatched = [item for item in unmatched
                     if ((item.get("config") in configs and
                          configs[str(item["config"])].get("solution_module") in scanned_modules) or
                         (item.get("file") and str(item["file"]).removeprefix("OAI/") in
                          {path.relative_to(lean_root).as_posix().removeprefix("OAI/") for path in paths}))]
    short_counts = {short: len(names) for short, names in by_short_names.items()}
    # Scope modules supply their own import entry by default; configured solution
    # modules take precedence and are emitted as distinct records when necessary.
    def candidate_rows_for_file(file_data: dict[str, Any]) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        for candidate in file_data.get("candidates", []):
            name = candidate.get("name")
            if name:
                entries = import_modules.get(str(name), []) or [candidate["module"]]
                fams = families.get(str(name), [])
                for import_module in entries:
                    rows.append({
                        "schema_version": 1, "repo": args.repo, "revision": args.revision,
                        "module": candidate["module"], "status": "candidate", "checks": [],
                        "name": name, "import_module": import_module, "signature": None,
                        "source_path": candidate["source_path"], "families": fams, "axioms": None,
                        "source_hash": candidate["source_hash"],
                        "declaration_kind": candidate["declaration_kind"],
                        "visibility": candidate["visibility"], "line": candidate["line"],
                        "short_name": candidate["short_name"],
                        "namespace_hint": candidate.get("namespace_hint"),
                        "short_name_ambiguous": short_counts[candidate["short_name"]] > 1,
                    })
            else:
                rows.append({
                    "schema_version": 1, "repo": args.repo, "revision": args.revision,
                    "module": candidate["module"], "status": "candidate", "checks": [],
                    "name": None, "import_module": candidate["module"], "signature": None,
                    "source_path": candidate["source_path"], "families": [], "axioms": None,
                    "source_hash": candidate["source_hash"], "declaration_kind": candidate["declaration_kind"],
                    "visibility": candidate["visibility"], "line": candidate["line"],
                    "short_name": candidate["short_name"], "short_name_ambiguous": True,
                    "namespace_hint": candidate.get("namespace_hint"),
                })
        rows.sort(key=lambda row: (str(row.get("module") or ""),
                                   str(row.get("name") or row.get("short_name") or ""),
                                   str(row.get("source_path") or ""),
                                   int(row.get("line") or 0),
                                   str(row.get("import_module") or "")))
        return rows

    candidate_rows: list[dict[str, Any]] = []
    if args.mode == "exact":
        candidate_rows = [row for data in file_state.values() for row in candidate_rows_for_file(data)]
    metadata_hashes: dict[str, str] = {}
    metadata_files = [lean_root / "formalization.yaml", *sorted((lean_root / "docs").glob("*.md")),
                      *sorted((lean_root / "ComparatorChallenges").glob("*.json"))]
    patch_root = lean_root / "patches"
    if patch_root.is_dir():
        metadata_files.extend(path for path in sorted(patch_root.rglob("*")) if path.is_file())
    upstream_toolchain = lean_root / "lean-toolchain"
    if upstream_toolchain.is_file():
        metadata_files.append(upstream_toolchain)
    for path in metadata_files:
        if path.is_file():
            try:
                metadata_hashes[path.relative_to(lean_root).as_posix()] = sha256(path.read_bytes())
            except OSError:
                pass
    fingerprint_items = {**file_hashes, **{f"metadata/{key}": value for key, value in metadata_hashes.items()}}
    tool_path = Path(__file__).resolve()
    fingerprint_items["tool/indexer.py"] = sha256(tool_path.read_bytes())
    lock_path = tool_path.with_name("source.lock.json")
    if lock_path.is_file():
        fingerprint_items["tool/source.lock.json"] = sha256(lock_path.read_bytes())
    if args.mode == "exact":
        project = Path(args.project_dir).resolve()
        fingerprint_items["environment/lean-command"] = sha256(args.lean_command.encode("utf-8"))
        for filename in ("lean-toolchain", "lake-manifest.json", "lakefile.toml", "lakefile.lean"):
            path = project / filename
            if path.is_file():
                fingerprint_items[f"environment/{filename}"] = sha256(path.read_bytes())
    input_fingerprint = sha256("\n".join(f"{path}\0{fingerprint_items[path]}" for path in sorted(fingerprint_items)).encode())

    # Preserve exact rows only when the complete scoped input is unchanged.
    old_index_path = out / "index.jsonl"
    old_exact = read_jsonl(old_index_path)
    candidate_by_decl = {(str(row.get("module")), str(row.get("name")), str(row.get("source_path")),
                          str(row.get("import_module"))): row
                         for row in candidate_rows if row.get("name")}

    def exact_row_is_current(row: dict[str, Any]) -> bool:
        candidate = candidate_by_decl.get((str(row.get("module")), str(row.get("name")),
                                           str(row.get("source_path")), str(row.get("import_module"))))
        return bool(candidate and row.get("source_hash") == candidate.get("source_hash"))

    exact_rows = [row for row in old_exact if row.get("status") == "verified" and
                  row.get("repo") == args.repo and row.get("revision") == args.revision and
                  row.get("input_fingerprint") == input_fingerprint and
                  exact_row_is_current(row)]
    exact_failures: list[dict[str, Any]] = []
    attempted_modules: list[str] = []
    loaded_modules: set[str] = set()
    loaded_source_modules: set[str] = set()
    exact_targets_total = 0
    exact_target_verified = 0
    generated_records_total = 0
    explicit_names = list(dict.fromkeys(args.name or []))
    unmatched_name_requests = 0
    if args.mode == "exact":
        if not (args.module or args.config or args.directory):
            raise ValueError("exact mode requires a bounded --module, --config, or --directory scope")
        selected_candidates = candidate_rows
        config_names: set[str] | None = None
        if args.config:
            normalized = args.config if args.config.startswith("ComparatorChallenges/") else f"ComparatorChallenges/{args.config}"
            if not normalized.endswith(".json"):
                normalized += ".json"
            config_data = configs[normalized]
            config_names = set(config_data.get("theorem_names", []) + config_data.get("definition_names", []))
            solution_module = str(config_data.get("solution_module"))
            if args.module and args.module != solution_module:
                raise ValueError(f"--module {args.module} does not match config solution_module {solution_module}")
            selected_candidates = [row for row in selected_candidates
                                   if row.get("name") in config_names and row.get("import_module") == solution_module]
        elif args.module:
            # A bare import entry can be a pure re-export with no declaration in
            # its own file. Re-key every source declaration in the scanned import
            # closure to that entry, without requiring Comparator metadata.
            reexported: dict[tuple[str, str, str], dict[str, Any]] = {}
            for row in selected_candidates:
                lifted = dict(row)
                lifted["import_module"] = args.module
                key = (str(lifted["module"]), str(lifted.get("name") or lifted.get("short_name")),
                       str(lifted["source_path"]))
                reexported[key] = lifted
            selected_candidates = list(reexported.values())
        if args.directory:
            prefix = args.directory.strip("/")
            selected_candidates = [row for row in selected_candidates if row.get("source_path", "").startswith(prefix)]
        if explicit_names:
            requested_candidates: list[dict[str, Any]] = []
            for requested_name in explicit_names:
                def matches_request(row: dict[str, Any]) -> bool:
                    full_from_hint = ".".join(part for part in (str(row.get("namespace_hint") or ""),
                                                                  str(row.get("short_name") or "")) if part)
                    return requested_name in {row.get("name"), row.get("short_name"), full_from_hint}

                matches = [row for row in selected_candidates if matches_request(row)]
                public = [row for row in matches if row.get("name") and row.get("visibility") != "private"]
                private = [row for row in matches if row.get("visibility") == "private"]
                unresolved = [row for row in matches if not row.get("name") and row.get("visibility") != "private"]
                if not matches:
                    unmatched_name_requests += 1
                    exact_failures.append({"kind": "requested_name_not_found", "name": requested_name,
                                           "module": args.module, "config": args.config, "scope": scope})
                    continue
                request_unresolved = False
                if private:
                    request_unresolved = True
                    exact_failures.append({"kind": "private_name_not_exported", "requested_name": requested_name,
                                           "candidates": [{"short_name": row.get("short_name"),
                                                           "namespace_hint": row.get("namespace_hint"),
                                                           "source_path": row.get("source_path")} for row in private]})
                if unresolved:
                    request_unresolved = True
                    exact_failures.append({"kind": "candidate_name_unresolved", "requested_name": requested_name,
                                           "candidates": [{"short_name": row.get("short_name"),
                                                           "namespace_hint": row.get("namespace_hint"),
                                                           "source_path": row.get("source_path")} for row in unresolved]})
                if request_unresolved:
                    unmatched_name_requests += 1
                requested_candidates.extend(public)
            deduplicated: dict[tuple[str, str, str, str], dict[str, Any]] = {}
            for row in requested_candidates:
                deduplicated[_record_id(row)] = row
            selected_candidates = list(deduplicated.values())
        modules = sorted({str(row["import_module"]) for row in selected_candidates})
        if not modules and not explicit_names:
            exact_failures.append({"kind": "no_exact_targets", "scope": scope,
                                   "requested_names": sorted(config_names or [])})
        module_sources = {module_for_path(lean_root, path): path.relative_to(lean_root).as_posix() for path in paths}
        module_hashes = {module_for_path(lean_root, path): file_hashes.get(path.relative_to(lean_root).as_posix()) for path in paths}
        for entry_module in modules:
            module_rows = [row for row in selected_candidates if row["import_module"] == entry_module]
            target_rows = [row for row in module_rows if row.get("name") and row.get("visibility") != "private"]
            if not target_rows and not args.include_generated:
                continue
            target_keys = {_record_id(row) for row in target_rows}
            exact_rows = [old for old in exact_rows if _record_id(old) not in target_keys]
            exact_targets_total += len(target_rows)
            attempted_modules.append(entry_module)
            generated_modules = sorted(module_sources) if args.include_generated else [entry_module]
            results, generated_results, raw, returncode = exact_probe(
                Path(args.project_dir).resolve(), shlex.split(args.lean_command), entry_module,
                target_rows, generated_modules, args.include_generated, args.timeout)
            if returncode != 0:
                exact_failures.append({"kind": "lean_module_load_failed", "module": entry_module,
                                       "returncode": returncode, "diagnostic": raw[-6000:]})
                continue
            loaded_modules.add(entry_module)
            loaded_source_modules.update(walk_import_closure(lean_root, entry_module, import_map) & scanned_modules)
            for row in target_rows:
                result = results.get(str(row["name"]))
                if result and not result.get("error") and result.get("module") == row.get("module"):
                    verified = dict(row)
                    fixture_source = args.repo == "fixture/demo" and args.revision == "fixture"
                    verified["status"] = "candidate" if fixture_source else "verified"
                    verified["signature"] = result["signature"]
                    verified["axioms"] = result["axioms"]
                    verified["input_fingerprint"] = input_fingerprint
                    verified["checks"] = [
                        {"check": "lean_module_loaded", "evidence": entry_module},
                        {"check": "environment_constant_found", "evidence": result["name"]},
                        {"check": "definition_module_resolved", "evidence": result["module"]},
                        {"check": "environment_type_pretty_printed", "evidence": result["signature"]},
                        {"check": "collectAxioms", "evidence": result["axioms"]},
                    ]
                    if fixture_source:
                        verified["checks"].append({"check": "fixture_only", "evidence": "not a repository verification"})
                    exact_rows.append(verified)
                    exact_target_verified += 1
                else:
                    kind = "definition_module_mismatch" if result and result.get("module") else "exact_declaration_missing"
                    exact_failures.append({"kind": kind, "module": entry_module,
                                           "expected_definition_module": row.get("module"),
                                           "actual_definition_module": result.get("module") if result else None,
                                           "name": row.get("name"), "diagnostic": result.get("error") if result else raw[-4000:]})
            if args.include_generated:
                seen_generated: set[tuple[str, str]] = set()
                for result in generated_results:
                    actual_module = result.get("module")
                    name = result.get("name")
                    if not actual_module or not name or actual_module not in module_sources:
                        continue
                    key = (str(actual_module), str(name))
                    if key in seen_generated:
                        continue
                    seen_generated.add(key)
                    generated_records_total += 1
                    fixture_source = args.repo == "fixture/demo" and args.revision == "fixture"
                    exact_rows.append({
                        "schema_version": 1, "repo": args.repo, "revision": args.revision,
                        "module": actual_module, "status": "candidate" if fixture_source else "verified",
                        "checks": [
                            {"check": "lean_module_loaded", "evidence": entry_module},
                            {"check": "environment_generated_constant_found", "evidence": result["kind"]},
                            {"check": "definition_module_resolved", "evidence": actual_module},
                            {"check": "environment_type_pretty_printed", "evidence": result["signature"]},
                            {"check": "collectAxioms", "evidence": result["axioms"]},
                        ] + ([{"check": "fixture_only", "evidence": "not a repository verification"}] if fixture_source else []),
                        "name": name, "import_module": entry_module, "signature": result["signature"],
                        "source_path": module_sources[actual_module], "families": [], "axioms": result["axioms"],
                        "source_hash": module_hashes.get(actual_module), "input_fingerprint": input_fingerprint,
                        "visibility": result.get("visibility", "public"), "declaration_kind": result["kind"],
                        "generated": True, "short_name": str(name).split(".")[-1],
                    })
        if exact_targets_total == 0 and generated_records_total == 0 and not exact_failures:
            exact_failures.append({"kind": "no_exact_targets", "scope": scope})
    candidate_count = 0
    private_candidate_count = 0
    if args.mode == "exact":
        write_jsonl(out / "candidates.jsonl", candidate_rows)
        candidate_count = len(candidate_rows)
        private_candidate_count = sum(1 for row in candidate_rows
                                      if row.get("visibility") == "private" and not row.get("name"))
    else:
        with (out / "candidates.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
            for data in file_state.values():
                for row in candidate_rows_for_file(data):
                    stream.write(json_line(row) + "\n")
                    candidate_count += 1
                    if row.get("visibility") == "private" and not row.get("name"):
                        private_candidate_count += 1
    write_jsonl(out / "index.jsonl", exact_rows)
    write_jsonl(out / "errors.jsonl", [*scan_errors, *unmatched, *exact_failures])
    if not args.no_cache:
        with state_path.open("w", encoding="utf-8", newline="\n") as stream:
            json.dump({"repo": args.repo, "revision": args.revision,
                       "input_fingerprint": input_fingerprint,
                       "scanner_fingerprint": scanner_fingerprint,
                       "files": file_state}, stream, ensure_ascii=False, sort_keys=True, indent=2)
            stream.write("\n")
    duplicate_names = []
    for short, names in sorted(by_short_names.items()):
        if len(names) > 1:
            duplicate_names.append({"short_name": short, "names": sorted(names)})
    active_solution = None
    if args.config:
        active_config = args.config if args.config.startswith("ComparatorChallenges/") else f"ComparatorChallenges/{args.config}"
        if not active_config.endswith(".json"):
            active_config += ".json"
        active_solution = configs.get(active_config, {}).get("solution_module")
    config_modules = sorted({str(data.get("solution_module")) for data in configs.values()
                             if data.get("solution_module") and
                             (not (args.module or args.config or args.directory) or
                              str(data.get("solution_module")) in scanned_modules or
                              str(data.get("solution_module")) == args.module or
                              str(data.get("solution_module")) == active_solution)})
    missing_modules = []
    for entry_module in config_modules:
        target = check_module_path(lean_root, entry_module)
        if not target.is_file():
            missing_modules.append({"kind": "missing_solution_module", "module": entry_module,
                                    "expected_path": str(target.relative_to(lean_root))})
    missing_import_modules = []
    for importing_module, imports in import_map.items():
        for imported_module in imports:
            if imported_module.startswith("OAI.") and not check_module_path(lean_root, imported_module).is_file():
                missing_import_modules.append({"kind": "missing_import_module", "module": imported_module,
                                               "imported_by": importing_module,
                                               "expected_path": str(check_module_path(lean_root, imported_module).relative_to(lean_root))})
    with (out / "errors.jsonl").open("a", encoding="utf-8", newline="\n") as f:
        for row in missing_modules:
            f.write(json_line(row) + "\n")
        for row in missing_import_modules:
            f.write(json_line(row) + "\n")
    total_files = len(paths)
    loaded_files = len(loaded_source_modules)
    report = {
        "schema_version": 1, "repo": args.repo, "revision": args.revision,
        "scope": scope, "source_root": str(lean_root), "input_fingerprint": input_fingerprint,
        "files_total": total_files,
        "files_scanned": total_files - len([row for row in scan_errors if row.get("kind") == "scan_failure"]),
        "scan_failures": len([row for row in scan_errors if row.get("kind") == "scan_failure"]),
        "candidate_declarations": candidate_count, "exact_modules_attempted": attempted_modules,
        "private_candidates_unresolved": private_candidate_count,
        "exact_modules_loaded": len(loaded_modules),
        "exact_verified_records": len([row for row in exact_rows if row.get("status") == "verified"]),
        "generated_declarations_extracted": generated_records_total,
        "exact_target_declarations": exact_targets_total + unmatched_name_requests,
        "exact_target_declarations_extracted": exact_target_verified,
        "exact_module_coverage": (loaded_files / total_files if total_files else 0.0),
        "exact_declaration_coverage": (exact_target_verified / (exact_targets_total + unmatched_name_requests)
                                        if exact_targets_total + unmatched_name_requests else 0.0),
        "exact_requested_names": len(explicit_names),
        "exact_unmatched_name_requests": unmatched_name_requests,
        "exact_global_candidate_coverage": (exact_target_verified / candidate_count if candidate_count else 0.0),
        "incremental_cache_hits": sum(1 for row in file_state.values() if row.get("cache_hit")),
        "incremental_cache_files": len(file_state),
        "incremental_cache_enabled": not args.no_cache,
        "source_bytes_scanned": total_bytes,
        "duplicate_short_names": duplicate_names,
        "duplicate_short_name_count": len(duplicate_names),
        "unmatched_metadata": unmatched,
        "unmatched_metadata_count": len(unmatched),
        "missing_solution_modules": missing_modules,
        "missing_import_modules": missing_import_modules,
        "errors_file": "errors.jsonl",
        "outputs": ["index.jsonl", "candidates.jsonl", "errors.jsonl"],
        "metadata_counts": next((item for item in metadata_errors if item.get("kind") == "metadata_summary"), {}),
    }
    (out / "coverage.json").write_text(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                                          encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))
    return 1 if scan_errors or unmatched or missing_modules or missing_import_modules or exact_failures else 0


def run_query(args: argparse.Namespace) -> int:
    def identity(row: dict[str, Any]) -> tuple[str, str, str, str, str]:
        key_name = (row.get("short_name") if row.get("visibility") == "private" else
                    row.get("name") or row.get("short_name"))
        return (str(row.get("repo") or ""), str(row.get("revision") or ""),
                str(row.get("module") or ""), str(key_name or ""),
                str(row.get("source_path") or "") + "\0" + str(row.get("import_module") or ""))

    def matches(row: dict[str, Any]) -> bool:
        if args.name and args.name.casefold() not in str(row.get("name") or row.get("short_name") or "").casefold():
            return False
        if args.module and args.module not in {str(row.get("module")), str(row.get("import_module"))}:
            return False
        if args.family and args.family not in row.get("families", []):
            return False
        return True

    # Stream query results. Exact records are visited first so their candidate
    # counterparts can be skipped without loading either complete JSONL file.
    indexed_hits: set[tuple[str, str, str, str, str]] = set()
    count = 0
    for row in iter_jsonl(Path(args.index)):
        if not matches(row):
            continue
        key = identity(row)
        if key in indexed_hits:
            continue
        indexed_hits.add(key)
        print(json_line(row))
        count += 1
    for row in iter_jsonl(Path(args.candidates)):
        if not matches(row):
            continue
        key = identity(row)
        if key in indexed_hits:
            continue
        indexed_hits.add(key)
        print(json_line(row))
        count += 1
    return 0 if count else 1


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    scan = sub.add_parser("scan", help="scan source files and update candidates.jsonl")
    scan.add_argument("--source-root", required=True, help="root containing OAI/, docs/, ComparatorChallenges/ and formalization.yaml")
    scan.add_argument("--output-dir", required=True)
    scan.add_argument("--repo", default=UPSTREAM_REPO)
    scan.add_argument("--revision", default=UPSTREAM_REVISION)
    scan.add_argument("--module", help="scan exactly this Lean source module")
    scan.add_argument("--config", help="scan the source import closure of a ComparatorChallenges JSON config")
    scan.add_argument("--directory", help="scan a directory under the Lean root (or under OAI/)")
    scan.add_argument("--mode", choices=("source", "exact"), default="source")
    scan.add_argument("--name", action="append", help="limit exact mode to a full declaration name; repeatable")
    scan.add_argument("--include-generated", action="store_true",
                      help="also enumerate Lean-generated constructors, recursors and projections in the loaded source scope")
    scan.add_argument("--project-dir", default=".", help="working directory for the Lean command")
    scan.add_argument("--lean-command", default="lake env lean", help="command used for exact mode")
    scan.add_argument("--timeout", type=int, default=180, help="per module exact-check timeout")
    scan.add_argument("--no-cache", action="store_true",
                      help="perform a full source pass without reading or writing the local parse cache")
    scan.set_defaults(func=run_scan)
    query = sub.add_parser("query", help="search generated JSONL by name, module or family")
    query.add_argument("--index", default="index.jsonl")
    query.add_argument("--candidates", default="candidates.jsonl")
    query.add_argument("--name", help="substring of full or short declaration name")
    query.add_argument("--module")
    query.add_argument("--family")
    query.set_defaults(func=run_query)
    return p


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        return args.func(args)
    except (OSError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
