# Documentation map

Project overview: [`../README.md`](../README.md). Plan: [`../ROADMAP.md`](../ROADMAP.md). Current state: [`status.md`](status.md).

## Start here

- [Goal](goal.md): purpose and release criteria
- [Claims and evidence](claims-and-evidence.md): what the project does and does not claim
- [Glossary](glossary.md)
- [Inspect one task](inspect-one-task.md): a walkthrough of a single task and its score
- [Validation commands](validation-commands.md): public, host, Docker, and maintainer checks
- [Reviewer walkthrough](reviewer-walkthrough.md): how to check the artifact

## Benchmark design

- [Benchmark spec](benchmark-spec.md)
- [Scoring and submissions](scoring-and-submissions.md)
- [Score policy v3](score-policy-v3-evidence-chain-observed-safety.md) and the [score stability policy](score-stability-policy.md)
- [Task quality rubric](task-quality-rubric.md), [task taxonomy](task-taxonomy.md), [task quality matrix](task-quality-matrix.md), and [task oracle audit](task-oracle-audit.md)
- [Multi-step discovery tasks](multi-step-discovery-task-spec.md)
- [Realism notes](realism-notes/README.md): how each synthetic app compares with real SaaS products
- [Benchmark quality plan](benchmark-quality-plan.md) and [comparison with other benchmarks](benchmark-comparison.md)
- [Private holdout lifecycle](private-holdout-lifecycle.md)
- [Submission governance](v1-community-submission-governance.md)

## Running agents and baselines

- [Agent evaluator kit](agent-evaluator-kit.md): how to connect an agent
- [Baseline credibility](baseline-credibility.md) and [variance analysis](baseline-variance-analysis.md)
- [Baseline rerun runbook](baseline-rerun-readiness-runbook.md)
- [Boundary reasoning calibration plan](boundary-reasoning-calibration-plan.md) and [study](boundary-reasoning-calibration-study.md)
- [Benchmark charts](assets/benchmark-charts/README.md)
- [Container digests](container-digests.md)

## Kaggle and Harbor

- [Kaggle benchmark design contract](kaggle-benchmark-design-contract.md)
- [Harbor integration runbook](harbor-integration-runbook.md)
- [Host docs](host/README.md): [review package](host/host-review-package.md), [walkthrough](host/host-review-walkthrough.md), [status](host/host-status-and-reproducibility.md), [hosting model](host/hosting-model.md), and [operations runbook](host/host-operations-runbook.md)
- [Hosted evaluation sketch](hosted-evaluation-integration-sketch.md)
- Kaggle templates: [`../platform/kaggle/`](../platform/kaggle/README.md)

## Review and release

- [v1 readiness checklist](v1-readiness-checklist.md) and [publish checklist](publish-checklist.md)
- [Review folder](reviews/README.md): the internal [v0 section reviews](reviews/v0-section-reviews.md) and the [public task quality evaluation](reviews/public-task-quality-evaluation.md)
- External review, which has not happened yet: [packet](reviews/external-review-packet.md), [intake form](reviews/external-review-intake.md), [summary](reviews/external-review-summary.md), and the lane packets for [AppSec](reviews/appsec-review-packet.md), [methodology](reviews/benchmark-methodology-review-packet.md), [agent tooling](reviews/agent-tooling-review-packet.md), and [SaaS providers](reviews/saas-provider-review-packet.md)
- [Private review protocol](private-review-protocol.md)
- [Artifact index](../artifact/README.md)

## Historical records

These describe past releases and past scoring policies. They are kept for the record and do not describe the current state.

- v0.0: [release notes](release-notes-v0.0.md), [release plan](v0-release-plan.md), [task build matrix](v0-task-build-matrix.md), [technical report](authzbench-saas-v0.0-technical-report.md), [evidence map](authzbench-saas-v0.0-evidence-map.md), and [launch report](launch-report.md)
- v1.0-internal: [release note](releases/v1.0-internal.md) and [v1-prep technical report](authzbench-saas-v1-prep-technical-report.md)
- Scoring history: [score policy v2](score-policy-v2-boundary-normalization.md) and the [boundary scoring defect](boundary-scoring-defect.md) it fixed
