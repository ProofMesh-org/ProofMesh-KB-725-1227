#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
project_dir="$PWD"
rev=a2bbc6fd79ca59f967fa6599169d1e688ca75185
src=.lake/openai-math
if [[ ! -d "$src/.git" ]]; then
  git init -q "$src"
  git -C "$src" remote add origin https://github.com/openai/math.git
fi
cd "$src"
if ! git cat-file -e "$rev^{commit}" 2>/dev/null; then
  git fetch --depth=1 --filter=blob:none origin "$rev"
fi
git sparse-checkout set --cone lean/OAI/NumberTheory/GaussianMoat
git checkout --detach "$rev"
test "$(git rev-parse HEAD)" = "$rev"
test -s lean/LICENSE
cmp -s lean/LICENSE "$project_dir/UPSTREAM-LICENSE"
test -z "$(git status --porcelain --untracked-files=all)"
