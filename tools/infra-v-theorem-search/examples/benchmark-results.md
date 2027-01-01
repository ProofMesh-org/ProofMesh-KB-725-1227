# Theorem search benchmark

Candidate rows: 3; positive queries: 15; negative queries: 5.
Positive Top-1: 15/15; positive Top-5: 15/15; negative false positives: 0/5.

| ID | Query | Kind | Top-1 | Top-5 | Returned candidates / filtered scope |
| --- | --- | --- | --- | --- | --- |
| exact-quadratic-name | OAI.Erdos970.Erdos970Final.erdos_970_quadratic | positive | yes | yes | OAI.Erdos970.Erdos970Final.erdos_970_quadratic; guarded: none |
| jacobsthal-import-prefix | OAI.NumberTheory.Jacobsthal.Main | positive | yes | yes | OAI.Erdos970.Erdos970Final.erdos_970_quadratic, OAI.Erdos970.Erdos970Final.erdos_970_iterated_log; guarded: none |
| quadratic-english | quadratic bound for Jacobsthal's function | positive | yes | yes | OAI.Erdos970.Erdos970Final.erdos_970_quadratic, OAI.Erdos970.Erdos970Final.erdos_970_iterated_log; guarded: none |
| quadratic-chinese | 互素短区间二次上界 | positive | yes | yes | OAI.Erdos970.Erdos970Final.erdos_970_quadratic, OAI.Erdos970.Erdos970Final.erdos_970_iterated_log; guarded: none |
| quadratic-symbols | Jacobsthal k² upper bound | positive | yes | yes | OAI.Erdos970.Erdos970Final.erdos_970_quadratic, OAI.Erdos970.Erdos970Final.erdos_970_iterated_log; guarded: none |
| quadratic-coprime-window | coprime short interval with quadratic growth in k | positive | yes | yes | OAI.Erdos970.Erdos970Final.erdos_970_quadratic, OAI.Erdos970.Erdos970Final.erdos_970_iterated_log; guarded: none |
| exact-iterated-log-name | OAI.Erdos970.Erdos970Final.erdos_970_iterated_log | positive | yes | yes | OAI.Erdos970.Erdos970Final.erdos_970_iterated_log; guarded: none |
| iterated-log-english | iterated logarithm improvement for Jacobsthal's function | positive | yes | yes | OAI.Erdos970.Erdos970Final.erdos_970_iterated_log, OAI.Erdos970.Erdos970Final.erdos_970_quadratic; guarded: none |
| iterated-log-chinese | 迭代对数改进 | positive | yes | yes | OAI.Erdos970.Erdos970Final.erdos_970_iterated_log; guarded: none |
| iterated-log-formula | k² / (log log (3*k))² bound | positive | yes | yes | OAI.Erdos970.Erdos970Final.erdos_970_iterated_log, OAI.Erdos970.Erdos970Final.erdos_970_quadratic; guarded: none |
| exact-ostmann-name | OAI.Ostmann.inverseGoldbach | positive | yes | yes | OAI.Ostmann.inverseGoldbach; guarded: none |
| ostmann-chinese-alias | 素数集和集不可分解 | positive | yes | yes | OAI.Ostmann.inverseGoldbach; guarded: none |
| single-word-jacobsthal | Jacobsthal | positive | yes | yes | OAI.Erdos970.Erdos970Final.erdos_970_quadratic, OAI.Erdos970.Erdos970Final.erdos_970_iterated_log; guarded: none |
| short-module-prefix | OAI | positive | yes | yes | OAI.Erdos970.Erdos970Final.erdos_970_iterated_log, OAI.Erdos970.Erdos970Final.erdos_970_quadratic, OAI.Ostmann.inverseGoldbach; guarded: none |
| variable-offset-depends-on-inputs | variable offset chosen for each modulus and signed start | positive | yes | yes | OAI.Erdos970.Erdos970Final.erdos_970_quadratic, OAI.Erdos970.Erdos970Final.erdos_970_iterated_log; guarded: none |
| forward-goldbach-english | Every sufficiently large even integer is a sum of two primes | negative | n/a | n/a | ∅; guarded: OAI.Erdos970.Erdos970Final.erdos_970_quadratic (forward_goldbach), OAI.Erdos970.Erdos970Final.erdos_970_iterated_log (forward_goldbach), OAI.Ostmann.inverseGoldbach (forward_goldbach) |
| forward-goldbach-chinese | 每个大偶数是两个素数之和 | negative | n/a | n/a | ∅; guarded: OAI.Erdos970.Erdos970Final.erdos_970_quadratic (forward_goldbach), OAI.Erdos970.Erdos970Final.erdos_970_iterated_log (forward_goldbach), OAI.Ostmann.inverseGoldbach (forward_goldbach) |
| fixed-offset-near-miss | one fixed offset works for every signed starting point | negative | n/a | n/a | ∅; guarded: OAI.Erdos970.Erdos970Final.erdos_970_quadratic (fixed_offset_for_all_starts), OAI.Erdos970.Erdos970Final.erdos_970_iterated_log (fixed_offset_for_all_starts) |
| fixed-offset-chinese-near-miss | 对所有有符号起点使用同一个固定平移 | negative | n/a | n/a | ∅; guarded: OAI.Erdos970.Erdos970Final.erdos_970_quadratic (fixed_offset_for_all_starts), OAI.Erdos970.Erdos970Final.erdos_970_iterated_log (fixed_offset_for_all_starts) |
| unrelated-no-answer | Riemann hypothesis for zeta zeros | negative | n/a | n/a | ∅; guarded: none |

## Failures

None.
