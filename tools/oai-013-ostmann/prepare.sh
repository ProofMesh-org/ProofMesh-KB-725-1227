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

git -C "$src" sparse-checkout set --cone \
  lean/OAI/NumberTheory/Ostmann \
  lean/OAI/NumberTheory/PrimeGaps \
  lean/OAI/NumberTheory/Jacobsthal \
  lean/patches
git -C "$src" checkout --detach "$rev"
test "$(git -C "$src" rev-parse HEAD)" = "$rev"
test -z "$(git -C "$src" status --porcelain --untracked-files=all)"

lake env true

for package in AINTLIB PrimeNumberTheoremAnd StrongPNT; do
  package_dir=".lake/packages/$package"
  patch_file="$PWD/$src/lean/patches/${package}-lean4341.patch"
  if git -C "$package_dir" apply --check "$patch_file"; then
    git -C "$package_dir" apply "$patch_file"
  elif git -C "$package_dir" apply --reverse --check "$patch_file"; then
    : # The compatibility patch is already applied in this working tree.
  else
    echo "Cannot apply upstream Lean 4.34.1 patch for $package" >&2
    exit 1
  fi
done
