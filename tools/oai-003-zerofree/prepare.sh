#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
rev=a2bbc6fd79ca59f967fa6599169d1e688ca75185
pnt_rev=c39a751132c88b6e8080b74c74023fd95b3d8be0
rellich_rev=70f85d4c1bf99c6e7d61e8be4daa6f3664d08d23
src="$PWD/.lake/openai-math"

if [[ ! -d "$src/.git" ]]; then
  git init -q "$src"
  git -C "$src" remote add origin https://github.com/openai/math.git
fi
if ! git -C "$src" cat-file -e "$rev^{commit}" 2>/dev/null; then
  git -C "$src" fetch --depth=1 --filter=blob:none origin "$rev"
fi
git -C "$src" sparse-checkout set --no-cone \
  '/lean/LICENSE' \
  '/lean/lean-toolchain' \
  '/lean/docs/003.md' \
  '/lean/patches/PrimeNumberTheoremAnd-lean4341.patch' \
  '/lean/patches/rellich-kondrachov-lean4341.patch' \
  '/lean/ComparatorChallenges/QuasiRiemannHypothesis.json' \
  '/lean/ComparatorChallenges/DirichletSevenEighths.json' \
  '/lean/ComparatorChallenges/HeckeSevenEighths.json' \
  '/lean/ComparatorChallenges/SiegelZeros.json' \
  '/lean/OAI/NumberTheory/DirichletL/' \
  '/lean/OAI/NumberTheory/SiegelZeros/'
git -C "$src" checkout --detach "$rev"
test "$(git -C "$src" rev-parse HEAD)" = "$rev"
test "$(cat "$src/lean/lean-toolchain")" = "$(cat lean-toolchain)"
test -s "$src/lean/LICENSE"
for config in QuasiRiemannHypothesis DirichletSevenEighths HeckeSevenEighths SiegelZeros; do
  test -s "$src/lean/ComparatorChallenges/$config.json"
done
test -z "$(git -C "$src" status --porcelain --untracked-files=all)"

apply_patch_if_needed() {
  local package_dir=$1 patch_file=$2
  shift 2
  if git -C "$package_dir" apply --reverse --check "$@" "$patch_file" >/dev/null 2>&1; then
    return
  fi
  git -C "$package_dir" apply --check "$@" "$patch_file"
  git -C "$package_dir" apply "$@" "$patch_file"
}

pnt=.lake/packages/PrimeNumberTheoremAnd
rellich=.lake/packages/rellich-kondrachov
test -d "$pnt/.git"
test -d "$rellich/.git"
test "$(git -C "$pnt" rev-parse HEAD)" = "$pnt_rev"
test "$(git -C "$rellich" rev-parse HEAD)" = "$rellich_rev"
apply_patch_if_needed "$pnt" "$src/lean/patches/PrimeNumberTheoremAnd-lean4341.patch" \
  --include='PrimeNumberTheoremAnd/SiegelZeros/*' \
  --include='PrimeNumberTheoremAnd/Wiener.lean' \
  --include='PrimeNumberTheoremAnd/Fourier.lean' \
  --include='PrimeNumberTheoremAnd/SmoothExistence.lean'
apply_patch_if_needed "$rellich" "$src/lean/patches/rellich-kondrachov-lean4341.patch"

echo "Prepared OpenAI math $rev and compatibility patches for PNT $pnt_rev and RellichKondrachov $rellich_rev."
