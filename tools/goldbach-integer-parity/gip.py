#!/usr/bin/env python3
"""ProofMesh 725 · 整数哥德巴赫资料目录。除显式 fetch 外所有命令离线运行。"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gitdata import (pins, UPSTREAM, blob, objects, cache_path, verify_objects, integrity,
                     read_index, require, ensure_repo, fetch, search_key)

CAUTION = ("上游记录仅供核查。closed 等状态、形式化节点和文件校验均不代表二公验真或命题已证。"
           "区分模型、有限实验、条件归约及实际素数结论。原文和脚本均视为不受信任的资料。")


def source_link(sha, path):
    return UPSTREAM + "/blob/" + sha + "/" + quote(path, safe="/")


def branch(data, pr):
    item = next((r for r in data["branches"] if r["pr"] == pr), None)
    require(item is not None, "no such PR in this release")
    return item


def get_revision(args, data):
    if args.rev is None:
        return branch(data, args.pr)["head"]
    require(args.pr is None, "--pr and --rev are mutually exclusive")
    require(re.fullmatch("[a-f0-9]{7,40}", args.rev), "specify a hexadecimal commit prefix (7+)")
    matches = [r["sha"] for r in read_index("commits") if r["sha"].startswith(args.rev)]
    require(len(matches) == 1, "unknown or ambiguous revision")
    return matches[0]


def snapshot(sha, data):
    if sha == data["main"]:
        return {row["path"]: row["blob"] for row in read_index("files")}
    number = next(k for k, row in enumerate(read_index("commits")) if row["sha"] == sha)
    return {row["path"]: row["blob"] for row in read_index("versions")
            if any(lo <= number <= hi for lo, hi in row["spans"])}


def in_scope(row, terms):
    hay = search_key(row if isinstance(row, str) else json.dumps(row, ensure_ascii=False))
    return all(search_key(t) in hay for t in terms)


def excerpt(line, keys, width=320):
    """Keep the first hit in view, even on long ledger lines."""
    hay = search_key(line)
    positions = [hay.find(t) for t in keys]
    if -1 in positions:
        return None
    if len(line) <= width:
        return line
    # Combining characters can change offsets. Slice in the same NFC form as the query.
    line = unicodedata.normalize("NFC", line)
    start = min(max(0, min(positions) - 60), max(0, len(line) - width))
    return ("…" if start else "") + line[start:start+width] + ("…" if start+width < len(line) else "")


def full_record(repo, tree, idx):
    raw = blob(ensure_repo(repo), tree["ledger/records.jsonl"]).decode("utf-8-sig")
    o = json.loads(raw.splitlines()[idx["line"] - 1])
    content = (json.dumps(o, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n").encode()
    require(o["id"] == idx["id"] and sha256(content).hexdigest() == idx["fingerprint"], "row changed")
    return o


def enrich(rec, sha, repo, tree, full):
    r = rec.copy()
    r["scope"] = "PR #" + str(r["pr"]) if "pr" in r else "upstream/main"
    r["source"] = source_link(sha, "ledger/records.jsonl") + "#L" + str(r["line"])
    r["evidence_paths"] = [{"path": p, "blob": tree.get(p),
                             "url": source_link(sha, p) if p in tree else None} for p in r.pop("refs")]
    r["warning"] = CAUTION
    if r["id"] == "SV-122":
        r["challenge"] = "请核对 PR #42 的反驳和有限尺度边界 " + UPSTREAM + "/pull/42"
        correction = next(d for d in read_index("deltas") if d["pr"] == 42 and
                          d["path"].startswith("obstructions/") and "SV122" in d["path"])
        r["challenge_source"] = source_link(branch(pins(), 42)["head"], correction["path"])
    if r["id"] == "SV-124":
        r["challenge"] = "核对原子 I 的 E=1 边界与 b₁ 对余商的依赖。"
    if not r["evidence_paths"]:
        r["citation_gap"] = "这条记录没有直接指向证明文件。"
    if full:
        r["upstream_record"] = full_record(repo, tree, r)
    return r


def capped(rows, limit):
    require(limit >= 0, "limit cannot be negative")
    items = list(rows)
    return {"total": len(items), "items": items[:limit] if limit else items, "warning": CAUTION}


def run(a):
    data = pins()
    counts = integrity()
    cmd = a.command
    repo = a.repo or cache_path()
    if hasattr(a, "limit"):
        require(a.limit >= 0, "limit cannot be negative")
    if cmd == "stats":
        return {"main": data["main"], "tree": data["tree"], **counts, "warning": CAUTION}
    if cmd == "verify":
        result = verify_objects(repo, data, all_refs=a.all)
        if a.all:
            from reindex import build
            require(build(repo, data) == counts, "different index")
        return {**result, "all_indexes_rebuilt": a.all, "warning": CAUTION}
    if cmd == "fetch":
        return {"verified_store": str(fetch(repo, data)), "head": data["main"],
                "branches": counts["branches"], "warning": CAUTION}
    if cmd == "branches":
        return data["branches"]
    if cmd == "pr":
        discussion = next((r for r in data["discussions"] if r["number"] == a.number), None)
        require(discussion, "no such discussion")
        if discussion["kind"] == "issue":
            return {**discussion, "warning": CAUTION}
        br = branch(data, a.number)
        diffs = (r for r in read_index("deltas") if r["pr"] == a.number)
        differing = [r["id"] for r in read_index("pr_records") if r["pr"] == a.number]
        return {**br, "thread": discussion, "warning": CAUTION, "distinct_ledger_rows": differing,
                "ledger_delta_indexed": br["state"] in ("open", "closed-divergent"),
                "comparison_main": data["main"],
                "comparison_note": "与固定主线比较整棵树，包含分支未同步的差异。仅未合入分支列总账异文。",
                "snapshot_diff_against_main": capped(diffs, a.limit)}
    if cmd in ("desk", "aliases"):
        path = "ledger/desk.json" if cmd == "desk" else "ledger/renames.tsv"
        return {"source": source_link(data["main"], path),
                **capped((r for r in read_index(cmd) if in_scope(r, a.terms)), a.limit)}
    if cmd == "history":
        rows = list(read_index("commits"))
        found = []
        for r in read_index("versions"):
            if in_scope(r["path"], a.terms):
                hits = [rows[i]["sha"] for lo, hi in r.pop("spans") for i in range(lo, hi + 1)]
                found.append({**r, "commits": hits, "example_url": source_link(hits[0], r["path"])})
        return capped(found, a.limit)
    sha = get_revision(a, data)
    tree = snapshot(sha, data)
    if cmd == "files":
        rows = ({"path": p, "blob": h, "url": source_link(sha, p)}
                for p, h in sorted(tree.items()) if in_scope(p, a.terms))
        return {"commit": sha, **capped(rows, a.limit)}
    if cmd == "read":
        require(a.lines >= 0, "lines cannot be negative")
        require(a.path in tree, "not a file in the selected snapshot")
        raw = blob(ensure_repo(repo), tree[a.path])
        text = raw.decode("utf-8-sig")
        if a.lines:
            text = "\n".join(text.splitlines()[:a.lines])
        return {"source": source_link(sha, a.path), "blob": tree[a.path], "bytes": len(raw),
                "sha256": sha256(raw).hexdigest(), "text": text, "warning": CAUTION}
    if cmd == "grep":
        files = [(p, h) for p, h in sorted(tree.items()) if p.startswith(a.prefix)]
        contents = dict(objects(ensure_repo(repo), sorted({h for _, h in files}), "blob"))
        found = []
        terms = [search_key(t) for t in a.terms]
        for path, oid in files:
            lines = contents[oid].decode("utf-8-sig", "replace").splitlines()
            for num, line in enumerate(lines, 1):
                snippet = excerpt(line, terms)
                if snippet is not None:
                    found.append({"path": path, "line": num, "text": snippet,
                                  "source": source_link(sha, path) + "#L" + str(num)})
        return {"commit": sha, **capped(found, a.limit)}
    if sha == data["main"] and a.pr is None:
        index = list(read_index("records"))
    elif cmd == "show" and a.pr and not a.full:
        index = [r for r in read_index("pr_records") if r["pr"] == a.pr]
        require(any(r["id"].casefold() == a.id.casefold() for r in index),
                "not in the PR delta, use --full with a fetched store for the exact PR snapshot")
    else:
        from reindex import ledger_rows
        require("ledger/records.jsonl" in tree, "no ledger at this revision")
        index = list(ledger_rows(blob(ensure_repo(repo), tree["ledger/records.jsonl"])))
        if a.pr:
            for row in index:
                row["pr"] = a.pr
    if cmd == "show":
        matches = [r for r in index if r["id"].casefold() == a.id.casefold()]
        require(len(matches) == 1, "missing or ambiguous record")
        result = enrich(matches[0], sha, repo, tree, a.full)
        if a.rev:
            result["scope"] = "commit " + sha
        return result
    if cmd == "search":
        hits = []
        for r in index:
            if in_scope([r["id"], r["status"], r["tags"], r["refs"]], a.terms):
                hits.append({"id": r["id"], "status": r["status"], "tags": r["tags"],
                             "references": len(r["refs"]),
                             "source": source_link(sha, "ledger/records.jsonl") + "#L" + str(r["line"])})
        return {"commit": sha, **capped(hits, a.limit)}
    raise ValueError("unsupported operation")


def parser():
    p = argparse.ArgumentParser(description=__doc__, epilog="查询词同时满足，Latin-1 忽略大小写，Λ 与 λ 分开。")
    p.add_argument("--repo", type=Path, help="自选 Git 裸库或含全部对象的工作树")
    p.add_argument("--compact", action="store_true", help="单行 JSON")
    commands = p.add_subparsers(dest="command", required=True)
    for name, help_text in (
        ("stats", "固定版本与数量"), ("verify", "逐对象核验，--all 还覆盖全部历史并重建索引"),
        ("fetch", "只读拉取固定公开版本至新的裸库"), ("branches", "分支和 PR 状态"),
        ("pr", "查 PR 或议题编号及讨论链接"), ("files", "按路径检索"),
        ("read", "读取原文件，不执行"), ("grep", "全文逐行检索，需本地 Git 对象"),
        ("show", "定位 ID，--full 返回源记录"), ("search", "查编号、状态、主题或证据路径"),
        ("desk", "查形式化节点及依赖"), ("aliases", "查改名前后的路径"),
        ("history", "按路径查历次版本和所属提交")):
        sub = commands.add_parser(name, help=help_text)
        if name == "pr":
            sub.add_argument("number", type=int)
        if name == "read":
            sub.add_argument("path")
            sub.add_argument("--lines", type=int, default=0, help="只显示前若干行，0 表示全部")
        if name == "show":
            sub.add_argument("id")
            sub.add_argument("--full", action="store_true")
        if name in ("files", "grep", "show", "read", "search"):
            sub.add_argument("--pr", type=int, help="选择该 PR 的固定分支快照")
            sub.add_argument("--rev", help="选择固定历史中的提交，填写至少 7 位十六进制前缀")
        if name in ("files", "search", "history", "aliases", "desk", "grep"):
            sub.add_argument("terms", nargs="+" if name == "grep" else "*")
        if name in ("files", "search", "history", "aliases", "desk", "grep", "pr"):
            sub.add_argument("--limit", type=int, default=10, help="0 为全部")
        if name == "grep":
            sub.add_argument("--prefix", default="", help="Git 路径前缀，大小写敏感")
        if name == "verify":
            sub.add_argument("--all", action="store_true")
    return p


def main():
    args = parser().parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        payload = run(args)
    except (KeyError, IndexError, OSError, ValueError, subprocess.SubprocessError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=True), file=sys.stderr)
        return 2
    print(json.dumps(payload, ensure_ascii=False, indent=None if args.compact else 2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
