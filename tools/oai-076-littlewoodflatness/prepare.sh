#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

rev=a2bbc6fd79ca59f967fa6599169d1e688ca75185
src=.lake/openai-math
if [[ ! -d "$src/.git" ]]; then
  mkdir -p "$src"
  git -C "$src" init -q
  git -C "$src" remote add origin https://github.com/openai/math.git
fi
origin=$(git -C "$src" remote get-url origin)
if [[ "$origin" != https://github.com/openai/math.git ]]; then
  printf 'Unexpected source remote: %s\n' "$origin" >&2
  exit 1
fi
if ! git -C "$src" cat-file -e "$rev^{commit}" 2>/dev/null; then
  git -C "$src" fetch --depth=1 --filter=blob:none origin "$rev"
fi
git -C "$src" sparse-checkout set --cone \
  lean/OAI/Analysis/Littlewood \
  lean/OAI/MeasureTheory/Integral
git -C "$src" checkout --detach "$rev"
test "$(git -C "$src" rev-parse HEAD)" = "$rev"
test -z "$(git -C "$src" status --porcelain --untracked-files=all)"
