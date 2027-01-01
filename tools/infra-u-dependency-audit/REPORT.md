# U dependency audit summary

Snapshot cutoff: `2027-01-01T15:44:41Z`.
Upstream source: `openai/math@a2bbc6fd79ca59f967fa6599169d1e688ca75185` (Apache-2.0).

## Integration snapshots

| Project | Snapshot | Revision | Lean SHA | Configs | Resolved | Global exclusive | Boundaries | Gaps | Complete |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| `grh-compact` | merged | `44f5caee4e17b78110695e8994a0e571944461ad` | `eb6cafb7290e8bd5f2937522d8d804f58f02bafc` | 0 | 1 | 1 | 1 | 1 | false |
| `oai-384-erh` | merged | `44f5caee4e17b78110695e8994a0e571944461ad` | `5045d0056413266e57c625dcd7c365b10e377c52` | 2 | 1083 | 1083 | 437 | 777 | false |
| `oai-021-jacobsthal` | pr_snapshot | `8820fd4dca8ab57b49e8d5b533d101bbec6479bc` | `5045d0056413266e57c625dcd7c365b10e377c52` | 2 | 820 | 626 | 122 | 504 | false |
| `oai-007-correlations` | pr_snapshot | `acd6feb3648166e2a3ad18a098e9a0585e38374a` | `5045d0056413266e57c625dcd7c365b10e377c52` | 2 | 2168 | 2108 | 218 | 606 | false |
| `oai-013-ostmann` | pr_snapshot | `46a2fd6fa21bdfc7698c3eac89d7c319c778169c` | `5045d0056413266e57c625dcd7c365b10e377c52` | 2 | 7519 | 7341 | 330 | 1522 | false |
| `oai-012-dickman` | pr_snapshot | `e1b445c0cbcd47fafef15fd58210c7414d2902aa` | `5045d0056413266e57c625dcd7c365b10e377c52` | 1 | 1793 | 1689 | 215 | 514 | false |
| `oai-028-gaussian-moat` | pr_snapshot | `be62a7a7e3a1e546f182aca771155fc91b583529` | `5045d0056413266e57c625dcd7c365b10e377c52` | 1 | 42 | 42 | 1 | 1 | false |
| `oai-003-zero-free` | pr_snapshot | `e9adc611c8d591c082192bc16e2e159f98f2b935` | `5045d0056413266e57c625dcd7c365b10e377c52` | 4 | 3233 | 3232 | 515 | 1300 | false |
| `oai-076-littlewood-flatness` | pr_snapshot | `0d2e08e36d66fdb895328e7b8b582f037525ad0b` | `5045d0056413266e57c625dcd7c365b10e377c52` | 4 | 29 | 29 | 11 | 14 | false |
| `oai-182-square-difference` | pr_snapshot | `1271cb2f4853d70fad71a6122299c3cb2f51c2d2` | `5045d0056413266e57c625dcd7c365b10e377c52` | 1 | 82 | 82 | 1 | 1 | false |
| `oai-024-totient-asymptotic` | pr_snapshot | `e807942743064bd0779e2aaf900c6ebabe828c6e` | `5045d0056413266e57c625dcd7c365b10e377c52` | 4 | 812 | 812 | 30 | 42 | false |
| `oai-023-patterson` | pr_snapshot | `ea79d1de4a30346d1db1d6ca468c14244b97293d` | `5045d0056413266e57c625dcd7c365b10e377c52` | 1 | 3595 | 3594 | 156 | 319 | false |
| `oai-179-circulant-hadamard` | pr_snapshot | `0ffe49538625ffb4e81adffaa227726efd884e8c` | `5045d0056413266e57c625dcd7c365b10e377c52` | 2 | 74 | 74 | 94 | 155 | false |

Direct imports are parsed from Lean module headers. A closure is incomplete whenever any import is unresolved; partial counts below are not called full closures.

## Required entry comparisons

- `oai-003-zero-free` vs `oai-384-erh`: 0 resolved modules intersect; exact environment match = `False`.
  Resolved overlap is zero; 122 same pinned external boundary module(s) remain opaque, including `Mathlib`.
  Path from `oai-384-erh`: `ERH → OAI.NumberTheory.ExtendedRiemannHypothesis.FormalConjectures → Mathlib`.
  Path from `oai-003-zero-free`: `ZeroFree → OAI.NumberTheory.SiegelZeros.Main → OAI.NumberTheory.SiegelZeros.Characters.BiquadraticBasisGroupTransport → Mathlib`.
- `oai-021-jacobsthal` vs `oai-384-erh`: 0 resolved modules intersect; exact environment match = `False`.
  Resolved overlap is zero; 46 same pinned external boundary module(s) remain opaque, including `Mathlib`.
  Path from `oai-384-erh`: `ERH → OAI.NumberTheory.ExtendedRiemannHypothesis.FormalConjectures → Mathlib`.
  Path from `oai-021-jacobsthal`: `Jacobsthal → OAI.NumberTheory.Jacobsthal.Main → OAI.NumberTheory.Jacobsthal.Conclusions.QuadraticBound → OAI.NumberTheory.Jacobsthal.Conclusions.JacobsthalFromRootLower → OAI.NumberTheory.Jacobsthal.Conclusions.JacobsthalBudgetSeparation → OAI.NumberTheory.Jacobsthal.Conclusions.JacobsthalSurvivorScale → OAI.NumberTheory.Jacobsthal.Conclusions.JacobsthalSourceRounding → OAI.NumberTheory.Jacobsthal.Sieve.ResidueCountDifference → OAI.NumberTheory.Jacobsthal.Sieve.EulerProductRatio → OAI.NumberTheory.Jacobsthal.Estimates.FundamentalBlockEstimate → OAI.NumberTheory.Jacobsthal.Primes.PrimeDensityBlocks → OAI.NumberTheory.Jacobsthal.Estimates.DisjointBlockExpansion → OAI.NumberTheory.Jacobsthal.Analysis.BonferroniDensity → OAI.NumberTheory.Jacobsthal.Estimates.BonferroniBlocks → OAI.NumberTheory.Jacobsthal.Sieve.IntervalBoundingSieve → OAI.NumberTheory.Jacobsthal.Primes.LargePrimeDeletion → OAI.NumberTheory.Jacobsthal.Conclusions.Targets → OAI.NumberTheory.Jacobsthal.Model → Mathlib`.

## Jacobsthal configuration de-duplication

- `Jacobsthal`: challenge `ComparatorChallenges.Jacobsthal` → solution `OAI.NumberTheory.Jacobsthal.Main`, state `pr_snapshot`.
- `JacobsthalImproved`: challenge `ComparatorChallenges.JacobsthalImproved` → solution `OAI.NumberTheory.Jacobsthal.Main`, state `pr_snapshot`.
- Kept 2 configs and 1 unique solution module(s).

## Reuse evidence and blockers

- Exact-environment cache candidates: 0.
- Projects blocked from compatibility grouping: 13.
- Measured time saved: `None`; no controlled warm/cold benchmark was run.
- Source-byte de-duplication estimate: 4039302 bytes; this is not compiled-cache savings.
- Environment key includes the exact Lean version and repository SHA, Mathlib revision, full Lake manifest SHA-256, Lakefile/build-options fingerprint, and pinned target platform. Analysis-host platform is recorded separately and is never substituted for the target. Source equality alone never approves `.olean` reuse.
- Blocker classes: `no source file in pinned or materialized source roots`.
- `grh-compact` environment blockers: `runner label 'ubuntu-latest' is mutable or does not pin OS and architecture`.
- `oai-384-erh` environment blockers: `runner label 'ubuntu-latest' is mutable or does not pin OS and architecture`.
- `oai-021-jacobsthal` environment blockers: `runner label 'ubuntu-latest' is mutable or does not pin OS and architecture`.
- `oai-007-correlations` environment blockers: `runner label 'ubuntu-latest' is mutable or does not pin OS and architecture`.
- `oai-013-ostmann` environment blockers: `runner label 'ubuntu-latest' is mutable or does not pin OS and architecture`.
- `oai-012-dickman` environment blockers: `runner label 'ubuntu-latest' is mutable or does not pin OS and architecture`.
- `oai-028-gaussian-moat` environment blockers: `runner label 'ubuntu-latest' is mutable or does not pin OS and architecture`.
- `oai-003-zero-free` environment blockers: `runner label 'ubuntu-latest' is mutable or does not pin OS and architecture`.
- `oai-076-littlewood-flatness` environment blockers: `runner label 'ubuntu-latest' is mutable or does not pin OS and architecture`.
- `oai-182-square-difference` environment blockers: `runner label 'ubuntu-latest' is mutable or does not pin OS and architecture`.
- `oai-024-totient-asymptotic` environment blockers: `runner label 'ubuntu-latest' is mutable or does not pin OS and architecture`.
- `oai-023-patterson` environment blockers: `runner label 'ubuntu-latest' is mutable or does not pin OS and architecture`.
- `oai-179-circulant-hadamard` environment blockers: `runner label 'ubuntu-latest' is mutable or does not pin OS and architecture`.

### Compatible groups for W


No same-name different-source conflict was found in the real source set; a regression fixture exercises this diagnostic.

## Upstream-only configuration inventory

Scanned 508 parseable config files; 482 have no matching imported solution module in the frozen target snapshots.
- `lean/ComparatorChallenges/AbelianVarietyLFunctionNonvanishing.json` → `OAI.AlgebraicGeometry.AbelianVariety.LFunctionNonvanishing` (`openai/math@a2bbc6fd79ca59f967fa6599169d1e688ca75185`).
- `lean/ComparatorChallenges/AbhyankarSathaye.json` → `OAI.AlgebraicGeometry.AbhyankarSathaye.Counterexample` (`openai/math@a2bbc6fd79ca59f967fa6599169d1e688ca75185`).
- `lean/ComparatorChallenges/AffineBernstein.json` → `OAI.Analysis.AffineBernstein.Main` (`openai/math@a2bbc6fd79ca59f967fa6599169d1e688ca75185`).
- `lean/ComparatorChallenges/AlgebraicIndependenceEPi.json` → `OAI.NumberTheory.Transcendence.Exponential.EulerPi` (`openai/math@a2bbc6fd79ca59f967fa6599169d1e688ca75185`).
- `lean/ComparatorChallenges/AlgebraicIndependenceExpPi.json` → `OAI.NumberTheory.Transcendence.Exponential.EulerPi` (`openai/math@a2bbc6fd79ca59f967fa6599169d1e688ca75185`).
- `lean/ComparatorChallenges/AlgorithmicThinTrees.json` → `OAI.Combinatorics.ThinTrees.AlgorithmicMain` (`openai/math@a2bbc6fd79ca59f967fa6599169d1e688ca75185`).
- `lean/ComparatorChallenges/AmplitudeDamping.json` → `OAI.InformationTheory.AmplitudeDamping.Main` (`openai/math@a2bbc6fd79ca59f967fa6599169d1e688ca75185`).
- `lean/ComparatorChallenges/AntiDeSitterCosmicCensorship.json` → `OAI.MathematicalPhysics.VacuumCollapse.SmoothBranching.AntiDeSitterCosmicCensorship` (`openai/math@a2bbc6fd79ca59f967fa6599169d1e688ca75185`).
- `lean/ComparatorChallenges/ArithmeticHierarchy.json` → `OAI.Hierarchy.Strict` (`openai/math@a2bbc6fd79ca59f967fa6599169d1e688ca75185`).
- `lean/ComparatorChallenges/ArnoldCounterexample.json` → `OAI.Geometry.Arnold.Main` (`openai/math@a2bbc6fd79ca59f967fa6599169d1e688ca75185`).
- `lean/ComparatorChallenges/ArtinCAT0.json` → `OAI.GroupTheory.ArtinCAT0.Main` (`openai/math@a2bbc6fd79ca59f967fa6599169d1e688ca75185`).
- `lean/ComparatorChallenges/ArtinParabolicIntersections.json` → `OAI.Topology.ArtinGroups.ParabolicIntersections.Main` (`openai/math@a2bbc6fd79ca59f967fa6599169d1e688ca75185`).

## Verification limits

The analyzer verifies source bytes and explicit Lean import headers. It does not claim module compilation or measured cache savings. External package sources that were not materialized remain blocked with the importer path preserved in `gaps.jsonl`. Use `lean --deps <entry.lean>` to cross-check direct imports; use an actual Lake project build to establish compilation evidence.

## Independent Lean dependency queries

The recorded direct `lean --deps` checks on #021, #384, and #003 all exited 0 and include the expected OAI wrapper imports. Exact command outputs are in [`checks/lean-deps-spotcheck.txt`](checks/lean-deps-spotcheck.txt). Each output also lists two implicit `Init.olean` paths. The audit graph covers explicit imports; the implicit Init inputs are covered by the pinned Lean version and repository SHA. These queries do not show that the paths were compiled or cached.
