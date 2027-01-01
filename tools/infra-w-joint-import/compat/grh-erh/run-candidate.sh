#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
rm -rf candidate-logs
mkdir -p candidate-logs

run_step() {
  local label=$1
  shift
  local log="candidate-logs/$label.log"
  echo "== $label =="
  if { TIMEFORMAT='ELAPSED_SECONDS=%3R'; time "$@"; } >"$log" 2>&1; then
    printf 'RUN_STATUS=success\n' >>"$log"
    cat "$log"
  else
    cat "$log"
    echo "first candidate failure: $label (raw log: $log)" >&2
    return 1
  fi
}

# Replay the side that must move from Lean 4.34.1 first, so a version blocker
# is recorded before spending time rebuilding the larger GRH closure.
run_step baseline-erh-build lake build ERH
run_step baseline-erh-example lake env lean BaselineERH.lean
python3 ../../check_axioms.py candidate-logs/baseline-erh-example.log \
  OAI.NumberTheory.ERH.extended_riemann_hypothesis

run_step baseline-grh-build lake build GrhIntegration
run_step baseline-grh-example lake env lean BaselineGRH.lean
python3 ../../check_axioms.py candidate-logs/baseline-grh-example.log riemannHypothesis

run_step joint-forward-build lake build JointCheck
run_step joint-forward-example lake env lean Joint.lean
python3 ../../check_axioms.py candidate-logs/joint-forward-example.log \
  riemannHypothesis OAI.NumberTheory.ERH.extended_riemann_hypothesis

run_step joint-reverse-example lake env lean JointReverse.lean
python3 ../../check_axioms.py candidate-logs/joint-reverse-example.log \
  riemannHypothesis OAI.NumberTheory.ERH.extended_riemann_hypothesis
echo "GRH + ERH passed in the 4.35.0 / Mathlib 56a0058 candidate"
