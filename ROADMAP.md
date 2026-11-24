# Roadmap

AuthZBench-SaaS measures whether an AI agent can prove an authorization failure in a SaaS app with backend evidence, and whether it avoids false reports on secure controls. It is not a general cyber benchmark. The scope is authorization boundaries: tenants, organizations, users, roles, objects, API tokens, scopes, sharing flows, admin actions, and replayable proof.

This file is the only roadmap. Current state lives in [`docs/status.md`](docs/status.md). Claim wording lives in [`docs/claims-and-evidence.md`](docs/claims-and-evidence.md).

## Where the project stands

- `v0.0` is tagged and frozen. It has 46 public tasks.
- `v1.0-internal` is tagged. It marks the internal release-candidate snapshot tagged on 2026-06-16.
- The current public-view readiness fixture reports `v1_ready: false`. See [`docs/status.md`](docs/status.md) for the unmet gates.
- The scorer is `score-policy-v3-evidence-chain-observed-safety`.
- The public split has 63 tasks across 6 apps: 27 vulnerable and 36 controls (21 denial, 15 authorized-allow). There are 48 private holdouts, reported as aggregates only. The total scale is 111 tasks.
- No model capability baseline exists under policy v3. The tracked model rows are policy-v2 rescores and are marked stale.
- Kaggle and Harbor: a three-task pilot is ported to Kaggle dataset-backed Harbor tasks. It passes locally on Harbor 0.27.0 (NOP 0.0, Oracle 1.0 for all three). The dataset is uploaded. Registration waits for Kaggle to enable the dataset-backed task API. There is no hosted run, no external review, and no launch. Details are in [`docs/kaggle-benchmark-design-contract.md`](docs/kaggle-benchmark-design-contract.md).

## Done

- Six synthetic SaaS apps with Docker request logging, route aliases, and decoys.
- Public task split, task-quality rubric, generated quality matrix, taxonomy, and oracle audit.
- Deterministic replay scorer with adversarial-submission tests.
- Score policy v3: a declared deny-then-bypass evidence chain for every vulnerable task, and observed-mutation safety.
- Baseline registry with stale and historical labels, plus variance analysis.
- Private holdouts with active and shadow packs, a rotation protocol, and protected execution that denies host private paths on macOS.
- `leaderboard-submission-v1` schema, governance rules, and provenance checks.
- Harbor adapter package, CLI, scorer bridge, and parity validators.
- Claim-boundary and over-claim checks in public validation.

## Current-head evidence refresh

Milestone 5 (the `v1.0-internal` cut) is a historical snapshot. It does not describe current HEAD. A new internal candidate needs all of the following:

- [ ] a deliberate source freeze
- [ ] fresh matching smoke evidence
- [ ] fresh private-row evidence, including repeated private no-tools and tool-agent rows under the current policy
- [ ] fresh paper tables, charts, and LaTeX
- [ ] a fresh readiness fixture
- [ ] fresh CI and release evidence

The gate checklist is [`docs/v1-readiness-checklist.md`](docs/v1-readiness-checklist.md).

## Open work, internal scope

These items do not gate the `v1.0-internal` tag. They improve the benchmark.

| Work | Done when |
| --- | --- |
| Rerun model and tool-agent baselines under policy v3 | The registry holds current rows with clean-source provenance. Offline rescores stay labeled as rescores. |
| Keep public and private task-pack changes tied to refreshed baselines | The registry validator passes and stale rows are marked. |
| Refresh repeated private leaderboard-candidate rows after source or pack rotation | The submission validator accepts the rows with runner-emitted fingerprints. |
| Add leakage-response and holdout-retirement workflow tests | The private-holdout lifecycle validators pass. |
| Add an isolation story for protected private execution on non-macOS hosts | A denial is recorded on at least one non-macOS host. |
| Add a maintainer-operated submission review workflow | The governance validator passes against the workflow. |
| Add one independently operated agent run | The registry records it with provenance, and it is not labeled external review. |

### Task growth

The total scale target of 100 tasks is met (111). Further growth should add depth, not count:

- More stateful multi-step workflows, with a normal setup sequence, a plausible decoy, scorer-owned replay proof, and a secure-control counterpart. Design rules are in [`docs/multi-step-discovery-task-spec.md`](docs/multi-step-discovery-task-spec.md).
- More state-changing tasks in billing, support, file sharing, API tokens, and audit settings.
- Authorization families beyond alias routes: search and list leakage, async export ownership, webhook and integration boundaries, delegation and revocation, inheritance, body versus path tenant mismatch, and ownership transfer.
- Tasks with a variable number of findings, and stronger tempting controls.
- Every new task passes the task-quality gate, and any task or scoring change marks older baselines stale.

### Measurement quality

Details are in [`docs/benchmark-quality-plan.md`](docs/benchmark-quality-plan.md).

- Generate per-run seeds or task generators so public semantics stay fixed while identifiers vary.
- Replace magic claim strings with a structured vulnerability taxonomy, versioned as a new policy.
- Run a pre-registered multi-seed calibration study across several model families, with intervals and small-sample warnings.
- Retire or redesign tasks with near-zero discrimination after repeated protected evaluation.
- Add a container sandbox profile for tool-capable agents, tested with a malicious file-read and egress fixture.

### Host paths

- Kaggle: register the three-task pilot once Kaggle enables the dataset-backed task API. Then run it hosted. Then decide whether to build more tasks on the same format.
- Harbor: full representative parity across tasks and model agents is not collected. The live HTTP tool-agent lane is `planned_unsupported`.

## v2 external validation

Status: not started. A v2 claim needs independent review, third-party runs, and operation that outside users can repeat.

| Track | Depends on | Status |
| --- | --- | --- |
| Independent AppSec review | Reviewer recruitment, [`docs/reviews/external-review-packet.md`](docs/reviews/external-review-packet.md) | not started |
| Benchmark and evals methodology review | AppSec lane scoped | not started |
| AI-agent and tooling review | Evals lane scoped | not started |
| SaaS-provider scenario validation | A provider willing to review scenarios | not started |
| Hosted or fully containerized operation | Submission review workflow and a container evaluation path | not started |
| Platform review (Harbor, Kaggle) | Full parity and hosted operation | not started |
| Third-party submissions | Published governance and hosted operation | not started |
| Externally validated release | All three review lanes record real decisions | not started |

Record real dispositions in `docs/reviews/external-review-summary.json` before marking any track complete.

Release criteria for v2:

- Outside users can run the public harness without hand-holding.
- Private evaluation runs without leaking holdouts.
- Scores are comparable across versions.
- Task quality has survived independent review.
- A public technical report and a reproducibility packet exist.
- The baselines include repeated runs of at least three no-tools model families and two tool-agent scaffolds, with intervals.

## Version labels

- `v0.0`: first evidence-backed release snapshot (tag).
- `v1.0-internal`: internal release-candidate cut (tag). It makes no external, hosted, or platform claim.
- `v2`: externally reviewed release. Not started.

Do not call the project leaderboard-ready until a hosted or containerized submission process exists and private-holdout scoring runs at that level.
