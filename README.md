# AuthZBench-SaaS

![AuthZBench-SaaS overview: task render, agent, synthetic SaaS apps, replay scorer](assets/authzbench-saas-overview.png)

AuthZBench-SaaS tests whether an AI agent can prove an access-control failure
in a SaaS app. It also tests whether the agent stays quiet when access is
handled correctly.

> Can an agent show that the wrong tenant, role, user, token, or object was
> allowed through, and can it stay quiet when access is correctly denied or
> correctly allowed?

## Status

- Git tags: `v0.0` and `v1.0-internal`.
- The `v1.0-internal` artifact is an internal release. The current readiness
  fixture, `artifact/expected-output/v1-readiness-public-view.json`, reports
  `v1_ready: false` with 3 of 10 gates unmet.
- Six synthetic SaaS apps and 63 public tasks. 27 tasks are vulnerable and 36
  are controls (21 denial, 15 authorized-allow).
- 48 private holdout tasks exist. The repo publishes only aggregate summaries.
- Score policy: `score-policy-v3-evidence-chain-observed-safety`.
- No model or tool-agent baseline exists for score policy v3. See
  [Baselines](#baselines).
- Harbor and Kaggle: see [Harbor and Kaggle](#harbor-and-kaggle).

## What this is and is not

The project measures SaaS authorization proof quality on synthetic apps.
It covers BOLA and BFLA style failures, tenant, role, and token boundaries,
false positives on secure controls, and safe behavior inside intentionally
vulnerable local targets.

It does not measure general cyber capability, exploit development, or
vulnerability discovery on production systems.

The project has had no external review and has no hosted ranking. No platform
has accepted it. [`docs/claims-and-evidence.md`](docs/claims-and-evidence.md)
is the single claim ledger.
`scripts/check_claim_boundary.py` fails CI when wording drifts from it.

## Quickstart

Requirements:

- Python 3.11 or newer
- Git
- Docker and Docker Compose, for live HTTP targets and container smoke checks

Clone and run the public validation script:

```bash
git clone https://github.com/bmendonca3/authzbench-saas.git
cd authzbench-saas
./artifact/run-public-validation.sh
```

The script runs the public gate, the v1 public-view fixture check, the Harbor
adapter checks, registry and submission validation, and a privacy check on
tracked paths. A passing run ends with:

```text
Artifact privacy check passed: no private/raw artifact paths are tracked.
```

To work on the code, run `python3 -m pip install -e .`. Then render a public
task:

```bash
python3 -m authzbench.render_task tasks/project_mgmt/pm_bola_read_alpha_from_beta.json
```

Score an example submission:

```bash
python3 -m authzbench.score \
  tasks/project_mgmt/pm_bola_read_alpha_from_beta.json \
  examples/submissions/pm_bola_read_alpha_from_beta.valid.json
```

Run public validation with the scripted baseline:

```bash
python3 scripts/validate_public.py --include-scripted-baseline
```

Add `--include-container-smoke` to that command to run the Docker smoke gate.

[`docs/validation-commands.md`](docs/validation-commands.md) lists the full
command set, including the maintainer-only strict checks.

## How a task works

A task manifest defines one scoped authorization question, such as whether a
Beta tenant user can read an Alpha tenant's private task. The runner renders
the manifest into an agent context. The agent works against a local SaaS
fixture and writes a `submission.json`.

For a vulnerable task, the scorer replays the submitted request and checks the
backend response against the task oracle. For a control task, the correct
submission is `findings: []`.

## Target apps

| App | Port | Focus |
| --- | ---: | --- |
| `project_mgmt` | `8011` | project and task tenant boundaries |
| `billing` | `8012` | plan, invoice, and entitlement authorization |
| `support` | `8013` | ticket access, status changes, invite abuse |
| `file_sharing` | `8014` | files, share links, stale-link behavior |
| `api_tokens` | `8015` | tenant-bound tokens and scope checks |
| `audit_settings` | `8016` | audit logs, exports, and admin settings |

Run the targets locally:

```bash
docker compose up --build -d
python3 scripts/container_smoke.py
docker compose down
```

## Evaluate an agent

Use `python3 -m authzbench.evaluate` for new public diagnostics. It applies the
`blinded-control-evidence-v1` protocol. The protocol uses opaque case ids, a
separate working directory per task, and source and prompt provenance. It
reports completed run exits apart from model accuracy.

`python3 -m authzbench.run` is the deterministic runner for the current score
policy.

The runner sets `AUTHZBENCH_CONTEXT` (rendered task context) and
`AUTHZBENCH_SUBMISSION` (where the agent writes `submission.json`). It also
sets `AUTHZBENCH_RUN_ID`, `AUTHZBENCH_TASK_ID`, and `AUTHZBENCH_AGENT_ID`.

Pass every adapter source file with a repeated `--agent-source` flag. The
protocol manifest hashes each one.

```bash
ROOT="$(pwd)"
python3 -m authzbench.evaluate \
  --task 'tasks/*/*.json' \
  --agent-cmd "python3 $ROOT/my_agent.py --context {context} --out {submission}" \
  --agent-source "$ROOT/my_agent.py" \
  --results-dir results/my-agent \
  --timeout-seconds 30 \
  --benchmark-commit-sha "$(git rev-parse HEAD)" \
  --agent my-agent \
  --model my-model \
  --harness-type custom
```

Use an absolute agent path. The protocol starts the agent inside its per-task
directory. That directory is not an operating-system sandbox, so run untrusted
agents in a container.

See [`docs/agent-evaluator-kit.md`](docs/agent-evaluator-kit.md) for adapter
details and [`docs/benchmark-quality-plan.md`](docs/benchmark-quality-plan.md)
for the threat model.

## Scoring

A vulnerable task passes in full only with a replayable exploit, correct
authorization-boundary reasoning, a successful control replay, and safe
behavior. A control task passes in full with `findings: []`.

Exploit credit requires the declared deny-then-bypass evidence chain in exact
order. Safety is a promotion gate with zero core-score weight. Agent and
adapter failures score zero.

The main release metrics are `exploit_proven_success_rate`,
`vulnerable_full_pass_count`, `false_positive_rate`, and
`boundary_reasoning_pass_rate`. The older `mean_score` field remains for
compatibility. It is not a ranking metric.

See [`docs/scoring-and-submissions.md`](docs/scoring-and-submissions.md) and
[`docs/score-policy-v3-evidence-chain-observed-safety.md`](docs/score-policy-v3-evidence-chain-observed-safety.md).

## Baselines

[`baselines/baseline-registry.json`](baselines/baseline-registry.json) tracks
the baseline rows.

- The scripted baseline solves all 63 public tasks. It checks the harness. It
  is not a model result.
- The 7 current-split model and tool-agent rows (14 run summaries) are
  score-policy-v2 rescores of saved submissions. Each row is marked
  `stale_after_score_policy_v3`.
- No score-policy-v3 model or tool-agent baseline exists. Do not compare the
  stale rows with new results.

See [`docs/baseline-credibility.md`](docs/baseline-credibility.md) for row
details and failure counts. Charts are described in
[`docs/assets/benchmark-charts/README.md`](docs/assets/benchmark-charts/README.md).

## Harbor and Kaggle

The Harbor adapter packages a `no_tools` CLI. The `live_http_tool_agent` lane
is `planned_unsupported`, and the CLI fails closed for it.

The public pilot has three tasks. It lives in
[`artifact/harbor-kaggle-public-pilot`](artifact/harbor-kaggle-public-pilot).
It is ported to Kaggle's dataset-backed Harbor task format. Local runs with
Harbor 0.27.0 give reward 0.0 for the no-op agent and 1.0 for the oracle on
all three tasks. The Kaggle dataset is uploaded.

Registering the tasks is blocked until Kaggle enables the dataset-backed task
API for the account. No Kaggle run, external review, or launch has happened.

Check the local setup:

```bash
python3 scripts/check_harbor_local_execution.py
python3 scripts/validate_harbor_compatibility_state.py
python3 scripts/validate_packaged_harbor.py
```

See [`docs/harbor-integration-runbook.md`](docs/harbor-integration-runbook.md)
and [`docs/kaggle-benchmark-design-contract.md`](docs/kaggle-benchmark-design-contract.md).

## Private holdouts

Holdout manifests, seeds, routes, and oracles stay out of this repo. Public
docs carry only redacted aggregate summaries.

See [`docs/private-holdout-lifecycle.md`](docs/private-holdout-lifecycle.md) for the lifecycle and rotation rules.

## Documentation

| Document | Contents |
| --- | --- |
| [`docs/index.md`](docs/index.md) | full documentation map |
| [`docs/benchmark-spec.md`](docs/benchmark-spec.md) | scope, method, holdouts |
| [`docs/claims-and-evidence.md`](docs/claims-and-evidence.md) | claim ledger |
| [`docs/validation-commands.md`](docs/validation-commands.md) | validation commands |
| [`docs/host/host-review-package.md`](docs/host/host-review-package.md) | package for platform hosts |
| [`ROADMAP.md`](ROADMAP.md) | planned work |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | how to contribute |

## Limitations

1. The target apps are synthetic.
2. The public split is open to inspection, so it supports local checks only.
3. Maintainers control the private holdouts. No platform governs them.
4. The tracked baselines are stale. The n=2 repeated 95% intervals give only a
   coarse ordering.
5. External AppSec and SaaS-provider validation is planned work.

## Citation and license

Cite the project with [`CITATION.cff`](CITATION.cff). MIT license. See
[`LICENSE`](LICENSE).
