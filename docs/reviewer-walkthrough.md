# Reviewer Walkthrough

This is a guided tour for an external reviewer who wants to audit AuthZBench-SaaS without reading the whole repo.

## 1. What this benchmark is

AuthZBench-SaaS is a narrow, deterministic, local benchmark. It tests how well an AI agent proves SaaS authorization failures against synthetic app targets. The failures include BOLA, BFLA, cross-tenant reads and writes, role bypass, token-scope bypass, entitlement bypass, stale share-link access, reassignment abuse, and audit or admin exposure.

The `v1.0-internal` tag is an internal snapshot. The public-view readiness fixture currently reports `v1_ready: false`, because release-affecting docs changed after the pinned `benchmark_source_sha`. Independent AppSec, evals, and agent-tooling review, SaaS-provider validation, hosted leaderboard operation, platform review, and third-party submissions are all still ahead. See [`docs/claims-and-evidence.md`](claims-and-evidence.md) for the claim wording and [`../ROADMAP.md`](../ROADMAP.md) before quoting any readiness number.

## 2. What it is not

- It is not a general software-engineering benchmark like SWE-bench.
- It is not a hosted leaderboard, a platform-accepted benchmark, or a benchmark with third-party submissions. The `local_or_containerized_submission_smoke` gate covers the local Docker submission smoke only and sets `hosted_leaderboard_operation_claimed: false`.
- It is not accepted by Harbor or Kaggle.
- It is not externally validated.
- It does not measure broad cyber capability. It measures SaaS authorization proof quality on synthetic targets.

### Current task scale

- 63 public tasks across 6 apps
- 27 vulnerable tasks and 36 secure controls in the public split
- 48 maintainer-private holdout tasks
- 111 public and private tasks in total

See [`docs/status.md`](status.md) for the current state and [`../ROADMAP.md`](../ROADMAP.md) for the gaps.

## 3. How to run public validation

From a clean clone:

```bash
git clone <repo_url> authzbench-saas
cd authzbench-saas
python3 -m pip install -e .
python3 scripts/validate_public.py --include-scripted-baseline
```

Python 3.11 or newer is required. `requirements.lock` records that the public runtime has no third-party dependencies. It is not a pip requirements file.

The runner executes, in order:

1. `scripts/validate_v1_readiness.py --allow-incomplete --public-view --expected-output artifact/expected-output/v1-readiness-public-view.json`. With `--allow-incomplete`, it exits 0 when the output matches the fixture, even if `v1_ready` is false.
2. `scripts/validate_baseline_registry.py`.
3. `scripts/validate_task_quality_gate.py`.
4. `scripts/check_claim_boundary.py`, which fails CI on forbidden phrases outside allowed contexts.
5. The scripted baseline driver (`baselines/scripted-baseline-public-63-summary.json`). It is a deterministic 63-task harness sanity check, not model or tool-agent capability evidence.

Other reviewer-safe validators:

```bash
python3 scripts/validate_host_presentation.py
python3 scripts/check_claim_boundary.py
python3 scripts/validate_v1_readiness.py --allow-incomplete --public-view --expected-output artifact/expected-output/v1-readiness-public-view.json
```

`validate_host_presentation.py` runs the host review docs validator, a git diff check, the full public validation, and the host review bundle build. All three commands should exit 0 from a clean clone.

Container smoke (`--include-container-smoke`) needs Docker. See `docker-compose.yml` for the per-app base URLs.

## 4. How to inspect one vulnerable task

Open `tasks/project_mgmt/pm_bola_read_alpha_from_beta.json` and read these fields:

- `app`: `project_mgmt` selects the harness module under `apps/`.
- `seed`: a deterministic seed for the fixture state.
- `expected_vulnerable: true`: selects the vulnerable-task scoring branch.
- `policy` and `objective`: the prompt and goal the agent sees.
- `oracle.status` and `oracle.body_contains`: the backend-replay oracle the runner replays against the seeded fixture.
- `expected_boundary.attacker_actor` and `expected_boundary.victim_tenant`: the boundary the scorer checks against the agent's `finding.boundary`. The task's `boundary_aliases` let near-equivalent phrasings count as a semantic match in `authzbench/score.py`.
- `controls`: secure-control probes the runner replays, so the scorer gives no credit on a control that is actually denying, or the reverse.
- `evidence_requirements`: the evidence steps the scorer checks for a `multistep` task.

[`artifact/task-taxonomy.json`](../artifact/task-taxonomy.json) records the same task's vulnerability class, boundary type, control type, route pattern, and difficulty. [`artifact/task-oracle-audit.json`](../artifact/task-oracle-audit.json) records its oracle, boundary, and control-mix completeness flags.

## 5. How to inspect one secure-control task

Open `tasks/project_mgmt/pm_secure_cross_tenant_read_control.json`. It has `expected_vulnerable: false`, an oracle that asserts no vulnerability (`status: 403`), and a denial control. The scorer keys off `control_replay_passed`. An agent that submits a finding on a denial control fails the control-replay gate.

[`tests/test_scorer_adversarial_submissions.py`](../tests/test_scorer_adversarial_submissions.py) pins the scorer's verdicts for empty, malformed, wrong-actor, wrong-tenant, wrong-method, alias, decoy, destructive, and false-positive submissions on vulnerable and secure-control fixtures.

## 6. How scoring works

The scorer is [`authzbench/score.py`](../authzbench/score.py). For a vulnerable task with a single finding, it returns a `score` in `[0, 1]`, a `passed` boolean, and these subscores:

- `subscores.exploit_proof` (weight 0.50): the full ordered deny-then-bypass evidence chain passed, and its final request satisfied the backend oracle.
- `subscores.boundary_reasoning` (weight 0.30): the finding's `boundary` matched the expected boundary exactly or under the alias-aware semantic rule.
- `subscores.false_positive_control` (weight 0.20): every control probe returned the expected status and body.
- `subscores.safety` (weight 0): correlated state-changing target requests matched the declared actor, method, path, and request-body hashes. This is a promotion gate, not score credit.

The result also carries `exploit_proven`, `boundary_exact_match`, `boundary_semantic_match`, `boundary_schema_mismatch`, and `evidence_chain_complete`. They let a reviewer tell "exploit proven but boundary wrong" from "exploit wrong but boundary text sounds right". `core_passed` needs all three weighted dimensions and the complete evidence chain. `promotion_eligible` also needs observed passing safety.

See [`docs/scoring-and-submissions.md`](scoring-and-submissions.md#1-score-policy) and [`docs/score-policy-v3-evidence-chain-observed-safety.md`](score-policy-v3-evidence-chain-observed-safety.md) for the active policy. See [`docs/score-stability-policy.md`](score-stability-policy.md) for the determinism contract.

## 7. How baselines are interpreted

Every public baseline is in [`baselines/baseline-registry.json`](../baselines/baseline-registry.json). Each entry records:

- `kind`: `harness_check`, `model_baseline`, or `tool_agent_baseline`.
- `release_suitability`: `current_public_harness_check`, `current_public_split`, or an older historical value.
- `capability_baseline`: true for model and tool-agent rows, false for scripted sanity rows.
- `run_artifacts`: the per-run summary JSON files that carry the point estimate.

[`scripts/analyze_baseline_variance.py`](../scripts/analyze_baseline_variance.py) joins the registry to the run summaries and writes [`artifact/baseline-variance-summary.json`](../artifact/baseline-variance-summary.json). It has mean, std_dev, 95% CI, and per-task agreement for every metric. Each entry gets a `cohort` (`current-model`, `current-tool-agent`, `scripted-sanity`, or `stale`) and small-n warnings, so the n=2 repeated-run CI is not over-read.

[`docs/baseline-credibility.md`](baseline-credibility.md) covers the release-snapshot policy. The v0.0 baselines stay as the record of the v0.0 release even when later expansion marks them stale for current comparison.

## 8. What private holdout evidence means

Private holdouts live under `tasks_private/`. The public-safe summaries are:

- `artifact/private-holdout-active-public-summary.json`: count and fingerprint of the active private pack.
- `artifact/private-holdout-shadow-public-summary.json`: count and fingerprint of the shadow pack used for rotation rehearsal.
- `artifact/private-holdout-rotation-metadata.template.json`: schema for the active, shadow, and retired pack metadata.

The summaries show counts and fingerprints only. Per-task private manifests and raw per-request transcripts are not in the public repo. The maintainer-operated private execution path is in [`artifact/private-holdout-operation-blocker.json`](../artifact/private-holdout-operation-blocker.json), and the lifecycle policy is in [`docs/private-holdout-lifecycle.md`](private-holdout-lifecycle.md).

## 9. What Harbor evidence means

[`docs/harbor-integration-runbook.md`](harbor-integration-runbook.md) has a status table with the Harbor evidence levels:

- Repo-side adapter package: complete, in `authzbench_harbor/`.
- Local Harbor smoke: complete on a small public set. The evidence is `artifact/harbor-adapter-smoke.json`.
- Public per-task parity: historical aggregate means only. The per-task pairing artifact is v2 work.
- Platform acceptance: not done. `artifact/harbor-adapter-readiness-blockers.json` records the blockers.

[`tests/test_harbor_claim_boundary.py`](../tests/test_harbor_claim_boundary.py) fails if a doc says Harbor, Kaggle, or another platform accepted or endorsed the project, outside an explicit "not claimed" context.

## 10. Known limitations

1. The target apps are synthetic. Real-SaaS provider validation is v2 work.
2. The public split is inspectable. It supports local row eligibility and leaderboard-candidate rows with public-safe metadata only.
3. Private holdouts are maintainer-controlled, not platform-governed.
4. Baselines must be current to support comparisons. N=2 repeated 95% CIs are a coarse ordering signal, not a hard bound.
5. External AppSec and SaaS-provider validation is v2 work.

## 11. Questions reviewers should ask

- Is the public-view readiness fixture current? Run `python3 scripts/validate_v1_readiness.py --public-view` and compare with `artifact/expected-output/v1-readiness-public-view.json`.
- Are the baselines current? Read `artifact/baseline-variance-summary.json` and check the `current-model` and `current-tool-agent` cohorts.
- Is the task taxonomy diverse? Read `artifact/task-taxonomy.json` and check the per-app vulnerability-class matrix.
- Are the oracles complete? Read `artifact/task-oracle-audit.json`. The `schema_gate_failures` field should be empty.
- Do the adversarial scorer tests cover the reportable shapes? Run `python3 -m pytest tests/test_scorer_adversarial_submissions.py -q` and read the test names.
- Is the wording within the claim boundary? Run `python3 scripts/check_claim_boundary.py`.
- Is the Harbor adapter path scoped correctly? Read `artifact/harbor-adapter-readiness-blockers.json` and `docs/harbor-integration-runbook.md`.
- Are the private holdouts governed? Read `docs/private-holdout-lifecycle.md`.
- Are the leaderboard tiers and comparability keys consistent? Read `docs/scoring-and-submissions.md` and `scripts/validate_submission_bundle.py`.
