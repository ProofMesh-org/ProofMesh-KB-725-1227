# OpenAI #160 · quantitative van der Waerden lower bound

This is an independent Lean 4.34.1 Lake project. Its proof source is pinned to OpenAI Math commit [`a2bbc6fd79ca59f967fa6599169d1e688ca75185`](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean), and its Mathlib revision is pinned to `d13f23b723b8a846827a245b89c10fc7d3f11612`. `prepare.sh` checks out only the recursive `OAI` import closure of the proof entry plus the Comparator JSON and upstream license files. It does not import or build the Comparator challenge module.

## Reproduce

Run from this directory with Git, Python 3, and elan installed:

```sh
bash prepare.sh
lake exe cache get
lake build VanDerWaerden
lake env lean Check.lean
```

In Bash, run the same fail-closed axiom audit as CI:

```sh
set -euo pipefail
lake env lean Check.lean 2>&1 | tee axioms.log
python3 audit_axioms.py axioms.log
```

Downstream files can use `import VanDerWaerden`. [Check.lean](Check.lean) gives an explicit downstream application and the `r = 2` specialization. The local wrapper imports the actual proof entry `OAI.Combinatorics.ProgressionColoring.Main`; it does not restate or weaken its definition.

## Checked statement

The configured declaration is `OAI.QuantitativeVanDerWaerden.uniform_lower_bound`. It proves that there is one absolute `K : ℕ`, independent of the color count, such that for every `k ≥ K` and every `r ≥ 2`,

```lean
(k : ℝ) ^ ((1 / 100000 : ℝ) * k * (Nat.log 2 r : ℝ)) <
  (OAI.QuantitativeVanDerWaerden.W r k : ℝ)
```

`Nat.log 2 r` is the integer floor of the base-two logarithm. The strict inequality and the factor `1 / 100000` are preserved. `Check.lean` applies the theorem and specializes it to `r = 2`, retaining the same existential threshold and obtaining the exponent `(1 / 100000 : ℝ) * k`. The formalized declaration does not provide a numeric value for `K`. This project checks only the one declaration listed by the pinned Comparator config; it does not claim the paper's sharper intermediate estimates or independently replay the Comparator harness.

## Source dependencies and reuse

At the pinned revision, recursively following `OAI` imports from `Main` reaches 115 distinct upstream `OAI` modules totaling 14,837 source lines. This count excludes Mathlib and other Lake packages; the build task count is emitted by Lake during CI. The only other integrated project with OpenAI `OAI` source is `tools/oai-erh`; its entry closure is in the NumberTheory ERH tree, and its module-name intersection with this Combinatorics closure is empty. The other registered Lean projects import no OpenAI `OAI` modules.

The proof entry imports `CyclicWitness`, `UniformTransfer`, and `LargeColorConsequences`. The main lower bound is obtained by applying `uniform_lower_of_cyclicLowerBound` to `exists_cyclic_coloring`. `CyclicLowerBound c` is a problem-specific proposition: past one threshold, each `k` has a modulus `N ≥ 2` of size at least `k^(c*k)` and a coloring `C : ZMod N → Bool`. `CyclicAvoids C k` requires that for every starting residue `a` and every nonzero step `d`, it is not the case that all `j < k` have the same color as `C a`; thus it forbids a monochromatic `k`-term progression with nonzero cyclic step. The transfer lemma turns that witness into the uniform color-count lower bound. These names are available through the import, but this project performs Comparator axiom auditing only for `uniform_lower_bound`.

The imported results concern colorings of finite intervals and cyclic groups that avoid monochromatic arithmetic progressions. Goldbach concerns representing even integers as sums of two primes. The construction does use prime scales as a technical ingredient, but it states no `p + q = n` representation and proves no bridge from its coloring predicates to prime-pair representations. The cyclic construction and transfer pattern are useful as examples of formalized finite combinatorics, but this theorem supplies no direct Goldbach lemma or proof step.

The upstream OpenAI Math source is Apache-2.0 licensed. At the pinned revision, the root `LICENSE` and `lean/LICENSE` are byte-identical; `prepare.sh` retains both in the pinned checkout under `.lake/openai-math/`. The upstream tree and exact revision are linked above for attribution and verification.
