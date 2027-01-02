#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

rev=a2bbc6fd79ca59f967fa6599169d1e688ca75185
src=.lake/openai-math
if [[ ! -d "$src/.git" ]]; then
  git init -q "$src"
  git -C "$src" remote add origin https://github.com/openai/math.git
fi
if ! git -C "$src" cat-file -e "$rev^{commit}" 2>/dev/null; then
  git -C "$src" fetch --depth=1 --filter=blob:none origin "$rev"
fi
git -C "$src" sparse-checkout init --cone
git -C "$src" sparse-checkout set lean/OAI/NumberTheory/PrimeGaps
git -C "$src" checkout --detach "$rev"
test "$(git -C "$src" rev-parse HEAD)" = "$rev"
test -z "$(git -C "$src" status --porcelain --untracked-files=all)"
cmp PrimeGaps.json <(git -C "$src" show "$rev:lean/ComparatorChallenges/PrimeGaps.json")
test -s "$src/LICENSE"
