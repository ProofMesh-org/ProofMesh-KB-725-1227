# Cross project dependency audit

This read only analyzer parses Lean module headers in the frozen integration snapshots, follows direct imports, preserves unresolved package edges, and computes closure and reuse evidence. It does not rewrite projects or claim that an `.olean` was built or reused.

## Inputs and frozen inventory

`projects.json` freezes the inventory at `2027-01-01T15:44:41Z`. It includes merged PR #4 and #5 snapshots plus open integration PR snapshots #6–#16, each at its recorded full head SHA. `openai/math` is pinned to `a2bbc6fd79ca59f967fa6599169d1e688ca75185` and licensed Apache-2.0. PR #2 is recorded as excluded because its replay/KB changes do not provide an independent Lean/Lake project or integration entry module.

The configuration inventory comes from `lean/ComparatorChallenges` at that upstream SHA. The analyzer reads the two Jacobsthal JSON configurations independently and uses their `solution_module`; it does not treat `challenge_module` as the proof module.

Every named checkout must be clean and have the frozen `HEAD`. The entry wrapper and each OAI `prepare.sh` are also compared with their exact git objects. Materialized `.lake/packages` checkouts must match their full lock revisions and be clean. OAI project Mathlib and Lean pins must agree with the upstream `lake-manifest.json` and `lean-toolchain` at the fixed upstream commit.

## Run

Use Python 3.11 or newer. Check out the root aliases at the exact revisions in `projects.json`, and check out `openai/math` at its pinned revision. A complete run is:

```sh
python3 tools/infra-u-dependency-audit/audit.py analyze \
  --spec tools/infra-u-dependency-audit/projects.json \
  --root main=/path/to/main-snapshot \
  --root pr6=/path/to/pr6 --root pr7=/path/to/pr7 --root pr8=/path/to/pr8 \
  --root pr9=/path/to/pr9 --root pr10=/path/to/pr10 --root pr11=/path/to/pr11 \
  --root pr12=/path/to/pr12 --root pr13=/path/to/pr13 --root pr14=/path/to/pr14 \
  --root pr15=/path/to/pr15 --root pr16=/path/to/pr16 \
  --root openai=/path/to/openai-math --out /tmp/u-dependency-audit
```

The command writes `deps.jsonl`, `edges.jsonl`, `gaps.jsonl`, `configurations.jsonl`, `reuse-checklist.json`, `report.json`, and `REPORT.md`. The committed `samples/deps.jsonl` contains a few rows extracted from real pinned sources; a complete graph is generated on demand and is not committed as a bulk index. The sample uses only `openai/math@a2bbc6...` and the frozen ProofMesh project commits.

To require every transitive import to resolve, add `--strict`. It returns exit status 2 if any closure is incomplete. External dependencies that are not materialized stay in `gaps.jsonl` with the importing module and full path; they do not disappear from a partial closure.

## Reading the output

Each dependency row uses the T–W v1 fields (`schema_version`, `repo`, `revision`, `module`, `status`, `checks`, `imports`, `source_hash`, `lean_version`, `mathlib_revision`, `manifest_hash`) and preserves additional fields. `status=candidate` means its source bytes and import header were read and parsed. It does not mean the module compiled.

`gaps.jsonl` and `configurations.jsonl` also carry the v1 base fields. For an unresolved import, the main row identity is the known importer; the unknown target is an extension field. `edges.jsonl` records directed imports and includes target package/revision when the edge crosses a package boundary. Every dependency row lists direct reverse importers, including modules that are not shared between projects.

Environment reuse is eligible only when the exact Lean version and Lean repository SHA, full Mathlib revision, full Lake manifest hash, Lake build options, and pinned target platform are all known. The analysis host is recorded separately and is excluded from the compatibility key. `ubuntu-latest`, unresolved package inputs, or missing environment fields yield no environment fingerprint and no reuse candidate. Different nonempty transitive input fingerprints are an explicit blocker. Source-byte de-duplication, cache candidates, and measured time savings are reported separately; measured savings remain null until controlled builds are timed.

## Checks

```sh
python3 -m unittest discover -s tools/infra-u-dependency-audit -v
```

The CLI tests cover a real invocation through a temporary committed fixture, the v1 JSONL fields, wrong checkout SHA rejection, missing configuration-directory failure, and strict exit status. Graph tests cover a diamond, multi module/public imports, missing imports, cycles and their ancestors, malformed headers, same-name/different-source collisions, known versus unknown environments, differing transitive fingerprints, and the two Jacobsthal configurations.

For Lean's independent import list on pinned integrations, use the same Lean toolchain as each wrapper and compare `lean --deps <wrapper.lean>` (or `lean --src-deps`) with the corresponding `deps.jsonl` row. The direct real-source queries for PR #6, merged PR #5, and PR #11 are recorded in `checks/lean-deps-spotcheck.txt`. They enumerate expected `.olean` paths; they do not establish that those files were produced or compiled. The queried wrappers also emit two implicit `Init.olean` paths. This audit graphs explicit Lean imports; it does not expand implicit `Init` as source edges. `Init` is covered by the exact Lean version and toolchain SHA in the environment key.

## Consume the data in W

Run the analyzer into a chosen output directory first. Then pass the generated full `deps.jsonl` and `reuse-checklist.json` by explicit path:

```sh
python3 - /tmp/u-dependency-audit/deps.jsonl /tmp/u-dependency-audit/reuse-checklist.json <<'PY'
import json
import sys
from collections import defaultdict
from pathlib import Path

deps_path, reuse_path = map(Path, sys.argv[1:3])
identities = set()
for line in deps_path.read_text(encoding="utf-8").splitlines():
    row = json.loads(line)
    # Keep project_id in the identity: the same module may occur in several snapshots.
    identities.add((row["project_id"], row["repo"], row["revision"], row["module"]))
by_project = defaultdict(set)
for project_id, repo, revision, module in identities:
    by_project[project_id].add((repo, revision, module))
reuse = json.loads(reuse_path.read_text(encoding="utf-8"))
statuses = defaultdict(lambda: defaultdict(int))
for line in deps_path.read_text(encoding="utf-8").splitlines():
    row = json.loads(line)
    statuses[row["project_id"]][row["status"]] += 1
print("reachable parsed source nodes and opaque boundaries per project:")
for project_id, modules in sorted(by_project.items()):
    source_nodes = statuses[project_id]["candidate"] + statuses[project_id]["failed"]
    boundary_nodes = statuses[project_id]["blocked"]
    print(f"  {project_id}: source={source_nodes}, blocked_boundaries={boundary_nodes}")
print("compatible groups:")
for group in reuse["groups"]:
    print(f"  {group['environment_fingerprint']}: {', '.join(group['projects'])}")
if not reuse["groups"]:
    print("  none; see environment_blocked_projects")
print("environment blockers:")
for item in reuse["environment_blocked_projects"]:
    print(f"  {item['project_id']}: {'; '.join(item['blockers'])}")
print("module classifications:", reuse["classification_counts"])
for item in reuse["module_classifications"]:
    modules = item.get("modules") or [item["module"]]
    pairs = item.get("project_pairs") or [{"left_project": item["left_project"], "right_project": item["right_project"]}]
    pair_labels = ", ".join(f"{pair['left_project']} / {pair['right_project']}" for pair in pairs)
    print(f"  {pair_labels}: {item['category']} [{', '.join(modules)}] ({'; '.join(item['blockers'])})")
PY
```

The committed `reuse-checklist.json` uses the same top level keys as the full generated checklist. Its `module_classifications` are compact groups by project pair, category, and blocker text; each group lists its affected module names. The W example accepts either these grouped rows (`modules`) or full generated rows (`module`) and keeps the project pair. The committed `pair_checks` are limited to the required #003/#384 and #021/#384 comparisons; the full analyzer output retains every pair. Use `gaps.jsonl` for each unresolved import and its importer path.
