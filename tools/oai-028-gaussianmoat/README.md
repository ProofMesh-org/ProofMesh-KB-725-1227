# OpenAI #028 · Gaussian moat

This is an independent Lake project that exports `import GaussianMoat`. It replays the pinned upstream proof module without editing or copying its Lean source into this repository.

## Pinned source and license

- Upstream repository: [`openai/math`](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean)
- Full upstream commit: `a2bbc6fd79ca59f967fa6599169d1e688ca75185`
- Attribution: proof source from the `openai/math` repository; the checked GaussianMoat Lean modules have no separate individual author headers at this commit.
- Comparator configuration: [`GaussianMoat.json`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/ComparatorChallenges/GaussianMoat.json)
- Proof entry: [`OAI.NumberTheory.GaussianMoat.Main`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/OAI/NumberTheory/GaussianMoat/Main.lean)
- License: Apache-2.0, copied from the pinned upstream `lean/LICENSE` as [UPSTREAM-LICENSE](UPSTREAM-LICENSE). The sparse checkout used by `prepare.sh` is also checked against that copy. Upstream source remains unmodified.
- Lean: `leanprover/lean4:v4.34.1`
- Mathlib: `d13f23b723b8a846827a245b89c10fc7d3f11612`; its transitive Lake package revisions are pinned in [lake-manifest.json](lake-manifest.json).

The configuration names `OAI.GaussianMoat.fullMain` as its only theorem, has no `definition_names`, and permits only `propext`, `Classical.choice`, and `Quot.sound`. The workflow checks that exactly this theorem is printed and that every reported axiom is in that allowlist.

## Reproduce

From this directory, with Git, elan, and Lake installed:

```sh
bash prepare.sh
lake exe cache get
lake build GaussianMoat
lake env lean Check.lean
```

`prepare.sh` sparse-checks out the recursive proof-source closure at the pinned commit and verifies both the source SHA and license. At that SHA, the deduplicated closure contains 41 Lean modules and 12,703 source lines, all under `OAI/NumberTheory/GaussianMoat`. There are no overlapping OAI source modules in the already integrated `tools/grh` or `tools/oai-erh` source closures. The 9-package Mathlib lock exactly matches `tools/oai-erh`; `tools/grh` uses different revisions for Mathlib and all eight of its transitive dependencies. This remains a separate Lake workspace.

## Statement and use

The Comparator settings are `solution_module = OAI.NumberTheory.GaussianMoat.Main`, `theorem_names = [OAI.GaussianMoat.fullMain]`, `definition_names = []`, and `permitted_axioms = [propext, Quot.sound, Classical.choice]`.

`PrimeVertex` is the subtype of all irreducible Gaussian integers. The graph at a real bound `D` joins distinct vertices whose complex Euclidean distance is at most `D`; coordinates are the real and imaginary integer coordinates of `GaussianInt`. The theorem does not restrict vertices to a quadrant or quotient by units. Thus every irreducible axis Gaussian integer is covered, and associates are separate vertices. In particular, for a rational prime `p ≡ 3 mod 4`, the four axis associates `p`, `-p`, `ip`, and `-ip` are all included; `2` ramifies and primes `p ≡ 1 mod 4` split in the Gaussian integers, so neither case gives an axis prime vertex.

`fullMain` proves both endpoints for every `D : ℝ`:

- `MainEndpoint`: no injective sequence `z : ℕ → GaussianInt` consisting of irreducibles can have every consecutive Euclidean step bounded by `D`.
- `UniformEndpoint`: there exists one natural-number bound `B` for that `D` such that every connected component is finite with cardinality at most `B`, and every injective finite walk `z : Fin n → GaussianInt` with those step bounds has `n ≤ B`. Here `n` counts vertices, so a nonempty such walk has `n - 1` edges.

The result supplies an existential `B` depending on `D`; it does not give an explicit formula or a computable bound. `Check.lean` checks the full theorem type and directly applies its uniform endpoint to an arbitrary `D`.

```lean
import GaussianMoat

example : OAI.GaussianMoat.MainEndpoint ∧ OAI.GaussianMoat.UniformEndpoint :=
  OAI.GaussianMoat.fullMain
```

## Reusable material and limits

The recursively imported source exposes several potentially reusable pieces, subject to their stated hypotheses:

- `Model` defines the graph, components, and the two endpoints on irreducible `GaussianInt`s.
- `LatticeComponents` proves finite-box and norm-ball facts, converts absence of infinite injective bounded-step walks into finite lattice components, and proves `finite_prime_walk_bound` from a uniform component bound. Its sieve-periodicity arguments require the concrete `SplitSieve` structure and finite modulus data.
- `WalkGeometry` gives discrete rectangle and path-difference covering lemmas, lattice-coordinate maps, and finite lattice-ball/pixel bounds. These are geometric tools with displacement, separation, or nondegeneracy hypotheses.
- `PrimeMass` proves weighted prime mass in logarithmic windows for unit residue classes and `exists_split_factor` for rational primes congruent to `1 mod 4`; these results are specialized to the Gaussian-prime sieve setup.
- `SieveCertificate` and `SieveSmoothing` package the number-theoretic and entropy estimates needed for the no-walk argument. Their interfaces depend on Gaussian divisibility, residue classes, and the certificate's batch/smoothing conditions.

These are useful formal building blocks for lattice geometry and Gaussian-prime sieves, but the source contains no Goldbach statement or additive representation result for sums of rational primes. The prime-mass and sieve results may offer techniques to adapt; they do not directly advance a Goldbach proof. This integration replays Lean and audits the declared axioms. It does not run the upstream Comparator verifier or promote a KB V3 card.
