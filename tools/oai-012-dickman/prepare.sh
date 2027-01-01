#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

openai_rev=a2bbc6fd79ca59f967fa6599169d1e688ca75185
pnt_rev=c39a751132c88b6e8080b74c74023fd95b3d8be0
strongpnt_rev=2f5835c322314f55f1026ec2f139d704b7c45c69
openai_dir=.lake/openai-math
pnt_dir=.lake/PrimeNumberTheoremAnd
strongpnt_dir=.lake/StrongPNT

init_checkout() {
  local dir="$1" url="$2" rev="$3"
  shift 3
  if [[ ! -d "$dir/.git" ]]; then
    git init -q "$dir"
    git -C "$dir" remote add origin "$url"
  fi
  if [[ "$(git -C "$dir" remote get-url origin)" != "$url" ]]; then
    echo "unexpected remote in $dir" >&2
    exit 1
  fi
  if ! git -C "$dir" cat-file -e "$rev^{commit}" 2>/dev/null; then
    git -C "$dir" fetch --depth=1 --filter=blob:none origin "$rev"
  fi
  if (($#)); then
    git -C "$dir" sparse-checkout set --cone "$@"
  fi
  git -C "$dir" checkout --detach "$rev"
  test "$(git -C "$dir" rev-parse HEAD)" = "$rev"
}

init_checkout "$openai_dir" https://github.com/openai/math.git "$openai_rev" \
  lean/OAI/NumberTheory/JointDickman \
  lean/OAI/NumberTheory/TwoPointCorrelations \
  lean/OAI/NumberTheory/Jacobsthal \
  lean/OAI/NumberTheory/PrimeGaps \
  lean/OAI/NumberTheory/EgyptianFractions \
  lean/patches
test -z "$(git -C "$openai_dir" status --porcelain --untracked-files=all)"
test -f "$openai_dir/lean/LICENSE"
test -f "$openai_dir/lean/patches/PrimeNumberTheoremAnd-lean4341.patch"
test -f "$openai_dir/lean/patches/StrongPNT-lean4341.patch"

# Keep the package source checkouts in Lake's ignored build directory. The
# upstream compatibility patches are read from the pinned OpenAI checkout.
init_checkout "$pnt_dir" \
  https://github.com/AlexKontorovich/PrimeNumberTheoremAnd.git "$pnt_rev"
init_checkout "$strongpnt_dir" \
  https://github.com/math-inc/strongpnt.git "$strongpnt_rev"

apply_patch_checked() {
  local dir="$1" rev="$2" patch="$3"
  local patch_path="$PWD/$openai_dir/lean/patches/$patch"
  test "$(git -C "$dir" rev-parse HEAD)" = "$rev"
  if git -C "$dir" apply --reverse --check "$patch_path" 2>/dev/null; then
    echo "${dir##*/} compatibility patch already applied"
  elif git -C "$dir" apply --check "$patch_path" 2>/dev/null; then
    git -C "$dir" apply --whitespace=nowarn "$patch_path"
    git -C "$dir" apply --reverse --check "$patch_path"
    echo "${dir##*/} compatibility patch applied"
  else
    echo "compatibility patch conflicts with pinned checkout $dir ($rev)" >&2
    exit 1
  fi
}

# Loading the pinned manifest restores only Mathlib and LeanArchitect before
# applying the source-compatible dependency patches.
lake env lean --version
apply_patch_checked "$pnt_dir" "$pnt_rev" PrimeNumberTheoremAnd-lean4341.patch
apply_patch_checked "$strongpnt_dir" "$strongpnt_rev" StrongPNT-lean4341.patch
