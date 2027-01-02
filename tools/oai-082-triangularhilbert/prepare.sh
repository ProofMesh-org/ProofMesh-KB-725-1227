#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

rev=a2bbc6fd79ca59f967fa6599169d1e688ca75185
src=.lake/openai-math
if [[ ! -d "$src/.git" ]]; then
  git init -q "$src"
  git -C "$src" remote add origin https://github.com/openai/math.git
fi
origin=$(git -C "$src" remote get-url origin)
if [[ "$origin" != "https://github.com/openai/math.git" ]]; then
  echo "unexpected upstream remote: $origin" >&2
  exit 1
fi
if [[ -n "$(git -C "$src" status --porcelain --untracked-files=all)" ]]; then
  echo "refusing to replace a modified upstream checkout: $src" >&2
  exit 1
fi
if ! git -C "$src" cat-file -e "$rev^{commit}" 2>/dev/null; then
  git -C "$src" fetch --depth=1 --filter=blob:none origin "$rev"
fi
git -C "$src" sparse-checkout set --no-cone \
  '/lean/ComparatorChallenges/TriangularHilbert.lean' \
  '/lean/ComparatorChallenges/TriangularHilbert.json' \
  '/lean/OAI/Analysis/TriangularHilbert/' \
  '/lean/docs/082.md' \
  '/lean/LICENSE' \
  '/lean/lakefile.lean' \
  '/lean/lean-toolchain'
git -C "$src" checkout --detach "$rev"
test "$(git -C "$src" rev-parse HEAD)" = "$rev"
test "$(cat "$src/lean/lean-toolchain")" = "leanprover/lean4:v4.34.1"
test -z "$(git -C "$src" status --porcelain --untracked-files=all)"
