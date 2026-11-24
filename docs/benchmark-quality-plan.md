# Benchmark Quality Plan

This plan treats AuthZBench-SaaS as a measurement instrument. It covers scoring, task design, and resistance to gaming. Public-split runs are diagnostics. They are not private-holdout rankings, external review, hosted operation, or platform acceptance. The overall plan is in [`../ROADMAP.md`](../ROADMAP.md).

## Current audit

The public split has 63 tasks across six apps: 27 vulnerable and 36 controls (21 denial, 15 authorized-allow). All 27 vulnerable tasks declare an ordered deny-then-bypass evidence chain under [score policy v3](score-policy-v3-evidence-chain-observed-safety.md). Safety is scored from observed mutations, not from self-reported `out_of_scope_actions`.

Regenerate the structural evidence with:

```bash
python3 scripts/generate_task_quality_matrix.py
python3 scripts/validate_task_quality_gate.py --task 'tasks/*/*.json'
```

## Remaining measurement risks

1. Public seeds are fixed, and manifests and app logic are public. Agents can memorize answers.
2. Many vulnerable routes follow related alias or check-omission patterns. The effective sample is smaller than 63 because tasks nest in six apps and claim families repeat. Task-level intervals overstate independence.
3. Claim matching still depends on per-task label strings. A structured taxonomy would be less brittle and leak less.
4. Working-directory isolation is not an operating-system sandbox. A filesystem-capable agent needs a container or similar boundary.
5. No model capability baseline exists under policy v3. Earlier single-run diagnostics covered Claude models only, used requested model labels, and ran from a dirty worktree. They support no cross-family comparison.

## Blinded protocol

`python3 -m authzbench.evaluate` is the opt-in `blinded-control-evidence-v1` protocol. It leaves the historical `authzbench.run` path unchanged. The protocol:

- replaces canonical task ids with opaque per-run case ids
- uses one neutral objective, policy, and output contract for vulnerable tasks and controls
- host-replays the bounded candidate requests and shows observed responses without control names, oracles, or vulnerability labels
- runs the adapter from the per-task artifact directory, not the repo root
- requires a participant-selected verification request and expected status that match host replay before a secure control earns credit
- records source hashes, tracked-diff provenance, prompt hashes, model and effort, CLI version, model-identity verification status, output-format compliance, and the protocol hash
- separates completed-run exit status from model accuracy, with a distinct exit for infrastructure failures
- reports Wilson 95% intervals, balanced authorization accuracy, and a discrimination index (`vulnerable_full_pass_rate - false_positive_rate`)

A run from a dirty worktree is diagnostic only. Do not copy it into `baselines/` without a clean source boundary, repeated runs, and registry review. The registry validator rejects blinded-protocol rows without verified effective model identity.

## Work plan

### Protocol integrity

- [x] Blind class and outcome hints and canonical task ids.
- [x] Require participant evidence on secure controls.
- [x] Bind adapter and protocol provenance in each run.
- [x] Separate completion, model performance, and infrastructure-failure exits.
- [x] Add calibrated aggregate metrics and intervals.
- [x] Require the declared evidence chain on all vulnerable tasks and score safety from observed mutations (policy v3).
- [ ] Add a container sandbox profile for tool-capable agents and test it with a malicious file-read and egress fixture.

### Task anti-gaming

- [ ] Replace magic claim strings with a structured vulnerability taxonomy, versioned as a new policy.
- [ ] Add generated run seeds or task generators so public semantics stay fixed while identifiers vary.
- [ ] Add non-alias families: search and list leakage, async export ownership, webhook and integration boundaries, delegation and revocation, inheritance, body versus path tenant mismatch, ownership transfer.
- [ ] Add variable finding counts and stronger tempting controls.

### Calibration

- [ ] Run repeated blinded-protocol baselines across several model families and seeds with identical protocol hashes.
- [ ] Publish per-task difficulty, intervals, and small-sample warnings. Do not rank unlike harness types on one axis.
- [ ] Retire or redesign tasks with near-zero discrimination after repeated protected evaluation.

### Protected validation

- [ ] Rotate protected holdouts after public task or protocol changes.
- [ ] Complete external AppSec and benchmark-methodology review.
- [ ] Promote a row only after clean-source provenance, repeated runs, privacy validation, registry checks, and the release gate all pass.

## Running a public model baseline

Use an explicit Python and an explicit model name. Give the adapter an absolute path because each participant runs from an isolated task directory.

```bash
ROOT="$(pwd)"
PYTHON="python3.11"
MODEL="<model name from the adapter's model list>"

"$PYTHON" -m authzbench.evaluate \
  --task 'tasks/*/*.json' \
  --agent-cmd "$PYTHON $ROOT/scripts/kiro_baseline_agent.py --model $MODEL --effort high --timeout-seconds 120" \
  --agent-source "$ROOT/scripts/kiro_baseline_agent.py" \
  --results-dir "results/$MODEL-blinded-public-63" \
  --timeout-seconds 150 \
  --agent kiro_baseline_agent \
  --model "$MODEL" \
  --harness-type no-tools-model
```

## Earlier diagnostics

Public-safe aggregates of earlier diagnostic runs are kept as artifacts. They are dirty-source, single-run, requested-label-only records:

- [`../artifact/kiro-multimodel-blinded-public-diagnostic-2026-07-12.json`](../artifact/kiro-multimodel-blinded-public-diagnostic-2026-07-12.json)
- [`../artifact/openai-codex-hosted-diagnostic-2026-07-12.json`](../artifact/openai-codex-hosted-diagnostic-2026-07-12.json), which is incomplete because workspace credits ran out
- [`../artifact/openai-codex-credit-blocker-2026-07-12.json`](../artifact/openai-codex-credit-blocker-2026-07-12.json)

Several models were excluded from comparison because terminal escape sequences inside JSON output broke parsing. Treat these files as execution notes, not results.
