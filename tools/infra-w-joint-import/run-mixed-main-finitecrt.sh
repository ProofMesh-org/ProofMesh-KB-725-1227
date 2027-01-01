#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
rm -rf mixed-logs
mkdir -p mixed-logs
rm -f evidence/mixed/joint.jsonl

run_step() {
  local label=$1
  shift
  local log="mixed-logs/$label.log"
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

run_step jacobsthal-main-build lake build OAI.NumberTheory.Jacobsthal.Main
run_step jacobsthal-main-example lake env lean BaselineJacobsthal.lean
python3 check_axioms.py mixed-logs/jacobsthal-main-example.log \
  OAI.Erdos970.Erdos970Final.erdos_970_quadratic

run_step ostmann-finitecrt-build lake build OAI.NumberTheory.Ostmann.FiniteCRT
run_step ostmann-finitecrt-example lake env lean BaselineFiniteCRT.lean
python3 check_axioms.py mixed-logs/ostmann-finitecrt-example.log \
  OAI.Ostmann.shifted_difference_coprime

run_step joint-forward lake env lean MixedMainFiniteCRT.lean
python3 check_axioms.py mixed-logs/joint-forward.log \
  OAI.Erdos970.Erdos970Final.erdos_970_quadratic \
  OAI.Ostmann.shifted_difference_coprime
run_step joint-reverse lake env lean MixedMainFiniteCRTReverse.lean
python3 check_axioms.py mixed-logs/joint-reverse.log \
  OAI.Erdos970.Erdos970Final.erdos_970_quadratic \
  OAI.Ostmann.shifted_difference_coprime

mkdir -p evidence/mixed
cp mixed-logs/jacobsthal-main-build.log evidence/mixed/
cp mixed-logs/jacobsthal-main-example.log evidence/mixed/
cp mixed-logs/ostmann-finitecrt-build.log evidence/mixed/
cp mixed-logs/ostmann-finitecrt-example.log evidence/mixed/
cp mixed-logs/joint-forward.log evidence/mixed/
cp mixed-logs/joint-reverse.log evidence/mixed/
python3 capture_data.py --mixed-main-finitecrt \
  --logs-dir evidence/mixed --output evidence/mixed/joint.jsonl
echo "Jacobsthal.Main + Ostmann.FiniteCRT passed in both import orders"
