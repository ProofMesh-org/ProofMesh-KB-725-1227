# OpenAI Math #179: circulant Hadamard and even Barker results

This independent Lake project replays the two proof entry points in [OpenAI Math result #179](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/docs/179.md). Both Comparator JSON files and both `solution_module` sources are pinned by `prepare.sh` to the same full upstream commit, `a2bbc6fd79ca59f967fa6599169d1e688ca75185`. The project uses Lean 4.34.1 and Mathlib commit `d13f23b723b8a846827a245b89c10fc7d3f11612`, matching the upstream Lake manifest.

Upstream Lean files are checked out sparsely under `.lake/openai-math`; this project does not copy or modify the proofs. The upstream repository's [LICENSE](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/LICENSE) is Apache-2.0. Source and attribution remain at the pinned upstream revision.

## Reproduce

With Git and elan installed, run these commands from this directory:

```sh
bash prepare.sh
lake exe cache get
lake build CirculantHadamard
lake env lean Check.lean
```

`prepare.sh` verifies the upstream checkout SHA and a clean sparse checkout. [`Check.lean`](Check.lean) imports only `CirculantHadamard`, checks both declarations and their axioms, then uses each main theorem in a downstream example: no real circulant Hadamard matrix of order 8, and no length-6 Barker sequence. The workflow checks each upstream Comparator JSON against its expected solution module, theorem name, empty definition list, and permitted axiom set. It fails on a missing or duplicate axiom report, a command error, or any unpermitted axiom.

The two downstream calls are:

```lean
example : ¬ OAI.CirculantHadamard.ExistsRealCirculantHadamard 8 := by
  intro h
  have horders :=
    (OAI.CirculantHadamard.exists_iff_order_one_or_four 8 (by omega)).mp h
  rcases horders with h1 | h4 <;> omega

example : ¬ ∃ h : Fin 6 → ℤ, OAI.CirculantHadamard.Barker.IsBarker h := by
  rintro ⟨h, hb⟩
  have hlength :=
    OAI.CirculantHadamard.Barker.even_length_eq_two_or_four h (by omega)
      (⟨3, rfl⟩ : Even 6) hb
  rcases hlength with h2 | h4 <;> omega
```

## Mathematical scope

`OAI.CirculantHadamard.exists_iff_order_one_or_four` takes a positive natural order `n` and states that an actual real circulant sign Hadamard matrix exists exactly when `n = 1` or `n = 4`. The matrix predicate requires cyclic rows and the full Hadamard Gram identity.

`OAI.CirculantHadamard.Barker.even_length_eq_two_or_four` takes a positive even `n` and an integer sign sequence `h : Fin n → ℤ`. Its `IsBarker h` premise bounds every nonzero **aperiodic** autocorrelation in absolute value by one. It concludes `n = 2 ∨ n = 4`. The proof also uses **periodic** autocorrelation to connect Barker sequences to the circulant matrix theorem; the two correlation notions are distinct. This result does not classify odd Barker lengths.

The checks here replay the Lean source and audit the two theorem axiom lists against the pinned Comparator configurations. They do not run the full Comparator verifier or certify a ProofMesh V3 knowledge card.

## Reusable source results and relevance

The recursively imported OAI source closure contains 73 distinct modules and 9,773 source lines (not counting Mathlib and Lean imports). The OAI source closure of the already integrated #384 project contains 509 modules and 93,884 lines at the same upstream revision; these two OAI module sets have no overlap. Their Lake manifests share the same nine locked package revisions (Mathlib and its eight transitive packages), so the package-level dependency overlap is nine of nine.

Some reusable results from the imported modules are:

- `OAI.CirculantHadamard.existsReal_iff_integer_autocorrelation` (`MatrixBridge`): with `[NeZero n]`, converts the actual real matrix predicate to an integer `±1` row whose cyclic autocorrelation is `n` at shift zero and `0` at every other shift.
- `OAI.CirculantHadamard.order_reduction` (`OrderReduction`): for `1 < n` and an actual real circulant Hadamard matrix, yields `n = 4 * u^2` for a positive odd natural `u`.
- `OAI.CirculantHadamard.not_exists_four_mul_odd_square` (`BinaryContradiction`): for odd `u > 1`, excludes a real circulant Hadamard matrix of order `4 * u^2`.
- Barker `aperiodic_even_shift_zero` (`Parity`): a Barker sequence of even length has zero aperiodic autocorrelation at each even shift `k` with `0 < k < n`.
- Barker `periodic_eq_aperiodic_add` (`Wraparound`): for `[NeZero n]` and a nonzero cyclic shift, expresses the periodic correlation as the sum of the two wrapped aperiodic correlations.
- Barker `periodic_mod_four` (`PeriodicModFour`): with `[NeZero n]`, a sign-valued sequence, and any `a : Fin n`, each periodic correlation differs from `n` by a multiple of four. `four_dvd_length` in `Barker.Main` requires `[NeZero n]`, `IsBarker h`, even `n`, and `2 < n`; it combines this with the even-shift result to prove `4 ∣ n`.

These results formalize cyclic matrix and autocorrelation arguments. They have no direct Goldbach statement or prime-sum interface in the inspected source. Finite cyclic or additive-combinatorics techniques may be conceptually useful, but applying them to Goldbach would require a separate proved connection to primes and Goldbach representations; this integration supplies none.
