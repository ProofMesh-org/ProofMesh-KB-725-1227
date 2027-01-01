# OpenAI #024 · Totient value asymptotics

This standalone Lake project exposes the proofs from OpenAI Math at the fixed commit [`a2bbc6fd79ca59f967fa6599169d1e688ca75185`](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean). `prepare.sh` fetches the `TotientAsymptotic` and `TotientFibers` source directories, verifies the checkout SHA and its clean state, and leaves the upstream `lean/LICENSE` in the generated checkout. The upstream Lean sources are Apache-2.0 licensed. The two JSON files in `config/` are exact Comparator snapshots from the same SHA and drive the audited theorem and permitted-axiom sets.

The project pins Lean 4.34.1, Mathlib `d13f23b723b8a846827a245b89c10fc7d3f11612`, and PrimeNumberTheoremAnd `c39a751132c88b6e8080b74c74023fd95b3d8be0`. From this directory, reproduce the checks with:

```sh
set -euo pipefail
bash prepare.sh
lake exe cache get
lake build TotientAsymptotic
lake env lean Check.lean 2>&1 | tee axioms.log
python3 audit_axioms.py axioms.log
```

Downstream files can use `import TotientAsymptotic`. `Check.lean` checks and prints the axioms for the four declarations from `TotientAsymptotic.json` and the `companion_zero_case` declaration from `TotientCompanionZero.json`. It directly calls the `k = 1, 2` positivity theorem and the strict zero theorem under its no-seed premise. In the second example the premise is explicit; it does not assert that the premise holds for a particular numerical `k`.

The value-counting distinction is part of the statements. In `Basic.lean`, `V x` is the number of distinct totient values at most `x`. `N k x` counts distinct totient values `v ≤ x`; it selects values whose least positive preimage satisfies `(k*x, (k+1)*x]`. These are not counts of all integers mapping to the values. The least positive preimage is `ell v`, defined by choosing the least positive `n` with `n.totient = v`.

The main theorem directly states a uniform asymptotic for `AH H (fun _ => 1)`, a positive bounded coefficient for `A (fun _ => 1)`, and `V x / mainTerm x → 1`. `mainTerm` is defined in `Basic.lean` as `x / log x * G x (m x) * A (fun _ => 1) (theta x)`. The same theorem directly includes regular variation, `V (c*x) / V x → c` for each `c > 0`; this is not a downstream corollary. For the weighted theorem the input condition is `1 ≤ k`. It separates the normalized asymptotic from its seed alternatives: if a strict seed `∃ d, IsTotient d ∧ k*d < ell d` exists, it gives positive coefficient bounds and the ratio asymptotic; if no such seed exists, it proves exactly `N k x = 0` for all `x > 0` and `A (fk k) s = 0` on `0 ≤ s < 1`. The special theorem `weighted_totient_one_two` supplies a positive lower bound when `k` is 1 or 2. `coefficient_nonnegative` directly proves `0 ≤ AH H (fun _ => 1) s` for `s ∈ [0,1)`.

Example calls from `Check.lean` are:

```lean
example (k : ℕ) (hk : k ∈ ({1, 2} : Finset ℕ)) :
    ∃ c : ℝ, 0 < c ∧
      ∀ s ∈ Set.Ico (0 : ℝ) 1, c ≤ OAI.TotientAsymptotic.A (OAI.TotientAsymptotic.fk k) s :=
  OAI.TotientAsymptotic.weighted_totient_one_two k hk

example (k : ℕ) (hk : 0 < k)
    (hno : ¬ ∃ d : ℕ, OAI.TotientAsymptotic.IsTotient d ∧ k * d < OAI.TotientAsymptotic.ell d) :
    (∀ x : ℝ, 0 < x → OAI.TotientAsymptotic.N k x = 0) ∧
    (∀ s ∈ Set.Ico (0 : ℝ) 1,
      OAI.TotientAsymptotic.A (OAI.TotientAsymptotic.fk k) s = 0) :=
  OAI.TotientAsymptotic.companion_zero_case k hk hno
```

Within namespace `OAI.TotientAsymptotic`, source-confirmed reusable declarations and their assumptions are:

- `ell_spec` (`Basic.lean`): from `IsTotient d`, obtains `0 < ell d` and `(ell d).totient = d`.
- `ell_le` (`Basic.lean`): if `0 < n` and `n.totient = d`, then `ell d ≤ n`.
- `N_le_V` (`Arithmetic.lean`): for every natural `k` and real `x`, `N k x ≤ V x`.
- `fk_nonneg` (`Companion.lean`): when `0 ≤ r`, `0 ≤ fk k r` for every natural `k`.
- `AH_nonneg` (`TailBounds.lean`): for `s ∈ [0,1)` and `f` satisfying `0 ≤ f r ≤ 1` for every `r ≥ 1`, proves `0 ≤ AH H f s`.
- `ell_eq_mul_of_full_fiber` (`Arithmetic.lean`): if `IsTotient d`, `b > 0`, and every positive preimage of `v` is `b` times a positive preimage of `d` iff it has the matching source preimage, then `ell v = b * ell d`.

These declarations support least-preimage and weighted totient-value estimates. In the existing OpenAI ERH integration, no OAI source module overlaps this 811-module closure; both standalone projects pin the same Mathlib commit. They do not currently share a Lake workspace, so joint imports have not been tested. The source has no Goldbach statement or bridge to additive prime representations; its value for Goldbach work is indirect, and no direct Goldbach application is established here.

The entry points recursively import 811 OpenAI Math modules (810 under `TotientAsymptotic` and `TotientFibers.FiniteFiber`), totaling 73,021 Lean source lines, before Mathlib and PrimeNumberTheoremAnd dependencies. This project verifies that closure as an independent Lean 4.34.1 project. It does not certify a full Comparator replay or KB V3 promotion.
