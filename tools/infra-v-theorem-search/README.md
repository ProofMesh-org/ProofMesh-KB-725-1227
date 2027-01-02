# V: offline theorem search and Lean declaration mapping

`search.py` reads UTF-8 JSONL with T’s schema-v1 declaration rows. It prints ranked records as JSONL to stdout or to a new output file. It never rewrites the input index: `--output` uses exclusive file creation and fails if that path already exists, including a hard link to an existing index.

The command uses only Python 3.10+ standard-library modules. Search does not use a network, model, service, or API key.

## Quick run

```sh
python3 search.py '迭代对数改进' \
  --index examples/index.jsonl \
  --annotations examples/annotations.jsonl
```

The first result is `OAI.Erdos970.Erdos970Final.erdos_970_iterated_log`. Its record carries the source revision, defining module, full imported signature alias, source path, state, and axiom field. `_v_search.check_candidate` shows the actual candidate invocation:

```lean
import OAI.NumberTheory.Jacobsthal.Main
#check OAI.Erdos970.Erdos970Final.erdos_970_iterated_log
```

`#check` is a candidate command, not a proof claim. `_v_search.proposition_match` remains `not_assessed_by_lexical_search`. Downstream compilation becomes `verified` only when the record’s `checks` includes a successful `downstream #check` with nonempty evidence. Unknown type analysis remains JSON `null`. Search scores and token overlap never stand in for Lean checking.

To write a new JSONL file, choose a path that does not already exist:

```sh
python3 search.py '互素短区间二次上界' \
  --index examples/index.jsonl \
  --annotations examples/annotations.jsonl \
  --output /tmp/v-search.jsonl
```

An empty match writes no JSONL rows and exits successfully. `--explain-empty` prints a reason to stderr. Invalid JSON, schema violations, conflicting duplicate keys, and existing output paths return a nonzero exit code.

## Input and output contract

Each T row is keyed by `repo`, full `revision`, and complete declaration `name`. The reader validates the required schema-v1 fields and values, then preserves every original field, including fields it does not understand. Repeated identical keys with identical rows are deduplicated. A conflicting row at the same key is an error so callers do not silently lose version-specific data. Exact Lean names are case- and punctuation-sensitive; same-named declarations from different repositories or revisions remain separate results.

An optional annotation JSONL sidecar uses the same three-field key. It separates:

- `manual_aliases`, `human_gloss`, and `type_analysis` as human-authored interpretations;
- `upstream_notes` with an explicit source path and fixed revision;
- `_v_search` scores and hit reasons as automatic lexical inference.

The search result preserves T’s record at the top level and adds `_v_search` (or a collision-safe `_v_search_result` key when the input already has `_v_search`). `type` is read from `signature`; when it is missing or null, output type analysis is explicitly null. The original signature alias is retained. Any expansion of an alias is kept in annotation provenance, not substituted for the source type.

## Tokenization, ranking, and ties

The algorithm is deterministic:

1. Normalize Unicode with NFKC; map common Lean/math symbols (`∀`, `∃`, `≤`, `≥`, `ℕ`, `ℤ`, `ℝ`, `²`, `∆`) to searchable words. Latin identifiers split on punctuation. Chinese runs contribute characters and adjacent bigrams.
2. Use per-record human aliases, then a small documented synonym set for coprimality, quadratic bounds, iterated logarithms, upper bounds, and sumsets.
3. An exact full Lean name receives +1000. An exact module/import-module prefix on a dot boundary receives +500. An exact curated alias receives +400. Token overlap adds 12 per name token, 9 per module token, 7 per alias token, 4 per human-gloss token, 2 per upstream-note token, and 1 per signature token. A one-word keyword is accepted only when it occurs in a name, module, or curated alias; other lexical queries need at least two matched tokens and 18% coverage.
4. Sort by score descending, token coverage descending, then `repo`, `revision`, and `name` ascending. This is the complete tie rule.

Natural-language rankings are candidate generation only. Two conservative scope guards cover common nearby-but-not-equivalent searches: a universal even/prime/sum statement is not answered by Ostmann’s inverse Goldbach theorem, and a single fixed offset for all starts is not answered by Jacobsthal’s `∀ a, ∃ i < m` result. Variable offsets chosen after the input modulus and start are supported. Other logical relationships remain `not_assessed_by_lexical_search` until a human or a proof check establishes them.

## Pinned sample and source boundaries

`examples/index.jsonl` contains three actual declarations from [`openai/math` at `a2bbc6fd79ca59f967fa6599169d1e688ca75185`](https://github.com/openai/math/tree/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean), not fixture rows. The index captures the two distinct Jacobsthal results and the real Ostmann inverse-Goldbach declaration:

- `Jacobsthal.json` and `JacobsthalImproved.json` both name `OAI.NumberTheory.Jacobsthal.Main` as the solution import module. One import can check both full declarations; challenge module names are not used as proof imports.
- `OAI.Ostmann.inverseGoldbach` is defined in `OAI.NumberTheory.Ostmann.Complete`. Its source type alias `OAI.Ostmann.InverseGoldbach` expands to a statement about the symmetric difference between a sumset of two nontrivial sets and the prime set. It is not the forward Goldbach claim that every sufficiently large even integer is a sum of two primes. The forward query is tested against this actual candidate row and is scope-filtered to an empty result.
- The `ComparatorChallenges/OstmannComplete.lean` file is a challenge statement containing placeholders; this sample points to the actual `OAI/.../Complete.lean` proof module instead.

The `lean/` source tree is Apache-2.0; see the pinned upstream [`lean/LICENSE`](https://github.com/openai/math/blob/a2bbc6fd79ca59f967fa6599169d1e688ca75185/lean/LICENSE). The checked-in Lean validation project pins Lean `4.34.1`, Mathlib revision `d13f23b723b8a846827a245b89c10fc7d3f11612`, and its `lake-manifest.json`. It fetches only the required upstream `OAI/NumberTheory/Jacobsthal` subtree and its pinned dependency repositories at validation time; third-party source and build caches are not committed.

Recreate the small source index from a fresh, sparse upstream checkout (the extractor verifies the full Git revision, Apache license, challenge theorem names, actual proof declaration paths, and source type aliases):

```sh
git clone --filter=blob:none --no-checkout https://github.com/openai/math.git /tmp/openai-math-v
git -C /tmp/openai-math-v fetch --depth=1 origin a2bbc6fd79ca59f967fa6599169d1e688ca75185
git -C /tmp/openai-math-v sparse-checkout init --no-cone
git -C /tmp/openai-math-v sparse-checkout set --no-cone \
  /lean/LICENSE \
  /lean/ComparatorChallenges/Jacobsthal.json \
  /lean/ComparatorChallenges/JacobsthalImproved.json \
  /lean/ComparatorChallenges/OstmannComplete.json \
  /lean/OAI/NumberTheory/Jacobsthal/Conclusions/QuadraticBound.lean \
  /lean/OAI/NumberTheory/Jacobsthal/Conclusions/IteratedLogBound.lean \
  /lean/OAI/NumberTheory/Ostmann/Complete.lean
git -C /tmp/openai-math-v checkout --detach a2bbc6fd79ca59f967fa6599169d1e688ca75185
python3 extract_sample.py --repo-root /tmp/openai-math-v --output /tmp/v-index.jsonl
```

`extract_sample.py` writes only a new path. If passed a fresh Lean log containing the corresponding `#check` lines and one `#print axioms` report per declaration, it also records those checks and marks only the evidenced rows `verified`:

```sh
python3 extract_sample.py --repo-root /tmp/openai-math-v \
  --lean-log /tmp/axioms.log --output /tmp/v-checked-index.jsonl
```

The extracted fields are cross-checked against each declaration’s real proof module; the source `signature` remains the type alias as written in Lean. A local run against this pinned tree reproduced the sample’s three declaration names, modules, signatures, paths, and family IDs. Verification fields depend on whether `--lean-log` is supplied.

## Real Lean check from a retrieved result

`check_from_search.py` deduplicates import modules but keeps each retrieved declaration. It refuses to combine the same declaration name across different repository revisions. The generated Lean file is written only to a new path.

```sh
python3 search.py 'OAI.NumberTheory.Jacobsthal.Main' \
  --index examples/index.jsonl \
  --annotations examples/annotations.jsonl \
  --output /tmp/v-search-lean.jsonl
python3 check_from_search.py \
  --search /tmp/v-search-lean.jsonl \
  --output /tmp/Check.from-search.lean
cd validation
bash prepare.sh
export XDG_CACHE_HOME=/tmp/v-lean-cache
lake exe cache get
lake build Jacobsthal
set -o pipefail
lake env lean /tmp/Check.from-search.lean | tee /tmp/v-lean-axioms.log
python3 ../validate_lean_log.py --search /tmp/v-search-lean.jsonl --log /tmp/v-lean-axioms.log
```

The generated file imports the record’s actual `import_module` once, then runs `#check` and `#print axioms` for the two retrieved Jacobsthal declarations. `validate_lean_log.py` rejects Lean errors, requires a nonempty `#check` type matching the indexed signature for every retrieved name, requires one axiom report per name, and allows only `propext`, `Classical.choice`, and `Quot.sound`. `set -o pipefail` preserves a Lean process failure through `tee`. `prepare.sh` needs network access for the fixed source and dependencies; the normal search command remains offline.

The checked-in [`examples/lean-check.log`](examples/lean-check.log) is the actual output from the pinned project. Both retrieved Jacobsthal declarations type-check with the indexed aliases and report `propext`, `Classical.choice`, and `Quot.sound`. The Ostmann row stays `untested` because this run selected only the Jacobsthal import module.

When T’s formal index is available, replace the sample path only:

```sh
python3 search.py '互素短区间二次上界' \
  --index /path/to/T/index.jsonl \
  --annotations examples/annotations.jsonl
```

The annotation sidecar joins only on matching `repo`, full revision, and declaration name. If the formal index uses another revision, supply a sidecar keyed to that revision or omit it and rely on source names/signatures until annotations are added. No result is written into `index.jsonl`.

## Benchmark and regressions

Run the 20 bilingual and negative cases with:

```sh
python3 -m unittest discover -s tests -v
python3 evaluate.py \
  --index examples/index.jsonl \
  --annotations examples/annotations.jsonl \
  --cases examples/benchmark.jsonl
```

`examples/benchmark-results.md` records each query, expected top hit, negative false positive count, scope-filtered near misses, and failure cases. Coverage includes full declaration names, exact aliases, one-word keywords, short module prefixes, both Jacobsthal bounds, the variable-offset quantifier, a fixed-offset near miss, English/Chinese forward Goldbach negatives with Ostmann in the candidate set, and an unrelated no-answer query.

The required PR workflow runs the offline search and contract regressions. A separate `workflow_dispatch` input runs the pinned Lean build and checks the declarations selected by search, so the costly upstream build does not run on every small PR change.
