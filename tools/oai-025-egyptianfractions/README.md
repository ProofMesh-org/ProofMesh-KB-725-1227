# OpenAI Math #025 · Egyptian fractions

This standalone Lake project exposes both upstream modules through
`import EgyptianFractions`:

- `OAI.NumberTheory.EgyptianFractions.Main`
- `OAI.NumberTheory.ShortEgyptian.Main`

The source is fetched at the fixed OpenAI Math commit
[`a2bbc6fd79ca59f967fa6599169d1e688ca75185`](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean).
The project uses Lean 4.34.1 and Mathlib commit
`d13f23b723b8a846827a245b89c10fc7d3f11612`, the same Mathlib pin used by the
existing `tools/oai-erh` project. The two proof entry points recursively import
348 distinct upstream `OAI` modules totaling 44,201 source lines. Their only
external Lean namespace imports are Mathlib; the dependency closure includes
the modules imported as `Mathlib`, `Mathlib.Basic.Complex.Basic`,
`Mathlib.NumberTheory.ArithmeticFunction.VonMangoldt`, and
`Mathlib.NumberTheory.Chebyshev`.

The upstream repository includes an Apache-2.0 `LICENSE` at its root and a
second `lean/LICENSE` for the Lean project. `prepare.sh` retains both in the
fixed sparse checkout under `.lake/openai-math`; the proof sources are not
copied or edited here. No separate NOTICE file applies to these two source
trees.

## Reproduce

Install Git and `elan`, then run from this directory:

```sh
bash prepare.sh
lake exe cache get
lake build EgyptianFractions
set -o pipefail
lake env lean Check.lean | tee axioms.log
python3 check_axioms.py axioms.log
```

`prepare.sh` verifies the exact upstream commit and an unmodified sparse
checkout. The project manifest pins Mathlib and its resolved dependencies.
The build replays the imported theorem closure; the `Check.lean` command
checks the ten named declarations and has explicit type ascriptions for all
ten public statements. `check_axioms.py` compares the audited names against
both pinned Comparator JSON files and rejects omitted, extra, or unconfigured
axioms. This is a Lean replay and an axiom audit, not a full Comparator run or
an independent mathematical review of the paper.

## What the theorems say

`OAI.Problem337.egyptian_length_is_minimum` concerns proper fractions
`a / b` with `1 ≤ a < b`. An `IsEgyptianExpansion` is a fixed-length tuple
whose denominators are at least 2, strictly increasing (so distinct), and
whose reciprocal sum is `a / b`. `egyptianLength a b` is the least length of
such an expansion; the theorem proves the minimum is attained and is no
larger than any other witnessed length. `main_double_log_order` bounds the
largest of these minimum lengths over proper numerators by positive constant
multiples of `log (log b)` for all sufficiently large `b`.

The `1`-expansion results use the separate `IsOneExpansion` predicate, where
every denominator is positive, the tuple is strictly increasing, and its
reciprocal sum is 1. `F k` counts
the exact-`k` expansions of 1, not the shortest length of a proper fraction.
`one_expansions_finite_and_bounded` proves finiteness, a counting upper bound,
and the coordinate bound `n i ≤ k ^ (2 ^ i.val)`. `counting_double_log_order`
then gives `log (log (F k)) = Θ(k)` for sufficiently large `k`.

For prescribed denominators, `D k` is the set of integers `m ≥ 2` that occur
in at least one exact-`k` expansion of 1. Strict monotonicity makes the
denominators distinct. `exact_marker_padding` applies when `r ≥ 3`: it
extends an existing exact-`r` expansion by one term while retaining a
denominator already present. `every_exact_marker_occurs`
shows that every `m ≥ 2` occurs at some exact length. The quantitative
statement `quantitative_marked_length` gives, for every `ε > 0`, a threshold
`mε`; each `m ≥ mε` occurs in an exact expansion whose length is at most
`(257 / log 2 + ε) * log (log m)`. It is an existence bound for a marked
expansion, not a claim that this is a minimum marked length.

`missingDenominators k` is `{m | 2 ≤ m} \ D k`. The theorem
`missing_denominator_semantics` proves `D k` is finite and that the missing
set is nonempty. It then gives its least value `v k`: `v k ≥ 2`, `v k ∉ D k`, and every `m` with
`2 ≤ m < v k` belongs to `D k`. It also gives an elementary upper bound for
`v k`. `prescribed_denominator_corollary` is the asymptotic statement about
this least missing denominator: eventually
`exp (exp (k / 600)) ≤ v k ≤ 1 + k ^ (2 ^ (k - 1))`, with the stated
`liminf`/`limsup` bounds for `log (log (v k)) / k`. This is different from
prescribing one fixed denominator `m`.

The `OAI.ShortEgyptian.main` theorem is a separate result about
`OAI.ShortEgyptian.IsExpansion`, its `minLength` and the maximum `maxMinLength`
over proper numerators. `IsExpansion a b ns` requires
`ns.Pairwise (· < ·)`, every denominator in `ns` to be at least 2, and the
reciprocal sum to equal `a / b`. `minLength a b` is the `sInf` of lengths of
lists satisfying that predicate; `maxMinLength b` takes the supremum over
numerators in `Ico 1 b`. The theorem proves existence of expansions and the
same `Θ(log (log b))` order for this short-expansion formalization's maximal
minimum length. The unified import exposes this result along with the nine
`OAI.Problem337` theorems.

For example, the downstream check invokes the marker theorem at `m = 2`:

```lean
example : ∃ k : ℕ, 2 ∈ OAI.Problem337.D k :=
  OAI.Problem337.every_exact_marker_occurs 2 (by norm_num)
```

## Reusable results and limits

The imported source includes these reusable lemmas and their conditions:

- `EgyptianFractions/LengthBasic.lean`:
  `egyptianLength_le_of_expansion` takes an actual `Fin k` expansion witness
  and proves the least length is at most `k`; `egyptianLength_attained_of_exists`
  takes existence of some finite expansion and produces one at the `sInf`
  length.
- `EgyptianFractions/EgyptianExistence.lean`:
  `exists_strict_unit_fraction_sum` is the greedy existence construction for
  naturals `a`, `b` with `1 ≤ a` and `a < b`.
- `EgyptianFractions/DenominatorBound.lean`:
  `ordered_unit_denominator_bound` assumes a positive, weakly monotone tuple
  whose reciprocal sum is 1; `one_expansion_denominator_bound` specializes
  this to `IsOneExpansion` and gives `n i ≤ k ^ (2 ^ i.val)`.
- `EgyptianFractions/MissingSemantics.lean`:
  `missing_denominator_semantics_of_bound` assumes that coordinate bound for
  every exact expansion, then proves `D k` finite, missing denominators
  nonempty, the `sInf` value `v k` is least and absent, and the stated upper
  bound.
- `ShortEgyptian/UpperAssembly.lean`:
  `dense_remainder` assumes `S > 0`, `4 < exp (dimX * S)`, positive `C`, a
  `DenseData S C` witness, `A > 0`, and `A ≤ exp S`; it builds a unit-sum
  remainder for `A / C` with a logarithmic length bound.

These are reusable inside Egyptian-fraction arguments when their hypotheses
match. The short-expansion density and remainder assembly lemmas require the
`DenseData` supply hypotheses shown in their source.

The closure has no shared `OAI` modules with the existing `tools/oai-erh`
source closure (509 modules) or the `tools/grh` project (which imports an
external `Main`, not an `OAI` module). OAI-025 and OAI-ERH share the same
Mathlib revision. The Egyptian-fraction statements do not prove a Goldbach
prime-pair assertion: their reusable machinery concerns distinct unit
fractions, denominator bounds, divisors, and density constructions. Any
Goldbach application would need a separately proved bridge from those objects
to sums of primes; no such bridge is supplied here.

The two OAI-025 modules are jointly importable in this project's Lean 4.34.1
environment. This project does not change the repository's Lean 4.36.0
validator, V3 cards, or tool registry. Another project can use the library
only after configuring a compatible Lean/Mathlib environment and adding this
project's source; cross-project import has not been tested by this integration.
