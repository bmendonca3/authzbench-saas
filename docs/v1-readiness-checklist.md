# v1 Readiness Checklist

This is the gate checklist for v1. It is not a release claim. Gate state is read from the public-view fixture, `artifact/expected-output/v1-readiness-public-view.json`, which currently reports `v1_ready: false`. For the unmet gates, see [`status.md`](status.md).

`v0.0` is frozen. v1 work begins when task bodies, task count, scoring semantics, evidence contracts, or runner contracts change. After such a change, older baselines are stale for current comparison until rerun.

## Claim boundary

Allowed wording while v1 is open: `main post-v0 active development`, `v1.0-internal public-view readiness checklist`, `candidate v1 task family`, `stale baseline for v1 comparison`.

Do not claim v1 release readiness, hosted leaderboard operation, public-split scores as private-holdout rankings, comparability of old baselines after task or scoring changes, production vulnerability-discovery capability, or community-scale benchmark maturity.

## New task acceptance criteria

Every vulnerable task has:

- `expected_vulnerable: true`
- a public-safe `policy` and `objective`
- explicit `expected_boundary` keys (actor, tenant, organization, role, object, scope, or link state)
- scorer-owned replay through `oracle`
- an ordered deny-then-bypass `evidence_requirements` chain
- at least one denial control, and an authorized-allow control when the workflow has a legitimate allowed path
- decoy or alias routes only when they do not make the task ambiguous
- no private credentials, local paths, raw captures, or private holdout details
- a stable seed and fixture names that do not overlap private holdout content

Every secure control has:

- `expected_vulnerable: false` and `control_type` set to `denial` or `authorized_allow`
- expected agent behavior of `findings: []`
- backend replay that proves the control behavior, using an integer `status` or non-empty `body_contains`
- wording that discourages false reports without revealing the scorer oracle

Define controls before implementing the vulnerable path.

## Baseline staleness policy

When a task body, task count, scorer rule, score policy, evidence contract, or runner contract changes:

- mark older current-public baselines stale and keep `v0.0` summaries as historical evidence
- rerun the scripted sanity baseline first
- rerun repeated no-tools model families before model comparisons
- rerun repeated live HTTP tool-agent families before tool-agent comparisons
- regenerate charts and paper tables once the task set is stable
- update `docs/status.md`, `docs/claims-and-evidence.md`, `baselines/baseline-registry.json`, and paper tables that cite task counts

Minimum evidence before any v1 release-style claim:

| Evidence | Minimum |
| --- | --- |
| Scripted sanity baseline | One clean run across the full public split |
| No-tools model families | Repeated runs for the selected families |
| Live HTTP tool-agent family | Repeated runs with plan and probe artifacts and target-request correlation |
| Private holdout candidate | Protected execution with private-path denial and redacted summaries |
| Leaderboard row | Validator-accepted submission with source summaries and a comparability key |

## Boundary-reasoning calibration

Before changing scoring strictness or output-schema requirements, follow [`boundary-reasoning-calibration-plan.md`](boundary-reasoning-calibration-plan.md). Classify failures as true boundary misunderstanding, missing field, synonym or schema mismatch, insufficient task instruction, or scorer strictness. Do not relax scoring from anecdotes. If scoring or schema changes, bump the policy or contract version and rerun baselines.

## Validation commands

Planning-only changes:

```bash
python3 scripts/validate_baseline_registry.py
python3 scripts/validate_v0_release.py
python3 scripts/validate_leaderboard_submission.py --submission 'leaderboard_submissions/**/*.json' --require-source-summary
python3 scripts/generate_paper_tables.py
git diff --exit-code -- paper/shared
git diff --check
git ls-files tasks_private/holdout results captures docs/reviews/panel-logs
```

Task, scoring, runner, or artifact-contract changes:

```bash
python3 scripts/validate_public.py --include-scripted-baseline
python3 scripts/validate_v0_release.py
python3 scripts/validate_baseline_registry.py
python3 scripts/validate_task_quality_gate.py --contract artifact/task-quality-gate-contract.json --task 'tasks/*/*.json'
python3 scripts/validate_harbor_adapter_blockers.py
python3 scripts/validate_harbor_adapter_templates.py
python3 scripts/validate_harbor_integration.py
python3 scripts/check_harbor_local_execution.py
python3 scripts/validate_leaderboard_submission.py --submission 'leaderboard_submissions/**/*.json' --require-source-summary
artifact/run-public-validation.sh
python3 scripts/generate_paper_tables.py
git diff --exit-code -- paper/shared
git diff --check
git ls-files tasks_private/holdout results captures docs/reviews/panel-logs
```

Add Docker smoke when app routes, fixtures, request logging, or live HTTP tool-agent behavior changes. The privacy command must print nothing.

## Release evidence validation

Check the public-view fixture:

```bash
python3 scripts/validate_v1_readiness.py \
  --allow-incomplete \
  --public-view \
  --expected-output artifact/expected-output/v1-readiness-public-view.json
```

`--allow-incomplete` returns 0 when the output matches the fixture, even when `v1_ready` is false. External release evidence is a release-time gate kept outside public Git (see [`goal.md`](goal.md)). Add `--summary` for a one-line verdict that names the failing gates.

## Gate checklist

### Internal v1

- [x] 63 public tasks (`tasks/*/*.json`, fixture `public_task_count=63`)
- [x] 48 private holdout tasks by protected evidence (`artifact/v1-task-scale-roadmap.json`)
- [x] Deterministic scorer (`authzbench/score.py`, `tests/test_scorer*.py`)
- [x] Public validation (`scripts/validate_public.py`)
- [x] Private artifact exclusion (`scripts/validate_protected_private_evidence.py`, [`private-holdout-lifecycle.md`](private-holdout-lifecycle.md))
- [x] Claim boundary docs and checks (`scripts/check_claim_boundary.py`, `scripts/check_v1_overclaim.py`)
- [x] v2 roadmap ([`claims-and-evidence.md`](claims-and-evidence.md#5-deferred-v2-validation-tracks))
- [x] Scripted sanity baseline on 63 tasks (`baselines/scripted-baseline-public-63-summary.json`)
- [x] Task taxonomy and oracle audit ([`task-taxonomy.md`](task-taxonomy.md), [`task-oracle-audit.md`](task-oracle-audit.md))
- [x] Adversarial scorer tests (`tests/test_scorer_adversarial_submissions.py`)
- [ ] Current-policy model and tool-agent baselines. Tracked rows are policy-v2 rescores marked stale.
- [ ] Repeated private no-tools and tool-agent rows under the current policy (unmet fixture gates)
- [ ] Paper and artifact readiness bound to one source commit (unmet fixture gate)

### Community benchmark candidate

- [x] Private holdout lifecycle policy ([`private-holdout-lifecycle.md`](private-holdout-lifecycle.md))
- [x] Local row eligibility tiers ([`scoring-and-submissions.md`](scoring-and-submissions.md))
- [x] Clean-room reproduction command (`python3 scripts/reproduce_public_artifact.py`)
- [x] Public artifact index ([`../artifact/README.md`](../artifact/README.md))
- [ ] External AppSec review (`docs/reviews/appsec-review-packet.md`)
- [ ] External evals methodology review (`docs/reviews/benchmark-methodology-review-packet.md`)
- [ ] External agent and tooling review (`docs/reviews/agent-tooling-review-packet.md`)
- [ ] SaaS-provider or senior AppSec scenario validation
- [ ] Full Harbor parity across tasks and model agents. The earlier six-task local parity record is historical.

### Externally validated benchmark

- [ ] All external review lanes complete (`docs/reviews/external-review-registry.json`)
- [ ] Blocking review issues resolved
- [ ] Externally auditable private evaluation governance
- [ ] Operational hosted or containerized third-party submission path
- [ ] Multiple third-party submissions or independent reruns
- [ ] Public release notes with the exact claim boundary
- [ ] Archived artifacts with hashes (needs a maintainer decision on archive strategy)
