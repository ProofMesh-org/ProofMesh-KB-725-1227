# OpenAI Math joint-import experiment

This isolated Lake project tests whether two distinct OpenAI Math proof modules can coexist in one Lean file. It uses the same sparse checkout and the same Mathlib dependency for both modules. The OpenAI Math source is pinned to full commit [`a2bbc6fd79ca59f967fa6599169d1e688ca75185`](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean), whose `lean/LICENSE` is Apache-2.0. The fixed Lean toolchain is 4.34.1 and the root Lake manifest pins Mathlib to `d13f23b723b8a846827a245b89c10fc7d3f11612`.

## Reproduce

With Git, Python 3, elan, Lean 4.34.1, and network access available:

```sh
bash prepare.sh && lake exe cache get && bash run-experiment.sh
```

`prepare.sh` checks out only the Jacobsthal and Ostmann source trees, challenge JSON files, and upstream Lean compatibility patches. It verifies the exact source commit and checks out the three pinned dependency sources from the upstream source manifest. The project lock file is `lake-manifest.json`; `prepare.sh` supplies the source tree because OpenAI Math is not itself a Lake package dependency here.

The pull-request workflow also runs `bash run-smoke.sh`. That smaller CI replay imports the real upstream modules `OAI.NumberTheory.Jacobsthal.Conclusions.JacobsthalFinite` and `OAI.NumberTheory.Ostmann.FiniteCRT` together, proves one concrete downstream example from each, checks both axiom lists, and retries with the import order reversed. Its fresh baseline, forward, reverse, example, and axiom evidence is written to `smoke-logs/joint.jsonl` and uploaded with the raw logs. The main Jacobsthal/Ostmann theorems below are replayed by the full manual workflow because their source closure is much larger.

The experiment first builds each source module separately and runs a downstream example for each. It then builds `Joint.lean`, which imports both different modules in one file and calls both theorem declarations, and compiles `JointReverse.lean` with the import order swapped. Every example is a proof term that invokes the upstream theorem. The script checks the exact expected `#print axioms` declarations and permits only `propext`, `Classical.choice`, and `Quot.sound`. A build or axiom-check error exits nonzero.

Each timing log ends with a unique `RUN_STATUS=success` line appended only after its command exits successfully. The JSONL generator requires that final marker, so elapsed output or axiom lines printed before a later error cannot produce `verified` data.

The two JSON challenge records for Jacobsthal both point to `OAI.NumberTheory.Jacobsthal.Main`; they are included as configuration evidence but are not counted as two imported modules. The Ostmann proof entry is `OAI.NumberTheory.Ostmann.Main`, from `OstmannPrimes.json`. `ComparatorChallenges.*` files are not imported as proofs.

On success, `capture_data.py` writes `joint.jsonl` from the fixed source files. Each record includes the full source revision, direct imports, source SHA-256, Lean version, Mathlib revision, manifest SHA-256, challenge-to-solution mapping, and the checked steps. `run-logs/` keeps raw per-step output and elapsed time locally; the specialized workflow uploads the same logs as an artifact.

## Expected output

The final line is:

```text
all baseline, joint import, example, axiom, and reversed-order checks passed
```

`joint.jsonl` contains one record for `OAI.NumberTheory.Jacobsthal.Main` and one for `OAI.NumberTheory.Ostmann.Main`. Both must have `status: "verified"` only after the full script succeeds. A failure leaves the first failing command's raw output in `run-logs/<step>.log`; inspect that file and its `ELAPSED_SECONDS` value before changing the pinned environment.

Before any proof replay, source-only records can be regenerated as `candidate` with `python3 capture_data.py --candidate --output joint.jsonl`. This mode has no build claims. The normal mode requires fresh current-run build/example logs and valid axiom output before it can write `verified` records.

For a downstream consumer with this directory available at `$W_DIR`:

```sh
python3 - "$W_DIR/joint.jsonl" <<'PY'
import json, sys
for line in open(sys.argv[1], encoding="utf-8"):
    row = json.loads(line)
    print(row["repo"], row["revision"], row["module"], row["status"])
PY
```

## U dependency handoff

When U exports `deps.jsonl`, give W the explicit paths to that file and U's lock inputs. W joins by `repo`, `revision`, and `module`, checks the imports and source hash against its fixed-source records, verifies U's manifest hash, Mathlib pin, and Lean toolchain, then reports whether the complete environment tuple matches W's lock:

```sh
python3 tools/infra-w-joint-import/check_u_deps.py \
  --deps "$U_ROOT/deps.jsonl" \
  --u-manifest "$U_ROOT/lake-manifest.json" \
  --u-toolchain "$U_ROOT/lean-toolchain" \
  --module OAI.NumberTheory.Jacobsthal.Main \
  --module OAI.NumberTheory.Ostmann.Main
```

The consumer reads U's UTF-8 JSONL and leaves it untouched. A `null` hash, toolchain, or Mathlib revision is not compatibility evidence. A different manifest or toolchain group is reported without calling it an exact environment match. No T/U/V artifact was supplied in this task workspace, so this path-based handoff is implemented but cross-workstation validation is pending their explicit exports. The real W proof result above comes from the pinned OpenAI source checkout, not from a local path in another workstream.

## Scope and migration suggestion

This is an upstream-module compatibility trial, not a claim that the PR #6 project has merged or that W has been integrated with another workstream. Keep each experiment's toolchain and lock file local. For eventual shared use, select one Lean version and one Mathlib revision, rebuild each source from its pinned Git commit in that Lake environment, and provide non-colliding public module names. The GRH/ERH projects currently use different Lean and Mathlib revisions; retain them as separate projects until an explicit source-rebuild experiment shows that a common environment compiles.

See [compatibility.md](compatibility.md) for environment groups, results, and the attempted GRH/ERH alignment.
