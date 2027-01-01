#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

upstream_rev=a2bbc6fd79ca59f967fa6599169d1e688ca75185
src="$PWD/.lake/openai-math"
if [[ ! -d "$src/.git" ]]; then
  git init -q "$src"
  git -C "$src" remote add origin https://github.com/openai/math.git
fi
if ! git -C "$src" cat-file -e "$upstream_rev^{commit}" 2>/dev/null; then
  git -C "$src" fetch --depth=1 --filter=blob:none origin "$upstream_rev"
fi
git -C "$src" sparse-checkout set --cone \
  lean/OAI/NumberTheory/CubicGram \
  lean/OAI/NumberTheory/CubicMoment \
  lean/OAI/NumberTheory/DirichletL \
  lean/ComparatorChallenges \
  lean/patches \
  lean/docs
git -C "$src" checkout --detach "$upstream_rev"
test "$(git -C "$src" rev-parse HEAD)" = "$upstream_rev"
test -z "$(git -C "$src" status --porcelain --untracked-files=all)"

python3 - <<'PY'
import json
from pathlib import Path
source = json.loads(Path(".lake/openai-math/lean/lake-manifest.json").read_text(encoding="utf-8"))
locked = json.loads(Path("lake-manifest.json").read_text(encoding="utf-8"))
source_packages = {package["name"]: package for package in source["packages"]}
locked_packages = {package["name"]: package for package in locked["packages"]}
drift = {
    name: {"locked": package["rev"], "upstream": source_packages.get(name, {}).get("rev")}
    for name, package in locked_packages.items()
    if name not in source_packages
    or package["rev"] != source_packages[name]["rev"]
    or package["inherited"] != source_packages[name]["inherited"]
}
if drift:
    raise SystemExit(f"Lake lock differs from the pinned upstream manifest subset: {drift}")
PY

# Lake restores packages from the committed manifest without updating the lock.
lake env true

apply_patch_once() {
  local name="$1" url="$2" rev="$3" path="$PWD/.lake/packages/$1"
  local patch="$src/lean/patches/$name-lean4341.patch"
  test -d "$path/.git" || { echo "missing pinned Lake package: $name" >&2; exit 1; }
  test "$(git -C "$path" rev-parse HEAD)" = "$rev" || {
    echo "$name checkout does not match $rev" >&2
    exit 1
  }
  test "$(git -C "$path" remote get-url origin)" = "$url" || {
    echo "$name origin does not match $url" >&2
    exit 1
  }
  if git -C "$path" apply --check --reverse "$patch" >/dev/null 2>&1; then
    return
  fi
  git -C "$path" apply --check "$patch"
  git -C "$path" apply "$patch"
  git -C "$path" apply --check --reverse "$patch"
}

apply_patch_once StrongPNT https://github.com/math-inc/strongpnt.git \
  2f5835c322314f55f1026ec2f139d704b7c45c69
apply_patch_once PrimeNumberTheoremAnd https://github.com/AlexKontorovich/PrimeNumberTheoremAnd.git \
  c39a751132c88b6e8080b74c74023fd95b3d8be0
apply_patch_once rellich-kondrachov https://github.com/abenenson/rellich-kondrachov.git \
  70f85d4c1bf99c6e7d61e8be4daa6f3664d08d23
