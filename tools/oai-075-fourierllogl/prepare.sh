#!/usr/bin/env bash
set -euo pipefail
project_dir="$(cd "$(dirname "$0")" && pwd)"
cd "$project_dir"
rev=a2bbc6fd79ca59f967fa6599169d1e688ca75185
src=.lake/openai-math
mkdir -p .lake
if [[ ! -d "$src/.git" ]]; then
  git init -q "$src"
  git -C "$src" remote add origin https://github.com/openai/math.git
fi
if ! git -C "$src" cat-file -e "$rev^{commit}" 2>/dev/null; then
  git -C "$src" fetch --depth=1 --filter=blob:none origin "$rev"
fi
git -C "$src" sparse-checkout set --cone \
  lean/OAI/Analysis/FourierLLogL \
  lean/OAI/Analysis/Fourier
git -C "$src" checkout --detach "$rev"
test "$(git -C "$src" rev-parse HEAD)" = "$rev"
test -z "$(git -C "$src" status --porcelain --untracked-files=all)"
git -C "$src" show "$rev:lean/ComparatorChallenges/FourierLLogL.json" > .lake/FourierLLogL.json
