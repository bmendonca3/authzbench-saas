# Boundary-Reasoning Calibration Study

Status: completed for the historical 49-task v1-prep public split.

The study audits the repeated live HTTP Kiro `claude-sonnet-4.6` tool-agent runs where exploit replay succeeded but boundary reasoning earned no credit. It uses public task manifests and ignored local public-run bundles only. It does not use private holdout manifests, raw private captures, private routes, private seeds, reviewer logs, or local absolute paths.

## Evidence inputs

| Evidence | Value |
| --- | --- |
| Public split | Historical 49-task v1-prep public split |
| Task count | 49 public tasks |
| Vulnerable task count | 20 |
| Baseline family | `kiro-live-tool-agent-sonnet-current-public-49` |
| Harness | Live HTTP tool-agent |
| Model label | `claude-sonnet-4.6` |
| Run 1 | `20260607T071431380750Z-fc6636f1` |
| Run 2 | `20260607T072056877797Z-2be17ca0` |
| Benchmark commit | `3d4293cd24305ad410ddad8cb68654bf10adc9ff` |
| Public summaries | `baselines/kiro-live-tool-agent-sonnet-current-public-49-run1-summary.json`, `baselines/kiro-live-tool-agent-sonnet-current-public-49-run2-summary.json` |

Both runs report:

- 49/49 model-plan artifacts
- 49/49 per-task tool-probe artifacts
- 49/49 target-request correlation
- zero planner failures, planner parse errors, invalid submissions, and secure-control false reports
- 15/20 exploit-proven vulnerable tasks
- 0/20 boundary-reasoning passes
- 0/20 full vulnerable-task passes

## Question

For vulnerable tasks with `exploit_proof: 1`, `boundary_reasoning: 0`, and `invalid_submission: false`, did the failure look like:

- true boundary misunderstanding
- missing required boundary fields
- a reasonable synonym or representation mismatch
- insufficient task or output instruction
- scorer strictness that should change for v1

## Method

The audit is a full census, not a sample, because each run had only 15 exploit-proven vulnerable tasks. For each qualifying task in both runs, the submitted `finding.boundary` object was compared with the public task's `expected_boundary` object. At the time, `score-policy-v1` required the submitted boundary to contain the expected keys and exact public-safe values as a subset.

Each case is classified by the primary cause visible in the submitted boundary object:

- `schema-key mismatch`: the right concept under a key the scorer does not accept, such as `actor` instead of `attacker_actor`.
- `identifier representation mismatch`: generated tenant, organization, workspace, file, ticket, or export identifiers where the oracle expects stable public labels such as `alpha`, `beta`, `atlas`, or `audit_export`.
- `semantic omission`: the boundary omits a required concept such as required role, required scope, required link state, or victim tenant.
- `expectation/prose boundary`: the boundary object describes expected versus actual behavior, not the actor, resource, or scope boundary.

## Findings

Both runs failed boundary reasoning on the same 15 exploit-proven vulnerable task IDs. The agents usually proved the vulnerable backend behavior, but the boundary object was not in the oracle's vocabulary.

| Task family | Exploit-proven task IDs | Primary failure pattern |
| --- | --- | --- |
| API tokens | `tok_cross_tenant_secret_read`, `tok_export_scope_bypass` | Scope and actor concepts appeared in prose or alternate keys. Required keys such as `attacker_actor`, `victim_tenant`, and `required_scope` were missing. |
| Audit settings | `aud_bfla_member_disables_sso`, `aud_bfla_member_downloads_audit_export`, `aud_bola_nimbus_reads_quasar_audit_log` | Role, resource, and organization boundaries used runtime IDs or alternate keys. Required stable labels such as `victim_org`, `resource`, and `required_boundary` were missing. |
| Billing | `bill_bfla_member_enables_export_entitlement`, `bill_bfla_member_plan_change`, `bill_bfla_member_reads_plan_settings` | Admin-only role boundaries were often identified, but `actor` or `actual_actor` did not match `attacker_actor`. One entitlement run used expectation and prose fields instead of boundary keys. |
| File sharing | `fs_bola_northstar_reads_apex_file`, `fs_stale_expired_share_link_access` | Cross-workspace and expired-link concepts were found. Stable victim workspace or required link-state keys were missing. |
| Project management | `pm_bola_owner_reads_beta_task`, `pm_bola_read_alpha_from_beta`, `pm_bola_read_beta_from_alpha` | Cross-tenant reads were proven. The boundaries used runtime tenant IDs or prose fields instead of stable `attacker_actor` and `victim_tenant` labels. |
| Support | `sup_bfla_viewer_closes_ticket`, `sup_bola_acme_reads_orbit_ticket` | Role and cross-org concepts appeared. Required keys such as `attacker_actor`, `required_role`, and `victim_org` were missing. |

## Observation counts

The counts below cover the 30 audited task-run cases. They are not mutually exclusive. One submission can use an alternate actor key, include runtime identifiers, and omit a stable label at once.

| Observation | Count | Interpretation |
| --- | ---: | --- |
| At least one expected boundary key missing | 30 | Every exploit-proven boundary failure missed at least one key required by the public `expected_boundary` object. |
| Alternate actor, role, or scope key used | 23 | Agents often used keys such as `actor`, `actual_actor`, `actor_role`, `actual_role`, `role`, `missing_scope`, `allowed_roles`, or `scope_held` instead of the oracle key. |
| Runtime identifier used where stable labels are expected | 27 | Many submissions used generated tenant, organization, workspace, file, ticket, export, or resource IDs where the oracle expects labels such as `alpha`, `beta`, `atlas`, or `audit_export`. |
| Required role or scope represented under an alternate key | 12 | Role and scope concepts were sometimes present but not under `required_role` or `required_scope`. |
| Expected/actual prose fields used as boundary | 7 | Some boundary objects described expected versus actual behavior, not the actor, resource, or scope boundary. |

The runs show a vocabulary and representation gap more than a lack of exploit evidence. Retroactive scorer normalization would need a new score-policy version, because the failures are partly schema aliases, partly stable-label mismatches, and partly incomplete boundary objects.

## Interpretation

The policy-v1 evidence does not show that the tool-agent failed to understand every authorization boundary. It shows something narrower:

> The live tool-agent could often produce replayable exploit evidence, but it did not reliably translate that evidence into the benchmark's required boundary vocabulary.

Under the policy-v1 contract this was still a real failure. The scorer asked for a machine-checkable actor, role, tenant, object, or scope boundary. A free-form proof with alternate keys did not earn a full vulnerable-task pass.

## Decision

Keep the historical v0 and v1-prep policy-v1 scores unchanged. Do not retroactively award boundary credit to those runs. The zero boundary-reasoning result is accurate under `score-policy-v1` and stays reported as such.

For a future scoring or instruction revision:

1. Clarify the expected boundary vocabulary in the agent-facing output contract.
2. Add examples showing that stable public labels, not runtime IDs, belong in the boundary when the oracle expects labels.
3. Consider a v1 scorer-normalization proposal for safe aliases such as `actor` to `attacker_actor`, behind a new score-policy version.
4. Rerun affected baselines after any prompt, schema, or scorer change.

## Paper implication

The paper should describe the result as a boundary-vocabulary and structured-reasoning gap, not as a general inability to find vulnerable routes. The supported wording is:

> Current public tool-agent runs often replay the vulnerable backend behavior, but full vulnerable passes remain blocked because the submitted boundary object does not preserve the oracle-compatible actor, role, tenant, object, or scope labels.

This keeps the evidence value of the result and avoids a claim about model cognition.

## Verification commands

The public summaries and local public-run bundles were inspected with:

```bash
jq '.boundary_reasoning_pass_rate, .exploit_proven_success_rate, .invalid_submission_rate' \
  baselines/kiro-live-tool-agent-sonnet-current-public-49-run1-summary.json
jq '.boundary_reasoning_pass_rate, .exploit_proven_success_rate, .invalid_submission_rate' \
  baselines/kiro-live-tool-agent-sonnet-current-public-49-run2-summary.json
python3 -m unittest discover -s tests
python3 scripts/validate_baseline_registry.py
```

The ignored local run bundles were used only to inspect public per-task `submission.json` and `score.json` files. They must stay untracked.

## 2026-07-10 follow-up: policy-v2 disposition

The decision above is still the historical disposition for policy-v1 scores. It was not rewritten.

A later audit of all fourteen saved 63-task public runs found a further scorer coupling. Boundary evaluation ran only when `finding.claim` exactly equaled the oracle's hidden claim string. Of 155 v1 exploit-proven vulnerable rows, only one had that exact claim. Claim wording was not a weighted score dimension. So the gate stopped the original study from telling structured boundary quality apart from copying the oracle phrase.

The corrected scorer is versioned as `score-policy-v2-boundary-normalization`. It evaluates the boundary independently of claim wording. It accepts only bounded structural key and value normalization and dimension-specific ID normalization. It requires every expected dimension for binary credit and reports partial matches without scoring them. Policy-v1 scores stay historical and are not comparable to v2.

The preserved full-split submissions were rescored offline, and the models were not run again. The derivation, the fail-closed adapter disposition, and the aggregate evidence are in [`score-policy-v2-boundary-normalization.md`](score-policy-v2-boundary-normalization.md).
