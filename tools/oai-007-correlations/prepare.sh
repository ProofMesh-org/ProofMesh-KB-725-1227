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
  '/lean/LICENSE' \
  '/lean/README.md' \
  '/lean/lean-toolchain' \
  '/lean/patches/StrongPNT-lean4341.patch' \
  '/lean/patches/PrimeNumberTheoremAnd-lean4341.patch' \
  '/lean/ComparatorChallenges/OrdinaryElliott.json' \
  '/lean/ComparatorChallenges/OrdinaryElliott.lean' \
  '/lean/ComparatorChallenges/OrdinaryTwoPointCorrelations.json' \
  '/lean/ComparatorChallenges/OrdinaryTwoPointCorrelations.lean' \
  '/lean/OAI/NumberTheory/OrdinaryCorrelations/' \
  '/lean/OAI/NumberTheory/TwoPointCorrelations/' \
  '/lean/OAI/NumberTheory/TwoPoint/' \
  '/lean/OAI/NumberTheory/Jacobsthal/' \
  '/lean/OAI/NumberTheory/EgyptianFractions/'
git checkout --detach "$rev"
test "$(git rev-parse HEAD)" = "$rev"
test -z "$(git status --porcelain --untracked-files=all)"
