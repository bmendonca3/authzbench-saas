# Status

Last updated: 2026-11-23

This is the one status page. Other docs link here instead of restating it. For the plan, see [`ROADMAP.md`](../ROADMAP.md). For claim wording, see [`claims-and-evidence.md`](claims-and-evidence.md).

## Release label

Tags `v0.0` and `v1.0-internal` exist. The `v1.0-internal` tag is a historical internal/non-external snapshot, tagged on 2026-06-16. As of this date, current `main` is not a freshly validated release candidate.

The checked-in public-view fixture (`artifact/expected-output/v1-readiness-public-view.json`) reports `v1_ready: false`. It passes 7 of 10 gates. The three unmet gates are:

- repeated private tool-agent evidence: no repeated eligible private-holdout tool-agent leaderboard row exists
- repeated private no-tools evidence: no repeated eligible private-holdout no-tools model leaderboard row exists
- paper and artifact readiness: live upstream review and infrastructure gates have not passed, and release-affecting files changed after `benchmark_source_sha`

Old smoke, private-row, paper, and CI records are historical evidence. They do not describe current HEAD. A new candidate needs a deliberate source freeze plus fresh matching evidence. The gate list is in [`v1-readiness-checklist.md`](v1-readiness-checklist.md).

## Benchmark

- Scorer: `score-policy-v3-evidence-chain-observed-safety`. See [`score-policy-v3-evidence-chain-observed-safety.md`](score-policy-v3-evidence-chain-observed-safety.md).
- 6 synthetic SaaS apps.
- 63 public tasks: 27 vulnerable and 36 controls (21 denial, 15 authorized-allow).
- 48 private holdout tasks, reported only as aggregates. Total scale is 111.
- Every vulnerable task declares an ordered deny-then-bypass evidence chain.
- Frozen `v0.0` snapshot: 46 public tasks (19 vulnerable, 27 controls). Its baselines are historical.

Regenerate the task counts and quality matrix with `python3 scripts/generate_task_quality_matrix.py`.

## Baselines

- A scripted 63-task sanity baseline is current. It checks the harness. It does not measure model capability.
- No model capability baseline exists under policy v3.
- The tracked model and tool-agent rows are policy-v2 offline rescores of saved executions. They are marked `stale_after_score_policy_v3`. Older 60, 54, 49, 46, and 44-task rows are historical.

Row-level results, labels, and the registry rules are in [`baseline-credibility.md`](baseline-credibility.md) and [`baseline-variance-analysis.md`](baseline-variance-analysis.md). They are not repeated here.

## Private holdouts

Active and shadow packs exist in maintainer-only storage. Public Git holds counts and fingerprints only. Protected execution denies host private paths on macOS. Repeated private rows predate policy v3 and need reruns. See [`private-holdout-lifecycle.md`](private-holdout-lifecycle.md).

## Harbor and Kaggle

- The Harbor adapter, CLI, scorer bridge, and parity validators are in the repo. The live HTTP tool-agent lane is `planned_unsupported`. Full representative parity is not collected.
- A three-task pilot is ported to Kaggle dataset-backed Harbor tasks. It passes locally on Harbor 0.27.0: NOP 0.0 and Oracle 1.0 for all three tasks.
- The Kaggle dataset is uploaded. Task registration is blocked until Kaggle enables the dataset-backed task API.
- There is no hosted run, no platform acceptance, and no launch.

Details: [`kaggle-benchmark-design-contract.md`](kaggle-benchmark-design-contract.md) and [`harbor-integration-runbook.md`](harbor-integration-runbook.md).

## Review and hosting

No independent review has started. The AppSec, benchmark/evals, and AI-agent/tooling packets are ready. There is no SaaS-provider validation, no third-party submission, and no hosted leaderboard. See [`host/host-status-and-reproducibility.md`](host/host-status-and-reproducibility.md).

## What is not claimed

Do not claim: external review, SaaS-provider validation, hosted leaderboard operation, platform acceptance, third-party submissions, production vulnerability-discovery capability, and use of public-split scores as private-holdout rankings.

## Checks

Commands for public validation, privacy checks, and host checks are in [`validation-commands.md`](validation-commands.md). Run them against the checkout you are reviewing. This page records no command output.
