#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

rev=a2bbc6fd79ca59f967fa6599169d1e688ca75185
src=.lake/openai-math
remote=https://github.com/openai/math.git

if [[ ! -d "$src/.git" ]]; then
  git init -q "$src"
  git -C "$src" remote add origin "$remote"
fi
if [[ "$(git -C "$src" remote get-url origin)" != "$remote" ]]; then
  echo "unexpected upstream remote in $src" >&2
  exit 1
fi
if ! git -C "$src" cat-file -e "$rev^{commit}" 2>/dev/null; then
  git -C "$src" fetch --depth=1 --filter=blob:none origin "$rev"
fi
git -C "$src" sparse-checkout set --cone lean/OAI/NumberTheory/PowerFree
git -C "$src" checkout --detach "$rev"

test "$(git -C "$src" rev-parse HEAD)" = "$rev"
test -f "$src/LICENSE"
test -f "$src/lean/OAI/NumberTheory/PowerFree/Main.lean"
test -z "$(git -C "$src" status --porcelain --untracked-files=all)"
