"""Read a fixed public snapshot using Git plumbing. Never import or run upstream files."""
from __future__ import annotations

import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unicodedata

ROOT = Path(__file__).resolve().parent
UPSTREAM = "https://github.com/429349613/goldbach-integer-parity"
OID = re.compile("[0-9a-f]{40}")
INDEX = ROOT / "index"
INDEX_NAMES = ("aliases", "commits", "deltas", "desk", "files", "pr_records", "records", "versions")
# Greek case matters in mathematical text. In particular, Λ and λ are different functions.
_LATIN_LOWER = str.maketrans({chr(i): chr(i).lower() for i in range(256) if chr(i).isupper()})


def search_key(text):
    """Normalize combining marks and ignore Latin-1 case without folding Greek symbols."""
    return unicodedata.normalize("NFC", text).translate(_LATIN_LOWER)


def require(condition, description):
    if not condition:
        raise ValueError(description)


def pins():
    data = json.loads((ROOT / "pins.json").read_bytes())
    require(data["repo"] == UPSTREAM and data["format"] == 1, "unexpected upstream")
    rows = data["branches"]
    require(len(rows) == len({r["pr"] for r in rows}), "ambiguous PR number")
    require(len(rows) == len({r["name"] for r in rows}), "ambiguous branch name")
    require({r["number"] for r in data["discussions"] if r["kind"] == "pull"} ==
            {r["pr"] for r in rows if r["pr"] is not None}, "inconsistent PR links")
    for h in [data["main"], data["tree"]] + [row["head"] for row in rows]:
        require(isinstance(h, str) and OID.fullmatch(h), "unsafe object id")
    require([row["head"] for row in rows if row["pr"] is None] == [data["main"]], "main mismatch")
    return data


def git(repo, *args, stdin=None, timeout=150):
    # No replace refs, interactive credential prompts, recursion, shell hooks, LFS or checkout.
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "GCM_"))}
    env.update(GIT_NO_REPLACE_OBJECTS="1", GIT_TERMINAL_PROMPT="0", GIT_NO_LAZY_FETCH="1",
               GIT_ALLOW_PROTOCOL="https" if args[0] == "fetch" else "", GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_LFS_SKIP_SMUDGE="1", GCM_INTERACTIVE="Never")
    cmd = ["git", "-C", str(repo), "-c", "core.hooksPath=" + os.devnull,
           "-c", "credential.helper=", "-c", "http.followRedirects=false",
           "-c", "submodule.recurse=false", "-c", "fetch.fsckObjects=true",
           "-c", "maintenance.auto=false", *args]
    result = subprocess.run(cmd, input=stdin, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            env=env, timeout=timeout, check=False)
    if result.returncode:
        detail = result.stderr.decode("utf-8", "replace").strip()
        raise ValueError("git " + args[0] + " failed: " + detail[:550])
    return result.stdout


def objects(repo, ids, kind):
    """Batch reads, verifying each object ID instead of trusting a working directory."""
    ids = list(ids)
    require(all(isinstance(x, str) and OID.fullmatch(x) for x in ids), "bad SHA")
    if not ids:
        return
    data = io.BytesIO(git(repo, "cat-file", "--batch", stdin=("\n".join(ids) + "\n").encode("ascii")))
    for oid in ids:
        meta = data.readline().rstrip(b"\n").split()
        require(len(meta) == 3 and meta[:2] == [oid.encode(), kind.encode()], "missing " + kind + " " + oid)
        size = int(meta[2])
        content = data.read(size)
        require(len(content) == size and data.read(1) == b"\n", "truncated object " + oid)
        header = (kind + " " + str(size) + "\0").encode()
        require(hashlib.sha1(header + content).hexdigest() == oid, "invalid object " + oid)
        yield oid, content
    require(not data.read(1), "extra bytes in batch")


def blob(repo, oid):
    return next(objects(repo, [oid], "blob"))[1]


def cache_path():
    if os.environ.get("PM725_GIP_GIT"):
        return Path(os.environ["PM725_GIP_GIT"]).expanduser().resolve()
    return Path(os.environ.get("XDG_CACHE_HOME", str(Path.home() / ".cache"))) / "pm725-gip" / (pins()["main"] + ".git")


def ensure_repo(repo):
    require(repo.is_dir() and ((repo / ".git").exists() or (repo / "objects").is_dir()),
            "run gip.py fetch or pass --repo PATH first")
    return repo


def fetch(dest, data):
    """Use a new bare store, only from the pinned public URL. Never change an existing tree."""
    dest = dest.resolve()
    require(not dest.exists(), "destination exists, use verify or choose a new --repo")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".gip-", dir=dest.parent) as tmp:
        directory = Path(tmp)
        empty = directory / "empty"
        empty.mkdir()
        repo = directory / "git"
        repo.mkdir()
        git(repo, "init", "--bare", "--template=" + str(empty))
        tips = sorted({b["head"] for b in data["branches"]})
        refs = [oid + ":refs/heads/pm725/" + oid for oid in tips]
        git(repo, "fetch", "--no-tags", "--no-recurse-submodules", "--no-write-fetch-head",
            UPSTREAM + ".git", *refs, timeout=600)
        git(repo, "symbolic-ref", "HEAD", "refs/heads/pm725/" + data["main"])
        verify_objects(repo, data, all_refs=True)
        require(not dest.exists(), "target appeared while fetching")
        repo.rename(dest)
    return dest


def verify_objects(repo, data, all_refs=False):
    ensure_repo(repo)
    root = git(repo, "rev-parse", "--verify", data["main"] + "^{tree}").decode().strip()
    require(root == data["tree"], "main tree mismatch")
    refs = [b["head"] for b in data["branches"]] if all_refs else [data["main"]]
    if all_refs:
        want = {row["sha"] for row in read_index("commits")}
        got = set(git(repo, "rev-list", *refs).decode().splitlines())
        require(got == want, "commit graph differs from snapshot")
        git(repo, "fsck", "--strict", "--no-reflogs", "--no-dangling", *refs)
    sizes = {}
    for row in read_index("files"):
        sizes[row["blob"]] = row["bytes"]
    if all_refs:
        for row in read_index("versions"):
            sizes[row["blob"]] = row["bytes"]
    n = sum(1 for oid, payload in objects(repo, sorted(sizes), "blob") if len(payload) == sizes[oid])
    require(n == len(sizes), "blob size mismatch")
    return {"verified_blobs": n, "main_tree": root, "checked_branch_heads": len(refs)}


def read_index(name):
    with (INDEX / (name + ".jsonl")).open(encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


def integrity():
    payload = json.loads((INDEX / "counts.json").read_bytes())
    expected = {"pins.json"} | {"index/" + name + ".jsonl" for name in INDEX_NAMES}
    require(set(payload["sha256"]) == expected, "incomplete index manifest")
    for name, digest in payload["sha256"].items():
        require(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, "index changed: " + name)
    return payload["counts"]
