#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
source_dir="$(pwd)/.lake/openai-math/lean/patches"

apply_pinned_patch() {
  local package=$1 expected_revision=$2 expected_origin=$3 patch_name=$4
  local directory=".lake/packages/$package"
  local patch="$source_dir/$patch_name"
  local actual_revision actual_origin

  test -f "$patch" || { echo "Missing pinned upstream patch: $patch" >&2; return 1; }
  test -d "$directory/.git" || { echo "Missing Lake package checkout: $directory" >&2; return 1; }
  actual_revision=$(git -C "$directory" rev-parse HEAD)
  actual_origin=$(git -C "$directory" remote get-url origin)
  test "$actual_revision" = "$expected_revision" || {
    echo "$package revision mismatch: expected $expected_revision, got $actual_revision" >&2
    return 1
  }
  test "$actual_origin" = "$expected_origin" || {
    echo "$package origin mismatch: expected $expected_origin, got $actual_origin" >&2
    return 1
  }

  if git -C "$directory" apply --reverse --check "$patch" >/dev/null 2>&1; then
    echo "$package upstream compatibility patch already applied"
  elif git -C "$directory" apply --check "$patch"; then
    git -C "$directory" apply "$patch"
    echo "$package upstream compatibility patch applied"
  else
    echo "$package upstream compatibility patch does not apply cleanly" >&2
    return 1
  fi
}

apply_pinned_patch StrongPNT \
  2f5835c322314f55f1026ec2f139d704b7c45c69 \
  https://github.com/math-inc/strongpnt.git \
  StrongPNT-lean4341.patch
apply_pinned_patch PrimeNumberTheoremAnd \
  c39a751132c88b6e8080b74c74023fd95b3d8be0 \
  https://github.com/AlexKontorovich/PrimeNumberTheoremAnd.git \
  PrimeNumberTheoremAnd-lean4341.patch
