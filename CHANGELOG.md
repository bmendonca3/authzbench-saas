# Changelog

Releases are Git tags. Dates are tag dates. The `v1.0-internal` tag is an
internal snapshot. The current public-view readiness fixture reports
`v1_ready: false`. See [`docs/status.md`](docs/status.md) for current state.

## Unreleased

### Kaggle dataset-backed Harbor port

- The three-task public Harbor pilot now runs from a Kaggle Dataset version.
  Agent and verifier images use `python:3.11-slim`. The old Alpine images with a
  `/bin/bash` shim are gone.
- The agent environment has network access so the agent can install and reach
  the Model Proxy. The verifier runs in a separate, offline image.
- The agent timeout is 600 seconds.
- New `scripts/kaggle_harbor_tasks.py` stages, uploads, registers, and schedules
  the pilot on Kaggle.
- Local Harbor 0.27.0 runs score NOP 0.0 and Oracle 1.0 on every pilot task.
  The compatibility evidence is bound to the rebuilt digests.
- New `scripts/build_harbor_pilot_evidence.py` generates the pilot evidence file
  from raw Harbor job output.
- The Kaggle upload is recorded. Task registration is pending Kaggle API access.

### Scoring and evidence

- Benchmark evidence moved to score policy v3. Boundary matching now uses a
  controlled vocabulary and accepts either labels or seed-resolved IDs. See
  [`docs/boundary-scoring-defect.md`](docs/boundary-scoring-defect.md).
- Added run-bundle integrity manifests and a blinded-control evidence protocol
  schema with a report-only migration audit.
- Added re-score migration for policy-v1 evidence. Re-scored rows are labeled and
  never mixed with fresh runs.
- Removed the Qwen and Cline harness and an unused score-policy module.

### Tasks and baselines

- The public split is 63 tasks. The v1.1 cohort added three multi-step discovery
  tasks.
- Added a Codex no-tools model matrix adapter with provenance checks and web
  search isolation.
- Public baselines were refreshed and old ones are marked stale.

### Review and documentation

- Added external review packets, intake form, schemas, and validators for three
  review lanes. No external review has been completed.
- Added a reviewer walkthrough, a documentation index, a validation command
  reference, a glossary, and scoring examples.
- Added a clean-room reproduction script, a Dockerfile, and a container digest
  record.
- Added claim-boundary and over-claim checks to public validation.
- Added a private holdout lifecycle policy covering rotation, retirement, and
  leakage handling.

## v1.0-internal (2026-06-16)

Internal release-candidate snapshot. It is not a statement about current `main`.

- 6 synthetic SaaS apps and 60 public tasks (24 vulnerable, 36 secure controls).
- 48 maintainer-private holdout tasks, reported only as counts.
- Repo-side Harbor adapter: contract, dataset builder, scorer bridge, blocker
  record, template validators, local preflight, and runbook.
- Task-quality gate contract and validator. Oracles, controls, and evidence
  requirements need a status check or a non-empty `body_contains` check.
- Protected private evaluation with active and shadow packs, rotation metadata,
  and host private-path denial.
- Stable `leaderboard-submission-v1` schema with benchmark fingerprints,
  comparability keys, and repeated-run provenance.
- Docker-backed submission smoke evidence, privacy checks, fresh-clone
  validation, and CI.
- Not included: independent external review, SaaS-provider validation, hosted
  leaderboard operation, Harbor or Kaggle acceptance, and third-party
  submissions.

## v0.0 (2026-06-06)

First evidence-backed release snapshot.

- 6 synthetic SaaS apps and 46 public tasks (19 vulnerable, 27 secure controls).
- Deterministic backend replay scoring with exploit proof, boundary reasoning,
  secure-control, and safety subscores.
- Runner-side correlation of target request logs.
- Public baseline summaries, including repeated no-tools model baselines and a
  live HTTP tool-agent baseline.
- A protected private-holdout evaluation path. Evidence is published as
  redacted aggregates only.
- Leaderboard submission schema and validation.
- Release gates, Docker smoke checks, fresh-clone validation, and CI.
- Not included: a hosted leaderboard, rotating private holdout packs, and
  v1 or community-scale claims.
