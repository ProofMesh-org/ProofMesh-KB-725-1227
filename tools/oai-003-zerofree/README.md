# OpenAI #003 · quasi-Riemann hypothesis and Siegel zeros

This is an independent Lake project pinned to the OpenAI Lean source at [`a2bbc6fd79ca59f967fa6599169d1e688ca75185`](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean). Its public downstream entry point is `import ZeroFree`.

## Clean build

Install Git and `elan`, then run from this directory:

```sh
MATHLIB_CACHE_DIR=/tmp/mathlib-cache lake exe cache get
bash prepare.sh
lake build ZeroFree
lake env lean Check.lean
```

`lake-manifest.json` locks the package graph. `prepare.sh` fetches only the two upstream OAI source directories in the proof import closure, the four Comparator JSON files, the source documentation and the two upstream Lean 4.34.1 compatibility patches. It applies only the PNT patch files used by this closure and the pinned Rellich compatibility patch. Generated source and build output stay under `.lake/`.

## Versions and licenses

| Component | Pin |
| --- | --- |
| Lean | `leanprover/lean4:v4.34.1` |
| OpenAI Lean source | [`a2bbc6fd79ca59f967fa6599169d1e688ca75185`](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean) |
| Mathlib | [`d13f23b723b8a846827a245b89c10fc7d3f11612`](https://github.com/leanprover-community/mathlib4/tree/d13f23b723b8a846827a245b89c10fc7d3f11612) |
| PrimeNumberTheoremAnd | [`c39a751132c88b6e8080b74c74023fd95b3d8be0`](https://github.com/AlexKontorovich/PrimeNumberTheoremAnd/tree/c39a751132c88b6e8080b74c74023fd95b3d8be0) |
| RellichKondrachov | [`70f85d4c1bf99c6e7d61e8be4daa6f3664d08d23`](https://github.com/abenenson/rellich-kondrachov/tree/70f85d4c1bf99c6e7d61e8be4daa6f3664d08d23) |

OpenAI's Lean source is Apache-2.0 under its [`lean/LICENSE`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/LICENSE). PrimeNumberTheoremAnd and RellichKondrachov also carry Apache-2.0 licenses at their pinned revisions. Source headers and authorship notices remain in the fetched files; the OpenAI PNT compatibility patch also installs the upstream `SiegelZeros/NOTICE.md`. The Lake manifest pins the shared transitive dependencies to the revisions in the pinned OpenAI Lake configuration.

## What is covered

The project exports the five theorem declarations listed by the four pinned Comparator configurations:

| Theorem | Result and conditions |
| --- | --- |
| `OAI.riemannZeta_ne_zero_of_seven_eighths_lt_re` | `riemannZeta s ≠ 0` for every complex `s` with `7/8 < s.re`. |
| `OAI.DirichletCharacter.LFunction_ne_zero_of_seven_eighths_lt_re` | For every positive modulus and Dirichlet character, `L(χ,s) ≠ 0` when `7/8 < s.re`, except the principal-character pole `(χ = 1 ∧ s = 1)`. |
| `OAI.SevenEighths.HeckeFamily.LFunction_ne_zero_of_seven_eighths_lt_re` | The same bound for the finite-order Hecke family over `ℚ(√−3)`, excluding its principal-character pole. |
| `OAI.SiegelZeros.WeightedTorusJets.exists_absolute_real_zero_gap` | One `c > 0` works for all primitive, nonprincipal, real Dirichlet characters of conductor `q ≥ 3` and real zeros `0 < β < 1`: `c ≤ (1−β) log q`. |
| `OAI.SiegelZeros.WeightedTorusJets.dirichletRealZeroBound_proof` | A compatibility form of the same real-zero gap conclusion, with the zero assumptions bundled as a conjunction. |

For the Dirichlet and Hecke 7/8 statements, the hypotheses explicitly exclude the principal pole. The Siegel result gives no explicit numerical value for `c` and does not rule out real zeros away from the interval near `1` that its logarithmic bound excludes. The finite-order Hecke result is for the specified Eisenstein field family, not arbitrary number fields. The paper's later applications are outside this Lean scope; see the pinned [upstream scope document](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/docs/003.md).

## Reusable declarations

The Hecke file also provides `OAI.SevenEighths.HeckeFamily.LFunction_ofResidue_ne_zero_of_seven_eighths_lt_re`: it specializes the family result to a nonzero ideal `M`, a residue character trivial on units, and the same non-pole condition. `OAI.SevenEighths.HeckeRayFamily.LFunction_ne_zero_of_seven_eighths_lt_re` gives the corresponding result for a ray character at a nonzero modulus ideal. Both are in `OAI/NumberTheory/DirichletL/Hecke/Nonvanishing.lean` and inherit the `7/8 < s.re` hypothesis.

The main source modules are:

- `OAI/NumberTheory/DirichletL/Nonvanishing.lean` — zeta and Dirichlet results.
- `OAI/NumberTheory/DirichletL/Hecke/Nonvanishing.lean` — Hecke-family and ray-character results.
- `OAI/NumberTheory/SiegelZeros/Main.lean` — aggregation imports for the Siegel-zero result.
- `OAI/NumberTheory/SiegelZeros/Conclusions/Theorem.lean` — uniform real-zero gap.
- `OAI/NumberTheory/SiegelZeros/Characters/DirichletRealZeroBoundProof.lean` — bundled compatibility statement.

The closure of the three actual solution modules contains 3,232 OpenAI Lean modules and 556,376 source lines: 2,926 modules under `DirichletL/` and 306 under `SiegelZeros/`. The external imported source closures add 16 PrimeNumberTheoremAnd modules (9,296 lines) and 15 RellichKondrachov modules (3,993 lines); their source and patches are fetched from the pins above rather than copied into this project.

## Relationship to PR #5 and Goldbach work

The `tools/oai-erh` import closure in PR #5 contains 1,082 OpenAI modules and 199,972 lines. Its OAI module intersection with this project's closure is empty, so no proof module is duplicated or imported from #5. The zeta 7/8 result follows mathematically from PR #5's RH theorem together with the standard facts about trivial zeros and `ζ(1) ≠ 0`. Its primitive Dirichlet GRH theorem gives the 7/8 conclusion for primitive nontrivial zeros; extending that reasoning to every character also needs the primitive-character reduction and nonvanishing of the omitted Euler factors. The Siegel gap follows directly from GRH: for `q ≥ 3`, a real zero in `(0,1)` has `β = 1/2`, so `c = (log 3)/2` works. These are mathematical implications only; no joint Lean import or bridge to PR #5 has been verified here. PR #5's existential Hecke L-function interface omits finite Euler factors, so the specific Hecke-family result here still needs a proved identification and continuation bridge.

PR #4 is a separate project pinned to Lean 4.35.0. Neither a joint import with #4 nor a joint import with #5 is claimed.

Zero-free regions for Dirichlet L-functions and control of exceptional real zeros are analytic inputs to estimates for primes in arithmetic progressions, which can support broader Goldbach investigations. This project contains no Goldbach statement or proof.

## Verification boundary

`lake build ZeroFree` builds the independent import target. `Check.lean` checks all five declarations, calls each theorem in an explicitly typed example, and prints each theorem's axioms. CI compares the declaration list and every axiom set with the four pinned Comparator JSON files, allowing only `propext`, `Classical.choice`, and `Quot.sound`. This is Lean replay and an axiom check, not a run of the full Comparator validator.

Downstream files can use `import ZeroFree`. This project has not been combined with the separate `tools/oai-erh` Lake project, so a cross-project `import ZeroFree` plus `import ERH` build is not claimed.
