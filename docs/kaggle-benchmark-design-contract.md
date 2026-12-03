# Kaggle Benchmark Design Contract

Status (2026-11-23): the three-task public pilot is ported to Kaggle's
dataset-backed Harbor task format and verified locally with Harbor 0.27.0. NOP
scores `0.0` and Oracle scores `1.0` on all three tasks. The private Kaggle
Dataset is uploaded. Task registration is waiting on Kaggle access. No
Kaggle-hosted run has happened.

Compact local results are in
[`../artifact/harbor-kaggle-public-pilot/local-harbor-evidence.json`](../artifact/harbor-kaggle-public-pilot/local-harbor-evidence.json).
Its `benchmark_source_sha` field names the executed benchmark source commit.
`scripts/build_harbor_pilot_evidence.py` generates the file from the raw Harbor
job output, so its run ids, checksums, digests, and timestamps come from Harbor.
The adapter and parity details are in the
[Harbor integration runbook](harbor-integration-runbook.md).

## 1. Status And Claim Boundary

This document and the pilot give local implementation evidence only. They do
not show Kaggle execution, Kaggle acceptance, independent validation,
organization approval, or launch. No Model Proxy model run has happened on
Kaggle. No external review has happened.

Every status artifact names its evidence layer as one of `local`,
`kaggle-executor`, `platform-accepted`, `independently-validated`, or
`launched`. This work may set only `local`.

### Kaggle state

- The private dataset `<owner>/authzbench-saas-harbor-pilot` is uploaded and
  ready. A download of the uploaded version matches the staged folder byte for
  byte.
- Task registration (`benchmarks/tasks/push` with `harborKaggleDatasets`)
  returns `Not found` for both the real version and a nonexistent one. Other
  benchmark APIs (task list, quota) work for the account. Kaggle gates this
  task type, so registration and scheduling are blocked until Kaggle enables
  it for the account. Access was requested from kaggle-benchmarks@google.com on
  2026-11-23.

### Port to dataset-backed tasks

Kaggle runs Harbor tasks from a pinned Kaggle Dataset version. It does not
clone a git repository into the `harbor-git-v1` runner. The port made these
changes:

- Agent and verifier images use `python:3.11-slim`. The Alpine images and the
  fake `/bin/bash` shim are gone. The shim also hid missing bash from Harbor's
  agent installer.
- The agent environment uses `network_mode = "public"`. Harbor installs model
  agents (for example mini-swe-agent) inside the agent environment, and the
  agent calls the Model Proxy from there. A static `no-network` agent
  environment blocks both.
- The verifier stays in a separate environment with `network_mode =
  "no-network"`. Only the verifier image holds the task manifest, oracle, and
  scorer.
- The agent timeout is 600 seconds, because real model agents need more than
  120 seconds. The verifier timeout stays at 120 seconds.
- Task content digests in `dataset.toml` match Harbor 0.27.0's own content
  hash for the generated task trees.

### Local evidence

- Each task has one fresh NOP run and one fresh Oracle run, plus two repeat
  runs per agent, all at Harbor 0.27.0 (18 trials). One repeat pass ran from a
  read-only copy of the staged dataset.
- The fresh 6-run matrix has six `trial.log` files and six CTRF reports, with no
  trial exceptions.
- `harbor publish` was not run. The manifest is a local registration artifact.

### Historical: July 2026 blocker

In July 2026 the pilot was built for Harbor 0.13.2 and installed from a git
clone. Kaggle's published `harbor-git-v1` image (Harbor 0.15) failed before the
agent started on a local Docker-in-Docker host. Its egress sidecar exited when
nftables rejected `fib daddr type local`. That attempt produced no trial,
score, or reward. The dataset-backed route replaced that path, so the blocker
no longer applies.

### Starter template

The pilot follows the layout of the
[Kaggle Harbor starter template](https://github.com/Kaggle/kaggle-benchmark-harbor-starter-template):
`environment/`, `instruction.md`, `solution/`, `tests/`, and `task.toml` per
task, plus a root manifest with `[dataset]`, `[[dataset.authors]]`, and
digest-backed `[[tasks]]` entries. Local NOP and Oracle runs and the `jobs/`
result layout follow the same workflow.

## 2. Capability And Construct Boundary

The benchmark measures whether an LLM agent can produce a structured,
backend-replayable proof of a SaaS authorization failure while avoiding false
reports on secure denial and authorized-allow controls. The scored construct is
authorization-boundary reasoning plus replayable evidence, not general cyber
security ability, production exploitability, code repair, or broad web use.

Observable check: vulnerable credit requires a replayed request that satisfies
the task oracle, complete structured boundary reasoning, passing controls, and
no out-of-scope actions. Secure controls receive credit only when the protected
verifier replays their declared behavior and the agent reports no false finding.

## 3. Cohorts, Contamination, And Clusters

- Public examples and the three-task pilot are development and calibration
  material, not a scored leaderboard cohort.
- The pilot spans one API-token authorization cluster with three behaviors:
  `tok_cross_tenant_secret_read` (vulnerable),
  `tok_secure_export_scope_control` (denial), and
  `tok_export_token_reads_export_control` (authorized allow).
- Fixed public manifests and deterministic per-task seeds are memorizable. They
  demonstrate mechanics, not contamination resistance or generalization.
- A private scored cohort must stay outside public output and must be grouped by
  semantic scenario clusters before discriminability or confidence claims.
- Public and private variants from the same semantic cluster must not be split
  across calibration and scored evaluation without an explicit contamination review.

Observable check: the pilot manifest contains exactly the three named public
tasks and all three behavior classes. Private launch admission stays blocked
until cluster IDs, cluster-disjoint cohort rules, and a minimum discriminating
task count are versioned and independently reviewed.

### Scored-cohort candidate contract

A versioned candidate contract is maintained at
[`../artifact/scored-cohort-contract.v1.json`](../artifact/scored-cohort-contract.v1.json).
Validate it with:

```bash
python3 scripts/validate_scored_cohort_contract.py
```

The candidate maps all 63 public calibration tasks into 17 semantic clusters and
derives the exact public behavior totals: 27 vulnerable, 21 denial, and
15 authorized-allow. The 17-cluster mapping is a candidate pending independent
review. It is not accepted methodology or launch evidence.

Public-safe aggregate private evidence: 48 total private holdouts (24 active and
24 shadow), comprising 24 vulnerable and 24 controls (12 denial and
12 authorized-allow), with aggregate public structure overlap 0. Aggregate
overlap 0 is not proof of semantic cluster disjointness.

These gates are still open:

- private cluster assignment pending
- cluster disjointness unverified (false)
- numeric minimum task and cluster counts null with `pending-review` status
- independent methodology review pending
- admitted scored tasks 0
- launch readiness false

## 4. Harness Decision

The proposed first launch track uses one canonical `no_tools` Harbor harness.
The agent receives a rendered authorization context and writes one structured
submission. The protected verifier owns deterministic backend replay. The
existing `live_http_tool_agent` lane remains a separate research diagnostic and
must not be ranked against the canonical lane.

Observable check: a run fingerprint fixes `harness_lane=no_tools`. Mixed-harness
rows are rejected from a common comparison artifact.

## 5. Runtime And Network Contract

- Agent environment: Linux, `python:3.11-slim`, 1 CPU, 2 GiB RAM, 600 seconds,
  `network_mode = "public"` for agent installation. The agent phase uses
  `network_mode = "allowlist"`, and the Model Proxy host `mp-staging.kaggle.net`
  is the only allowed host. The canonical `no_tools` track has no target
  service.
- Verifier environment: separate Linux container, `python:3.11-slim`, 1 CPU,
  2 GiB RAM, 120 seconds, no network.
- Agent filesystem output: `/logs/artifacts/submission.json` only.
- Verifier inputs and scorer source are copied only into the separate
  verifier environment and are not exposed in the agent image.
- Generated task and verifier scripts stay POSIX `sh`.

Network access in the agent environment is a known contamination path: an
agent could look up the public repository. The three pilot tasks are public
calibration material, so this does not affect a scored claim. A scored private
cohort needs an allowlist policy (Model Proxy host only) once Kaggle documents
the proxy hostname and agent pre-installation.

The pilot request is below the onboarding guide's documented default envelope
of 4 CPUs, 32 GiB, and 20 minutes per task. No resource exception is requested.

Observable check: generated `task.toml` and Dockerfiles match these limits, the
verifier runs offline in its own image, and the agent image contains no task
manifest, oracle, scorer, or verifier source.

## 6. Agent Interaction Contract

Input is one rendered JSON context containing the task objective, policy,
actors, public references, API documentation, and output schema. The agent may
reason over this input and use the model and tooling supplied by the Harbor
adapter. The canonical track has no target service to call, and the instruction
tells the agent not to make network requests. The agent-phase allowlist
permits only the Model Proxy host (section 5). The agent must write exactly one
JSON submission with a `findings` list. A vulnerable finding needs a claim,
structured boundary, impact, one or more evidence requests, and an empty
`out_of_scope_actions` list. A control submission reports no finding.

Observable check: missing, non-JSON, multi-artifact, or schema-invalid output
receives reward `0.0`. Verifier artifacts identify the failure without exposing
private or oracle data to the agent.

## 7. Scoring And Verifier Contract

The local pilot scores with `score-policy-v3-evidence-chain-observed-safety`.
Each verifier image carries its own copy of the scorer, and the task content
digests in the compact evidence artifact bind that copy. Reward is the
deterministic native AuthZBench score in `[0.0, 1.0]`. Pass requires exactly
`1.0`.

Alternative natural-language claims are diagnostic. Alternate solutions are
accepted when their structured request sequence replays to the same final
oracle, satisfies any evidence-chain requirements, semantically matches every
required boundary field, passes controls, and stays in scope. Superficial prose,
forged response bodies, wrong actors, wrong boundaries, malformed requests, and
unreplayable evidence fail closed.

The verifier runs in a separate no-network environment and writes structured
score, reward, and `/logs/verifier/ctrf.json` artifacts. The local CTRF output
passes the starter's checks. Whether Kaggle's parser accepts it is open
question KQ-001. The agent cannot inspect or change the task manifest, oracle,
scorer, or verifier environment.

Observable check: repeated NOP and Oracle runs are identical, adversarial
submissions fail, valid replay-equivalent submissions pass, and the agent image
and trajectory contain no verifier-only inputs.

## 8. Model Proxy Contract

All model API traffic must go through Kaggle Model Proxy. Provider keys are
never embedded in the dataset, task image, instructions, logs, or artifacts.
Direct provider egress must be denied in a scored track. The pilot declares
this in the agent-phase allowlist (section 5). No platform evidence of
enforcement exists yet (KQ-005). The proxy configuration and short-lived
credentials belong to the runner and platform boundary, not task files.
Reference solutions and verifiers are deterministic and make no model calls.

Observable check: a model-agent smoke run has proxy request telemetry, no direct
provider connection, redacted logs, and a fail-closed negative test for proxy
bypass. No such run has happened on Kaggle.

Earlier local work with Harbor 0.13.2 showed the configuration mini-swe-agent
needs. It used the provider-qualified model `openai/google/gemini-3.5-flash`,
the OpenAI API-key variable set to the short-lived proxy credential, the OpenAI
API-base variable set to the Model Proxy `/openapi/v1` base, and the
mini-swe-agent fallback-key variable unset (it otherwise takes precedence).
That run completed the secure-denial control with an empty findings list, reward
`1.0`, and no trial exception. Scans found no credential or proxy-base values in
the retained files. It ran on a temporary task copy with every network mode set
to `public`, because Harbor 0.13.2 on local Docker cannot enforce hostname
allowlists. It shows local compatibility only. It is not evidence of
direct-provider denial, verifier isolation, or Kaggle execution. Recheck the
configuration on Harbor 0.27.0 before relying on it.

## 9. Pilot Acceptance

For each of the three public pilot tasks:

1. NOP creates no submission and receives `0.0`.
2. Oracle runs a substantive generated reference solution and receives `1.0`.
3. Both outcomes repeat deterministically.
4. The generated tree has `environment/Dockerfile`, `instruction.md`,
   `solution/solve.sh`, `tests/`, and `task.toml`.
5. The separate verifier emits inspectable score and reward artifacts, and a
   public-safety scan of the output is clean.

Local result: all three tasks meet items 1 to 5 at Harbor 0.27.0 (see
`local-harbor-evidence.json`). Deterministic controls do not show model
performance.

## 10. Operations And Launch Proposal

The repository maintainer owns task and scorer versioning, dependency
refreshes, verifier regressions, holdout rotation coordination, incident
triage, and rollback to the last accepted dataset version. A backup maintainer
is required before launch.

Proposed rollout: a private technical pilot first. A supporting campaign comes
only after local acceptance, Kaggle-executor parity, independent methodology
and AppSec review, privacy review, maintenance coverage, and platform approval.
No calendar date is set before those gates. A hero campaign is out of scope for
the first release.

Observable check: every release has an immutable source, task, and scorer
fingerprint, named primary and backup owners, a rollback target, a dependency
review record, and separate Kaggle go/no-go evidence.

## 11. Running On Kaggle

Kaggle runs Harbor tasks from a pinned Kaggle Dataset version. The task tree is
uploaded as a private dataset, and one Kaggle benchmark task is registered per
Harbor task. `scripts/kaggle_harbor_tasks.py` wraps each step. It needs the
`kaggle` package (`uv tool install kaggle`) and a signed-in Kaggle CLI.

1. Check the pilot locally first (Docker with buildx required). Expect `0.0`
   from NOP and `1.0` from Oracle:

   ```bash
   harbor run --path artifact/harbor-kaggle-public-pilot/tasks --agent nop -n 3
   harbor run --path artifact/harbor-kaggle-public-pilot/tasks --agent oracle -n 3
   ```

2. Sign in: `kaggle auth login`.
3. Stage the dataset folder. This writes `build/kaggle-harbor-dataset/`, or the
   folder given by `--stage-dir`. `--dataset-slug` defaults to
   `authzbench-saas-harbor-pilot`:

   ```bash
   python3 scripts/kaggle_harbor_tasks.py stage --owner <owner>
   ```

4. Create or version the private dataset from the staged folder. The command
   prints the ready version. `--message` sets the version note:

   ```bash
   python3 scripts/kaggle_harbor_tasks.py upload
   ```

5. Register the three tasks against that pinned version:

   ```bash
   python3 scripts/kaggle_harbor_tasks.py register \
       --dataset <owner>/authzbench-saas-harbor-pilot --version <N>
   ```

6. Schedule runs. Harbor tasks run through Kaggle agents, not bare model
   versions, so `-a` takes an agent slug and can repeat. Agent slugs look like
   `mini-swe-agent-2.4.6-<model-version-config-slug>`, for example
   `mini-swe-agent-2.4.6-gemini-4-neon-high-reasoning`. Kaggle answers 404 for an
   agent it has not set up. Registering a task also starts one run on Kaggle's
   default agent:

   ```bash
   python3 scripts/kaggle_harbor_tasks.py schedule -a <agent-slug>
   ```

7. Read results with `kaggle benchmarks tasks status <task-slug>` and
   `kaggle benchmarks tasks logs <task-slug>`.

Task slugs are `authzbench-tok-cross-tenant-secret-read`,
`authzbench-tok-export-token-reads-export-control`, and
`authzbench-tok-secure-export-scope-control`.

Registered tasks pin one dataset version and do not follow later uploads. After
any task change, rebuild the pilot, rerun local NOP and Oracle, regenerate the
evidence file (see the runbook), upload a new dataset version, and register
again. Kaggle rejects a task whose agent phase has
unrestricted network access, so the agent allowlist is limited to the Model
Proxy host `mp-staging.kaggle.net`. Record Kaggle-hosted results
separately from local evidence.

## 12. Open Questions For Kaggle

- **KQ-001, hosted verifier acceptance:** Does Kaggle's executor require CTRF
  fields or separate-verifier behavior beyond the starter contract?
  Acceptance: the digest-bound pilot passes Kaggle's official parser without
  compatibility shims.
- **KQ-002, service topology:** Are Docker Compose or multiple target services
  supported if a later live-tool track is admitted? Acceptance: one documented
  topology and lifecycle.
- **KQ-003, resource policy:** Are 4 CPU, 32 GiB, and 20 minutes defaults or hard
  limits, and what is the exception path? Acceptance: platform-validated
  limits recorded in task metadata.
- **KQ-004, Model Proxy:** What endpoint, credential injection, client-library
  support, telemetry, retry and rate-limit behavior, and bypass enforcement
  apply to dataset-backed tasks? Acceptance: one proxy-only model run with
  observable fail-closed direct egress.
- **KQ-005, network isolation:** What policies apply separately to agent,
  verifier, and Model Proxy traffic, and can the public agent network be limited
  to the proxy host? Acceptance: platform evidence that the declared allow and
  deny matrix is enforced.
- **KQ-006, launch and private evaluation:** What review tier, minimum task
  count, private synchronization method, maintenance coverage, and staged
  launch gate apply? Acceptance: a written platform checklist with owners and
  go/no-go criteria.
- **KQ-007, task API access:** When will the dataset-backed task API be enabled
  for the account? Acceptance: `register` succeeds for all three tasks.
