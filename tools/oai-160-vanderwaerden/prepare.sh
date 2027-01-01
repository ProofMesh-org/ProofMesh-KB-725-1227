#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

rev=a2bbc6fd79ca59f967fa6599169d1e688ca75185
src=.lake/openai-math
origin=https://github.com/openai/math.git

if [[ ! -d "$src/.git" ]]; then
  mkdir -p "$src"
  git -C "$src" init -q
  git -C "$src" remote add origin "$origin"
fi
if [[ "$(git -C "$src" remote get-url origin)" != "$origin" ]]; then
  echo "unexpected origin for $src" >&2
  exit 1
fi
if ! git -C "$src" cat-file -e "$rev^{commit}" 2>/dev/null; then
  git -C "$src" fetch --depth=1 --filter=blob:none origin "$rev"
fi

pattern_file=$(mktemp)
trap 'rm -f "$pattern_file"' EXIT
python3 - "$src" "$rev" > "$pattern_file" <<'PY'
import re
import subprocess
import sys

repo, rev = sys.argv[1:]
root = "OAI.Combinatorics.ProgressionColoring.Main"
seen = set()
pending = [root]
line_counts = {}


def show(path):
    result = subprocess.run(
        ["git", "-C", repo, "show", f"{rev}:{path}"],
        text=True,
        capture_output=True,
    )
    if result.returncode:
        raise SystemExit(f"cannot read pinned upstream source {path}: {result.stderr.strip()}")
    return result.stdout


def without_comments(text):
    out = []
    i = 0
    depth = 0
    in_string = False
    escaped = False
    while i < len(text):
        pair = text[i : i + 2]
        ch = text[i]
        if depth:
            if pair == "/-":
                depth += 1
                out.extend("  ")
                i += 2
            elif pair == "-/":
                depth -= 1
                out.extend("  ")
                i += 2
            else:
                out.append("\n" if ch == "\n" else " ")
                i += 1
        elif in_string:
            out.append("\n" if ch == "\n" else " ")
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            i += 1
        elif pair == "--":
            while i < len(text) and text[i] != "\n":
                out.append(" ")
                i += 1
        elif pair == "/-":
            depth = 1
            out.extend("  ")
            i += 2
        elif ch == '"':
            in_string = True
            out.append(" ")
            i += 1
        else:
            out.append(ch)
            i += 1
    return "".join(out)


while pending:
    module = pending.pop()
    if module in seen:
        continue
    path = "lean/" + module.replace(".", "/") + ".lean"
    content = without_comments(show(path))
    seen.add(module)
    line_counts[module] = len(content.splitlines())
    for line in content.splitlines():
        match = re.match(r"^\s*import\s+(.+?)\s*$", line)
        if not match:
            continue
        imports = re.findall(r"[A-Za-z_][A-Za-z0-9_']*(?:\.[A-Za-z_][A-Za-z0-9_']*)*", match.group(1))
        for imported in imports:
            if (imported == "OAI" or imported.startswith("OAI.")) and imported not in seen:
                pending.append(imported)

for module in sorted(seen):
    print("/lean/" + module.replace(".", "/") + ".lean")
print(f"resolved {len(seen)} OAI modules, {sum(line_counts.values())} source lines", file=sys.stderr)
PY
mapfile -t source_patterns < "$pattern_file"

git -C "$src" sparse-checkout init --no-cone
git -C "$src" sparse-checkout set --no-cone \
  /LICENSE \
  /lean/LICENSE \
  /lean/lean-toolchain \
  /lean/lakefile.lean \
  /lean/ComparatorChallenges/QuantitativeVanDerWaerden.json \
  "${source_patterns[@]}"
git -C "$src" checkout --force --detach "$rev"
test "$(git -C "$src" rev-parse HEAD)" = "$rev"
test -z "$(git -C "$src" status --porcelain --untracked-files=all)"
