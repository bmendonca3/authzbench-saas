# Kaggle-Like Host FAQ

## Is this a live Kaggle competition today?
No. This repository packages a host-review candidate for a proposed benchmark discussion. There is no live competition and no hosted leaderboard.

## Is this Kaggle accepted or endorsed?
No. The project does not claim platform acceptance, platform endorsement, hosted leaderboard operation, or external validation. "Kaggle-like" describes the format of the proposed review packet.

## Why not just submit labels in a CSV?
Because AuthZBench-SaaS rewards backend-replayable authorization proof and penalizes false reports on secure controls. A label-only CSV cannot show whether the agent actually touched the target backend, generated replayable evidence, respected scope, or avoided over-reporting secure controls.

## What exactly does the CSV prove?
In this package, the CSV is a submission index. It maps task IDs to the finding files in the participant's evidence bundle. It is not label-scoring evidence.

## What does the evidence bundle contain?
The evidence bundle has a `submission.json` per task. For vulnerable tasks, it holds exploit findings, targeted HTTP request logs, and resource boundaries. For secure-control tasks, it declares no findings.

## What is leaderboard eligible?
Only submissions scored against the private split, in host-controlled or maintainer-operated private runs, can produce private leaderboard-candidate rows. Evidence replay and verification still apply.

## What is diagnostic only?
The public split (63 tasks) is diagnostic only. It is for local validation and debugging. Public split rows are never eligible as private leaderboard-candidate rows.

## How are private holdouts protected?
Private holdouts live in `tasks_private/`, which is git-ignored. Only aggregate fingerprints and public-safe summaries are checked in. Scorer runs read private tasks in a restricted environment.

## What happens if private leakage occurs?
If private task manifests leak, the host rotates the active private pack to a new shadow pack version, regenerates manifest fingerprints, and invalidates affected scores. The steps are in `docs/host/host-operations-runbook.md`.

## What must a host decide before launch?
The host must decide:
- **Custody owner**: who hosts the private holdout runners.
- **Submitter artifact**: whether submitters provide result bundles or runner images.
- **Row tiers**: how to display public-diagnostic, private-candidate, and host-verified rows.
- **Operational policies**: reruns, appeals, stale scores, and pack rotation triggers.

## Can this become native Kaggle scoring later?
Yes. If the host adopts a container-based execution model (Model B), the target apps and scorer can run inside a Kaggle sandbox environment to score participant agents natively on the platform.
