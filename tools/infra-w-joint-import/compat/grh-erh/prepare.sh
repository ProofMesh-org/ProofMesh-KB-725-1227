#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

math_rev=a2bbc6fd79ca59f967fa6599169d1e688ca75185
math_url=https://github.com/openai/math.git
dest=.lake/openai-math

if [[ ! -d "$dest/.git" ]]; then
  mkdir -p "$(dirname "$dest")"
  git init -q "$dest"
  git -C "$dest" remote add origin "$math_url"
fi
[[ "$(git -C "$dest" remote get-url origin)" == "$math_url" ]] || {
  echo "error: unexpected origin for $dest" >&2
  exit 1
}
git -C "$dest" sparse-checkout init --cone
git -C "$dest" sparse-checkout set --cone \
  lean/OAI/Analysis/AffineBernstein \
  lean/OAI/LinearAlgebra/SpectralBooks \
  lean/OAI/NumberTheory/ExtendedRiemannHypothesis \
  lean/OAI/NumberTheory/Transcendence \
  lean/OAI/Probability/Perceptron
git -C "$dest" cat-file -e "$math_rev^{commit}" 2>/dev/null || \
  git -C "$dest" fetch --depth=1 --filter=blob:none origin "$math_rev"
[[ "$(git -C "$dest" rev-parse HEAD 2>/dev/null || true)" == "$math_rev" ]] || \
  git -C "$dest" checkout --detach "$math_rev"
test "$(git -C "$dest" rev-parse HEAD)" = "$math_rev"
test -z "$(git -C "$dest" status --porcelain --untracked-files=all)"

# The root manifest pins Mathlib and GRH; update installs their exact package graph.
lake update
echo "openai/math: pinned $math_rev"
echo "candidate toolchain: $(cat lean-toolchain)"
