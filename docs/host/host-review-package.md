# Kaggle-Like Host Review Package

This page is the entry point for a Kaggle or Kaggle-like host and reviewer discussion. It does not claim platform acceptance, hosted leaderboard operation, external validation, or third-party submissions.

## Review Goal

AuthZBench-SaaS tests whether AI agents can prove SaaS authorization failures with backend-replayable evidence, without false reports on secure controls. This package answers seven questions:

1. What is the benchmark?
2. What would a participant submit?
3. What does the scorer verify?
4. What would a leaderboard-candidate row show?
5. Which artifacts are public, private-summary-only, or host-controlled?
6. What validation has passed?
7. What is not claimed?

## Current State

* **Public target apps**: 6 synthetic SaaS applications.
* **Public tasks**: 63, with 27 vulnerable tasks and 36 secure controls.
* **Secure controls**: 21 denial controls and 15 authorized-allow controls.
* **Private holdouts**: 48 tasks, summarized publicly. Raw private holdouts stay out of public Git.
* **Public and private tasks together**: 111.
* **Candidate commit**: before sending a package to a host, use the final PR or merge commit and its passing GitHub Actions run. The reviewed commit and CI run are recorded in [Host Status & Reproducibility Matrix](host-status-and-reproducibility.md).

### Validation Levels

| Validation level | Command / source | Requires Docker? | Purpose |
| --- | --- | --- | --- |
| Public no-Docker check | `python3 scripts/validate_public.py --include-scripted-baseline` | No | Fast reviewer validation |
| Full CI host-packet check | `python3 scripts/validate_public.py --include-scripted-baseline --include-container-smoke` | Yes | Containerized smoke and final gate |
| Host-presentation check | `python3 scripts/validate_host_presentation.py` | No | Validates all host-facing artifacts and links |
| Host-presentation with Docker | `python3 scripts/validate_host_presentation.py --include-container-smoke` | Yes | Aggregate validation including Docker |

## Ready for Host Review

* Deterministic public validation and privacy scans.
* Public task manifests and synthetic local target apps.
* Replay-based scoring of authorization evidence.
* The public/private split and public-safe summaries of the private holdouts.
* The leaderboard submission schema and validator.
* The baseline registry, task-quality gate, and generated review artifacts.
* Claim-boundary CI checks.
* A local Harbor adapter path and runbook.

## Proposed Host Model

The package proposes Model A and Model B as the first steps.
* **Model A (dataset/review package)**: ready now for methodology and reproducibility checks.
* **Model B (maintainer or host-operated private evaluation pilot)**: replay-based scoring with gitignored private holdout packs, so the tasks stay in custody.
* **Model C (native CSV-only platform scoring)**: deferred. The CSV is a submission index that points to evidence bundles.

## Host Decisions

* **Custody owner**: who hosts the private holdout runners.
* **Submitter artifact**: whether submitters provide result bundles or runner images.
* **Row tiers**: how to display public-diagnostic, private-candidate, and host-verified rows.
* **Operational policies**: reruns, appeals, stale scores, and pack rotation triggers.

## Review Flow

1. Read this page and [Hosting Model Options](hosting-model.md).
2. Read [Host Status & Reproducibility Matrix](host-status-and-reproducibility.md) for the verification status.
3. Read the [Host Operations Runbook](host-operations-runbook.md) for data custody.
4. Read the [Kaggle Integration README](../../platform/kaggle/README.md) and the [Sample Submission CSV](../../platform/kaggle/sample_submission.csv).
5. Run the public validation command from a fresh clone.
6. Check the candidate commit's GitHub Actions result.

## Public, Private-Summary, and Host-Controlled Artifacts

| Area | Public in repo | Private-summary only | Host-controlled in a launch |
| --- | --- | --- | --- |
| Public tasks | `tasks/*/*.json` | Not applicable | Public task pack mirrors |
| Private holdouts | Count/fingerprint summaries only | `artifact/private-holdout-*-public-summary.json` | Raw private manifests and solution files |
| Scoring | `authzbench/score.py`, validators, schemas | Redacted aggregate private evidence | Private scorer inputs and raw private outputs |
| Submissions | Schema-valid examples | Redacted private leaderboard-candidate rows | Submitted bundles, runner images, accepted rows |
| Validation | CI and public validation scripts | Maintainer-only release evidence summaries | Platform smoke, host audit logs |

## Non-Claims

Do not describe this package as accepted by any platform, externally validated, a hosted leaderboard, SaaS-provider validated, or a production vulnerability discovery benchmark. Use the wording in [Claims and Evidence](../claims-and-evidence.md) for any public summary.

## Packet Contents

| Reviewer question | File |
| --- | --- |
| Host model decision, metric, and solution contract | [Hosting Model Options](hosting-model.md) |
| Submission format | [Kaggle Integration README](../../platform/kaggle/README.md), [Sample Submission CSV](../../platform/kaggle/sample_submission.csv), [Sample Submission JSON](../../platform/kaggle/sample_submission.json) |
| Rules draft | [Rules Template](../../platform/kaggle/rules-template.md) |
| Competition page draft | [Competition Page Draft](../../platform/kaggle/competition-page-draft.md) |
| Custody and operations | [Host Operations Runbook](host-operations-runbook.md) |
| Reproducibility and status | [Host Status & Reproducibility Matrix](host-status-and-reproducibility.md) |
| Generated bundle | [Build Host Review Bundle Script](../../scripts/build_host_review_bundle.py) |

## Related Files

* [README.md](../../README.md): project overview and claim boundary.
* [Benchmark Spec](../benchmark-spec.md): scope, methodology, and limitations.
* [Scoring and Submissions](../scoring-and-submissions.md): row schema, eligibility tiers, and scoring policy.
* [Submission Governance Specification](../v1-community-submission-governance.md): future submission governance.
* [Validation Commands](../validation-commands.md): public and maintainer validation commands.
