# OpenAI #097 · Euclidean Steinitz–Bergström bound

This is an independent Lake project that exposes `import Steinitz`. It replays the original proof at OpenAI Math commit [`a2bbc6fd79ca59f967fa6599169d1e688ca75185`](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean), using the theorem's matching Lean 4.34.1 toolchain and Mathlib revision `d13f23b723b8a846827a245b89c10fc7d3f11612`. `prepare.sh` checks out only the relevant Steinitz source directory and retrieves the Comparator JSON from that same commit. The upstream source license is Apache-2.0 and remains available at `.lake/openai-math/lean/LICENSE` after preparation.

## Reproduce

Install Git and elan, then run from this directory:

```sh
bash prepare.sh
lake exe cache get
lake build Steinitz
lake env lean Check.lean
```

`lake-manifest.json` pins Mathlib and its transitive dependencies. The first run needs network access for the pinned source and Mathlib cache. `Check.lean` applies the actual main theorem at its explicit downstream type and prints its axiom dependencies. CI compares the printed declaration set and each axiom set to the pinned Comparator JSON.

The expanded downstream example makes the quantifier order explicit: one `C` is chosen before `d`, `N`, and the vector family, and the ordering conclusion is extracted from the theorem's second component.

```lean
import Steinitz

theorem zero_sum_ordered_prefixes :
    ∃ C : ℝ, ∀ (d N : ℕ), 1 ≤ d → 1 ≤ N →
      ∀ (v : Fin N → OAI.EuclideanSteinitzBergstrom.Vector d),
        (∀ i, ‖v i‖ ≤ 1) →
        (∑ i, v i) = 0 →
        ∃ π : Equiv.Perm (Fin N), ∀ k : ℕ, k ≤ N →
          ‖∑ i ∈ Finset.univ.filter (fun i : Fin N => i.val < k), v (π i)‖ ≤
            C * Real.sqrt d := by
  obtain ⟨C, _, hOrdering⟩ := OAI.EuclideanSteinitzBergstrom.main
  exact ⟨C, hOrdering⟩
```

## Scope

For every positive dimension `d` and family size `N`, the imported theorem supplies one real absolute constant `C`. Given vectors in `EuclideanSpace ℝ (Fin d)` with norm at most one, it gives signs in `{−1, 1}` so that every prefix in the given order has norm at most `C * sqrt d`. Separately, if the vector sum is zero, it gives a permutation whose unsigned prefixes satisfy the same bound with that same `C`. The finite-index formulation permits repeated and zero vectors. The theorem is existential; it does not provide an online signing or ordering algorithm.

## Reusable statements and limits

The source-verified `OAI.EuclideanSteinitzBergstrom.signing_implies_ordering` turns a `SignedPrefixBound C` into an `OrderingPrefixBound C`; the latter assumes the input family sums to zero. `OAI.EuclideanSteinitzBergstrom.signedOrder_prefix_bound` is a public lemma (not `private`) in `OAI.Analysis.Steinitz.Transference`. For a zero-sum list in a real normed space, if ordinary prefixes have bound `B` and prefixes after signing have bound `D`, it yields the reordered prefix bound `(B + D) / 2`. The public `OAI.EuclideanSteinitz.Filter.filtered_signed_prefixes` lemma assumes `[Fintype ι] [DecidableEq ι] [Nonempty ι]` and `∀ i, vectorMass (b i) ≤ signingScale^2`; its conclusion bounds every signed prefix by `(2 * bodyScale * stateRadius) * sqrt (Fintype.card ι)`. Predictor and Gaussian-filter objects are constructed inside its proof, not extra caller-side hypotheses.

At the pinned source, the recursive explicit import closure of `Main` contains 10,489 unique Lean modules and 2,944,471 source lines, including 29 OpenAI OAI modules (15,082 lines). This count deduplicates modules by name and includes the Mathlib and Lean dependency sources. `lake build Steinitz` completed 8,954 Lake build jobs in the local replay. The existing `tools/oai-erh` project uses the same Lean 4.34.1 toolchain and Mathlib revision, but none of its OpenAI OAI source directories overlap these 29 modules. `tools/grh` is pinned to a different Mathlib revision. This project is independently usable; a combined import with either project has not been tested.

These finite vector-balancing statements may be useful if a separate argument encodes a problem as bounded vectors and zero-sum prefixes. They do not establish Goldbach prime-pair representations, count such representations, or supply a reduction from even integers and primes to this vector setting. No Goldbach-specific estimate or encoding appears in the source, so this integration alone does not advance the Goldbach conjecture. It replays the Lean declarations and audits their axioms; it does not run the full Comparator harness.
