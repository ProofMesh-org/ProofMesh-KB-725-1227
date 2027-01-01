#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

math_rev=a2bbc6fd79ca59f967fa6599169d1e688ca75185
math_url=https://github.com/openai/math.git

prepare_repo() {
  local dest=$1 url=$2 rev=$3 paths=${4:-}
  if [[ ! -d "$dest/.git" ]]; then
    [[ ! -e "$dest" || -z "$(find "$dest" -mindepth 1 -maxdepth 1 -print -quit)" ]] || {
      echo "error: $dest is not empty" >&2
      return 1
    }
    mkdir -p "$(dirname "$dest")"
    git init -q "$dest"
    git -C "$dest" remote add origin "$url"
  fi
  [[ "$(git -C "$dest" remote get-url origin)" == "$url" ]] || {
    echo "error: unexpected origin for $dest" >&2
    return 1
  }
  if [[ -n "$paths" ]]; then
    git -C "$dest" sparse-checkout init --cone
    git -C "$dest" sparse-checkout set --cone $paths
  elif [[ "$(git -C "$dest" config --bool core.sparseCheckout || true)" == true ]]; then
    git -C "$dest" sparse-checkout disable
  fi
  git -C "$dest" cat-file -e "$rev^{commit}" 2>/dev/null || \
    git -C "$dest" fetch --depth=1 --filter=blob:none origin "$rev"
  [[ "$(git -C "$dest" rev-parse HEAD 2>/dev/null || true)" == "$rev" ]] || \
    git -C "$dest" checkout --detach "$rev"
  [[ "$(git -C "$dest" rev-parse HEAD)" == "$rev" ]]
}

prepare_repo .lake/openai-math "$math_url" "$math_rev" \
  'lean/OAI/NumberTheory/Jacobsthal lean/OAI/NumberTheory/Ostmann lean/OAI/NumberTheory/PrimeGaps lean/ComparatorChallenges lean/patches'
test -z "$(git -C .lake/openai-math status --porcelain --untracked-files=all)"

manifest=.lake/openai-math/lean/lake-manifest.json
deps=$(python3 - "$manifest" <<'PY'
import json, sys

names = {"AbsorptionCutoff", "PrimeNumberTheoremAnd", "StrongPNT"}
with open(sys.argv[1], encoding="utf-8") as source:
    manifest = json.load(source)
packages = {p["name"]: p for p in manifest["packages"] if p["name"] in names}
if packages.keys() != names:
    raise SystemExit(f"missing upstream packages: {names - packages.keys()}")
for name in sorted(names):
    package = packages[name]
    print(name, package["url"], package["rev"], sep="\t")
PY
)

while IFS=$'\t' read -r name url rev; do
  [[ -n "$name" ]] || continue
  dest=".lake/packages/$name"
  patch="$PWD/.lake/openai-math/lean/patches/$name-lean4341.patch"
  prepare_repo "$dest" "$url" "$rev"
  if git -C "$dest" apply --reverse --check --whitespace=nowarn "$patch" >/dev/null 2>&1; then
    echo "$name: pinned $rev; patch already applied"
  else
    git -C "$dest" apply --whitespace=nowarn "$patch"
    echo "$name: pinned $rev; patch applied"
  fi
done <<< "$deps"

test "$(git -C .lake/openai-math rev-parse HEAD)" = "$math_rev"
echo "openai/math: pinned $math_rev"
