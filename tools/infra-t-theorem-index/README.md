# Upstream Lean theorem index

This tool builds a traceable JSONL index for declarations in `openai/math/lean/OAI`.
The source scan is deliberately conservative: a parsed spelling is a candidate,
and its type and axioms stay `null`. A record is `verified` only after Lean loads
an import entry, resolves the actual definition module, prints the declaration
type, and collects its axioms. Private source spellings stay without a
canonical name because Lean does not expose them through an importing module.
They remain candidates with a short name and namespace hint. Generated
environment declarations are not invented from source text; they are available
with `--include-generated`.

The upstream reference is pinned at
[`a2bbc6fd79ca59f967fa6599169d1e688ca75185`](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean).
Its `lean/LICENSE` is Apache-2.0 and its `lean/lean-toolchain` pins
`leanprover/lean4:v4.34.1`. This package has no Python dependencies and does not
copy upstream source into the KB repository. The static pass reads the complete
source tree when `--source-root` points at it; exact mode should be scoped to a
module, config, directory, or explicit names because loading the whole upstream
library is expensive.

## Minimal source scan

With a checkout of the pinned upstream repository at `$MATH`, run:

```sh
python3 tools/infra-t-theorem-index/indexer.py scan \
  --source-root "$MATH/lean" \
  --output-dir /tmp/theorem-index \
  --repo openai/math \
  --revision a2bbc6fd79ca59f967fa6599169d1e688ca75185 \
  --config Jacobsthal.json
```

The command follows the JSON config's `solution_module`, then follows source
imports to discover actual defining modules. It does not treat
`challenge_module` as the proof entry. For the pinned source, the two Jacobsthal
configs both resolve to `OAI.NumberTheory.Jacobsthal.Main`; the quadratic
declaration is defined in `OAI.NumberTheory.Jacobsthal.Conclusions.QuadraticBound`
and the improved declaration in
`OAI.NumberTheory.Jacobsthal.Conclusions.IteratedLogBound`. Both have family
`021` from `lean/docs/021.md`. An internal source candidate outside the two
challenge theorem lists is `OAI.Erdos970.Erdos970Final.source_root_survivor_lower`.

Expected output files are:

- `candidates.jsonl`: source-derived candidates. `signature` and `axioms` are
  `null`; private or unparseable names have `name: null` and retain a short-name
  hint.
- `index.jsonl`: exact records checked by Lean. This stays empty in source-only
  mode. It is rebuilt from current candidates, so removed inputs do not leave
  stale rows.
- `errors.jsonl`: file decoding/scanning failures, missing solution modules,
  unmatched challenge/formalization declarations, and exact-load diagnostics.
- `coverage.json`: source totals, failures, exact-load and declaration coverage,
  duplicate short names, unmatched metadata and an input fingerprint.
- `.cache.json`: local incremental parse cache. It belongs outside source control.

## T–W v1 JSONL fields

Each JSONL line is one UTF-8 JSON object. Every record has
`schema_version: 1`, `repo`, `revision`, `module`, `status`, and `checks`.
`repo` and `revision` identify the source snapshot; a real upstream record uses
`openai/math` and its complete 40-character SHA. `module` is the module that
defines the declaration, while `import_module` is the entry module used to
load it (which can be a re-export). `status` is `candidate` until a real Lean
environment check succeeds; the tool writes `verified` only for real-source
checks. Fixture/demo output stays `candidate`. `checks` lists each performed
step and its evidence. The shared status vocabulary also permits `failed`,
`blocked`, and `untested`; this tool records operational failures in
`errors.jsonl`.

`index.jsonl` and `candidates.jsonl` also carry these T fields:

| Field | Meaning |
| --- | --- |
| `name` | Full Lean declaration name, or `null` when source parsing cannot establish one safely. |
| `signature` | Lean-printed type including binders and universes, or `null` before exact extraction. |
| `source_path` | Path relative to the upstream `lean/` directory. |
| `families` | Three-digit paper family identifiers from linked docs, such as `021`. |
| `axioms` | `null` until checked, `[]` when Lean reports no axioms, or the names returned by `collectAxioms`. |

Extra fields such as `source_hash`, `input_fingerprint`, `visibility`, and
`short_name_ambiguous` support incremental updates and source lookup. Consumers
should ignore unknown fields and preserve them when rewriting records. Join
T-to-V records by `(repo, revision, name)` so declarations from different
upstream revisions remain distinct.

Repeat the same command to reuse unchanged source-file fingerprints. Changing or
removing a source file updates the candidate set and invalidates its exact row.
JSONL is UTF-8, one object per line, sorted deterministically, and includes the
T–W v1 required fields. Unknown fields are retained in consumer tools.

## Exact Lean extraction

Exact mode calls the project's Lean CLI. The project must already resolve the
module's dependencies and use the pinned Lean toolchain. For example, after
preparing a small Lake project that points at this upstream revision:

```sh
python3 tools/infra-t-theorem-index/indexer.py scan \
  --source-root "$MATH/lean" --output-dir /tmp/theorem-index \
  --repo openai/math --revision a2bbc6fd79ca59f967fa6599169d1e688ca75185 \
  --config Jacobsthal.json --module OAI.NumberTheory.Jacobsthal.Main --mode exact \
  --project-dir "$LAKE_PROJECT" --lean-command 'lake env lean'
```

The config limits the target set to its `theorem_names` and
`definition_names`; the module name is the import entry. Run once for each
config to index both distinct theorem names through the same entry. Use
`--name FULL.NAME` (repeatable) to restrict an exact pass further. To inspect a
non-configured internal lemma, use its defining module as `--module` and its
full source candidate as `--name`. A module that cannot be found or loaded is
written to `errors.jsonl`, and the command exits nonzero. Exact results have the
definition module in `module`, the import/re-export entry in `import_module`, a
Lean-printed binder-bearing `signature`, and the actual axiom list returned by
`Lean.Meta.collectAxioms`.

The self-contained real-project recipe and Lake lock are under
`tests/upstream-project/`. From the repository root, prepare the pinned Lean
project and Mathlib cache before running exact extraction:

```sh
project=tools/infra-t-theorem-index/tests/upstream-project
(cd "$project" && bash prepare.sh && lake exe cache get && lake build Jacobsthal)
```

`--directory OAI/NumberTheory/Jacobsthal` restricts the source pass to a source
directory. Scope filters can be combined. `--module` and `--config` follow the
source import closure. The input fingerprint includes scoped source and
metadata hashes, the upstream toolchain, Lean command, project toolchain, Lake
manifest, and project configuration. Changed dependencies or metadata
invalidate cached exact rows; failed loads clear attempted rows. The full
upstream OAI tree has 349,319 `.lean` files at the pinned SHA. Full source
scanning is explicit and manually triggered. For an uncached full pass, append
`--no-cache`; it reparses all selected files and does not read or write the
large per-file `.cache.json`, while still emitting candidates and coverage.
The pinned Git tree count uses NUL-delimited path output (`git ls-tree -rz`):
the default quoted text output escapes the Unicode subscript in
`OAI/Analysis/MatrixSigning/Arithmetic/Kappa₁.lean`, so a plain `.lean` suffix
filter undercounts by one. That tracked file's blob matches the scanned source
SHA-256 `605114ccc4babe4ca21da6623e8e4caa1b19e72e4486d5c6dfb1f19581abed0d`.
Normal CI checks the small Lean fixture; the real Jacobsthal import graph job
also runs on PR updates, checking both challenge theorems plus an internal
lemma.

## Attribution of the earlier full-scan errors

The original full scan reported 138 unmatched challenge/formalization rows and
5 missing imports. Their unmodified JSONL rows are preserved in
[`audits/original-full-scan-errors.jsonl`](audits/original-full-scan-errors.jsonl).
The attribution script preserves each original row and its baseline line
number, then adds current candidate locations, source hashes, exact import
lines, generator rules, and whether each earlier error remains in the
new scan. It does not filter or rewrite the indexer's current `errors.jsonl`.
It checks the scan coverage repo/revision and stores the coverage, source input
fingerprint, current-error file, and each hit source file's SHA-256 in the
attribution manifest.

At the pinned revision, the uncached OAI pass scanned all 349,319 source files
with zero scan failures and found 7,345,611 declaration candidates. It left
one metadata row outside the `lean/OAI` index boundary (HodgeCM) and five
missing PlaneColoring imports. The 137 recovered in-scope metadata rows cover
97 distinct full declaration names: 99 rows point to declarations present at
their referenced source paths, and 38 rows are reachable from their configured
solution entry. The remaining metadata row is the out-of-scope HodgeCM entry.
All five missing imports match concrete generated build outputs;
they remain in the current error file. Full-source exact loading was not run,
so its exact-load count is zero; the PR CI checks three real upstream exact
targets separately. The compact, hash-linked counts and remaining error rows
are in [`audits/full-scan-summary.json`](audits/full-scan-summary.json), with
per-row evidence in [`audits/full-scan-attribution.jsonl`](audits/full-scan-attribution.jsonl).

After running the full source scan, reproduce the per-row manifest with:

```sh
python3 tools/infra-t-theorem-index/audit_legacy_errors.py \
  --baseline tools/infra-t-theorem-index/audits/original-full-scan-errors.jsonl \
  --candidates /tmp/theorem-index-full/candidates.jsonl \
  --source-root "$MATH/lean" \
  --current-errors /tmp/theorem-index-full/errors.jsonl \
  --coverage /tmp/theorem-index-full/coverage.json \
  --repo openai/math \
  --revision a2bbc6fd79ca59f967fa6599169d1e688ca75185 \
  --output tools/infra-t-theorem-index/audits/full-scan-attribution.jsonl
```

`generated_output_expected` identifies a missing source file that the pinned
upstream build scripts create under the ignored `.lake/build/plane-coloring`
tree. Those import errors remain visible in the indexer's current
`errors.jsonl`; the classification records the source import and generator
evidence so consumers can distinguish a generated build output from a tracked
Lean file. `outside_oai_index_scope` identifies metadata whose source is
present in the pinned checkout but lies outside the index's `lean/OAI`
boundary. Other unmatched rows stay unresolved unless the manifest ties them
to an exact candidate or a concrete metadata mismatch.

For configured declarations without a separate `formalization.yaml` source
path, the manifest checks whether the configured `solution_module` imports the
candidate's definition module and records the import path and source lines.
Generated-import rows record the family-to-module rule, build-driver dispatch,
module-to-file mapping, output template, and the tracked `Setup.lean` rule for
finite-model job modules.

## Query and downstream handoff

Find candidates or verified rows by name, module, or family:

```sh
python3 tools/infra-t-theorem-index/indexer.py query \
  --index /tmp/theorem-index/index.jsonl \
  --candidates /tmp/theorem-index/candidates.jsonl \
  --name erdos_970
```

For V, pass the explicit `index.jsonl` path and join by `(repo, revision, name)`.
For U/W, the same output directory is independent of the `deps.jsonl` path;
consumers should pass whichever files they have explicitly:

```sh
python3 path/to/consumer.py --index /tmp/theorem-index/index.jsonl
python3 path/to/consumer.py --deps /path/to/deps.jsonl
```

Do not use the fixture output as upstream evidence. Fixture records use
`repo: "fixture/demo"`, `revision: "fixture"`, and are never marked verified.

## Failure diagnosis

`errors.jsonl` is the first place to inspect. A missing configured module or
`OAI.*` import is listed there and makes the command fail. A missing module means
the source root is incomplete or the pinned source changed; a Lean failure
usually means the Lake project has not restored the module's pinned dependencies
or is using a different toolchain. `coverage.json` distinguishes scan failures
from exact load attempts and exact declaration coverage. The tool returns exit
code 2 for invalid invocation/input and 1 when scan or exact errors remain.

The reproducible local regression is:

```sh
python3 -m unittest discover -s tools/infra-t-theorem-index/tests -v
```
