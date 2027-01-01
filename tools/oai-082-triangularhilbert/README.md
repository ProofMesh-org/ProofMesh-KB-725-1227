# OpenAI OAI-082 · Triangular Hilbert transform

This directory is an independent Lean 4.34.1 Lake project for the one theorem in OpenAI Math challenge 082. It fetches the original proof sources at the fixed commit `a2bbc6fd79ca59f967fa6599169d1e688ca75185`; the source commit is also the current `openai/math` `main` commit checked for this integration. The Comparator configuration is `lean/ComparatorChallenges/TriangularHilbert.json`, the proof entry point is `OAI.Analysis.TriangularHilbert.Main`, and the checked theorem is `OAI.TriangularHilbert.main_estimate`.

The upstream JSON at that commit lists no definitions, sets `enable_nanoda` to false, and permits only `propext`, `Classical.choice`, and `Quot.sound`. The original Lean source is fetched without edits. The same sparse checkout includes the Comparator challenge file for statement comparison only; its `main_estimate` body is `sorry`, so the imported proof comes only from `OAI.Analysis.TriangularHilbert.Main`. OpenAI Math's `lean/LICENSE` identifies Apache-2.0; `prepare.sh` retains that license in the sparse checkout. The Mathlib dependency is pinned to `d13f23b723b8a846827a245b89c10fc7d3f11612`, matching the source project and the repository's OAI-ERH integration.

## Reproduce

From this directory, with Git and elan installed:

```sh
bash prepare.sh
lake exe cache get
lake build TriangularHilbert
lake env lean Check.lean
```

If the default cache directory is read-only, set `XDG_CACHE_HOME` to a writable directory before `lake exe cache get`.

`prepare.sh` checks out only the upstream challenge statement/configuration, documentation, license, the complete `OAI.Analysis.TriangularHilbert` source directory, and the source Lake/toolchain files. Starting at `Main.lean`, recursive import parsing found 105 distinct OAI modules and 10,861 Lean source lines; every OAI import is within that directory. There are no OAI source modules in common with `tools/oai-erh`. Both projects use the same Mathlib commit. The generated upstream checkout and Lake build output are ignored and should not be edited.

The independent entry point is `import TriangularHilbert`. `Check.lean` repeats the explicit type of `main_estimate`, applies it to arbitrary `F` and `G` with the stated `MemLp` hypotheses, and prints the theorem's axioms. The existential `C` occurs outside the `∀ F G`, so one absolute constant works for every input pair. This project replays the Lean proof closure and audits the printed axiom list; it does not run the full Comparator validator or promote a V3 knowledge card.

A downstream caller can apply the theorem directly:

```lean
import TriangularHilbert

open MeasureTheory
open OAI.TriangularHilbert
open scoped ENNReal NNReal

example (F G : Plane → ℂ) (hF : MemLp F 3 volume) (hG : MemLp G 3 volume) :
    (∀ᵐ z : Plane, GoodPoint F G z) ∧
    AEMeasurable (maximal F G) volume ∧
    ∃ C : ℝ≥0,
      maximalNorm F G ≤ (C : ℝ≥0∞) * eLpNorm F 3 volume * eLpNorm G 3 volume := by
  obtain ⟨C, hEstimate⟩ := OAI.TriangularHilbert.main_estimate
  obtain ⟨hgood, hmeasurable, hbound⟩ := hEstimate F G hF hG
  exact ⟨hgood, hmeasurable, C, hbound⟩
```

## Mathematical scope

Write `Plane = ℝ × ℝ` with product Lebesgue measure. For complex-valued `F,G` and finite endpoints `0 < r < R`, the source defines

```text
T_(r,R)(F,G)(x,y) = ∫_{r < |t| < R} F(x+t,y) G(x,y+t) / t dt.
```

The maximal output is the `ENNReal` supremum of `‖T_(r,R)(F,G)(x,y)‖` over every such endpoint pair. In Lean this is an `iSup` in `ℝ≥0∞`, a complete lattice, so it needs no separate real-valued upper-bound proof. At points that fail `GoodPoint`, the defined output is zero.

For every pair of complex-valued inputs `F,G ∈ L³(ℝ²)`, `main_estimate` supplies one absolute constant `C ≥ 0` such that:

1. `GoodPoint F G z` holds for almost every `z`. It requires integrability on each standard annulus `(1/(n+2), n+2)`. This is one common full-measure condition, and those annuli contain every finite truncation annulus after choosing `n` large enough; hence all finite hard-truncation integrals are defined on the same set.
2. The maximal output is almost-everywhere measurable.
3. `maximalNorm F G`, defined as `(∫⁻ z, maximal F G z ^ (3/2)) ^ (2/3)`, is at most `C * ‖F‖₃ * ‖G‖₃`.

For a fixed finite interval, the `iSup` gives the pointwise bound `‖T_(r,R)(F,G)‖ₑ ≤ maximal F G` on that common full-measure set. To extract its scalar `eLpNorm` bound, expand the positive finite exponent formula: `eLpNorm T (3/2) = (∫⁻ z, ‖T z‖ₑ ^ (3/2)) ^ (2/3)`. Raise the pointwise inequality to `3/2`, apply `lintegral_mono_ae`, then apply monotonicity of the outer `ENNReal` power `2/3`. This gives `eLpNorm (truncation F G E) (3/2) volume ≤ maximalNorm F G` and hence the same `C * ‖F‖₃ * ‖G‖₃` bound. This needs only the elementary pointwise `iSup` domination plus integral and power monotonicity; it does not treat the `ENNReal` maximal function as the codomain of an ordinary `eLpNorm`, and no measurability is needed just to state this scalar bound. If a caller needs the stronger `MemLp`/`Lp` object for the fixed-interval output, it must also establish that output's a.e. strong measurability. `main_estimate` explicitly provides measurability of the maximal output, not of each fixed-interval output, so that stronger packaging needs a separate measurable-output lemma.

## Reusable proof components

- `OAI.Analysis.TriangularHilbert.TruncationCoordinates`: `truncation_eq_cyclicHard`, `Heat.CubicSliceGood.integrableOn_annulus`, `Heat.CubicSliceGood.goodPoint`, and `ae_goodPoint` connect the original two-coordinate truncations to the common integrability set.
- `OAI.Analysis.TriangularHilbert.Coordinates`: `measurePreserving_chartB`, `measurePreserving_chartC`, `memLp_cyclicB`, `memLp_cyclicC`, `eLpNorm_cyclicB`, and `eLpNorm_cyclicC` transfer the input hypotheses and norms through measure-preserving coordinate changes.
- `OAI.Analysis.TriangularHilbert.Main`: `maximal_eq_cyclicMax_ae`, `aemeasurable_maximal`, and `maximalNorm_eq_cyclicNorm` justify the reduction used by the final theorem.
- `OAI.Analysis.TriangularHilbert.RationalSup`, `CyclicMaxMoment`, and `CyclicNorm`: rational endpoint reduction, maximal-output measurability/moment bounds, and the bilinear norm estimate used to close the proof.

These are general harmonic-analysis components for this bilinear singular integral. The source establishes no link to prime distribution, additive-combinatorial structure, or Goldbach representations; any value for that research would be indirect, and no concrete application is identified here.

## Limits

The checked claim is only the symmetric maximal triangular Hilbert estimate at the `(3,3) → 3/2` exponents, for complex `L³` inputs and the finite hard truncations defined above. The build and axiom audit do not independently replay the Comparator challenge, and the current Check file does not claim `MemLp` for every individual truncated output.
