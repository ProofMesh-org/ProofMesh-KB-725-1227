#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
rm -rf smoke-logs
mkdir -p smoke-logs

run_step() {
  local label=$1
  shift
  local log="smoke-logs/$label.log"
  echo "== $label =="
  if { TIMEFORMAT='ELAPSED_SECONDS=%3R'; time "$@"; } >"$log" 2>&1; then
    printf 'RUN_STATUS=success\n' >>"$log"
    cat "$log"
  else
    cat "$log"
    echo "failed: $label (raw log: $log)" >&2
    return 1
  fi
}

run_step jacobsthal-small-build lake build OAI.NumberTheory.Jacobsthal.Conclusions.JacobsthalFinite
run_step ostmann-small-build lake build OAI.NumberTheory.Ostmann.FiniteCRT
run_step joint-forward lake env lean SmallJoint.lean
python3 check_axioms.py smoke-logs/joint-forward.log \
  OAI.Erdos970.NumberTheoryLean.JacobsthalFinite.exists_offset_one \
  OAI.Ostmann.shifted_difference_coprime
run_step joint-reverse lake env lean SmallJointReverse.lean
python3 check_axioms.py smoke-logs/joint-reverse.log \
  OAI.Erdos970.NumberTheoryLean.JacobsthalFinite.exists_offset_one \
  OAI.Ostmann.shifted_difference_coprime
python3 capture_data.py --smoke --logs-dir smoke-logs --output smoke-logs/joint.jsonl
echo "fixed-source small joint Lean sample passed in both import orders"
