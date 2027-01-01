#!/usr/bin/env python3
"""Wave64 2.0 的离线只读查询。只使用标准库，不执行资料中的命令或脚本。"""
import argparse
import hashlib
import json
import re
import stat
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

CODE = Path(__file__).resolve().parent
COMMIT = "add24562c39fb1b0d52249ee8c96efd513a73cb8"
KB = "91939e56ccc254d8b09ced1001f10e0564ea635a"
# 固定资料树的 path<TAB>bytes<TAB>sha256<LF> 逐路径排序后再哈希。
TREE = "4faafbc8ad0b358ecf9bb23eb326daaf047366e1f91daf6fba3fc98f08a975be"
ROOTS = ("core", "archive", "index", "original")
MENUS = ("review", "pending", "withdraw", "failed", "goals", "open", "recent", "selected")
NOTICE = "Wave64 2.0 历史资料，七项目标 0/7。关联记录只供定位，状态不传递，不代表 725 验收。"
TASKS = {"S90": (9, 21), "S94": (40, 40), "S96": (41, 41),
         "S99": (42, 42), "S104": (22, 36)}
NOTES = ["original/notes/%02d.md" % i for i in range(1, 6)]
FOLD = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")
WID = r"W[0-9]{5}"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def default_root():
    parent = CODE.parent
    staging = parent / "source_review" / "deliver" / "wave64-v2"
    return staging if not (parent / "index").exists() and staging.is_dir() else parent


def digest(data):
    return hashlib.sha256(data).hexdigest()


def normalize(text):
    # Λ 和 λ 是不同数学符号。仅折叠 ASCII 大小写。
    return unicodedata.normalize("NFC", text).translate(FOLD)


def safe_name(name):
    require(isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9_./-]+", name),
            "文件名不合法")
    parts = name.split("/")
    require(all(x and not x.endswith(".") and not re.match(
        r"(?i)^(con|prn|aux|nul|com[0-9]|lpt[0-9])(?:\.|$)", x) for x in parts),
        "文件名含空段、设备名或相对跳转")
    return parts


def regular(path, directory):
    info = path.lstat()
    test = stat.S_ISDIR if directory else stat.S_ISREG
    require(test(info.st_mode) and not (getattr(info, "st_file_attributes", 0) & 0x400),
            "拒绝符号链接、重解析点或非常规路径 " + path.name)


def by_id(rows, key):
    result = {}
    for row in rows:
        name = row[key]
        require(name not in result, "重复索引编号 " + name)
        result[name] = row
    return result


def sums(text):
    result = {}
    for line in text.splitlines():
        match = re.fullmatch(r"([a-f0-9]{64})  ([A-Za-z0-9_./-]+)", line)
        require(match is not None, "校验清单格式错误")
        sha, name = match.groups()
        safe_name(name)
        require(name not in result, "重复校验条目 " + name)
        result[name] = sha
    return result


class Library:
    def __init__(self, root):
        self.root = Path(root).resolve(strict=True)
        regular(self.root, True)
        self.manifest = by_id(json.loads(self.raw("MANIFEST.json")), "path")
        rows = []
        for name, item in sorted(self.manifest.items()):
            if safe_name(name)[0] in ROOTS:
                rows.append("%s\t%d\t%s\n" % (name, item["bytes"], item["sha256"]))
        require(digest("".join(rows).encode()) == TREE, "资料清单与固定版本不一致")
        self.facts = self.data("facts")
        self.proof = self.data("repository-proof")
        require(self.proof["commit"] == COMMIT and self.facts["kb"] ==
                self.proof["linked_kb"] == KB, "原始提交或 KB 版本不匹配")
        self.mss = by_id(self.data("manuscripts"), "id")
        self.records = by_id(self.jsonl("records"), "i")
        self.sources = by_id(self.jsonl("sources"), 0)
        self.lookup = {key.lower(): key for key in self.records}
        self.menus = self.data("menus")
        self.menus["selected"] = [x["i"] for x in self.data("selected-95")]
        self.members = defaultdict(list)
        for name, ids in self.menus.items():
            for item in ids:
                self.members[item].append(name)
        self.refs = {w: dict.fromkeys(s[8]) for w, s in self.sources.items()}
        self.locations = defaultdict(list)
        self.related = defaultdict(set)
        for key, record in self.records.items():
            for w, label in record["p"]:
                self.refs[w][key] = None
                self.locations[w, key].append(label)
            if record.get("document"):
                self.refs[record["document"]][key] = None
            for other in re.findall(r"[a-zA-Z0-9_.-]+", record["k"]):
                if other in self.records and other != key:
                    self.related[key].add(other)
                    self.related[other].add(key)
        self.types = self.data("types")
        self.phases = self.data("phases")
        self.flags = {w: [k for k in keys if self.flagged(k)] for w, keys in self.refs.items()}

    def raw(self, name):
        path = self.root
        parts = safe_name(name)
        for i, part in enumerate(parts):
            path = path / part
            regular(path, i < len(parts) - 1)
        return path.read_bytes()

    def checked(self, name):
        require(name in self.manifest, "清单缺少 " + name)
        item = self.manifest[name]
        raw = self.raw(name)
        require(len(raw) == item["bytes"] and digest(raw) == item["sha256"],
                "字节数或 SHA-256 校验失败 " + name)
        return raw

    def data(self, name):
        return json.loads(self.checked("index/" + name + ".json"))

    def jsonl(self, name):
        for line in self.checked("index/" + name + ".jsonl").decode().splitlines():
            yield json.loads(line)

    def location(self, w):
        m = self.mss.get(w)
        if not m:
            return "目录"
        if not m["path"]:
            return "附件未收录"
        require(m["path"] in ("core/" + w + ".txt", "archive/" + w + ".txt"),
                "稿件路径不匹配 " + w)
        return m["path"].split("/")[0]

    def manuscript(self, w):
        require(self.location(w) in ("core", "archive"),
                w + " 仅索引，未收录正文。可用 show 查看来源和关联。")
        m = self.mss[w]
        raw = self.checked(m["path"])
        lines = raw.decode().splitlines()
        require(len(lines) == m["lines"] and digest(raw) == m["sha256"],
                "稿件原行数或 SHA-256 不符 " + w)
        return lines

    def brief(self, key):
        row = self.records[key]
        brief = {"id": key, "title": row["t"], "status": row["s"],
                 "menus": self.members.get(key, [])}
        if row.get("note"):
            brief["note"] = row["note"]
        return brief

    def flagged(self, key):
        return bool(self.records[key].get("note") or
                    set(self.members.get(key, ())).intersection(MENUS[:4]))

    def alerts(self, keys):
        return [self.brief(k) for k in sorted(set(keys)) if self.flagged(k)]

    def source(self, w):
        s = self.sources[w]
        return {"id": w, "title": s[1], "lines": s[10], "local": self.location(w),
                "original": s[4], "alerts": self.flags[w]}

    def record(self, key):
        row = self.records[key]
        result = self.brief(key)
        sources = dict.fromkeys(p[0] for p in row["p"])
        if row.get("document"):
            sources[row["document"]] = None
        result.update(group=row["g"], summary=row["b"], limit=row["l"], notes=row["n"],
                      links=row["k"], extra=row["x"], pointers=row["p"],
                      sources=[self.source(w) for w in sources],
                      comparisons=[self.brief(z) for z in sorted(self.related[key])
                                   if self.records[z]["g"] == "X 对照"],
                      linked_alerts=self.alerts(self.related[key]),
                      same_source_alerts=self.alerts(
                          x for w in sources for x in self.refs[w] if x != key))
        if row.get("document"):
            result["document"] = row["document"]
        if "raw" in row:
            result["raw"] = row["raw"]
        return result

    def show(self, value, span=None, full=False):
        key = self.lookup.get(value.lower())
        if key:
            require(span is None and not full, "记录无正文行号，请先选择 W 编号")
            return self.record(key)
        match = re.fullmatch("(" + WID + r")(?:[~:](.+))?", value.upper())
        require(match is not None and match[1] in self.sources, "找不到编号 " + value)
        w = match[1]
        require(match[2] is None or span is None, "请只指定一次行号")
        span = match[2] if span is None else span
        s = self.sources[w]
        result = self.source(w)
        result.update(volume=s[6], ordinal=s[7], type=self.types[s[2]],
                      phase=self.phases[s[3]], manuscript=self.mss.get(w),
                      records=[dict(self.brief(k), labels=self.locations.get((w, k), []))
                               for k in self.refs[w]],
                      linked_alerts=self.alerts(z for k in self.refs[w] for z in self.related[k]
                                               if z not in self.refs[w]))
        if full or span is not None:
            lines = self.manuscript(w)
            a, b = 1, len(lines)
            if span is not None:
                pair = re.fullmatch(r"([0-9]+)(?:[-:–]([0-9]+))?", span)
                require(pair is not None, "行号示例 11 或 11-22")
                a, b = int(pair[1]), int(pair[2] or pair[1])
            require(1 <= a <= b <= len(lines), "行号超界或倒序，允许 1–%s" % len(lines))
            result["citation"] = "%s~%d-%d" % (w, a, b)
            result["text"] = list(enumerate(lines[a - 1:b], a))
            # 只解释纯数字的单个行区间，原始复合标签仍逐条保留。
            matches = []
            for key in self.refs[w]:
                for label in self.locations.get((w, key), []):
                    p = re.fullmatch(r"([0-9]+)(?:-([0-9]+))?", label)
                    if p and int(p[1]) <= b and int(p[2] or p[1]) >= a:
                        matches.append([key, label])
            result["overlapping_numeric_pointers"] = matches
        return result

    def tasks(self, task=None):
        names = TASKS if task is None else ["S" + task.upper().removeprefix("S")]
        lines = self.checked(NOTES[-1]).decode().splitlines()
        extern = self.data("extern")
        results = []
        for name in names:
            require(name in TASKS, "可查项目为 " + ", ".join(TASKS))
            a, b = TASKS[name]
            chapter = "\n".join(lines[a - 1:b])
            require(name in chapter and extern[name.lower()] in chapter, "第五章定位错误")
            ids = dict.fromkeys(re.findall(r"#r/([A-Za-z0-9_.-]+)", chapter))
            result = {"id": name, "url": extern[name.lower()], "chapter": NOTES[-1],
                      "range": [a, b], "text": chapter,
                      "records": [dict(self.brief(k), pointers=self.records[k]["p"],
                                       linked_alerts=self.alerts(self.related[k])) for k in ids],
                      "citations": re.findall(r"#w/(W[0-9]{5}~[0-9]+-[0-9]+)", chapter)}
            results.append(result)
        return results

    def stats(self):
        return {"facts": self.facts, "sources": len(self.sources),
                "records": len(self.records), "manuscripts": len(self.mss),
                "availability": Counter(self.location(w) for w in self.sources),
                "menus": {k: len(v) for k, v in self.menus.items()},
                "tasks": list(TASKS)}

    def listing(self, name):
        if name in self.menus or name == "records":
            for key in self.menus.get(name, self.records):
                yield self.brief(key)
        elif name == "original":
            for key in sorted(self.manifest):
                if key.startswith("original/"):
                    yield self.manifest[key]
        else:
            for w in (self.sources if name == "sources" else self.mss):
                if name in ("sources", "manuscripts") or name == self.location(w):
                    yield self.source(w)

    def search(self, words, scope, menu):
        terms = [normalize(t.strip()) for t in words]
        require(all(terms), "关键词不能为空")
        selected = set(self.menus[menu]) if menu else None
        require(not menu or scope != "notes", "章节没有记录菜单归属")

        def hit(text):
            folded = normalize(text)
            if not all(t in folded for t in terms):
                return None
            pos = folded.find(terms[0])
            start = max(pos - 50, 0)
            end = start + 180
            return ("…" if start else "") + text[start:end] + ("…" if end < len(text) else "")

        if scope in ("records", "all"):
            for key, row in self.records.items():
                if selected is not None and key not in selected:
                    continue
                snippet = hit("\n".join(v for v in row.values() if isinstance(v, str)) +
                              "\n" + "\n".join(" ".join(p) for p in row["p"]))
                if snippet is not None:
                    yield dict(self.brief(key), kind="record", snippet=snippet)
        if scope in ("sources", "all"):
            for w, s in self.sources.items():
                if selected is not None and selected.isdisjoint(self.refs[w]):
                    continue
                snippet = hit("\n".join((w, s[1], s[4], " ".join(s[8]))))
                if snippet is not None:
                    yield dict(self.source(w), kind="source", snippet=snippet)
        if scope in ("notes", "all") and selected is None:
            for path in NOTES + ["original/725/brief.md"]:
                for i, line in enumerate(self.checked(path).decode().splitlines(), 1):
                    snippet = hit(line)
                    if snippet is not None:
                        yield {"kind": "note", "path": path, "line": i, "snippet": snippet}
        if scope in ("all", "text", "core", "archive"):
            for w in self.mss:
                location = self.location(w)
                if location not in ("core", "archive") or scope not in ("all", "text", location):
                    continue
                if selected is not None and selected.isdisjoint(self.refs[w]):
                    continue
                for i, line in enumerate(self.manuscript(w), 1):
                    snippet = hit(line)
                    if snippet is not None:
                        yield {"kind": "line", "id": w, "local": location, "line": i,
                               "snippet": snippet, "alerts": self.flags[w]}

    def inventory(self):
        def visit(path):
            regular(path, True)
            for entry in path.iterdir():
                if stat.S_ISDIR(entry.lstat().st_mode):
                    yield from visit(entry)
                else:
                    regular(entry, False)
                    yield entry.relative_to(self.root).as_posix()
        for name in ROOTS:
            yield from visit(self.root / name)

    def verify(self):
        local = sums(self.raw("SHA256SUMS.txt").decode())
        expected = {k: v["sha256"] for k, v in self.manifest.items()}
        expected["MANIFEST.json"] = digest(self.raw("MANIFEST.json"))
        require(local == expected, "SHA256SUMS.txt 与 MANIFEST.json 不符")
        files = set(self.inventory())
        listed = {key for key in self.manifest if key.split("/")[0] in ROOTS}
        require(files == listed, "资料树新增或缺失文件 " + str(sorted(files ^ listed)[:10]))
        for path in sorted(self.manifest):
            # 扩展工具本身不属于固定数据版本，不按清单外部路径读取其他文件。
            if path not in listed and path != "README.md":
                raise ValueError("清单出现未定义资料范围 " + path)
            self.checked(path)
        upstream = self.proof["upstream_release"]
        release = self.checked("original/SHA256SUMS.txt")
        checks = sums(release.decode())
        names = {"Wave64-Parity-725-v2.zip", "Wave64-Parity-Reader-v2.zip"}
        pdf = "Wave64-Parity-725.pdf"
        require(set(checks) == names | {pdf}, "作者发布清单条目有误")
        require(checks[pdf] == digest(self.checked("original/docs/" + pdf)),
                "PDF 与发布清单不一致")
        checks["SHA256SUMS.txt"] = digest(release)
        require(set(checks) == set(upstream)
                and all(upstream[k] == "sha256:" + v for k, v in checks.items()),
                "作者清单与固定来源记录不一致")
        for w, m in self.mss.items():
            s = self.sources[w]
            require(m["ids"] == s[8] and m["lines"] == m["index_lines"] == s[10],
                    "索引互证失败 " + w)
            if m["path"]:
                self.manuscript(w)
        for w, keys in self.refs.items():
            require(all(key in self.records for key in keys), "无效关联记录 " + w)
        for name, ids in self.menus.items():
            require(all(k in self.records for k in ids), "菜单记录缺失 " + name)
            if name not in ("recent", "selected"):
                require([v["i"] for v in self.data(name)] == ids, "菜单不一致 " + name)
        for t in self.tasks():
            for citation in t["citations"]:
                self.show(citation)
        return {"root_sums": len(local), "manifest_rows": len(self.manifest),
                "data_sha256": TREE, "data_files": len(files),
                "original_files": sum(k.startswith("original/") for k in files),
                "pdf_verified": True, "external_zip_not_checked": sorted(names),
                "menus_and_links": True, "availability": self.stats()["availability"]}


def page(rows, args):
    require(args.offset >= 0 and args.limit >= 1, "offset 须非负，limit 须为正")
    result = {"offset": args.offset, "limit": args.limit, "total": 0, "items": []}
    for i, row in enumerate(rows):
        if args.offset <= i < args.offset + args.limit:
            result["items"].append(row)
        result["total"] += 1
    return result


def parse(argv):
    opt = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    opt.add_argument("--root", type=Path, default=argparse.SUPPRESS,
                     help="资料根目录，含 core、archive、index、original")
    opt.add_argument("--compact", action="store_true", default=argparse.SUPPRESS,
                     help="输出单行 JSON")
    p = argparse.ArgumentParser(description=__doc__, parents=[opt], allow_abbrev=False)
    commands = p.add_subparsers(dest="command", required=True, metavar="命令")

    def sub(name, title):
        return commands.add_parser(name, help=title, description=title, parents=[opt],
                                   allow_abbrev=False)

    sub("stats", "查看资料范围、局部正文数和状态菜单")
    sub("verify", "核原件、固定目录、哈希和索引一致性")
    sub("725", "查询五个 725 对接题目").add_argument("task", nargs="?", help="如 S104")
    for name, label in (("show", "W 编号或记录号，含关联状态"),
                        ("status", "与 show 相同，查看勘误与条件"),
                        ("read", "读取 W 正文，行号从 1 起，两端包含")):
        cmd = sub(name, label)
        cmd.add_argument("id", help="如 W04455、W07376~11-22、K015、FC-p02")
        cmd.add_argument("--lines", help="单行或起止行，如 7-12")
        if name == "read":
            cmd.add_argument("--plain", action="store_true", help="原行号与原文，附关联状态")
    index = sub("index", "浏览目录和菜单")
    index.add_argument("name", nargs="?", default="manuscripts",
                       choices=("manuscripts", "sources", "records", "original", "core",
                                "archive") + MENUS)
    search = sub("search", "关键词按字面取交集")
    search.add_argument("words", nargs="+")
    search.add_argument("--scope", default="all",
                        choices=("all", "records", "sources", "notes", "text", "core", "archive"))
    search.add_argument("--menu", choices=MENUS, help="只查该菜单及直接关联的 W 稿")
    for cmd in (index, search):
        cmd.add_argument("--offset", type=int, default=0, help="跳过前多少项")
        cmd.add_argument("--limit", type=int, default=20, help="最多返回多少项，默认 20")
    return p.parse_args(argv)


def query(lib, a):
    if a.command == "stats":
        return lib.stats()
    if a.command == "verify":
        return lib.verify()
    if a.command == "725":
        return lib.tasks(a.task)
    if a.command == "index":
        return page(lib.listing(a.name), a)
    if a.command == "search":
        return page(lib.search(a.words, a.scope, a.menu), a)
    return lib.show(a.id, a.lines, a.command == "read")


def main(argv=None):
    args = parse(argv)
    try:
        result = query(Library(getattr(args, "root", None) or default_root()), args)
        if getattr(args, "plain", False):
            print(NOTICE)
            print(result["citation"], result["title"])
            print(result["manuscript"]["source"], result["manuscript"]["sha256"])
            for number, line in result["text"]:
                print("%6d  %s" % (number, line))
            print("本段相交的纯数字引文", result["overlapping_numeric_pointers"])
            print("整稿关联记录（含其他段）")
            for entry in result["records"]:
                print(entry["id"], entry["status"], ",".join(entry["menus"]),
                      entry["title"], entry.get("note", ""))
            print("一跳关联警示（不传递）")
            for entry in result["linked_alerts"]:
                print(entry["id"], entry["status"], entry["title"], entry.get("note", ""))
            return 0
        output = {"ok": True, "commit": COMMIT, "kb": KB, "notice": NOTICE, "result": result}
        print(json.dumps(output, ensure_ascii=False, indent=None if getattr(args, "compact", False) else 2))
        return 0
    except (ValueError, OSError, KeyError, IndexError, TypeError) as e:
        print(json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    sys.exit(main())
