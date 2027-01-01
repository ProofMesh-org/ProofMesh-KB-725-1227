# GRH + ERH candidate

## Measured inputs and choice

The integrated GRH project is Lake package `grhIntegration`, public wrapper `GRH`, Lean 4.35.0, and Mathlib `56a005855ea17e0b0958f73ec801ae140b0a1679`. It wraps the fixed `lsernau/grh-lean@72fead102f663d5c7a407964a13dc0cf9d977207` package.

The integrated ERH project is Lake package `oai384`, public wrapper `ERH`, Lean 4.34.1, and Mathlib `d13f23b723b8a846827a245b89c10fc7d3f11612`. Its OpenAI source is `openai/math@a2bbc6fd79ca59f967fa6599169d1e688ca75185`.

Both fixed upstream sources declare Apache-2.0: [GRH `LICENSE` at its pin](https://github.com/lsernau/grh-lean/blob/72fead102f663d5c7a407964a13dc0cf9d977207/LICENSE) and [OpenAI Math `lean/LICENSE` at its pin](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/LICENSE).

This candidate selects the GRH side's Lean 4.35.0 and Mathlib SHA because the GRH code already builds in that environment and it is the newer of the two recorded Lean versions. It then fetches the pinned ERH proof source and recompiles it in that one environment. No `.olean` or build directory is copied from Lean 4.34.1. The run order checks the ERH baseline first so a migration blocker is captured before building the larger GRH closure.

## Reproduction

```sh
bash prepare.sh && lake exe cache get && bash run-candidate.sh
```

The candidate `lakefile.toml` has one root Mathlib dependency and imports the GRH Git package at its exact source revision. `ERH.lean` imports the actual OpenAI proof module. `Joint.lean` imports both wrappers and applies one theorem from each; `JointReverse.lean` swaps the import order. The script records each standalone baseline and the first failure with raw output in `candidate-logs/`.

If the source rebuild fails, `candidate-logs/` contains the error, and `compatibility.md` identifies the first blocked module and a smaller reproduction. A failure here is distinct from the existing independent PR #4 and PR #5 CI passes.

## Observed Lean 4.35.0 migration result

The pinned ERH baseline does **not** build against Mathlib `56a005855ea17e0b0958f73ec801ae140b0a1679`. `lake build ERH` ran for 208.352 seconds and exited nonzero. Its first failed target was `OAI.NumberTheory.Transcendence.Arith.Place.Defs` (job 9050/9062); source lines 86 and 90 call the unavailable `AddMonoid.fg_of_addGroup_fg`. The exact source SHA-256 is `b65ad7b0d0d2e70a3ca3b509b42be906c24a6bdd585edf8fa6ae6543a3d88466`. The unedited Lake log is [evidence/erh-lean435-baseline-failure.log](evidence/erh-lean435-baseline-failure.log).

The minimum reproducer is `MinimalBlocker.lean`; run it with `lake env lean MinimalBlocker.lean`. It exits nonzero with `Unknown constant AddMonoid.fg_of_addGroup_fg`. `ApiMigrationProbe.lean` checks one possible replacement, `AddGroup.fg_iff_addMonoid_fg.mp`, and passes in this candidate environment. That probe does not patch the pinned upstream module.

The same baseline run reported additional failures in `OAI.NumberTheory.ExtendedRiemannHypothesis.Price.Geometry.Base`, `OAI.NumberTheory.Transcendence.Arith.Local.Basic`, `OAI.NumberTheory.Transcendence.Shared.Wave`, and `OAI.NumberTheory.Transcendence.MixedTate.Rankin.Domain`. These include further type mismatches, a failed valuation rewrite, and missing identifiers `integral_fun_norm_addHaar` and `Subgroup.properlyDiscontinuousSMul_iff`. This confirms a multi-module Mathlib API migration is needed. The GRH baseline, ERH downstream example, and combined import orders were not run in this candidate; do not treat the two projects as compatible.
