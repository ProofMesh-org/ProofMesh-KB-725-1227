# OpenAI #020 · Power-free polynomial values

This is an independent Lake project exposing the pinned OpenAI Mathlib result through `import PowerFree`. It pins the upstream [Comparator configuration](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/PowerFreeValues.json), [proof entry point](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/NumberTheory/PowerFree/Main.lean), and [result description](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/docs/020.md) to commit `a2bbc6fd79ca59f967fa6599169d1e688ca75185`, with Lean 4.34.1 and Mathlib commit `d13f23b723b8a846827a245b89c10fc7d3f11612`. The upstream repository is licensed under Apache-2.0. Its README describes the proof artifacts as produced by an unnamed internal OpenAI model; the Git authors of the pinned `Main.lean` and `Model.lean` sources are James R. Lee (`jrl@openai.com`). `prepare.sh` keeps the unmodified source and its original `LICENSE` in the generated sparse checkout at `.lake/openai-math`.

## Reproduce

Install Git, elan, and Python 3, then run from this directory:

```sh
set -euo pipefail
export XDG_CACHE_HOME="${XDG_CACHE_HOME:-$PWD/.lake/xdg-cache}"
bash prepare.sh
lake exe cache get
lake build PowerFree
lake env lean Check.lean | tee axioms.log
python3 audit_axioms.py axioms.log
```

`prepare.sh` verifies the exact upstream commit and checks out only `lean/OAI/NumberTheory/PowerFree`. The cache path is kept under ignored `.lake/` by default. `set -euo pipefail` preserves Lean's exit status through the `tee` pipeline. The axiom audit reads the Comparator configuration directly from the pinned commit with `git show`; it fails if the configured theorem is missing, an extra declaration is printed, an axiom is outside the configured allow-list, or the Lean command fails. The project builds the import closure of `Main`, not the upstream Comparator challenge runner.

## Theorem and example

The exported theorem is `OAI.QuarticPowerFree.allDegrees`. For an integer polynomial `f`, it proves `DensityStatement f (f.natDegree - 2)` from:

- irreducibility of `f` after mapping coefficients to `ℚ`;
- `4 ≤ f.natDegree`;
- `LocallyAdmissible f (f.natDegree - 2)`.

The last hypothesis says that for every prime `p`, fewer than all residues modulo `p^k` are roots of `f`, where `k = f.natDegree - 2`. Equivalently, no fixed prime `k`th power divides every integer value of `f`.

The pinned Comparator JSON names exactly this one theorem, lists no separate definitions, and permits only `propext`, `Quot.sound`, and `Classical.choice`. The checked type agrees with `Main.lean`: `f` is irreducible over `ℚ`, `4 ≤ f.natDegree`, and `LocallyAdmissible f (f.natDegree - 2)` imply `DensityStatement f (f.natDegree - 2)`. Its supporting definitions are imported unchanged from the pinned [`Model.lean`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/NumberTheory/PowerFree/Model.lean): `PowerFree k a` excludes divisibility of `a` by every prime `k`th power; `LocallyAdmissible` is the strict root-count inequality `rho f (p^k) < p^k`; `localFactor` is `1 - rho f (p^k) / p^k`; and `DensityStatement` contains multipliability of the local factors, positivity of their product, and the little-o count estimate.

`Check.lean` contains the degree-four specialization: `k = 2`, so `DensityStatement f 2` is the positive-density square-free-values result under explicit irreducibility and local-admissibility hypotheses. This is the exact checked downstream example:

```lean
import PowerFree

#check OAI.QuarticPowerFree.allDegrees

example (f : Polynomial ℤ)
    (hirr : Irreducible (f.map (Int.castRingHom ℚ)))
    (hdegree : f.natDegree = 4)
    (hlocal : OAI.QuarticPowerFree.LocallyAdmissible f 2) :
    OAI.QuarticPowerFree.DensityStatement f 2 := by
  have hdeg : 4 ≤ f.natDegree := by omega
  simpa [hdegree] using
    OAI.QuarticPowerFree.allDegrees f hirr hdeg (by simpa [hdegree] using hlocal)

#print axioms OAI.QuarticPowerFree.allDegrees
```

`DensityStatement` contains convergence of the local-factor product, positivity of its value, and the asymptotic `count f k X = densityConstant f k * X + o_f(X)` for each fixed `f` and `k` (with `k = natDegree f - 2` in the main theorem). It does not assert an estimate uniform over varying `f`. The local factor is `1 - rho f (p^k) / p^k`; local admissibility makes every factor positive, and the theorem proves that the infinite product is positive. The count ranges over positive integers `n ≤ X`; `f(n)` may be negative, since divisibility treats either sign alike. Zero is not counted as power-free because every prime power divides zero. The theorem places no monicity, primitivity, or coefficient-height restriction on `f`.

## Reusable source components

The transitive OAI import closure from `Main` contains 63 modules and 23,269 source lines. It imports Mathlib as its only non-OAI module. Its OAI module names do not overlap the source directories used by the existing `tools/oai-erh` integration; both projects independently pin the same Mathlib commit.

Source-checked components that may be reused include:

- `OAI.QuarticPowerFree.prime_power_root_unique` (`Sieve.lean`): a root modulo `p^k` is unique in a residue class when the derivative is nonzero modulo `p` at the root.
- `OAI.QuarticPowerFree.rho_prime_pow_le_degree` (`Sieve.lean`): with `f.natDegree ≠ 0`, `k ≠ 0`, and `p` not dividing the resultant of `f` and its derivative, bounds the number of roots modulo `p^k` by `natDegree f`.
- `OAI.QuarticPowerFree.summable_local_proportion` (`Sieve.lean`): irreducibility over `ℚ`, `f.natDegree ≠ 0`, and `k > 1` suffice for summability of the local root proportions; this lemma does not require local admissibility.
- `OAI.QuarticPowerFree.localFactor_pos` (`Sieve.lean`): local admissibility alone makes each local factor positive.
- `OAI.QuarticPowerFree.densityConstant_converges_pos` (`Sieve.lean`): combines irreducibility, nonzero degree, `k > 1`, and local admissibility to establish multipliability and positivity of the Euler product.
- `OAI.QuarticPowerFree.quartic_dyadic_tail` (`Main.lean`): for a primitive, irreducible quartic with positive leading coefficient, supplies a power-saving bound for the dyadic count of large prime-square divisors.

These modules formalize local root counting, a sieve, and algebraic-number-field counting used to prove power-free polynomial-value density. They do not prove a Goldbach representation or a bridge from a Goldbach equation to these polynomial values; their use in Goldbach research is supporting infrastructure unless such a bridge is separately established.

This project is an independent Lean 4.34.1 import surface. It is not part of the repository's Lean 4.36.0 V3-card workflow, and this check is not a full Comparator replay.
