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
git sparse-checkout set --no-cone \
  '/lean/OAI/Combinatorics/SquareDifference/' \
  '/lean/LICENSE'
git checkout --detach "$rev"
test "$(git rev-parse HEAD)" = "$rev"
test -f lean/OAI/Combinatorics/SquareDifference/Main.lean
test -f lean/LICENSE
test -z "$(git status --porcelain --untracked-files=all)"

git show "$rev:lean/ComparatorChallenges/SquareDifference.json" | python3 -c 'import json,sys; x=json.load(sys.stdin); assert x["challenge_module"] == "ComparatorChallenges.SquareDifference"; assert x["solution_module"] == "OAI.Combinatorics.SquareDifference.Main"; assert x["theorem_names"] == ["OAI.SquareDifference.power_saving"]; assert x["definition_names"] == []; assert set(x["permitted_axioms"]) == {"propext", "Classical.choice", "Quot.sound"}'
printf 'Pinned and validated OpenAI/math %s\n' "$rev"
