# Artifact folder

This folder holds the local, public-safe records for the AuthZBench-SaaS benchmark. It contains no private holdout bodies, raw private results, captures, or credentials. Claim wording lives in [docs/claims-and-evidence.md](../docs/claims-and-evidence.md).

## Run the public validation

From the repository root:

```bash
artifact/run-public-validation.sh
```

The script runs the public validation, the baseline registry and leaderboard submission checks, and a check that no private or raw paths are tracked. Its last line is:

```text
Artifact privacy check passed: no private/raw artifact paths are tracked.
```

To check the public readiness snapshot:

```bash
python3 scripts/validate_v1_readiness.py \
  --allow-incomplete \
  --public-view \
  --expected-output artifact/expected-output/v1-readiness-public-view.json
```

`--public-view` ignores private checkout state, so the result is the same in a clean clone. The fixture currently reports `v1_ready: false`, with 7 of 10 gates passed.

To check the paper tables:

```bash
python3 scripts/generate_paper_tables.py
git diff --exit-code -- paper/shared
```

## Contents

Documents and scripts:

| Entry | What it is |
| --- | --- |
| [install.md](install.md) | Local setup and prerequisites. |
| [run-bundle.md](run-bundle.md) | How to package and check submitted run evidence. |
| `run-public-validation.sh` | The public validation entry point above. |

Expected outputs and reproduction:

| Entry | What it is |
| --- | --- |
| `expected-output/` | Stable outputs that the public validation compares against, including the public readiness fixture. |
| `reproduction/` | Summary of a public reproduction run. |
| `baseline-variance-summary.json` | Baseline variance summary. Tracked model and tool-agent rows are historical and need a rerun before comparison. |
| `scored-cohort-contract.v1.json` | Pending contract for the scored task cohort. |

Tasks and quality:

| Entry | What it is |
| --- | --- |
| `task-taxonomy.json` | Vulnerability classes by app. |
| `task-oracle-audit.json` | Oracle audit of the 63 public tasks. |
| `task-quality-gate-contract.json` | Quality gates that new tasks must pass. |
| `v1-task-scale-roadmap.json` | Plan for task counts, including private holdout counts. |

Private holdouts (aggregates and procedures only):

| Entry | What it is |
| --- | --- |
| `private-holdout-active-public-summary.json`, `private-holdout-shadow-public-summary.json` | Count-level summaries of the active and shadow packs. |
| `private-holdout-operation-blocker.json` | What still blocks private holdout operation. |
| `private-holdout-operation-runbook.json` | Maintainer procedure for operating private packs. |
| `private-holdout-rotation-metadata.template.json` | Template for the ignored rotation metadata file `tasks_private/holdout/rotation-metadata.json`. |

Harbor:

| Entry | What it is |
| --- | --- |
| `harbor-adapter-contract.json`, `harbor-adapter-metadata.json`, `harbor-adapter-readiness-blockers.json` | The Harbor adapter contract, local metadata, and open blockers. |
| `harbor-adapter-metadata.template.json`, `harbor-parity-experiment.template.json` | Templates for future adapter metadata and parity rows. |
| `harbor-adapter-smoke.json`, `harbor-local-execution-smoke.json`, `harbor-parity-experiment.json` | Earlier local smoke and parity records. They are historical. |
| `harbor-dataset-public-smoke/`, `harbor-kaggle-public-pilot/` | Generated Harbor datasets. The pilot is three tasks, verified locally with Harbor 0.27.0. |
| `historical/` | Older Harbor parity aggregates. |

Hosted execution and release:

| Entry | What it is |
| --- | --- |
| `hosted-submission-execution-runbook.json`, `submission-runner-smoke.json`, `submission-runner-smoke.template.json` | Runbook, current blocker record, and template for the hosted or containerized submission smoke. |
| `v1-release-candidate-validation.json`, `v1-release-candidate-validation-runbook.json`, `v1-release-candidate-validation.template.json` | Release-candidate validation record, runbook, and template. |
| `v1-paper-readiness-runbook.json` | Procedure for the final report and IEEE scaffold refresh. |
| `external-blockers-issue-tracker.json` | External blockers, formatted for GitHub issues. |

Model diagnostics from 2026-07-12:

| Entry | What it is |
| --- | --- |
| `kiro-multimodel-blinded-public-diagnostic-2026-07-12.json` | Aggregate of a blinded multi-model diagnostic. Model labels are the requested ones, not verified backends. |
| `openai-codex-model-catalog-2026-07-12.json`, `openai-codex-model-effort-matrix-2026-07-12.json` | Codex model catalog and the 27-configuration model and effort matrix. |
| `openai-codex-credit-blocker-2026-07-12.json` | Preflight that failed on workspace credits before any model inference. |
| `openai-codex-hosted-diagnostic-2026-07-12.json` | Aggregate of the 27-configuration admission and attempted full run. One configuration finished all 63 tasks. |

Files named `*.template.json` are starting shapes only. The validators reject them if they are copied unchanged.

## Release smoke and release evidence

The CI submission smoke is a rehearsal and cannot satisfy the hosted-execution gate. Release evidence reruns it against the active private pack:

```bash
python3 scripts/containerized_submission_smoke.py \
  --private-pack tasks_private/holdout/<active-pack> \
  --output artifact/submission-runner-smoke.json \
  --benchmark-source-sha "$(git rev-parse HEAD)" \
  --private-pack-version <active-pack-version> \
  --execution-scope release_candidate
```

Strict readiness takes external release evidence:

```bash
python3 scripts/validate_v1_readiness.py \
  --release-evidence <external-json>
```

Copy `v1-release-candidate-validation.template.json` outside tracked Git and fill it in. The required fields are listed in `v1-release-candidate-validation-runbook.json`.
