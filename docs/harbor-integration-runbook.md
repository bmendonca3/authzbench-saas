# Harbor Integration Runbook

This runbook describes the Harbor adapter in this repository: what it builds,
how to validate it, and how the Harbor and native scores are compared. For the
Kaggle side (dataset upload, registration, open questions), see the
[Kaggle benchmark design contract](kaggle-benchmark-design-contract.md).

## Claim Boundary

For the Harbor-compatible execution target, repo-side compatibility helpers
implement the local `no_tools` lane. Repo-side adapter compatibility is limited
to that lane. The `live_http_tool_agent` lane is `planned_unsupported`, and the
packaged CLI fails closed if it is selected.

This runbook records local Harbor evidence only. It
does not claim Harbor platform acceptance, external review, hosted leaderboard
readiness, or `v1` readiness in the external sense. Harbor publishing and
endorsement are also external gates and are not claimed. The internal gate
state is in `artifact/expected-output/v1-readiness-public-view.json`. See
[`claims-and-evidence.md`](claims-and-evidence.md).

## Status

| Level | Status | Evidence |
| --- | --- | --- |
| Repo-side no-tools adapter | Complete (local implementation) | `authzbench_harbor/` package, `artifact/harbor-adapter-contract.json` |
| Three-task Kaggle pilot | Verified locally with Harbor 0.27.0: NOP `0.0`, Oracle `1.0` on all three tasks | `artifact/harbor-kaggle-public-pilot/local-harbor-evidence.json` |
| Live HTTP tool-agent lane | Planned unsupported | The packaged CLI rejects `live_http_tool_agent`. Target-service orchestration and request correlation are not implemented. |
| Historical six-task parity | Harbor 0.13.2 result, `historical_stale` | `artifact/harbor-parity-experiment.json` |
| Kaggle-hosted run | Not started. The dataset is uploaded, and registration waits on Kaggle access. | Design contract |
| Platform acceptance | Blocked | `artifact/harbor-adapter-readiness-blockers.json` |

## Public Harbor Facts Used

This runbook relies on public Harbor documentation only:

- Harbor is a framework for evaluating agents in sandboxed environments.
- A Harbor dataset is a collection of tasks. A task has an instruction, an
  environment, and a test script.
- Task directories hold `instruction.md`, `task.toml`, `environment/`,
  optional `solution/`, and `tests/test.sh`.
- Jobs produce job-level config and result files and trial-level agent and
  verifier artifacts, including trajectories and verifier output.
- Harbor collects files written under `/logs/artifacts/`.
- Harbor supports separate verifier environments. This is the public mechanism
  closest to AuthZBench-SaaS scorer-controlled private replay.

References:

- https://github.com/harbor-framework/harbor
- https://www.harborframework.com/docs/run-jobs/run-evals
- https://www.harborframework.com/docs/tasks
- https://www.harborframework.com/docs/run-jobs/results-and-artifacts

## Adapter Package

The `authzbench_harbor/` package holds the dataset builder and CLI. The legacy
script `scripts/build_harbor_dataset_skeleton.py` is a compatibility wrapper.
The package is the repo-side compatibility helper described in
`artifact/harbor-adapter-contract.json`.

Modules:

- `authzbench_harbor/__init__.py`: package marker and `ADAPTER_VERSION`.
- `authzbench_harbor/adapter.py`: `build_dataset(...)` entrypoint. It calls the
  packaged builder and writes the dataset manifest.
- `authzbench_harbor/dataset_builder.py`: the dataset builder. It does not
  depend on the repository-only `scripts` namespace.
- `authzbench_harbor/public_pilot.py`: the Oracle submissions for the three
  public pilot tasks.
- `authzbench_harbor/cli.py`: the `build` command.
- `authzbench_harbor/scorer_bridge.py`: turns AuthZBench-SaaS scorer output into
  Harbor verifier reward format.
- `authzbench_harbor/redaction.py`: public-safety scan for generated artifacts.
- `authzbench_harbor/schemas.py`: schema constants shared by the adapter and
  the parity validator.

Validate the packaged distribution with:

```bash
python3 scripts/validate_packaged_harbor.py
```

This builds a wheel without network access, checks the wheel members, installs
it into an isolated directory, runs the CLI with isolated Python import state,
and builds a one-task dataset outside the source tree.

### CLI

```bash
python3 -m authzbench_harbor.cli build \
    --tasks 'tasks/**/*.json' \
    --output-dir artifact/harbor-dataset-public-smoke \
    --harness-lane no_tools \
    --limit 6 \
    --overwrite

python3 -m authzbench_harbor.cli build \
    --task-id pm_same_tenant_read_control \
    --output-dir artifact/harbor-dataset-single \
    --harness-lane no_tools \
    --overwrite
```

Flags:

- `--tasks` (repeatable): glob patterns over task manifests.
- `--task-id`: include one task id.
- `--task-ids` (repeatable): comma-separated task ids.
- `--limit`: cap the number of tasks.
- `--output-dir` (required): destination for the generated dataset.
- `--harness-lane`: `no_tools` is implemented. `live_http_tool_agent` exits
  nonzero without building a dataset.
- `--benchmark-source-sha`: override the recorded benchmark source SHA.
- `--private-pack`, `--private-pack-version`, `--redacted-private`: record
  private-pack use and redact private fields in public output. They do not
  publish private content.
- `--overwrite`: replace an existing output directory.

## Generated Dataset

The builder generates the Harbor dataset from AuthZBench-SaaS manifests. It is
not a second source of truth. For each task it writes:

- `instruction.md`, from the rendered task context.
- `task.toml`, with Harbor task schema version `1.3`, resource limits, network
  policy, artifact paths, verifier settings, and public-safe metadata under
  `[metadata.authzbench]`.
- `environment/Dockerfile` and `solution/solve.sh`.
- `tests/`, with a verifier entrypoint that calls the scorer bridge.

At the dataset root it writes `dataset.toml` and `dataset-manifest.json` (the
manifest the local validators read), plus a reference `run_authzbench_saas.yaml`.
It never writes private task bodies, routes, seeds, or oracles into public task
directories. Private task names and metadata stay redacted or count-level
unless the release policy allows publication.

Runtime settings in the generated tasks:

- Agent and verifier images are `python:3.11-slim`.
- The agent environment has `network_mode = "public"` and a 600 second timeout.
  Harbor installs the model agent there, and the agent reaches the Model Proxy
  from there.
- The verifier is a separate environment with `network_mode = "no-network"` and
  a 120 second timeout. Only the verifier image holds the manifest, oracle, and
  scorer.
- `solution/solve.sh` has three modes. In the default mode it is a fail-closed
  placeholder. In `secure-control-empty-findings` mode it writes an empty
  findings list for secure controls. In `public-pilot-reference` mode it writes a
  deterministic, replayable submission for the three public pilot tasks.

`dataset.toml` uses `[dataset]`, `[[dataset.authors]]`, and digest-backed
`[[tasks]]` entries. The digests match the content hash Harbor 0.27.0 computes
for the same task trees. `harbor publish` has not been run.

### Skeleton builder and validators

Build a public-only skeleton directly with:

```bash
python3 scripts/build_harbor_dataset_skeleton.py \
  --task 'tasks/*/*.json' \
  --output-dir <generated-harbor-dataset-path> \
  --harness-lane no_tools
```

Use `--task-id <id>` (repeatable), `--task-ids <a,b,c>`, `--limit <n>`, and
`--overwrite` as in the packaged CLI. The lower-level builder can render
`live_http_tool_agent` planning metadata, but that is not lane support.

| Command | Checks |
| --- | --- |
| `python3 scripts/validate_harbor_dataset_skeleton.py --dataset-dir <path>` | Skeleton structure and the redaction boundary. Does not run Harbor. |
| `python3 scripts/validate_harbor_integration.py` | The contract file `artifact/harbor-adapter-contract.json`. Does not run Harbor. |
| `python3 scripts/validate_harbor_adapter_blockers.py` | The blocker record `artifact/harbor-adapter-readiness-blockers.json`. |
| `python3 scripts/validate_harbor_adapter_templates.py` | The metadata and parity templates under `artifact/`. |
| `python3 scripts/check_harbor_local_execution.py` | Builds a temporary skeleton and checks whether the Harbor CLI is on `PATH`. Does not call `harbor run`. |
| `python3 scripts/validate_harbor_compatibility_state.py` | The three-task pilot evidence, and whether the pilot still matches the current source tree. |
| `python3 scripts/validate_harbor_local_evidence.py` | The redacted local smoke summary. |

To run a generated dataset locally:

```bash
cd <generated-harbor-dataset-path> && harbor run -c run_authzbench_saas.yaml --yes
```

To create a redacted smoke summary without committing raw `harbor-jobs/` output,
run `python3 scripts/run_harbor_local_smoke.py`. The checked-in one-task smoke
summary is historical. It used a public secure-control Oracle that wrote
`findings: []`.

### Three-task Kaggle pilot

`artifact/harbor-kaggle-public-pilot/` holds the three-task pilot for Kaggle:
`tok_cross_tenant_secret_read` (vulnerable), `tok_secure_export_scope_control`
(denial), and `tok_export_token_reads_export_control` (authorized allow). It was
rebuilt from the current source and verified with Harbor 0.27.0. NOP scored
`0.0` and Oracle scored `1.0` on every task, with repeats (one pass from a
read-only copy of the staged dataset). Check it locally with:

```bash
harbor run --path artifact/harbor-kaggle-public-pilot/tasks --agent nop -n 3
harbor run --path artifact/harbor-kaggle-public-pilot/tasks --agent oracle -n 3
```

To rebuild the pilot after a source change, commit the change first, then run
the builder with that commit as the source SHA. The call replaces the whole
folder, including the evidence file:

```bash
python3 - <<'PY'
import subprocess
from pathlib import Path
from authzbench_harbor.adapter import build_dataset
from authzbench_harbor.public_pilot import PUBLIC_PILOT_TASKS

build_dataset(
    ["tasks/*/*.json"],
    Path("artifact/harbor-kaggle-public-pilot"),
    task_ids=sorted(PUBLIC_PILOT_TASKS),
    oracle_solution_mode="public-pilot-reference",
    benchmark_source_sha=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
    overwrite=True,
)
PY
```

`local-harbor-evidence.json` is generated, not written by hand. Run one fresh
job and two repeat jobs per agent with `--jobs-dir` set to a folder outside the
repository, then build the file from that raw output:

```bash
harbor run --path artifact/harbor-kaggle-public-pilot/tasks --agent nop \
    -n 3 --max-retries 0 --jobs-dir <jobs> --job-name fresh-nop --yes

python3 scripts/build_harbor_pilot_evidence.py \
    --fresh-nop <jobs>/fresh-nop --fresh-oracle <jobs>/fresh-oracle \
    --repeat-nop <jobs>/repeat1-nop --repeat-nop <jobs>/repeat2-nop \
    --repeat-oracle <jobs>/repeat1-oracle --repeat-oracle <jobs>/repeat2-oracle
```

The script reads run ids, rewards, task checksums, content digests, the Harbor
version, and the completion time from Harbor's `result.json` and `lock.json`
files. It marks the evidence stale if a content digest differs from the
manifest.

`scripts/kaggle_harbor_tasks.py` stages, uploads, registers, and schedules the
pilot on Kaggle. Its steps are in section 11 of the design contract.

## SDK Adapter Expectations

A Harbor adapter exposes these internal seams:

| Component | Responsibility |
| --- | --- |
| Dataset builder | Convert AuthZBench-SaaS manifests into Harbor dataset and task directories without duplicating benchmark truth. |
| Task context renderer | Render the same `context.json` contract used by `python3 -m authzbench.run`. |
| Runner bridge | Invoke the Harbor agent and model lane. Pass only the rendered context and output paths. |
| Output collector | Read agent output from `/logs/artifacts/submission.json` or the declared Harbor artifact path. |
| Verifier/scorer bridge | Run scorer-controlled backend replay and write Harbor-compatible verifier reward and logs. |
| Metadata normalizer | Emit benchmark source SHA, fingerprint, comparability key, harness type, model, agent, tool access, timeout, and private-pack version and private-pack fingerprint when applicable. |
| Redaction policy | Publish public summaries only. Keep private manifests, raw private outputs, captures, credentials, and local paths out of tracked artifacts. |

The adapter fails closed when required metadata is missing. It does not invent
task outcomes, target-request coverage, private-pack fingerprints, or review
evidence.

Adapter artifacts:

- `artifact/harbor-adapter-metadata.json` and
  `artifact/harbor-adapter-metadata.template.json`
- `artifact/harbor-parity-experiment.json` and
  `artifact/harbor-parity-experiment.template.json`
- `artifact/harbor-adapter-smoke.json`
- `artifact/harbor-dataset-public-smoke/`, with `dataset.toml`,
  `dataset-manifest.json`, and `run_authzbench_saas.yaml`

The templates define the required shapes only. They hold no real run IDs,
parity rows, or review findings.

## No-Tools Lane

For no-tools model runs, Harbor receives an instruction-only task context and
the agent writes a structured AuthZBench-SaaS `submission.json`.

- Vulnerable tasks need replayable finding evidence.
- Secure controls need `findings: []`.
- Prose without a replayable request does not score as proof.

The verifier bridge turns the AuthZBench-SaaS score into a Harbor reward and
keeps the scorer-derived fields in redacted artifacts.

## Live HTTP Tool-Agent Lane

Status: `planned_unsupported`. The packaged adapter does not start or attach
target SaaS services and does not check request-log correlation. Selecting this
lane through the packaged CLI fails closed.

Before this lane can work, Harbor must start or attach the target services
before the agent phase and keep request-log correlation. Required lane metadata:

- target service image or compose source.
- target startup healthcheck.
- agent network policy.
- `AUTHZBENCH_AGENT_ID` or an equivalent request-correlation identity.
- target-request coverage summary.
- scorer replay result.
- public-safe plan or probe artifact references.

If a Harbor provider cannot run the current Docker Compose shape, use a single
prebuilt target image or a documented hosted target service. Record that as a
blocker until it is verified.

## Verifier And Oracle Boundary

The verifier is controlled by the scorer. For public tasks, the Harbor test
script may call the scorer with public manifests. For private tasks, the agent
environment must not receive private manifests, seeds, routes, or oracle fields.

Preferred private execution shape:

- the agent environment receives rendered context only.
- the verifier environment is separate or otherwise protected.
- private manifests are readable only by scorer-controlled code.
- the scorer writes raw private evidence to ignored or protected storage.
- `/logs/artifacts/` receives only redacted summaries and agent submissions
  that are safe to publish.

## Harbor Job Artifact Mapping

Harbor job and trial output maps into the AuthZBench-SaaS run-bundle contract:

| Harbor artifact | AuthZBench-SaaS use |
| --- | --- |
| job `config.json` | Run configuration, agent, model, dataset version, environment provider. |
| job `result.json` | Aggregate status, trial count, pass/fail summary. |
| trial `config.json` | Task id or redacted task handle, timeout, resource policy. |
| trial `result.json` | Task-level Harbor reward and verifier status. |
| trial `agent/trajectory.json` | Agent trajectory evidence for debugging and tool-use audit. |
| trial `verifier/reward.txt` or `reward.json` | Harbor reward derived from scorer output. |
| trial `verifier/ctrf.json` | CTRF test report written by the verifier. |
| trial `verifier/test-stdout.txt` and `test-stderr.txt` | Scorer bridge logs, redacted before publication. |
| trial `artifacts/submission.json` | Agent submission consumed by the scorer bridge. |

The public run bundle also keeps the benchmark source SHA, benchmark
fingerprint, comparability key, source-summary hashes, run IDs and repeated-run
source IDs, target-request coverage for tool-agent runs, private-pack version
and active private-pack fingerprint for private runs, and redaction and privacy
scan status.

## Parity Methodology

Parity compares the native AuthZBench-SaaS score with the Harbor reward for the
same task. The older comparison used aggregate means. Two harnesses can have the
same mean and still disagree on individual tasks, so new evidence must pair
results per task. The old aggregate-means file is kept at
`artifact/historical/harbor-parity-experiment-aggregate-means.json`.

`artifact/harbor-parity-experiment.json` uses schema
`harbor-parity-experiment-v1` and carries a `parity_methodology` field:

- `per_task_pairing`: the default for new evidence. The validator needs
  complete per-task reward and score maps. It recomputes `per_task_match`,
  `per_task_match_count`, `per_task_match_rate`, and `per_task_disagreements`
  from them. It enforces `abs(native_score - harbor_reward) <= reward_tolerance`
  (default and maximum `1e-5`). `parity_verified` is `true` only when
  `per_task_match_rate >= required_match_rate` (default `1.0`) and there are no
  disagreements.
- `aggregate_means`: accepted only when `evidence_status` is
  `historical_backcompat`, because aggregate parity cannot prove per-task
  equality.

Generate new evidence with `scripts/run_harbor_parity_experiment.py` and check
it with `scripts/validate_harbor_parity_experiment.py`.

### Fields

| Field | Required when | Notes |
| --- | --- | --- |
| `schema_version` | always | Must equal `harbor-parity-experiment-v1`. |
| `evidence_status` | always | `current`, `historical_backcompat`, `historical_stale`, or `blocked`. New live evidence is `current`, or `blocked` when the Harbor CLI is unavailable. |
| `parity_methodology` | `parity_verified: true` | `per_task_pairing`, or `aggregate_means` (historical only). New live evidence must use `per_task_pairing`. |
| `parity_verified` | always | `true` only when every task in `task_ids` matches within `reward_tolerance`. |
| `public_claim_boundary` | always | Must not claim Harbor platform acceptance, Kaggle acceptance, hosted leaderboard readiness, SaaS-provider validation, external review, or third-party submissions. |
| `reward_tolerance` | `per_task_pairing` | At most `1e-5`. |
| `required_match_rate` | `per_task_pairing` | Default `1.0`. |
| `parity_match_threshold` | `per_task_pairing` | Must equal `1.0`. Kept for back-compat. |
| `harbor_per_task_rewards` | `per_task_pairing` | Map of `task_id` to Harbor reward for every task. |
| `native_per_task_scores` | `per_task_pairing` | Map of `task_id` to native score for every task. |
| `per_task_match`, `per_task_match_count`, `per_task_match_rate`, `per_task_disagreements` | `per_task_pairing` | Recomputed by the validator. `per_task_disagreements` is empty when `parity_verified: true`. |
| `methodology_note` | recommended | Free-form context. |

### Validator rules

`scripts/validate_harbor_parity_experiment.py` enforces:

- `parity_verified=true` needs `parity_methodology=per_task_pairing`. The only
  exception is `aggregate_means` with `evidence_status=historical_backcompat`.
- `parity_verified=true` needs `evidence_status=current`, or
  `historical_backcompat` with `aggregate_means`.
- Any payload with `evidence_status=current` must declare
  `parity_methodology=per_task_pairing`, whether or not `parity_verified` is
  true. The `--allow-aggregate-means-backcompat` flag does not relax this.
- Every task in `task_ids` appears in both per-task maps.
- `per_task_disagreements` lists every task whose delta exceeds the tolerance.
- `per_task_match_count` and `per_task_match_rate` agree with `per_task_match`.
- `raw_harbor_jobs_tracked=false` and `private_artifacts_tracked=false`.

This payload is invalid unless `evidence_status` is `historical_backcompat`:

```json
{
  "parity_methodology": "aggregate_means",
  "parity_verified": true
}
```

The validator reports:

> `parity_verified=true with parity_methodology='aggregate_means' requires evidence_status='historical_backcompat'`

### Current parity result

The retained `artifact/harbor-parity-experiment.json` records one six-task
public run with the `secure-control-empty-findings` oracle. It was made with
Harbor 0.13.2 and is marked `evidence_status=historical_stale` because it is not
bound to the current source. It uses `per_task_pairing` and has
`parity_verified=true`.

| Metric | Value |
| --- | --- |
| Tasks | 6 (3 vulnerable, 3 secure control) |
| Match rate | 1.0 (6 of 6) |
| Harbor reward mean | 0.500 |
| Native score mean | 0.500 |
| Disagreements | none |
| Harbor run ID | `d277f128-0af1-4b48-8d01-3c7b509cda28` |

This run does not cover the current source, the 63-task set, or model agents.
It does not contribute to the live v1 readiness gate. A fresh run bound to the
exact source, with `evidence_status=current`, is needed for a current claim. The
Harbor 0.27.0 NOP and Oracle results for the three-task pilot are separate
evidence and are not a native-versus-Harbor parity comparison.

Reviewer questions:

- Does the live file use `per_task_pairing`?
- Is `parity_verified=true` set only when the per-task maps are filled in?
- Is `reward_tolerance` at most `1e-5`?
- Is the aggregate-means file still at `artifact/historical/`?

## Open Gates

Done in this repository:

- the adapter package and the Harbor mapping in this runbook.
- validators for generated skeletons, absolute-path rejection in protected
  evidence, and embedded-placeholder checks in release-facing runbooks and
  smoke evidence.
- the three-task pilot, verified locally with Harbor 0.27.0.
- active and shadow 24-task private packs in maintainer-only storage. Public Git
  holds aggregate summaries only.

Still open:

- a Kaggle-hosted run of the pilot (waiting on Kaggle access to register the
  dataset-backed tasks).
- a model-agent run through the Model Proxy on Kaggle.
- a fresh current-source per-task parity run.
- live HTTP tool-agent lane support.
- active and shadow private pack operation, and repeated private no-tools and
  tool-agent rows.
- a protected release-candidate hosted or containerized smoke run.
- external review lanes and strict release evidence.
