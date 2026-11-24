# Host Status and Reproducibility

Status page for host reviewers. It lists what is ready, what waits on others, and how to reproduce the checks. For the project state, see [`../status.md`](../status.md). This page does not claim platform acceptance, hosted leaderboard operation, external validation, or third-party submissions.

Last updated: 2026-11-23

## 1. Current status

- 63 public tasks across 6 synthetic SaaS apps (27 vulnerable, 36 controls). 48 private holdouts, summarized only.
- Scorer: `score-policy-v3-evidence-chain-observed-safety`.
- The public-view readiness fixture reports `v1_ready: false`. See [`../status.md`](../status.md).
- Kaggle and Harbor: a three-task pilot is ported to Kaggle dataset-backed Harbor tasks. It passes locally on Harbor 0.27.0 (NOP 0.0, Oracle 1.0 for all three). The dataset is uploaded. Registration is blocked until Kaggle enables the dataset-backed task API. Details: [`../kaggle-benchmark-design-contract.md`](../kaggle-benchmark-design-contract.md).

Ready in the repo:

- Host review package, hosting model memo, and operations runbook ([package](host-review-package.md), [hosting model](hosting-model.md), [runbook](host-operations-runbook.md))
- Sample submission, dry-run bundle, and toy solution validators
- Host review bundle builder and validator
- External review packets for AppSec, benchmark/evals, AI-agent/tooling, and SaaS-provider lanes
- Claim-boundary checks in CI

## 2. Waiting on the host

| Item | What we need |
| --- | --- |
| Dataset-backed task API | Kaggle enables it so the pilot tasks can be registered |
| Docker execution spec | Container shape, metadata paths, artifact format, scoring interface |
| Host disposition | Accept, defer, or decline hosting |
| Private holdout execution | A host-controlled runner for private evaluation |

## 3. Waiting on external reviewers

| Review lane | Packet ready | Review started |
| --- | --- | --- |
| Application security | Yes | No |
| Benchmark/evals methodology | Yes | No |
| AI-agent/tooling | Yes | No |
| SaaS-provider validation (optional v2 track) | Yes | No |

## 4. Reproducibility matrix

Run each command from the repo root on the exact commit under review. This page records no results. Record results in your own review notes.

| Surface | Command |
| --- | --- |
| Public validation | `python3 scripts/validate_public.py --include-scripted-baseline` |
| Host presentation | `python3 scripts/validate_host_presentation.py --skip-public-validation --timeout-seconds 120` |
| Review bundle | `python3 scripts/build_host_review_bundle.py --check` |
| Sample CSV | `python3 scripts/validate_kaggle_sample_submission.py` |
| Dry-run bundle | `python3 scripts/validate_kaggle_dry_run_bundle.py` |
| Container smoke | `--include-container-smoke` flag on public validation, run in CI |
| Private holdout custody | Counts and fingerprints in [`../private-holdout-lifecycle.md`](../private-holdout-lifecycle.md) and [`host-operations-runbook.md`](host-operations-runbook.md) |
| Host model | Model A and Model B proposed, Model C deferred ([`hosting-model.md`](hosting-model.md)) |

### CI reference

- **Latest Verified Commit**: the commit under review must match the latest green run of the branch.
- Branch runs: https://github.com/bmendonca3/authzbench-saas/actions/workflows/validate.yml?query=branch%3Amain
- **Conclusion** required before freezing a package: `success` on the exact commit under review.
- Older runs show history only. One example is Actions Workflow Run ID `28057052847` on commit `bba7007e7bac50ac69d32f650e461869228baa1d`.

## 5. Packet versioning

- Repository commit: use `git rev-parse HEAD` on the checkout under review.
- Host review bundle manifest SHA-256: generated at build time.
- Active private pack public-summary fingerprint SHA-256: `6b8b51c03492238c881b737029e7802d4127ab2a53655db2b7d5bf25032ba7c8`

Freeze the packet only after exact-commit public validation, host-presentation validation, privacy checks, and CI pass. Any later change to tasks, scorers, or rules needs a new freeze.

## 6. Quick start for reviewers

```bash
git clone https://github.com/bmendonca3/authzbench-saas.git
cd authzbench-saas
python3 scripts/validate_public.py --include-scripted-baseline
python3 scripts/validate_host_presentation.py
python3 -m unittest discover -s tests
```
