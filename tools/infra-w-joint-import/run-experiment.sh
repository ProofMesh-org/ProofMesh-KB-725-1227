#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
rm -rf run-logs
mkdir -p run-logs

run_step() {
  local label=$1
  shift
  local log="run-logs/$label.log"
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

run_step baseline-jacobsthal-build lake build OAI.NumberTheory.Jacobsthal.Main
run_step baseline-jacobsthal-example lake env lean BaselineJacobsthal.lean
python3 check_axioms.py run-logs/baseline-jacobsthal-example.log \
  OAI.Erdos970.Erdos970Final.erdos_970_quadratic

run_step baseline-ostmann-build lake build OAI.NumberTheory.Ostmann.Main
run_step baseline-ostmann-example lake env lean BaselineOstmann.lean
python3 check_axioms.py run-logs/baseline-ostmann-example.log OAI.Ostmann.main

run_step joint-forward-build lake build JointImportCheck
run_step joint-forward-example lake env lean Joint.lean
python3 check_axioms.py run-logs/joint-forward-example.log \
  OAI.Erdos970.Erdos970Final.erdos_970_quadratic OAI.Ostmann.main

run_step joint-reverse-example lake env lean JointReverse.lean
python3 check_axioms.py run-logs/joint-reverse-example.log \
  OAI.Erdos970.Erdos970Final.erdos_970_quadratic OAI.Ostmann.main

python3 capture_data.py
cp run-logs/joint.jsonl joint.jsonl
echo "all baseline, joint import, example, axiom, and reversed-order checks passed"
