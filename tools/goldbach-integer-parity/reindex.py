"""Rebuild all metadata from the fixed, read-only Git snapshot."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import csv
import io
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gitdata import ROOT, INDEX, pins, objects, git, ensure_repo, cache_path, require, search_key

VOCAB = """奇偶 奇偶性 反射 相位 移位 前缀 双线性 中心化 谱 反例 障碍 余项 有限 模型
证书 区间 短窗 短和 素数 权 正性 平均 逐点 逐偶数 符号 抵消 例外集 半素数 除数 卷积
粗数 分布水平 指标 特征 相关 绝对值 布尔 局部 随机 加法 乘法 大筛 矩 离差
无条件 条件 归约 质因子 导子 傅里叶 圆法 筛法 线性筛 陈氏 素数幂 中点
Ramanujan Vaughan Goldbach Fourier Elliott Halberstam Barban Davenport
Kloosterman Maynard Type Harman Buchstab Selberg Möbius Mobius Liouville
Bombieri Vinogradov Riemann Heath-Brown PGL2 RH GRH Gowers Chowla Bohr
Tao Gaussian Dirichlet Parseval Hardy Littlewood Cauchy PNT AP CRT
Chebyshev Λ λ μ ζ χ Type-I Type-II 等差数列 赋值 置换 拟随机 对称
方差 能量 经验 均方 系数 等式 单点 反证 边界 门槛 相变 格点 独立性
斜率 密度 转移 换元 开方 平方根 对角 主弧 次弧 小弧 验证 引理 保号""".split()


def terms(row):
    s = search_key(" ".join(str(row.get(k, "")) for k in ("idea", "reason", "evidence")))
    return sorted({w for w in VOCAB if search_key(w) in s and
                   (not w.isascii() or len(w) > 3 or re.search(r"(?<![a-z])" + re.escape(search_key(w)) + r"(?![a-z])", s))})


def serialize(obj):
    return (json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n").encode("utf-8")


def ledger_rows(raw):
    for i, line in enumerate(raw.decode("utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        o = json.loads(line)
        yield dict(id=o["id"], status=o["status"], refs=o.get("refs", []), line=i,
                   tags=terms(o), fingerprint=sha256(serialize(o)).hexdigest())


def spans(numbers):
    runs = []
    for k in numbers:
        if runs and k == runs[-1][1] + 1:
            runs[-1][1] = k
        else:
            runs.append([k, k])
    return runs


def build(repo, data, write=False):
    ensure_repo(repo)
    checksums = {"pins.json": sha256((ROOT / "pins.json").read_bytes()).hexdigest()}
    counts = {}

    def output(name, rows):
        rows = list(rows)
        content = b"".join(map(serialize, rows))
        file = INDEX / (name + ".jsonl")
        if write:
            INDEX.mkdir(parents=True, exist_ok=True)
            file.write_bytes(content)
        else:
            require(content == file.read_bytes(), "index mismatch: " + file.name)
        counts[name] = len(rows)
        checksums["index/" + file.name] = sha256(content).hexdigest()

    main = data["main"]
    tips = sorted({b["head"] for b in data["branches"]})
    commits = sorted(set(git(repo, "rev-list", *tips).decode().splitlines()))
    main_history = set(git(repo, "rev-list", main).decode().splitlines())
    roots, parents = {}, {}
    for h, raw in objects(repo, commits, "commit"):
        header = raw.split(b"\n\n", 1)[0].splitlines()
        roots[h] = header[0].split()[1].decode("ascii")
        parents[h] = [x[7:].decode("ascii") for x in header if x.startswith(b"parent ")]
    require(roots[main] == data["tree"], "root tree mismatch")
    require(all(p in roots for ps in parents.values() for p in ps), "shallow history")
    trees = {}
    needed = set(roots.values())
    while needed:
        todo = sorted(needed)
        needed.clear()
        for oid, raw in objects(repo, todo, "tree"):
            i, rows = 0, []
            while i < len(raw):
                j = raw.index(b"\0", i)
                mode, label = raw[i:j].decode("utf-8").split(" ", 1)
                child = raw[j+1:j+21].hex()
                require(label not in ("..", ".", ".git") and "/" not in label, "unexpected tree name")
                require(mode in ("40000", "100644", "100755", "120000"), "unexpected gitlink")
                if mode == "40000":
                    needed.add(child)
                rows.append((mode, label, child))
                i = j + 21
            trees[oid] = rows
        needed.difference_update(trees)

    @lru_cache(None)
    def flatten(oid):
        paths = []
        for mode, label, child in trees[oid]:
            if mode == "40000":
                paths.extend((label + "/" + name, m, h) for name, m, h in flatten(child))
            else:
                paths.append((label, mode, child))
        return paths

    def tree(sha):
        return {name: h for name, _, h in flatten(roots[sha])}

    versions, ids = defaultdict(list), set()
    for num, sha in enumerate(commits):
        for name, _, h in flatten(roots[sha]):
            versions[(name, h)].append(num)
            ids.add(h)
    lengths, ledgers, core = {}, {}, {}
    files = tree(main)
    for h, raw in objects(repo, sorted(ids), "blob"):
        lengths[h] = len(raw)
        if h in {files["ledger/desk.json"], files["ledger/renames.tsv"]}:
            core[h] = raw
        if ("ledger/records.jsonl", h) in versions:
            ledgers[h] = raw

    output("commits", (dict(sha=h, tree=roots[h], parents=parents[h], main=h in main_history) for h in commits))
    output("versions", (dict(path=p, blob=h, bytes=lengths[h], spans=spans(nums)) for (p, h), nums in sorted(versions.items())))
    output("files", (dict(path=p, mode=mode, blob=h, bytes=lengths[h]) for p, mode, h in sorted(flatten(roots[main]))))
    counts.update(main_history=len(main_history), history_paths=len({k[0] for k in versions}),
                  unique_blobs=len(set(files.values())), bytes=sum(lengths[h] for h in files.values()),
                  history_blobs=len(lengths), branches=len(data["branches"]), open_prs=sum(
                      b["state"] == "open" for b in data["branches"]),
                  discussions=len(data["discussions"]), comments=sum(len(r["comments"]) for r in data["discussions"]))

    @lru_cache(None)
    def catalogue(key):
        return list(ledger_rows(ledgers[key])) if key else []

    rows = catalogue(files["ledger/records.jsonl"])
    require(len({r["id"] for r in rows}) == len(rows), "duplicate main ledger ids")
    require(all(p in files for r in rows for p in r["refs"]), "dangling main references")
    output("records", rows)
    counts["links"] = sum(len(r["refs"]) for r in rows)
    counts["unreferenced_rows"] = sum(not r["refs"] for r in rows)
    counts["families"] = dict(sorted(Counter(r["id"].split("-")[0] for r in rows).items()))
    updates = []
    branch_only, drafts = set(), []
    for br in data["branches"]:
        if br["pr"] is None:
            continue
        at = tree(br["head"])
        branch_only.update(at.keys() - files.keys())
        for name in sorted(set(at) | set(files)):
            if at.get(name) != files.get(name):
                updates.append({"pr": br["pr"], "path": name, "blob": at.get(name)})
        if br["state"] in ("open", "closed-divergent"):
            main_rows = {r["id"]: r["fingerprint"] for r in rows}
            drafts.extend(dict(r, pr=br["pr"]) for r in catalogue(at.get("ledger/records.jsonl"))
                          if r["fingerprint"] != main_rows.get(r["id"]))
    output("deltas", updates)
    counts["extra_paths"] = len(branch_only)
    output("pr_records", drafts)
    output("desk", json.loads(core[files["ledger/desk.json"]]))
    table = csv.reader(io.StringIO(core[files["ledger/renames.tsv"]].decode("utf-8-sig")), delimiter="\t")
    next(table)
    output("aliases", (dict(previous=row[0], current=row[1]) for row in table if row))
    out = (json.dumps({"counts": counts, "sha256": checksums}, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()
    if write:
        (INDEX / "counts.json").write_bytes(out)
    else:
        require((INDEX / "counts.json").read_bytes() == out, "digest mismatch")
    return counts


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=cache_path())
    p.add_argument("--write", action="store_true", help="Regenerate metadata, default is compare only")
    a = p.parse_args()
    print(json.dumps(build(a.repo, pins(), a.write), ensure_ascii=False, indent=2))
