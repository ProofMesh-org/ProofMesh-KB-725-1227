#!/usr/bin/env bash
set -euo pipefail

build_ir=.lake/build/ir

if [[ ${1:-} == --all ]]; then
  if [[ -d "$build_ir" ]]; then
    find "$build_ir" -type f -name '*.setup.json' -delete
  fi
  exit 0
fi

[[ -d "$build_ir" ]] || exit 0

while IFS= read -r -d '' setup; do
  rel=${setup#"$build_ir"/}
  module=${rel%.setup.json}
  olean=".lake/build/lib/lean/${module}.olean"
  trace=".lake/build/lib/lean/${module}.trace"

  # Lake writes setup.json before invoking Lean, then writes the module trace
  # after the compiler finishes. Keep setup files until both completed outputs
  # are newer than the setup file.
  if [[ -f "$olean" && -f "$trace" && "$olean" -nt "$setup" && "$trace" -nt "$setup" ]]; then
    rm -f -- "$setup"
  fi
done < <(find "$build_ir" -type f -name '*.setup.json' -print0)
