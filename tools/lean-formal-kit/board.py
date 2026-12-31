"""Single-source task graph and hash-bound local review state."""
from collections import defaultdict
from contextlib import contextmanager
from graphlib import TopologicalSorter
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import tempfile

import kernel

SPECIAL = {"spec", "core", "full"}
ROLES = {"proof", "witness"}
CHECKS = {
    "spec": ("paper_reviews", "scope", "definitions", "nonvacuity", "premises", "citations"),
    "card": ("statement", "dependencies", "counterexample", "citations"),
    "assembly": ("whole_chain", "coverage", "assumptions", "citations", "kernel", "redaction"),
}


def digest(value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return sha256(raw.encode()).hexdigest()


def read(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected a regular file: {path.name}")
    return path.read_bytes().decode("utf8")


def decode(text):
    def unique(items):
        result = dict(items)
        if len(result) != len(items):
            raise ValueError("Duplicate JSON keys")
        return result
    return json.loads(text, object_pairs_hook=unique)


def identifiers(values):
    return (isinstance(values, list) and all(isinstance(v, str) and v.strip() == v and v for v in values)
            and len(set(values)) == len(values))


def principal(value):
    if not isinstance(value, str) or not re.fullmatch("[a-z][a-z0-9_-]{1,31}", value):
        raise ValueError("Use a short lowercase role ID")
    return value


def questions(target):
    return CHECKS["spec" if target == "spec" else "assembly" if target in SPECIAL else "card"]


def validate_review(report, authors):
    if (not isinstance(report, dict) or set(report) != {"target", "binding", "reviewer", "verdict", "evidence"}
            or not isinstance(report["target"], str) or not isinstance(report["binding"], str)):
        raise ValueError("Invalid review format")
    if principal(report["reviewer"]) in authors:
        raise ValueError("The reviewer must be outside the author list")
    evidence = report["evidence"]
    if (report["verdict"] not in ("pass", "fail") or not isinstance(evidence, dict)
            or set(evidence) != set(questions(report["target"]))
            or any(not isinstance(v, str) or not v.strip() for v in evidence.values())):
        raise ValueError("Supply a verdict and a concrete finding for every review question")


def atomic(path, obj):
    with tempfile.NamedTemporaryFile("w", encoding="utf8", dir=path.parent, delete=False) as out:
        json.dump(obj, out, indent=2, ensure_ascii=False, sort_keys=True)
        out.write("\n")
        out.flush()
        os.fsync(out.fileno())
    os.replace(out.name, path)


@contextmanager
def locked(root):
    # OS locks disappear if a process exits; logical claims stay in the ledger.
    lock = root / ".board.lock"
    if lock.is_symlink():
        raise ValueError("Invalid lock file")
    with lock.open("a+b") as f:
        if os.name == "nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX)
        yield


class Board:
    def __init__(self, root):
        self.root = Path(root)
        paper = read(self.root / "paper.md")
        defs = read(self.root / "Definitions.lean")
        self.definitions = kernel.guard(defs, definitions=True)
        raw = read(self.root / "plan.json")
        plan = self.plan = decode(raw)
        if not isinstance(plan, dict) or set(plan) != {"version", "authors", "imports", "cards", "core"}:
            raise ValueError("Invalid plan fields")
        if type(plan["version"]) is not int or plan["version"] != 1:
            raise ValueError("Unknown plan version")
        if not identifiers(plan["authors"]) or not plan["authors"]:
            raise ValueError("List every author under authors")
        self.authors = set(map(principal, plan["authors"]))
        if not identifiers(plan["imports"]) or not all(
                re.fullmatch(r"Mathlib(?:\.[A-Za-z][A-Za-z0-9_]*)*", module) for module in plan["imports"]):
            raise ValueError("Only preinstalled Mathlib modules may be added")
        self.lock = None
        if plan["imports"]:
            manifest = read(self.root / "lake-manifest.json")
            lock = decode(manifest)
            packages = lock.get("packages") if isinstance(lock, dict) else None
            if (not isinstance(packages, list) or not all(isinstance(p, dict) for p in packages)
                    or not identifiers([p.get("name") for p in packages])):
                raise ValueError("Require distinct named dependencies in the Mathlib lock")
            if (not any(p["name"] == "mathlib" for p in packages)
                    or not all(p.get("type") == "git" and re.fullmatch("[a-f0-9]{40}", p.get("rev", ""))
                               for p in packages)):
                raise ValueError("Require a Mathlib lock with exact git revisions")
            self.lock = sha256(manifest.encode()).hexdigest()
        self.spec = digest([kernel.VERSION, paper, defs, raw, self.lock])
        self.cards = {}
        if not isinstance(plan["cards"], list) or not plan["cards"]:
            raise ValueError("Empty plan")
        for row in plan["cards"]:
            if not isinstance(row, dict) or set(row) != {"id", "role", "type", "anchor", "uses", "tags"}:
                raise ValueError("Invalid card fields")
            key = row["id"]
            if (not isinstance(key, str) or not re.fullmatch(r"[A-Z][A-Za-z0-9]{0,47}", key)
                    or key in self.cards):
                raise ValueError("Duplicate or invalid card id")
            if not isinstance(row["anchor"], str) or not row["anchor"].strip() or paper.count(row["anchor"]) != 1:
                raise ValueError(f"{key}: anchor must be unique in the paper")
            if row["role"] not in ROLES or not identifiers(row["uses"]) or not identifiers(row["tags"]):
                raise ValueError(f"{key}: invalid role, dependencies or tags")
            kernel.guard(row["type"], single=True)
            self.cards[key] = row
        if (not identifiers(plan["core"]) or not plan["core"]
                or not set(plan["core"]) <= self.cards.keys()):
            raise ValueError("Invalid core scope")
        graph = {k: row["uses"] for k, row in self.cards.items()}
        if any(not set(parents) <= self.cards.keys() for parents in graph.values()):
            raise ValueError("Unknown dependency")
        self.order = list(TopologicalSorter(graph).static_order())
        self.closure = {}
        self.frontier = {}
        groups = defaultdict(set)
        for key in self.order:
            parents = graph[key]
            inherited = set().union(*(self.closure[p] for p in parents))
            self.closure[key] = inherited | set(parents)
            # Only shrink the display frontier. Never edit a formal dependency.
            self.frontier[key] = sorted(set(parents) - inherited)
            for tag in self.cards[key]["tags"]:
                groups["tag:" + tag].add(key)
            for p in self.frontier[key]:
                groups["uses:" + p].add(key)
        joined = defaultdict(list)
        for reason, members in groups.items():
            if len(members) > 1:
                joined[tuple(sorted(members))].append(reason)
        self.edges = [{"cards": list(group), "shared": reasons} for group, reasons in joined.items()]
        if (self.root / "proofs").is_symlink() or not (self.root / "proofs").is_dir():
            raise ValueError("Missing local proofs directory")
        self.state_path = self.root / ".board.json"
        self.state = (decode(read(self.state_path)) if self.state_path.exists() else
                      {"claims": {}, "builds": {}, "reviews": {}})
        if (not isinstance(self.state, dict) or set(self.state) != {"claims", "builds", "reviews"}
                or any(not isinstance(v, dict) for v in self.state.values())
                or any(not isinstance(v, dict) for v in self.state["reviews"].values())):
            raise ValueError("Invalid local board state")
        self.proofs = {}
        self.bindings = {"spec": self.spec}

    def proof(self, key):
        if key not in self.proofs:
            self.proofs[key] = read(self.root / "proofs" / (key + ".lean"))
        return kernel.guard(self.proofs[key])

    def scope(self, target):
        if target == "full" or target == "spec":
            return self.order
        roots = self.plan["core"] if target == "core" else [target]
        wanted = set(roots).union(*(self.closure[k] for k in roots))
        return [k for k in self.order if k in wanted]

    def binding(self, target):
        if target not in self.bindings:
            ids = self.scope(target)
            for key in ids:
                if key not in self.bindings:
                    self.proof(key)
                    parent_keys = [self.bindings[p] for p in self.cards[key]["uses"]]
                    self.bindings[key] = digest([self.spec, key, self.proofs[key], parent_keys])
            if target in {"core", "full"}:
                self.bindings[target] = digest([self.spec, target, [self.bindings[k] for k in ids]])
        return self.bindings[target]

    def prerequisites(self, target):
        if target == "spec":
            return []
        return ["spec"] + [k for k in self.scope(target) if k != target]

    def approved(self, target):
        # Revalidate the durable review itself on replay, not only its verdict flag.
        for key in [target, *self.prerequisites(target)]:
            report = self.state["reviews"].get(key)
            try:
                validate_review(report, self.authors)
                binding = self.binding(key)
            except ValueError:
                return False
            if (report["target"] != key or report["binding"] != binding or report["verdict"] != "pass"
                    or self.state["builds"].get(key) != binding):
                return False
        return True

    def require_ready(self, target):
        if target not in self.cards and target not in SPECIAL:
            raise ValueError("Unknown target")
        waiting = [k for k in self.prerequisites(target) if not self.approved(k)]
        if waiting:
            raise ValueError("Unreviewed dependencies: " + ", ".join(waiting))

    def status(self):
        def label(key):
            if not self.approved("spec") and key != "spec":
                return "spec_required"
            if key in self.state["claims"]:
                return "claimed"
            if any(not self.approved(k) for k in self.prerequisites(key)):
                return "waiting"
            try:
                current = self.binding(key)
            except ValueError:
                return "needs_proof"
            if self.approved(key):
                return "accepted"
            review = self.state["reviews"].get(key, {})
            if review.get("binding") == current and review.get("verdict") == "fail":
                return "hold"
            if self.state["builds"].get(key) == current:
                return "review_required"
            return "ready"
        keys = ["spec", *self.order, "core", "full"]
        status = {k: label(k) for k in keys}
        priority = defaultdict(int)
        for parents in self.frontier.values():
            for parent in parents:
                priority[parent] += 1
        ready = [k for k in self.order if status[k] in {"ready", "needs_proof"}]
        return {"spec_sha256": self.spec, "status": status, "claims": self.state["claims"],
                "cards": [dict(self.cards[k], output=f"proofs/{k}.lean", status=status[k])
                          for k in self.order],
                "parallel": sorted(ready, key=lambda k: -priority[k]),
                "draft": [k for k in self.order if status[k] == "waiting" and self.cards[k]["role"] == "proof"],
                "frontier": self.frontier, "hyperedges": self.edges}

    def save(self):
        atomic(self.state_path, self.state)
