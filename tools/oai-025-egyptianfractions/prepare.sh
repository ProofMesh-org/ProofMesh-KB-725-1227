#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

rev=a2bbc6fd79ca59f967fa6599169d1e688ca75185
src=.lake/openai-math
if [[ ! -d "$src/.git" ]]; then
  git init -q "$src"
  git -C "$src" remote add origin https://github.com/openai/math.git
fi

git -C "$src" sparse-checkout set --no-cone \
  '/LICENSE' \
  '/lean/LICENSE' \
  '/lean/lakefile.lean' \
  '/lean/lake-manifest.json' \
  '/lean/lean-toolchain' \
  '/lean/docs/025.md' \
  '/lean/ComparatorChallenges/EgyptianFractions.json' \
  '/lean/ComparatorChallenges/ShortEgyptianFractions.json' \
  '/lean/OAI/NumberTheory/EgyptianFractions/**' \
  '/lean/OAI/NumberTheory/ShortEgyptian/**'

if ! git -C "$src" cat-file -e "$rev^{commit}" 2>/dev/null; then
  git -C "$src" fetch --depth=1 --filter=blob:none origin "$rev"
fi
git -C "$src" checkout --detach "$rev"
test "$(git -C "$src" rev-parse HEAD)" = "$rev"
test -z "$(git -C "$src" status --porcelain --untracked-files=all)"
