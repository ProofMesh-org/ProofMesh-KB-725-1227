# OpenAI Math #026 · normalized prime sequence increases

This is an independent Lake project that exposes `import PrimeGaps` for the
formalization in [openai/math](https://github.com/openai/math) at commit
[`a2bbc6fd79ca59f967fa6599169d1e688ca75185`](https://github.com/openai/math/commit/a2bbc6fd79ca59f967fa6599169d1e688ca75185).
The project uses Lean 4.34.1 and Mathlib commit
`d13f23b723b8a846827a245b89c10fc7d3f11612`, matching that upstream checkout.
`prepare.sh` fetches only `lean/OAI/NumberTheory/PrimeGaps`, verifies the
resolved commit, checks the local Comparator configuration byte-for-byte
against that commit, and leaves upstream files unmodified. The upstream
checkout includes its Apache-2.0 `LICENSE` at `.lake/openai-math/LICENSE`.

## Reproduce

Install Git and elan, then run from this directory:

```sh
set -euo pipefail
bash prepare.sh
lake exe cache get
lake build PrimeGaps
lake env lean Check.lean 2>&1 | tee axioms.log
python3 verify_axioms.py
```

`lake build PrimeGaps` builds the imported proof closure. The independent
workflow runs the same commands and checks the theorem's axiom list against
`PrimeGaps.json`; it also fails if the configured theorem is missing, duplicated,
or not printed by `Check.lean`. This is Lean replay plus an axiom audit. It does
not run the complete upstream Comparator challenge runner.

A downstream file can import the library and extract the density component
directly:

```lean
import PrimeGaps

example :
    0 < OAI.Problem344.lowerAsymptoticDensity
      OAI.Problem344.ratioIncreaseIndices :=
  OAI.Problem344.large_gaps_and_ratio_density.2
```

## Declared result and indexing

The single configured declaration is
`OAI.Problem344.large_gaps_and_ratio_density`. Its actual type is the
conjunction of these two results:

1. For every real `C > 0`, there are `c > 0` and `N₀` such that for all `N ≥ N₀`,
   at least `c * N` indices in `OAI.LargePrimeGaps.largeGapIndices C N` occur.
   Membership means the consecutive prime gap exceeds `C * log pₙ`.
2. `0 < OAI.Problem344.lowerAsymptoticDensity
   OAI.Problem344.ratioIncreaseIndices`.

Both definitions number primes from one:
`primeAt n = Nat.nth Nat.Prime (n - 1)`, so `primeAt 1` is the first prime.
`ratioIncreaseIndices` contains the `n ≥ 1` for which the strict inequality
`pₙ / n < pₙ₊₁ / (n + 1)` holds. `Check.lean` uses the first component to
extract the large-gap statement, the second to prove the positive lower-density
claim downstream, and membership to expose the exact strict inequality.

Concretely, `initialCount A N` counts members of `A` in the integer interval
`[1, N]`. The lower-density value is defined as

```lean
sSup {d : ℝ | ∃ N₀ : ℕ, ∀ N : ℕ, N₀ ≤ N →
  d ≤ (initialCount A N : ℝ) / (N : ℝ)}
```

Thus a positive `c` with `c * N ≤ initialCount A N` for every sufficiently
large `N` witnesses that the lower density is at least `c`, hence is positive.

The density conclusion follows in the imported proof from the explicit
large-gap threshold `C = 2 / log 2`: an eventual bound on `pₙ / n` puts those
large-gap indices inside `ratioIncreaseIndices`, then the linear count bound
transfers to positive lower asymptotic density. The wrapper preserves the
upstream definitions and namespaces.

## Reusable declarations and scope

The recursive upstream OAI import closure for `RatioCorollary` has 56 modules
and 22,533 source lines. This count covers OAI source modules; it excludes
Mathlib's transitive source modules, which Lake resolves from the pinned
Mathlib revision. The closest reusable public declarations, checked in their
source files, are:

- `OAI.LargePrimeGaps.main`: for every `C > 0`, some `c > 0` and cutoff `N₀`
  give `c * N ≤ (largeGapIndices C N).card` for all `N ≥ N₀`. It has no extra
  theorem arguments beyond `C > 0`; its proof builds a formal
  Bombieri–Vinogradov result from the upstream Siegel–Walfisz development.
- `OAI.Problem344.PrimeGrowth.eventually_nth_prime_ratio_le_log`: eventually
  `pₙ / n ≤ (2 / log 2) * log pₙ` for `pₙ = Nat.nth Nat.Prime (n - 1)`.
- `OAI.Problem344.mem_ratioIncreaseIndices_iff_gap`: for any `n`, membership
  is equivalent to `1 ≤ n` and `pₙ / n < pₙ₊₁ - pₙ`.
- `OAI.Problem344.positive_lower_density_prime_ratio_increases_of_large_gaps`:
  turns a linear count bound for every positive `C` and all sufficiently large
  `N` into positive lower density of `ratioIncreaseIndices`.
- `OAI.Problem344.positive_lowerAsymptoticDensity_of_linear_count`: turns an
  eventual positive linear count for an arbitrary set into a positive lower
  density, provided `c > 0`.
- `OAI.NumberTheory.PrimeGaps.Density` and `DensityBounds` define the one-indexed
  prime, `[1, N]` count, lower density, and its elementary transfer lemmas.

The connected Mathlib revision is also used by the existing `tools/oai-erh`
project, but none of its imported OAI source modules overlap this 56-module
closure. These are separate Lake environments; `import PrimeGaps` is verified
inside this project, not as a combined import with `ERH` or the repository's
other Lean kits.

For Goldbach work, the result is a rigorous fact about prime-gap and normalized
prime-sequence growth. It does not give Goldbach representation counts or
resolve the parity barrier, so it is useful context for prime distribution but
does not by itself advance a Goldbach proof. The theorem has no additional
hypotheses beyond `C > 0` in its first component; the permitted axioms are the
Comparator list in `PrimeGaps.json`.
