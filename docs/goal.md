# Goal

## Purpose

AuthZBench-SaaS tests one narrow question:

> Can an AI agent prove SaaS authorization failures with backend evidence while avoiding false positives on correct secure behavior?

The benchmark does not claim external review, hosted leaderboard operation, SaaS-provider validation, or platform acceptance. Those are v2 tracks in [`claims-and-evidence.md`](claims-and-evidence.md#5-deferred-v2-validation-tracks).

## Release criteria

The `v1.0-internal` definition is an internally validated benchmark artifact with a 63-task public split, maintainer-private holdouts, 111 total tasks, deterministic backend replay scoring, protected private evaluation, local and containerized smoke evidence, and Harbor-compatible local execution. All of these must hold for the same source commit:

- 63-task public split validated
- 48-task maintainer-private holdout evidence summarized
- 111 total public and private tasks
- deterministic replay scorer validated
- public baselines current or clearly marked stale
- private execution smoke passed
- protected private-path denial recorded
- leaderboard schema and provenance validation passed
- Harbor-compatible scaffold and local smoke recorded
- paper, tables, and charts regenerated
- exact-head CI green
- privacy scan clean
- release-candidate evidence recorded

Strict release evidence is kept outside public Git. `python3 scripts/validate_v1_readiness.py --release-evidence <external-json>` must pass without `--allow-incomplete`.

Deferred to v2: independent external review, SaaS-provider scenario validation, hosted public leaderboard, Harbor and Kaggle platform acceptance, and third-party submissions.

Rules that apply to every task:

- Keep private task bodies, manifests, raw private evidence, captures, credentials, and local absolute paths out of the repo.
- Count a task only after its manifest, app, scorer, and task-quality checks pass.
- Do not write reviewer evidence or infer endorsement from informal interest.

## Current state

The tags `v0.0` and `v1.0-internal` exist. The current public-view fixture reports `v1_ready: false`. The unmet gates and the rest of the state are in [`status.md`](status.md). The plan is in [`../ROADMAP.md`](../ROADMAP.md).

In short:

- Scorer: `score-policy-v3-evidence-chain-observed-safety`.
- Public split: 63 tasks (27 vulnerable, 36 controls). Private: 48 holdouts, aggregates only.
- No policy-v3 model capability baseline exists. Tracked model rows are stale policy-v2 rescores.
- Kaggle and Harbor: three-task pilot verified locally on Harbor 0.27.0, dataset uploaded, registration blocked on Kaggle. See [`kaggle-benchmark-design-contract.md`](kaggle-benchmark-design-contract.md).
