#!/usr/bin/env python3
"""Read-only Lean import graph and conservative cache-reuse audit."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import re
import subprocess
import sys
import tomllib
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import urlparse

SCHEMA_VERSION = 1
PARSER_VERSION = "u-import-header-v1"
FULL_SHA = re.compile(r"^[0-9a-f]{40}$")
MODULE_TOKEN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*")
SOURCE_CACHE: dict[tuple[Any, ...], tuple[bytes, str] | None] = {}


class AuditError(Exception):
    pass


@dataclass(frozen=True)
class ImportEdge:
    module: str
    visibility: str
    line: int


@dataclass
class SourceRoot:
    root_id: str
    path: Path
    repo: str
    revision: str
    package: str
    source_prefix: str = ""
    module_prefixes: tuple[str, ...] = ()
    git_root: Path | None = None
    git_prefix: str = ""
    git_revision: str | None = None


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_hash(value: Any) -> str:
    return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())


def environment_key(environment: dict[str, Any]) -> str | None:
    if not environment.get("environment_eligible"):
        return None
    payload = {key: value for key, value in environment.items() if key not in {"analysis_platform", "environment_eligible", "environment_blockers"}}
    return canonical_hash(payload)


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AuditError(f"cannot read JSON {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise AuditError(f"expected a JSON object in {path}")
    return value


def git_value(root: Path, *args: str) -> str:
    proc = subprocess.run(["git", "-C", str(root), *args], text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if proc.returncode:
        raise AuditError(f"git {' '.join(args)} failed in {root}: {proc.stderr.strip()}")
    return proc.stdout.strip()


def verify_git_checkout(root: Path, expected_revision: str, label: str) -> None:
    head = git_value(root, "rev-parse", "HEAD")
    if head != expected_revision:
        raise AuditError(f"{label}: checkout HEAD {head} does not match frozen revision {expected_revision}")
    dirty = git_value(root, "status", "--porcelain", "--untracked-files=all")
    if dirty:
        raise AuditError(f"{label}: dirty checkout at {root}; refusing source fingerprints")


def git_blob(root: Path, revision: str, relative_path: str) -> bytes:
    proc = subprocess.run(["git", "-C", str(root), "show", f"{revision}:{relative_path}"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if proc.returncode:
        raise AuditError(f"pinned source missing {relative_path} at {revision}: {proc.stderr.decode(errors='replace').strip()}")
    return proc.stdout


def repo_from_url(url: str | None) -> str | None:
    if not url:
        return None
    if url.startswith("git@github.com:"):
        value = url.split(":", 1)[1]
    else:
        parsed = urlparse(url.replace("ssh://git@", "https://"))
        if parsed.hostname not in {"github.com", "www.github.com"}:
            return None
        value = parsed.path.lstrip("/")
    value = value.removesuffix(".git").strip("/")
    parts = value.split("/")
    return "/".join(parts[:2]) if len(parts) >= 2 else None


def repo_name_from_url(url: str | None) -> str | None:
    repo = repo_from_url(url)
    return repo.rsplit("/", 1)[1] if repo else None


def remove_comments(text: str) -> str:
    """Blank Lean line and nested block comments without shifting line numbers."""
    out: list[str] = []
    i = 0
    depth = 0
    in_string = False
    escaped = False
    while i < len(text):
        ch = text[i]
        nxt = text[i + 1] if i + 1 < len(text) else ""
        if depth:
            if ch == "/" and nxt == "-":
                depth += 1
                out.extend("  ")
                i += 2
                continue
            if ch == "-" and nxt == "/":
                depth -= 1
                out.extend("  ")
                i += 2
                continue
            out.append("\n" if ch == "\n" else " ")
            i += 1
            continue
        if in_string:
            out.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            i += 1
            continue
        if ch == '"':
            in_string = True
            out.append(ch)
            i += 1
            continue
        if ch == "-" and nxt == "-":
            while i < len(text) and text[i] != "\n":
                out.append(" ")
                i += 1
            continue
        if ch == "/" and nxt == "-":
            depth = 1
            out.extend("  ")
            i += 2
            continue
        out.append(ch)
        i += 1
    if depth:
        raise AuditError("unterminated Lean block comment")
    return "".join(out)


def parse_import_header(text: str) -> list[ImportEdge]:
    """Read module header imports, including `public import A B` lines."""
    clean = remove_comments(text)
    edges: list[ImportEdge] = []
    header_open = True
    for line_no, line in enumerate(clean.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        if not header_open:
            break
        if stripped in {"prelude", "module"}:
            continue
        if stripped in {"import", "public import", "meta import", "public meta import"}:
            raise AuditError(f"line {line_no}: import statement has no module name")
        match = re.match(r"^(?:(public)\s+)?(?:(meta)\s+)?import\s+(.+?)\s*$", stripped)
        if not match:
            header_open = False
            continue
        visibility = "public" if match.group(1) else "private"
        rest = match.group(3).replace(",", " ")
        names = MODULE_TOKEN.findall(rest)
        if not names:
            raise AuditError(f"line {line_no}: import statement has no module name")
        residue = MODULE_TOKEN.sub("", rest).strip()
        if residue:
            raise AuditError(f"line {line_no}: unsupported tokens in import header: {residue!r}")
        for name in names:
            edges.append(ImportEdge(name, visibility, line_no))
    return edges


def module_file(module: str) -> Path:
    return Path(*module.split(".")).with_suffix(".lean")


def read_source(root: SourceRoot, module: str) -> tuple[bytes, str] | None:
    cache_key = (str(root.path), root.repo, root.revision, root.module_prefixes, root.git_revision, module)
    if cache_key in SOURCE_CACHE:
        return SOURCE_CACHE[cache_key]
    if root.module_prefixes and module.split(".", 1)[0].casefold() not in {x.casefold() for x in root.module_prefixes}:
        return None
    rel = module_file(module)
    disk_path = root.path / rel
    if disk_path.is_file():
        SOURCE_CACHE[cache_key] = (disk_path.read_bytes(), rel.as_posix())
        return SOURCE_CACHE[cache_key]
    if root.git_root is not None:
        git_path = "/".join(part for part in (root.git_prefix, rel.as_posix()) if part)
        proc = subprocess.run(
            ["git", "-C", str(root.git_root), "show", f"{root.git_revision or root.revision}:{git_path}"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        if proc.returncode == 0:
            SOURCE_CACHE[cache_key] = (proc.stdout, rel.as_posix())
            return SOURCE_CACHE[cache_key]
    SOURCE_CACHE[cache_key] = None
    return None


def parse_roots(raw_roots: list[str]) -> dict[str, Path]:
    roots: dict[str, Path] = {}
    for value in raw_roots:
        if "=" not in value:
            raise AuditError(f"root must be NAME=PATH, got {value!r}")
        name, path = value.split("=", 1)
        if not name or name in roots:
            raise AuditError(f"duplicate or empty root alias {name!r}")
        roots[name] = Path(path).resolve()
    return roots


def package_entries(manifest: dict[str, Any]) -> list[dict[str, Any]]:
    raw_packages = manifest.get("packages")
    if not isinstance(raw_packages, list):
        raise AuditError("Lake manifest packages must be an array")
    out: list[dict[str, Any]] = []
    for package in raw_packages:
        if not isinstance(package, dict):
            raise AuditError("Lake manifest contains a malformed package entry")
        if package.get("type") == "path":
            continue
        repo = repo_from_url(package.get("url"))
        rev = package.get("rev")
        if package.get("type") != "git" or not repo or not isinstance(rev, str) or not FULL_SHA.fullmatch(rev):
            raise AuditError(f"Lake manifest package lacks a pinned Git source: {package.get('name', '<unnamed>')}")
        out.append({**package, "repo": repo, "revision": rev})
    return out


def package_roots(project_dir: Path, manifest: dict[str, Any], packages: list[dict[str, Any]]) -> list[SourceRoot]:
    pkg_dir = project_dir / str(manifest.get("packagesDir", ".lake/packages"))
    if not pkg_dir.is_dir():
        return []
    children = [p for p in pkg_dir.iterdir() if p.is_dir()]
    roots: list[SourceRoot] = []
    used: set[Path] = set()
    for package in packages:
        expected = {str(package.get("name", "")).casefold(), str(repo_name_from_url(package.get("url")) or "").casefold()}
        choices = [p for p in children if p.name.casefold() in expected and p not in used]
        if not choices:
            continue
        path = sorted(choices, key=lambda p: p.name)[0]
        used.add(path)
        roots.append(SourceRoot(
            root_id=f"package:{package.get('name', path.name)}", path=path,
            repo=package["repo"], revision=package["revision"], package=str(package.get("name", path.name)),
            module_prefixes=(str(package.get("name", path.name)), repo_name_from_url(package.get("url")) or ""),
        ))
    return roots


def boundary_maps(project: dict[str, Any], packages: list[dict[str, Any]], upstream: dict[str, Any]) -> dict[str, dict[str, str]]:
    mapping: dict[str, dict[str, str]] = {}
    for package in packages:
        for name in {str(package.get("name", "")), str(repo_name_from_url(package.get("url")) or "")}:
            if name:
                mapping[name.casefold()] = {"repo": package["repo"], "revision": package["revision"], "package": str(package.get("name", name))}
    for item in project.get("package_repositories", []):
        mapping[str(item["prefix"]).casefold()] = {"repo": item["repo"], "revision": item["revision"], "package": item["prefix"]}
    mapping["oai"] = {"repo": upstream["repo"], "revision": upstream["revision"], "package": "openai-math"}
    toolchain = project.get("toolchain_repository_revision")
    if isinstance(toolchain, str) and FULL_SHA.fullmatch(toolchain):
        for prefix in ("lean", "init", "std", "lake"):
            mapping[prefix] = {"repo": "leanprover/lean4", "revision": toolchain, "package": "lean4-toolchain"}
    return mapping


def workflow_target_platform(workflow_path: Path) -> tuple[str | None, str | None]:
    """Return a platform only for a workflow with a fixed hosted runner label."""
    try:
        text = workflow_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise AuditError(f"required workflow missing: {workflow_path}: {exc}") from exc
    runs_on = re.findall(r"^\s+runs-on:\s*([^#\n]+?)\s*(?:#.*)?$", text, flags=re.MULTILINE)
    if not runs_on:
        return None, "workflow has no statically readable runs-on label"
    labels = {value.strip().strip("'\"") for value in runs_on}
    if len(labels) != 1:
        return None, "workflow selects multiple or dynamic runner labels"
    runner = next(iter(labels))
    match = re.fullmatch(r"ubuntu-(\d{2}\.\d{2})", runner)
    if match:
        return f"linux/x86_64/ubuntu-{match.group(1)}", None
    match = re.fullmatch(r"windows-(\d{4})", runner)
    if match:
        return f"windows/x86_64/windows-{match.group(1)}", None
    match = re.fullmatch(r"macos-(\d+)", runner)
    if match:
        return f"darwin/arm64/macos-{match.group(1)}", None
    return None, f"runner label {runner!r} is mutable or does not pin OS and architecture"


def load_project(project: dict[str, Any], roots: dict[str, Path], upstream: dict[str, Any], upstream_lock: dict[str, Any], allow_fixture: bool = False) -> dict[str, Any]:
    alias = project["snapshot_root"]
    if alias not in roots:
        raise AuditError(f"project {project['id']} needs root alias {alias!r}")
    snapshot_dir = roots[alias]
    project_dir = snapshot_dir / project["project_path"]
    if not project_dir.is_dir():
        raise AuditError(f"project directory does not exist: {alias}/{project['project_path']}")
    logical_revision = project["snapshot_revision"]
    checkout_revision = project.get("checkout_revision", logical_revision)
    if allow_fixture and project.get("fixture"):
        if project.get("source_repo") != "fixture/demo" or logical_revision != "fixture":
            raise AuditError("fixture projects must use repo=fixture/demo and revision=fixture")
        if not FULL_SHA.fullmatch(checkout_revision):
            raise AuditError(f"fixture project {project['id']} checkout_revision must be a full SHA")
    elif not FULL_SHA.fullmatch(logical_revision) or checkout_revision != logical_revision:
        raise AuditError(f"project {project['id']} snapshot and checkout revisions must be the same full SHA")
    manifest_path = project_dir / project.get("manifest_path", "lake-manifest.json")
    if not manifest_path.is_file():
        raise AuditError(f"required Lake manifest missing: {manifest_path}")
    raw_manifest = manifest_path.read_bytes()
    try:
        manifest = json.loads(raw_manifest)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AuditError(f"invalid Lake manifest {manifest_path}: {exc}") from exc
    if not isinstance(manifest, dict):
        raise AuditError(f"Lake manifest is not an object: {manifest_path}")
    manifest_hash = sha256(raw_manifest)
    packages = package_entries(manifest)
    toolchain_path = project_dir / project.get("toolchain_path", "lean-toolchain")
    if not toolchain_path.is_file():
        raise AuditError(f"required Lean toolchain file missing: {toolchain_path}")
    toolchain_raw = toolchain_path.read_text(encoding="utf-8").strip()
    toolchain_match = re.fullmatch(r"leanprover/lean4:v?(\d+\.\d+\.\d+)", toolchain_raw)
    lean_version = toolchain_match.group(1) if toolchain_match else None
    mathlib_revision = next((p["revision"] for p in packages if "mathlib" in str(p.get("name", "")).casefold() or "mathlib4" in str(p.get("url", "")).casefold()), None)
    lakefile_path = project_dir / project.get("lakefile_path", "lakefile.toml")
    if not lakefile_path.is_file():
        raise AuditError(f"required Lake config missing: {lakefile_path}")
    lakefile_hash: str | None = None
    lake_options: Any = None
    raw = lakefile_path.read_bytes()
    lakefile_hash = sha256(raw)
    try:
        parsed = tomllib.loads(raw.decode("utf-8"))
        lake_options = {
            "global": parsed.get("leanOptions", {}),
            "libraries": [
                {"name": x.get("name"), "leanOptions": x.get("leanOptions", {}), "moreLeanArgs": x.get("moreLeanArgs", [])}
                for x in parsed.get("lean_lib", [])
            ],
        }
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise AuditError(f"invalid Lake config {lakefile_path}: {exc}") from exc
    workflow_path = roots[alias] / project.get("workflow_path", "")
    if not project.get("workflow_path"):
        raise AuditError(f"project {project['id']} has no frozen workflow path")
    target_platform, platform_error = workflow_target_platform(workflow_path)
    wrapper_path = project_dir / module_file(project["entry_module"])
    if not wrapper_path.is_file():
        raise AuditError(f"entry wrapper missing: {wrapper_path}")
    wrapper_relative = (Path(project["project_path"]) / module_file(project["entry_module"])).as_posix()
    expected_wrapper = git_blob(snapshot_dir, checkout_revision, wrapper_relative)
    if wrapper_path.read_bytes() != expected_wrapper:
        raise AuditError(f"entry wrapper differs from frozen git object: {wrapper_relative}")
    if project["id"].startswith("oai-"):
        prepare_path = project_dir / "prepare.sh"
        if not prepare_path.is_file():
            raise AuditError(f"OAI integration has no prepare.sh pin: {prepare_path}")
        prepare_bytes = git_blob(snapshot_dir, checkout_revision, (Path(project["project_path"]) / "prepare.sh").as_posix())
        if upstream["revision"].encode() not in prepare_bytes:
            raise AuditError(f"prepare.sh does not pin upstream {upstream['repo']}@{upstream['revision']}: {prepare_path}")
    expected_mathlib = upstream_lock.get("mathlib_revision")
    if project["id"].startswith("oai-") and mathlib_revision != expected_mathlib:
        raise AuditError(f"project {project['id']} Mathlib pin {mathlib_revision!r} disagrees with upstream lock {expected_mathlib!r}")
    if project["id"].startswith("oai-") and lean_version != upstream_lock.get("lean_version"):
        raise AuditError(f"project {project['id']} Lean {lean_version!r} disagrees with upstream toolchain {upstream_lock.get('lean_version')!r}")
    for package_root in package_roots(project_dir, manifest, packages):
        verify_git_checkout(package_root.path, package_root.revision, f"{project['id']} package {package_root.package}")
    for child in (project_dir / str(manifest.get("packagesDir", ".lake/packages"))).glob("*"):
        if child.is_dir() and child not in {r.path for r in package_roots(project_dir, manifest, packages)}:
            raise AuditError(f"materialized package is absent from or unmatched to the pinned Lake manifest: {child}")
    project_source = SourceRoot(
        root_id=f"project:{project['id']}", path=project_dir, repo=project["source_repo"],
        revision=project["snapshot_revision"], package=project["id"], source_prefix=project["project_path"],
        module_prefixes=(project["entry_module"].split(".", 1)[0],),
    )
    upstream_root = Path(upstream["root_alias_path"]) / upstream.get("module_root", "lean")
    upstream_source = SourceRoot(
        root_id="package:openai-math", path=upstream_root, repo=upstream["repo"],
        revision=upstream["revision"], package="openai-math", source_prefix=upstream.get("module_root", "lean"),
        module_prefixes=("OAI",),
        git_root=Path(upstream["root_alias_path"]), git_prefix=upstream.get("module_root", "lean"),
        git_revision=upstream.get("checkout_revision", upstream["revision"]),
    )
    env = {
        "lean_version": lean_version, "toolchain": toolchain_raw,
        "toolchain_repository_revision": project.get("toolchain_repository_revision"),
        "toolchain_file_hash": sha256(toolchain_raw.encode()) if toolchain_raw else None,
        "mathlib_revision": mathlib_revision, "manifest_hash": manifest_hash,
        "lakefile_hash": lakefile_hash, "build_options": lake_options,
        "build_options_hash": canonical_hash(lake_options) if lake_options is not None else None,
        "target_platform": target_platform,
        "analysis_platform": f"{sys.platform}/{platform.machine()}",
    }
    blockers = []
    if not lean_version or not FULL_SHA.fullmatch(str(env["toolchain_repository_revision"] or "")):
        blockers.append("exact Lean toolchain version and repository revision are required")
    if not mathlib_revision or not FULL_SHA.fullmatch(mathlib_revision):
        blockers.append("full Mathlib revision is missing")
    if not manifest_hash or not packages:
        blockers.append("complete Lake manifest is unavailable")
    if lake_options is None or not lakefile_hash:
        blockers.append("build options are unavailable")
    if not target_platform:
        blockers.append(platform_error or "target platform is unavailable")
    env["environment_eligible"] = not blockers
    env["environment_blockers"] = blockers
    env["environment_fingerprint"] = environment_key(env)
    return {
        **project, "project_dir": project_dir, "manifest": manifest, "packages": packages,
        "manifest_hash": manifest_hash, "manifest_error": None, "lean_version": lean_version,
        "mathlib_revision": mathlib_revision, "lakefile_hash": lakefile_hash, "build_options": lake_options,
        "wrapper_path": wrapper_relative,
        "environment": env, "source_roots": [project_source, upstream_source, *package_roots(project_dir, manifest, packages)],
        "boundaries": boundary_maps(project, packages, upstream), "nodes": {}, "edges": [], "gaps": [],
        "cycles": [], "paths": {}, "root_modules": [],
    }


def parse_project_graph(project: dict[str, Any]) -> None:
    seen: dict[str, dict[str, Any]] = project["nodes"]
    stack: list[str] = []
    active: set[str] = set()

    def providers_for(module: str) -> list[tuple[SourceRoot, bytes, str]]:
        found = []
        for root in project["source_roots"]:
            value = read_source(root, module)
            if value is not None:
                found.append((root, value[0], value[1]))
        return found

    def blocked_boundary(module: str, importer: dict[str, Any] | None, edge: ImportEdge, path: list[str], reason: str) -> str | None:
        boundary = project["boundaries"].get(module.split(".", 1)[0].casefold())
        project["gaps"].append({
            "project_id": project["id"], "entry_modules": project["root_modules"],
            "importer": ({"repo": importer["repo"], "revision": importer["revision"], "module": importer["module"], "source_path": importer["source_path"]} if importer else None),
            "import_module": module, "visibility": edge.visibility, "line": edge.line,
            "reason": reason, "boundary": boundary, "path": path + [module],
        })
        if not boundary or not FULL_SHA.fullmatch(boundary.get("revision", "")):
            return None
        key = f"{project['id']}|{boundary['repo']}|{boundary['revision']}|{module}"
        if key not in seen:
            seen[key] = {
                "node_key": key, "repo": boundary["repo"], "revision": boundary["revision"], "module": module,
                "status": "blocked", "checks": [{"name": "source_resolution", "result": "blocked", "evidence": reason}],
                "imports": None, "source_hash": None, "source_path": None, "package": boundary.get("package"),
                "resolution_status": "boundary_source_unavailable", "import_targets": [], "project_id": project["id"],
                "project_revision": project["snapshot_revision"], "snapshot_state": project["snapshot_state"],
                "lean_version": project["lean_version"], "mathlib_revision": project["mathlib_revision"],
                "toolchain_repository_revision": project["environment"]["toolchain_repository_revision"],
                "manifest_hash": project["manifest_hash"], "environment_fingerprint": project["environment"]["environment_fingerprint"],
                "build_options_hash": project["environment"]["build_options_hash"],
                "environment_eligible": project["environment"]["environment_eligible"],
                "environment_blockers": project["environment"]["environment_blockers"],
                "target_platform": project["environment"]["target_platform"],
                "input_fingerprint": None, "closure_complete": False,
            }
        project["paths"].setdefault(key, path + [module])
        return key

    def visit(module: str, path: list[str], importer: dict[str, Any] | None = None, edge: ImportEdge | None = None) -> str | None:
        current_edge = edge or ImportEdge(module, "private", 0)
        providers = providers_for(module)
        if not providers:
            return blocked_boundary(module, importer, current_edge, path, "no source file in pinned or materialized source roots")
        identities: dict[tuple[str, str, str], tuple[SourceRoot, bytes, str]] = {}
        for root, data, relative in providers:
            identities[(root.repo, root.revision, sha256(data))] = (root, data, relative)
        if len(identities) > 1:
            candidates = [{"repo": r.repo, "revision": r.revision, "source_hash": sha256(data), "source_path": rel} for r, data, rel in identities.values()]
            project["gaps"].append({
                "project_id": project["id"], "entry_modules": project["root_modules"],
                "importer": ({"repo": importer["repo"], "revision": importer["revision"], "module": importer["module"], "source_path": importer["source_path"]} if importer else None),
                "import_module": module, "visibility": current_edge.visibility, "line": current_edge.line,
                "reason": "same module name has multiple source identities", "candidates": candidates, "path": path + [module],
            })
            return None
        root, data, relative = next(iter(identities.values()))
        key = f"{project['id']}|{root.repo}|{root.revision}|{module}"
        project["paths"].setdefault(key, path + [module])
        if key in active:
            cycle = stack[stack.index(key):] + [key]
            if cycle not in project["cycles"]:
                project["cycles"].append(cycle)
            return key
        if key in seen:
            return key
        source_hash = sha256(data)
        source_path = (root.source_prefix.rstrip("/") + "/" + relative).lstrip("/")
        try:
            imports = parse_import_header(data.decode("utf-8"))
            parse_error = None
        except (UnicodeDecodeError, AuditError) as exc:
            imports, parse_error = [], str(exc)
        node: dict[str, Any] = {
            "node_key": key, "repo": root.repo, "revision": root.revision, "module": module,
            "status": "candidate" if parse_error is None else "failed",
            "checks": ([
                {"name": "utf8_read", "result": "pass", "evidence": source_path},
                {"name": "import_header_parse", "result": "pass", "evidence": PARSER_VERSION},
                {"name": "source_fingerprint", "result": "pass", "evidence": f"sha256:{source_hash}"},
            ] if parse_error is None else [{"name": "import_header_parse", "result": "fail", "evidence": parse_error}]),
            "imports": [x.module for x in imports] if parse_error is None else None,
            "source_hash": source_hash, "source_path": source_path, "package": root.package,
            "resolution_status": "resolved" if parse_error is None else "parse_failed", "import_targets": [],
            "project_id": project["id"], "project_revision": project["snapshot_revision"],
            "snapshot_state": project["snapshot_state"], "lean_version": project["lean_version"],
            "toolchain_repository_revision": project["environment"]["toolchain_repository_revision"],
            "mathlib_revision": project["mathlib_revision"], "manifest_hash": project["manifest_hash"],
            "environment_fingerprint": project["environment"]["environment_fingerprint"],
            "build_options_hash": project["environment"]["build_options_hash"],
            "environment_eligible": project["environment"]["environment_eligible"],
            "environment_blockers": project["environment"]["environment_blockers"],
            "target_platform": project["environment"]["target_platform"],
            "input_fingerprint": None, "closure_complete": parse_error is None,
        }
        seen[key] = node
        if parse_error:
            project["gaps"].append({
                "project_id": project["id"],
                "importer": {"repo": node["repo"], "revision": node["revision"], "module": module, "source_path": source_path, "source_hash": source_hash},
                "import_module": module, "reason": parse_error, "path": path + [module],
            })
            return key
        active.add(key)
        stack.append(key)
        for child_edge in imports:
            target_key = visit(child_edge.module, path + [module], node, child_edge)
            target = seen.get(target_key) if target_key else None
            node["import_targets"].append({
                "module": child_edge.module, "visibility": child_edge.visibility, "line": child_edge.line,
                "repo": target.get("repo") if target else None, "revision": target.get("revision") if target else None,
                "source_hash": target.get("source_hash") if target else None,
                "status": target.get("status") if target else "blocked", "target_key": target_key,
            })
            if target_key:
                project["edges"].append({
                    "from": key, "to": target_key, "module": child_edge.module,
                    "visibility": child_edge.visibility, "line": child_edge.line,
                    "cross_repo": node["repo"] != target["repo"] or node["revision"] != target["revision"],
                    "target_source": {"repo": target["repo"], "revision": target["revision"], "source_path": target.get("source_path")},
                })
                if target.get("status") != "candidate" or not target.get("closure_complete", False):
                    node["closure_complete"] = False
            else:
                node["closure_complete"] = False
        stack.pop()
        active.remove(key)
        return key

    project["root_modules"] = [project["entry_module"]]
    project["entry_node_key"] = visit(project["entry_module"], [])
    for config in project.get("configs", []):
        solution = config.get("solution_module")
        if solution and solution not in project["root_modules"]:
            project["root_modules"].append(solution)
            visit(solution, [])
    cycle_keys = {key for cycle in project["cycles"] for key in cycle}
    reverse_edges: dict[str, set[str]] = defaultdict(set)
    for source_key, node in seen.items():
        for target in node.get("import_targets", []):
            if target.get("target_key"):
                reverse_edges[target["target_key"]].add(source_key)
    affected = set(cycle_keys)
    pending = list(cycle_keys)
    while pending:
        key = pending.pop()
        for ancestor in reverse_edges.get(key, set()):
            if ancestor not in affected:
                affected.add(ancestor)
                pending.append(ancestor)
    for key in affected:
        seen[key]["closure_complete"] = False
        seen[key]["closure_blockers"] = ["cycle in transitive import graph"]
    memo: dict[str, str | None] = {}
    visiting: set[str] = set()

    def fingerprint(key: str) -> str | None:
        if key in memo:
            return memo[key]
        if key in visiting:
            memo[key] = None
            return None
        node = seen[key]
        if (node["status"] != "candidate" or not node.get("source_hash") or
                not node.get("closure_complete", False) or
                not project["environment"].get("environment_eligible", False)):
            memo[key] = None
            return None
        visiting.add(key)
        children: list[tuple[str, str]] = []
        for target in node["import_targets"]:
            child_key = target.get("target_key")
            child_hash = fingerprint(child_key) if child_key else None
            if child_hash is None:
                visiting.remove(key)
                memo[key] = None
                return None
            children.append((target["module"], child_hash))
        visiting.remove(key)
        memo[key] = canonical_hash({"source_hash": node["source_hash"], "environment_fingerprint": node["environment_fingerprint"], "imports": sorted(children)})
        return memo[key]

    for key, node in seen.items():
        if node["status"] == "candidate":
            node["input_fingerprint"] = fingerprint(key)


def collect_configs(projects: list[dict[str, Any]], roots: dict[str, Path], upstream: dict[str, Any]) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    upstream_root = roots[upstream["root_alias"]]
    upstream_dir = upstream_root / upstream.get("module_root", "lean") / "ComparatorChallenges"
    if not upstream_dir.is_dir():
        raise AuditError(f"required upstream configuration directory missing: {upstream_dir}")
    upstream_configs = sorted(upstream_dir.glob("*.json"))
    if not upstream_configs:
        raise AuditError(f"required upstream configuration directory is empty: {upstream_dir}")
    for path in upstream_configs:
        try:
            raw = path.read_bytes()
            data = json.loads(raw)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise AuditError(f"invalid upstream configuration {path}: {exc}") from exc
        if isinstance(data, dict) and isinstance(data.get("solution_module"), str):
            result.append({
                "id": path.stem, "repo": upstream["repo"], "revision": upstream["revision"],
                "module": data["solution_module"], "source_path": path.relative_to(upstream_root).as_posix(),
                "challenge_module": data.get("challenge_module"), "solution_module": data["solution_module"],
                "source_hash": sha256(raw), "project_ids": [], "integration_states": [],
                "checks": [{"name": "json_parse", "result": "pass", "evidence": "fixed upstream source JSON"}],
            })
    for project in projects:
        local_dir = project["project_dir"]
        for path in sorted(local_dir.rglob("*.json")):
            if path.name == "lake-manifest.json" or any(part in {".lake", ".git"} for part in path.parts):
                continue
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            solution = data.get("solution_module") if isinstance(data, dict) else None
            if isinstance(solution, str):
                result.append({
                    "id": f"{project['id']}:{path.relative_to(local_dir).as_posix()}",
                    "repo": project["source_repo"], "revision": project["snapshot_revision"],
                    "module": solution, "source_path": project["project_path"] + "/" + path.relative_to(local_dir).as_posix(),
                    "challenge_module": data.get("challenge_module"), "solution_module": solution,
                    "source_hash": sha256(path.read_bytes()), "project_ids": [], "integration_states": [],
                    "checks": [{"name": "json_parse", "result": "pass", "evidence": "project config JSON"}],
                })
    unique: dict[tuple[str, str, str], dict[str, Any]] = {}
    for row in result:
        unique[(row["repo"], row["revision"], row["source_path"])] = row
    return list(unique.values())


def summarize(projects: list[dict[str, Any]], configs: list[dict[str, Any]], upstream: dict[str, Any], cutoff: str) -> dict[str, Any]:
    module_sets: dict[str, set[tuple[str, str, str]]] = {}
    same_name: dict[str, set[tuple[str, str, str]]] = defaultdict(set)
    reverse_count: Counter[tuple[str, str, str]] = Counter()
    reverse_projects: dict[tuple[str, str, str], set[str]] = defaultdict(set)
    project_rows: list[dict[str, Any]] = []
    all_nodes: list[dict[str, Any]] = []
    for project in projects:
        resolved: set[tuple[str, str, str]] = set()
        blocked = 0
        reverse: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for edge in project["edges"]:
            importer = project["nodes"].get(edge["from"])
            target = project["nodes"].get(edge["to"])
            if importer and target:
                reverse[edge["to"]].append({
                    "repo": importer["repo"], "revision": importer["revision"], "module": importer["module"],
                    "source_path": importer.get("source_path"), "visibility": edge["visibility"], "line": edge["line"],
                    "project_id": project["id"],
                })
        for key, node in project["nodes"].items():
            node["reverse_importers"] = sorted(reverse.get(key, []), key=lambda x: (x["repo"], x["revision"], x["module"], x["line"]))
        for node in project["nodes"].values():
            all_nodes.append(node)
            same_name[node["module"]].add((node["repo"], node["revision"], node.get("source_hash") or "<unavailable>"))
            if node["status"] == "candidate":
                resolved.add((node["repo"], node["revision"], node["module"]))
            else:
                blocked += 1
        module_sets[project["id"]] = resolved
        for edge in project["edges"]:
            node = project["nodes"].get(edge["to"])
            if node:
                key = (node["repo"], node["revision"], node["module"])
                reverse_count[key] += 1
                reverse_projects[key].add(project["id"])
        solution_modules = {n["module"] for n in project["nodes"].values()}
        configs_for = [c for c in configs if c.get("solution_module") in solution_modules]
        project_rows.append({
            "id": project["id"], "label": project["label"], "snapshot_state": project["snapshot_state"],
            "snapshot_revision": project["snapshot_revision"], "entry_modules": project["root_modules"],
            "configuration_count": len(configs_for), "unique_solution_modules": len({c["solution_module"] for c in configs_for}),
            "resolved_modules": len(resolved), "boundary_nodes": blocked, "unresolved_imports": len(project["gaps"]),
            "cycles": project["cycles"],
            "closure_complete": bool(project["nodes"]) and not project["gaps"] and not project["cycles"] and all(n.get("closure_complete") for n in project["nodes"].values()),
            "lean_version": project["lean_version"], "mathlib_revision": project["mathlib_revision"],
            "toolchain_repository_revision": project["environment"]["toolchain_repository_revision"],
            "manifest_hash": project["manifest_hash"], "lakefile_hash": project["lakefile_hash"],
            "build_options_hash": project["environment"]["build_options_hash"],
            "target_platform": project["environment"]["target_platform"],
            "analysis_platform": project["environment"]["analysis_platform"],
            "environment_eligible": project["environment"]["environment_eligible"],
            "environment_blockers": project["environment"]["environment_blockers"],
            "environment_fingerprint": project["environment"]["environment_fingerprint"], "manifest_error": project["manifest_error"],
        })
    all_resolved_counts: Counter[tuple[str, str, str]] = Counter()
    for values in module_sets.values():
        all_resolved_counts.update(values)
    for row in project_rows:
        project_id = row["id"]
        exclusive = sorted(identity for identity in module_sets[project_id] if all_resolved_counts[identity] == 1)
        row["global_exclusive_count"] = len(exclusive)
        row["global_exclusive_modules"] = [{"repo": repo, "revision": rev, "module": module} for repo, rev, module in exclusive]
    pairwise: list[dict[str, Any]] = []
    for i, left in enumerate(projects):
        for right in projects[i + 1:]:
            common = module_sets[left["id"]] & module_sets[right["id"]]
            left_boundaries = {(n["repo"], n["revision"], n["module"]) for n in left["nodes"].values() if n["status"] == "blocked"}
            right_boundaries = {(n["repo"], n["revision"], n["module"]) for n in right["nodes"].values() if n["status"] == "blocked"}
            boundary_common = left_boundaries & right_boundaries

            def path_for(project: dict[str, Any], identity: tuple[str, str, str]) -> list[str] | None:
                for node_key, node in project["nodes"].items():
                    if (node["repo"], node["revision"], node["module"]) == identity:
                        return project["paths"].get(node_key)
                return None

            sample_identity = next(iter(sorted(common))) if common else next(iter(sorted(boundary_common))) if boundary_common else None
            pairwise.append({
                "left": left["id"], "right": right["id"], "resolved_shared": len(common),
                "shared_modules": [{"repo": r, "revision": rev, "module": mod} for r, rev, mod in sorted(common)],
                "shared_boundary_count": len(boundary_common),
                "shared_boundaries": [{"repo": r, "revision": rev, "module": mod} for r, rev, mod in sorted(boundary_common)],
                "path_examples": ([
                    {"project_id": left["id"], "module": sample_identity[2], "path": path_for(left, sample_identity)},
                    {"project_id": right["id"], "module": sample_identity[2], "path": path_for(right, sample_identity)},
                ] if sample_identity else []),
                "left_exclusive": len(module_sets[left["id"]] - module_sets[right["id"]]),
                "right_exclusive": len(module_sets[right["id"]] - module_sets[left["id"]]),
                "same_lean_version": bool(left["lean_version"] and right["lean_version"] and left["lean_version"] == right["lean_version"]),
                "same_mathlib_revision": bool(left["mathlib_revision"] and right["mathlib_revision"] and left["mathlib_revision"] == right["mathlib_revision"]),
                "same_manifest_hash": bool(left["manifest_hash"] and right["manifest_hash"] and left["manifest_hash"] == right["manifest_hash"]),
                "same_build_options_hash": bool(left["environment"]["build_options_hash"] and right["environment"]["build_options_hash"] and left["environment"]["build_options_hash"] == right["environment"]["build_options_hash"]),
                "same_platform": bool(left["environment"]["target_platform"] and right["environment"]["target_platform"] and left["environment"]["target_platform"] == right["environment"]["target_platform"]),
                "same_environment": bool(left["environment"]["environment_fingerprint"] and right["environment"]["environment_fingerprint"] and left["environment"]["environment_fingerprint"] == right["environment"]["environment_fingerprint"]),
            })
    counts: Counter[tuple[str, str, str]] = Counter()
    for values in module_sets.values():
        counts.update(values)
    shared_rank = [
        {"repo": repo, "revision": rev, "module": mod, "project_count": count,
         "projects": sorted(pid for pid, values in module_sets.items() if (repo, rev, mod) in values),
         "reverse_user_count": reverse_count[(repo, rev, mod)], "reverse_users": sorted(reverse_projects[(repo, rev, mod)])}
        for (repo, rev, mod), count in sorted(counts.items(), key=lambda item: (-item[1], item[0])) if count > 1
    ]
    conflicts = [
        {"module": module, "providers": [{"repo": r, "revision": rev, "source_hash": h} for r, rev, h in sorted(providers)]}
        for module, providers in sorted(same_name.items()) if len(providers) > 1
    ]
    for config in configs:
        users = [p for p in projects if config["solution_module"] in {n["module"] for n in p["nodes"].values()}]
        config["project_ids"] = sorted(p["id"] for p in users)
        config["integration_states"] = [{"project_id": p["id"], "state": p["snapshot_state"], "snapshot_revision": p["snapshot_revision"]} for p in users]
        config["integration_state"] = "merged" if any(p["snapshot_state"] == "merged" for p in users) else ("pr_snapshot" if users else "upstream_only")
        config["status"] = "candidate" if config.get("source_hash") else "blocked"
    for project in projects:
        relevant = [c for c in configs if project["id"] in c.get("project_ids", [])]
        by_solution: dict[str, list[str]] = defaultdict(list)
        for config in relevant:
            by_solution[config["solution_module"]].append(config["id"])
        for node in project["nodes"].values():
            node["configuration_ids"] = sorted(by_solution.get(node["module"], []))
    source_sizes: dict[str, int] = {}
    per_project_sizes: Counter[str] = Counter()
    for node in all_nodes:
        if node["status"] != "candidate" or not node.get("source_hash"):
            continue
        project = next(p for p in projects if p["id"] == node["project_id"])
        root = next((r for r in project["source_roots"] if r.repo == node["repo"] and r.revision == node["revision"] and r.package == node.get("package")), None)
        value = read_source(root, node["module"]) if root else None
        if value:
            size = len(value[0])
            source_sizes[node["source_hash"]] = size
            per_project_sizes[node["project_id"]] += size
    source_dedup = max(0, sum(per_project_sizes.values()) - sum(source_sizes.values()))
    groups: dict[str, list[str]] = defaultdict(list)
    environment_blocked_projects: list[dict[str, Any]] = []
    for project in projects:
        if project["environment"]["environment_eligible"] and project["environment"]["environment_fingerprint"]:
            groups[project["environment"]["environment_fingerprint"]].append(project["id"])
        else:
            environment_blocked_projects.append({"project_id": project["id"], "blockers": project["environment"]["environment_blockers"]})
    nodes_by_name: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for node in all_nodes:
        nodes_by_name[node["module"]].append(node)
    classifications: list[dict[str, Any]] = []
    candidate_groups: dict[tuple[str, str, str, str], set[str]] = defaultdict(set)
    for module, nodes in sorted(nodes_by_name.items()):
        for i, left in enumerate(nodes):
            for right in nodes[i + 1:]:
                if left["project_id"] == right["project_id"]:
                    continue
                if not left.get("source_hash") or not right.get("source_hash"):
                    category = "opaque_boundary"
                    blockers = ["source bytes unavailable"]
                elif left["repo"] != right["repo"] or left["revision"] != right["revision"] or left["source_hash"] != right["source_hash"]:
                    category = "same_name_different_source"
                    blockers = ["module name maps to different package/revision/source fingerprint"]
                elif left.get("lean_version") != right.get("lean_version"):
                    category = "same_source_different_toolchain"
                    blockers = ["Lean toolchain differs"]
                elif (not left.get("environment_eligible") or not right.get("environment_eligible") or
                      not left.get("environment_fingerprint") or not right.get("environment_fingerprint")):
                    category = "environment_unknown"
                    blockers = sorted(set(left.get("environment_blockers", [])) | set(right.get("environment_blockers", [])))
                elif (left.get("environment_fingerprint") == right.get("environment_fingerprint") and
                      left.get("input_fingerprint") and left.get("input_fingerprint") == right.get("input_fingerprint")):
                    category = "reusable_candidate"
                    blockers = []
                    candidate_groups[(module, left["source_hash"], left["environment_fingerprint"], left["input_fingerprint"])].update({left["project_id"], right["project_id"]})
                else:
                    category = "same_source_environment_blocked"
                    blockers = []
                    if left.get("manifest_hash") != right.get("manifest_hash"):
                        blockers.append("full Lake manifest differs")
                    if left.get("mathlib_revision") != right.get("mathlib_revision"):
                        blockers.append("Mathlib revision differs")
                    if left.get("build_options_hash") != right.get("build_options_hash"):
                        blockers.append("build options differ")
                    if left.get("target_platform") != right.get("target_platform"):
                        blockers.append("target platform differs")
                    if left.get("input_fingerprint") is None or right.get("input_fingerprint") is None:
                        blockers.append("transitive input fingerprint is incomplete")
                    elif left.get("input_fingerprint") != right.get("input_fingerprint"):
                        blockers.append("transitive input fingerprints differ")
                classifications.append({
                    "module": module,
                    "left_project": left["project_id"], "right_project": right["project_id"],
                    "left_source": {"repo": left["repo"], "revision": left["revision"], "source_hash": left.get("source_hash")},
                    "right_source": {"repo": right["repo"], "revision": right["revision"], "source_hash": right.get("source_hash")},
                    "category": category, "blockers": blockers,
                })
    reuse = {
        "policy": "Candidate reuse requires matching source identity, exact Lean toolchain, Mathlib revision, complete Lake manifest, build options, platform, and transitive input fingerprint.",
        "groups": [{"environment_fingerprint": key, "projects": sorted(value), "group_size": len(value)} for key, value in sorted(groups.items())],
        "environment_blocked_projects": environment_blocked_projects,
        "module_classifications": classifications,
        "classification_counts": dict(Counter(c["category"] for c in classifications)),
        "candidate_module_reuse_count": len(candidate_groups),
        "candidate_module_groups": [{"module": key[0], "source_hash": key[1], "environment_fingerprint": key[2], "input_fingerprint": key[3], "projects": sorted(value)} for key, value in sorted(candidate_groups.items())],
        "measured_savings_seconds": None,
        "source_dedup_bytes_estimate": source_dedup, "source_dedup_is_not_cache_savings": True,
        "pair_checks": pairwise,
        "blockers": sorted({gap.get("reason", "unresolved dependency") for project in projects for gap in project["gaps"]}),
    }
    return {
        "schema_version": SCHEMA_VERSION, "inventory_cutoff_utc": cutoff,
        "upstream": {k: upstream[k] for k in ("repo", "revision", "license") if k in upstream},
        "project_count": len(projects), "projects": project_rows, "pairwise_intersections": pairwise,
        "shared_module_ranking": shared_rank, "same_name_conflicts": conflicts, "reuse": reuse,
        "configuration_count": len(configs), "configuration_states": dict(Counter(c.get("integration_state", "unknown") for c in configs)),
        "configurations": configs,
    }


def write_report(report: dict[str, Any]) -> str:
    lines = [
        "# U dependency audit summary", "", f"Snapshot cutoff: `{report['inventory_cutoff_utc']}`.",
        f"Upstream source: `{report['upstream']['repo']}@{report['upstream']['revision']}` ({report['upstream'].get('license', 'license not recorded')}).", "",
        "## Integration snapshots", "", "| Project | Snapshot | Revision | Lean SHA | Configs | Resolved | Global exclusive | Boundaries | Gaps | Complete |", "|---|---|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for p in report["projects"]:
        lines.append(f"| `{p['id']}` | {p['snapshot_state']} | `{p['snapshot_revision']}` | `{p['toolchain_repository_revision']}` | {p['configuration_count']} | {p['resolved_modules']} | {p['global_exclusive_count']} | {p['boundary_nodes']} | {p['unresolved_imports']} | {str(p['closure_complete']).lower()} |")
    lines.extend(["", "Direct imports are parsed from Lean module headers. A closure is incomplete whenever any import is unresolved; partial counts below are not called full closures.", "", "## Required entry comparisons", ""])
    pairmap = {(p["left"], p["right"]): p for p in report["pairwise_intersections"]}
    pairmap.update({(p["right"], p["left"]): p for p in report["pairwise_intersections"]})
    for left, right in (("oai-003-zero-free", "oai-384-erh"), ("oai-021-jacobsthal", "oai-384-erh")):
        pair = pairmap.get((left, right))
        if pair:
            exact = pair["same_environment"]
            lines.append(f"- `{left}` vs `{right}`: {pair['resolved_shared']} resolved modules intersect; exact environment match = `{exact}`.")
            if pair["shared_modules"]:
                sample = pair["shared_modules"][0]
                lines.append(f"  Example shared module: `{sample['module']}` from `{sample['repo']}@{sample['revision']}`.")
                for path_row in pair.get("path_examples", []):
                    lines.append(f"  Path from `{path_row['project_id']}`: `{' → '.join(path_row.get('path') or [])}`.")
            elif pair.get("shared_boundaries"):
                sample = pair["shared_boundaries"][0]
                lines.append(f"  Resolved overlap is zero; {pair['shared_boundary_count']} same pinned external boundary module(s) remain opaque, including `{sample['module']}`.")
                for path_row in pair.get("path_examples", []):
                    lines.append(f"  Path from `{path_row['project_id']}`: `{' → '.join(path_row.get('path') or [])}`.")
            else:
                lines.append("  No shared resolved module was observed in the available source roots.")
    lines.extend(["", "## Jacobsthal configuration de-duplication", ""])
    jacob = [c for c in report["configurations"] if c.get("id") in {"Jacobsthal", "JacobsthalImproved"} and c.get("repo") == report["upstream"]["repo"]]
    for item in jacob:
        lines.append(f"- `{item['id']}`: challenge `{item.get('challenge_module')}` → solution `{item['solution_module']}`, state `{item.get('integration_state')}`.")
    lines.append(f"- Kept {len(jacob)} configs and {len({c['solution_module'] for c in jacob})} unique solution module(s).")
    lines.extend(["", "## Reuse evidence and blockers", "", f"- Exact-environment cache candidates: {report['reuse']['candidate_module_reuse_count']}.", f"- Projects blocked from compatibility grouping: {len(report['reuse']['environment_blocked_projects'])}.", f"- Measured time saved: `{report['reuse']['measured_savings_seconds']}`; no controlled warm/cold benchmark was run.", f"- Source-byte de-duplication estimate: {report['reuse']['source_dedup_bytes_estimate']} bytes; this is not compiled-cache savings.", "- Environment key includes the exact Lean version and repository SHA, Mathlib revision, full Lake manifest SHA-256, Lakefile/build-options fingerprint, and pinned target platform. Analysis-host platform is recorded separately and is never substituted for the target. Source equality alone never approves `.olean` reuse."])
    if report["reuse"]["blockers"]:
        lines.append("- Blocker classes: " + "; ".join(f"`{x}`" for x in report["reuse"]["blockers"]) + ".")
    if report["reuse"]["environment_blocked_projects"]:
        for item in report["reuse"]["environment_blocked_projects"]:
            lines.append(f"- `{item['project_id']}` environment blockers: " + "; ".join(f"`{x}`" for x in item["blockers"]) + ".")
    lines.extend(["", "### Compatible groups for W", ""])
    for group in report["reuse"]["groups"]:
        lines.append(f"- `{group['environment_fingerprint']}`: {', '.join(f'`{x}`' for x in group['projects'])}.")
    if report["same_name_conflicts"]:
        lines.extend(["", "### Same-name source conflicts", ""])
        for conflict in report["same_name_conflicts"]:
            lines.append(f"- `{conflict['module']}`: " + ", ".join(f"`{p['repo']}@{p['revision']}`" for p in conflict["providers"]) + ".")
    else:
        lines.extend(["", "No same-name different-source conflict was found in the real source set; a regression fixture exercises this diagnostic."])
    only = [c for c in report["configurations"] if c.get("integration_state") == "upstream_only"]
    lines.extend(["", "## Upstream-only configuration inventory", "", f"Scanned {report['configuration_count']} parseable config files; {len(only)} have no matching imported solution module in the frozen target snapshots."])
    for item in only[:12]:
        lines.append(f"- `{item['source_path']}` → `{item['solution_module']}` (`{item['repo']}@{item['revision']}`).")
    lines.extend(["", "## Verification limits", "", "The analyzer verifies source bytes and Lean import headers. It does not claim module compilation or measured cache savings. External package sources that were not materialized remain blocked with the importer path preserved in `gaps.jsonl`. Use `lake env lean --deps <entry.lean>` or the project build to add build-backed evidence.", ""])
    return "\n".join(lines)


def analyze(args: argparse.Namespace) -> int:
    roots = parse_roots(args.root)
    spec = read_json(Path(args.spec))
    if spec.get("schema_version") != SCHEMA_VERSION:
        raise AuditError("projects spec schema_version must be 1")
    allow_fixture = bool(args.allow_fixture and spec.get("fixture") is True)
    if args.allow_fixture and not allow_fixture:
        raise AuditError("--allow-fixture requires a spec explicitly marked fixture=true")
    upstream = dict(spec["upstream"])
    if upstream["root_alias"] not in roots:
        raise AuditError(f"upstream needs root alias {upstream['root_alias']!r}")
    upstream_checkout_revision = upstream.get("checkout_revision", upstream["revision"])
    if allow_fixture:
        if upstream.get("repo") != "fixture/demo" or upstream.get("revision") != "fixture" or not FULL_SHA.fullmatch(upstream_checkout_revision):
            raise AuditError("fixture upstream must use repo=fixture/demo, revision=fixture, and a full checkout_revision")
    elif not FULL_SHA.fullmatch(upstream["revision"]) or upstream_checkout_revision != upstream["revision"]:
        raise AuditError("upstream source and checkout revisions must match a full 40-character SHA")
    upstream["checkout_revision"] = upstream_checkout_revision
    upstream["root_alias_path"] = str(roots[upstream["root_alias"]])
    expected_roots: dict[str, tuple[str, str]] = {
        upstream["root_alias"]: (str(upstream_checkout_revision), f"upstream {upstream['repo']}")
    }
    if not isinstance(spec.get("projects"), list) or not spec["projects"]:
        raise AuditError("projects spec must contain a nonempty projects array")
    for raw in spec["projects"]:
        alias = raw.get("snapshot_root")
        if alias not in roots:
            raise AuditError(f"project {raw.get('id', '<unknown>')} needs root alias {alias!r}")
        expected = raw.get("checkout_revision", raw.get("snapshot_revision"))
        logical = raw.get("snapshot_revision")
        if allow_fixture and raw.get("fixture"):
            if raw.get("source_repo") != "fixture/demo" or logical != "fixture" or not FULL_SHA.fullmatch(str(expected)):
                raise AuditError(f"fixture project {raw.get('id')} must use repo=fixture/demo, revision=fixture, and full checkout_revision")
        elif not FULL_SHA.fullmatch(str(logical)) or expected != logical:
            raise AuditError(f"project {raw.get('id')} snapshot and checkout revisions must match a full SHA")
        previous = expected_roots.get(alias)
        if previous and previous[0] != expected:
            raise AuditError(f"root alias {alias!r} is assigned conflicting frozen revisions")
        expected_roots[alias] = (expected, f"project root {alias}")
    for alias, (revision, label) in expected_roots.items():
        verify_git_checkout(roots[alias], revision, label)
    upstream_manifest_path = f"{upstream.get('module_root', 'lean')}/lake-manifest.json"
    upstream_toolchain_path = f"{upstream.get('module_root', 'lean')}/lean-toolchain"
    try:
        upstream_manifest = json.loads(git_blob(roots[upstream["root_alias"]], upstream_checkout_revision, upstream_manifest_path))
        upstream_toolchain = git_blob(roots[upstream["root_alias"]], upstream_checkout_revision, upstream_toolchain_path).decode("utf-8").strip()
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AuditError(f"invalid pinned upstream Lake inputs: {exc}") from exc
    upstream_packages = package_entries(upstream_manifest)
    upstream_mathlib = next((p["revision"] for p in upstream_packages if "mathlib" in str(p.get("name", "")).casefold() or "mathlib4" in str(p.get("url", "")).casefold()), None)
    upstream_toolchain_match = re.fullmatch(r"leanprover/lean4:v?(\d+\.\d+\.\d+)", upstream_toolchain)
    if not upstream_mathlib or not upstream_toolchain_match:
        raise AuditError("pinned upstream lock must contain a full Mathlib revision and exact Lean version")
    upstream_lock = {"mathlib_revision": upstream_mathlib, "lean_version": upstream_toolchain_match.group(1)}
    projects = [load_project(raw, roots, upstream, upstream_lock, allow_fixture) for raw in spec["projects"]]
    if len({p["id"] for p in projects}) != len(projects):
        raise AuditError("duplicate project id in spec")
    configs = collect_configs(projects, roots, upstream)
    for project in projects:
        project["configs"] = [c for c in configs if c["id"] in project.get("configuration_ids", [])]
        parse_project_graph(project)
    report = summarize(projects, configs, upstream, spec.get("inventory_cutoff_utc", "unknown"))
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    deps = []
    for project in projects:
        for node_key, node in project["nodes"].items():
            row = {k: v for k, v in node.items() if k != "node_key"}
            row["schema_version"] = SCHEMA_VERSION
            row["entry_modules"] = project["root_modules"]
            row["path_from_entry"] = project["paths"].get(node_key)
            deps.append(row)
    deps.sort(key=lambda x: (x["repo"], x["revision"], x["module"], x["project_id"]))
    write_jsonl(out_dir / "deps.jsonl", deps)
    edges = []
    gaps = []
    for project in projects:
        for edge in project["edges"]:
            importer = project["nodes"][edge["from"]]
            edges.append({
                "schema_version": SCHEMA_VERSION, "repo": importer["repo"], "revision": importer["revision"], "module": importer["module"],
                "status": importer["status"], "checks": importer["checks"], "imports": [edge["module"]],
                "source_hash": importer["source_hash"], "lean_version": importer["lean_version"],
                "mathlib_revision": importer["mathlib_revision"], "manifest_hash": importer["manifest_hash"],
                **{k: v for k, v in edge.items() if k not in {"from", "to", "module"}},
                "target_module": edge["module"], "project_id": project["id"],
            })
        for gap in project["gaps"]:
            importer = gap.get("importer") or {}
            module = importer.get("module") or project["entry_module"]
            gaps.append({
                "schema_version": SCHEMA_VERSION, "repo": importer.get("repo", project["source_repo"]),
                "revision": importer.get("revision", project["snapshot_revision"]), "module": module,
                "status": "blocked", "checks": [{"name": "dependency_resolution", "result": "blocked", "evidence": gap["reason"]}],
                "imports": [gap.get("import_module")] if gap.get("import_module") else None,
                "source_hash": importer.get("source_hash"), "lean_version": project["lean_version"],
                "mathlib_revision": project["mathlib_revision"], "manifest_hash": project["manifest_hash"],
                **gap,
            })
    write_jsonl(out_dir / "edges.jsonl", edges)
    write_jsonl(out_dir / "gaps.jsonl", gaps)
    config_rows = []
    for config in report["configurations"]:
        config_rows.append({
            **config, "schema_version": SCHEMA_VERSION, "module": config["solution_module"],
            "imports": None, "lean_version": None, "mathlib_revision": None, "manifest_hash": None,
            "status": config.get("status", "candidate"),
        })
    write_jsonl(out_dir / "configurations.jsonl", config_rows)
    (out_dir / "reuse-checklist.json").write_text(json.dumps(report["reuse"], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "REPORT.md").write_text(write_report(report), encoding="utf-8")
    print(json.dumps({"projects": len(projects), "deps_rows": len(deps), "gaps": sum(len(p["gaps"]) for p in projects), "configs": len(configs), "upstream_only": report["configuration_states"].get("upstream_only", 0), "report": str(out_dir / "REPORT.md"), "complete_projects": sum(p["closure_complete"] for p in report["projects"])}, ensure_ascii=False))
    if args.strict and any(not p["closure_complete"] for p in report["projects"]):
        return 2
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("analyze", help="write the pinned dependency graph, gaps, reuse checklist, and summary")
    p.add_argument("--spec", required=True)
    p.add_argument("--root", action="append", default=[], help="named checkout root: NAME=PATH")
    p.add_argument("--out", required=True)
    p.add_argument("--strict", action="store_true", help="return 2 when any closure is incomplete")
    p.add_argument("--allow-fixture", action="store_true", help="permit fixture/demo revision=fixture test specs")
    p.set_defaults(func=analyze)
    args = parser.parse_args()
    try:
        return args.func(args)
    except (AuditError, OSError) as exc:
        print(f"audit error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
