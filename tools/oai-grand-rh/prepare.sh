#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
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
git ls-tree -r --name-only "$rev" lean/OAI |
  awk -F/ '$4 == "Langlands" {print $1 "/" $2 "/" $3 "/" $4}' |
  sort -u | git sparse-checkout set --cone --stdin
git checkout --detach "$rev"
test "$(git rev-parse HEAD)" = "$rev"
test -z "$(git status --porcelain --untracked-files=all)"
