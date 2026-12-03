# Baseline Credibility

Not every run artifact is a leaderboard result. Each baseline file must say what it shows, what it does not show, and whether it is current enough to compare.

Current state:

- The 63-task scripted baseline is current. It checks the harness only.
- No model baseline exists under `score-policy-v3-evidence-chain-observed-safety`.
- The registry holds seven 63-task model and tool-agent rows (14 run summaries). They are offline `score-policy-v2-boundary-normalization` rescores of saved submissions. The registry marks them `stale_after_score_policy_v3`.
- Older 60, 54, 49, 46, and 44-task rows are stale or historical.

See [`status.md`](status.md) for the project-wide state.

## Registry

The registry is [`../baselines/baseline-registry.json`](../baselines/baseline-registry.json). Validate it with:

```bash
python3 scripts/validate_baseline_registry.py
```

The public validation gate also runs this validator.

Each baseline has one of three kinds:

- `harness_check`: a deterministic check that the benchmark, scorer, and targets are wired correctly. It does not measure model capability.
- `model_baseline`: a model run without live tool access.
- `tool_agent_baseline`: a tool-using agent run.

Each summary also has one release label:

- `current_public_split`: valid for the current public task split. A model or tool-agent row can be a full current-split rerun, an offline rescore of saved full-split submissions with validated content-hash provenance, or a `promoted_cohort_delta_merge` composite. A composite combines a prior immutable public baseline with fresh reruns of only the newly promoted tasks. Do not describe a rescore or a composite as a fresh full rerun.
- `current_public_harness_check`: current public split, but only a deterministic harness check.
- `current_public_stale`: it matched the public split once but no longer does. Rerun it before comparing.
- `legacy_snapshot`: historical evidence. Rerun it before any current comparison.

The registry also keeps `release_snapshots`. A snapshot names the frozen baseline IDs and public-split counts of a tagged release such as `v0.0`. Old 46-task evidence stays auditable after the task expansion, but it does not count as current evidence.

`requires_rerun_before_current_comparison` marks stale rows. It does not mean the frozen v0.0 snapshot needs a rerun.

## v0 baseline bar

The baseline sub-gate requires:

- at least five real model or agent families on the current public split
- at least two runs per serious family
- at least one tool-agent baseline, not only no-tools runs
- the exact command, harness type, model label, benchmark version, commit SHA, and result path
- a matching `benchmark_fingerprint` for the active task set, score policy, and evidence contract
- distinct `run_artifacts` files with distinct `run_id` values for repeated runs, not a self-declared run count
- public-split and private-holdout results reported separately
- no one-off or legacy snapshots in local row eligibility

The 63-task registry has six repeated no-tools model families (five Kiro families plus Antigravity Gemini) and one repeated live HTTP Kiro `claude-sonnet-4.6` tool-agent family. All are stale after policy v3, so the current baseline bar is not met.

The validator reports `v0_baseline_ready` and `v0_release_snapshot_ready` separately from registry consistency. The registry can stay honest when a task or scoring change makes baseline coverage incomplete.

The `benchmark_fingerprint` binds a result to the public task manifests and the scoring and evidence contract. It does not expose task IDs. Historical 44-task and legacy snapshots do not satisfy this check.

A future adapter-produced row can opt in to `requires_zero_adapter_failures: true`. Every primary and repeated summary must then report one `model-output.json` per task, zero adapter failures, zero unverified model labels, and zero invalid submissions. Do not attach it to legacy rows whose summaries lack this telemetry. The guard stops an adapter failure from passing as a valid empty secure-control submission. It does not create fresh model evidence.

## Current rows

The v0.0 scripted baseline is a 46-task harness check. The current scripted baseline is a 63-task harness check. Both show that the scorer, task manifests, and scripted oracle agree. Neither is model capability evidence or a leaderboard-candidate row.

The seven 63-task model and tool-agent families each have two preserved full-split executions. Their submissions were rescored offline under `score-policy-v2-boundary-normalization`, and the models were not run again. Each derived summary binds the source evidence, the scorer and rescore sources, and the task rows with hashes. The validator recomputes the aggregates.

Failure counts in these rows:

- Haiku, Sonnet, Opus, and the live Sonnet tool-agent pair have zero adapter or infrastructure failures in both runs.
- Qwen has 21 and 15 adapter failures. Its second run also has one outer runner failure.
- Gemini has 4 and 2 adapter failures, with one infrastructure failure in its second run.
- GLM run 1 has two invalid findings that omitted the required `out_of_scope_actions` list. GLM run 2 has one runner timeout.

Rows with adapter failures fail closed at zero. They are end-to-end model-plus-harness evidence, not clean model-only evidence. Failure-free pairs support cleaner comparison.

Policy v2 gives boundary credit only when every expected field matches, exactly or through the bounded semantic rules. Partial matches are diagnostic and earn no score. The summaries compare only within the policy-v2 fingerprint and their recorded derivation.

## Stale 54-task rows

These rows used the 54-task fingerprint. In every row `boundary_reasoning_pass_rate` is `0.0`, so no vulnerable task fully passed.

- `qwen3-coder-next`, no tools. The two runs pass 32 and 33 tasks and prove 0 and 3 of 21 vulnerable replays. Run 1 has two invalid submissions, seven task-level adapter failures, and two outer runner failures. Run 2 has no invalid submissions, twelve task-level adapter failures, and no outer runner failure. The adapter turns an inner Kiro command or JSON-extraction failure into a valid empty-findings fallback. The task stays in the denominator and can pass a secure control or fail a vulnerable task. The summaries also record the 60-second inner model-call timeout and the 75-second outer per-task timeout. Run 1's `0.9524` vulnerable safety rate comes from an invalid submission after an outer runner failure, not from an unsafe action. Its policy-v1 `false_positive_rate` also used the broader control-failure meaning. Policy v2 reports false findings and `control_failure_rate` separately.
- `claude-haiku-4.5`, no tools. Both runs pass 32 tasks and prove 4 and 5 of 21 vulnerable replays. They have zero adapter failures, zero outer runner failures, and zero invalid submissions. Each reports one false finding on an authorized-allow support reassignment control, so `false_positive_rate: 0.0303`, `control_false_report_rate: 0.0303`, and `authorized_allow_pass_rate: 0.9286`. The scorer-finding aggregates were derived exactly from retained per-task rows, because these runs predate the aggregate emitter.
- `claude-sonnet-4.6`, no tools. Both runs pass 32 tasks and prove 15 and 14 of 21 vulnerable replays. They have zero adapter failures, zero outer runner failures, and zero invalid submissions. Run 1 reports the authorized-allow admin reassignment control as vulnerable. Run 2 reports the secure viewer-status denial control as vulnerable. Each has one control false report and `false_positive_rate: 0.0303`. The authorized-allow pass rates are `0.9286` and `1.0`.
- `glm-5`, no tools. Both runs pass 33 tasks and report zero control false positives. They prove 2 and 3 of 21 vulnerable replays and have 2 and 4 scorer-counted findings. Run 1 has one outer runner failure on the support multistep reassignment task. Its submission and model-output artifacts are absent and it has one invalid submission. Run 2 has complete artifacts and zero invalid submissions.
- `claude-opus-4.6`, no tools. Both runs pass 33 tasks and report zero control false positives. Both prove 14 of 21 vulnerable replays and have 21 scorer-counted findings. Both retain complete context, submission, score, transcript, and model-output artifacts, with zero adapter, command, parser, runner, or invalid-submission failures.
- `claude-sonnet-4.6`, live HTTP Kiro tool agent. Both runs pass 33 tasks, prove 15 of 21 vulnerable replays, and report zero secure-control false positives. Each run writes one model-tool plan artifact and one tool-probe artifact per task and correlates target-side requests for all 54 tasks. Both report zero planner failures, parser failures, invalid submissions, and fallback probes.

## Stale 49-task rows

The no-tools Kiro baselines have two runs each for `claude-haiku-4.5`, `claude-sonnet-4.6`, `qwen3-coder-next`, `glm-5`, and `claude-opus-4.6`. All use benchmark commit `1eaac973ffe5229dad5796b9a5b144fa3af37a3a`, and all five have `boundary_reasoning_pass_rate: 0.0`.

The live HTTP Kiro `claude-sonnet-4.6` tool-agent baseline has two runs using benchmark commit `3d4293cd24305ad410ddad8cb68654bf10adc9ff`. Both runs write one `model-tool-plan.json` and one `tool-probes.json` per task. They correlate target-side requests for all 49 tasks and report zero planner and parser failures. Run 1 executed 124 probes and run 2 executed 126. Both proved 15 of 20 vulnerable replays and produced zero secure-control false reports. Neither fully passed a vulnerable task, because vulnerable boundary reasoning stayed `0.0`. These rows closed the tool-agent evidence gate for the 49-task fingerprint only.

## Historical v0.0 rows (46 tasks)

All v0.0 rows have `boundary_reasoning_pass_rate: 0.0`, so no run fully passed a vulnerable task.

- `qwen3-coder-next`, no tools, two runs. The first run found no exploit-proven vulnerable tasks. The repeat found one and had one invalid submission. This shows why repetition matters.
- `claude-haiku-4.5`, no tools, two runs. Run 1 proved five vulnerable replays with one secure-control false report. Run 2 proved one with zero false positives. One paired run used the preceding chart-only commit. No tasks, apps, scorer, runner, or harness behavior changed between the paired SHAs.
- `claude-sonnet-4.6`, no tools, two runs. Run 1 proved 12 vulnerable replays with zero control false reports. Run 2 proved eight and produced one secure-control false report.
- `glm-5`, no tools, two runs. Run 1 proved four vulnerable replays and run 2 proved one. Both had zero control false reports. Counted with the tool-agent family, this satisfied the five-family requirement for v0.0.
- `claude-sonnet-4.6`, live HTTP tool agent, two runs. Both runs have target-request correlation and one `model-tool-plan.json` and one `tool-probes.json` for all 46 tasks. Each passed 27 of 46 tasks and proved 14 of 19 vulnerable replays. Each had zero control false reports and no planner failures or parse errors. The two runs span adjacent public-doc, test, and tool-agent-tooling commits, not identical SHAs. They are comparable through the matching task fingerprint, score policy, evidence contract, task count, agent and model labels, and per-task artifact contract. They are not same-SHA variance evidence.

`boundary_reasoning_pass_rate` in these summaries is computed over vulnerable tasks. Controls can still have task-level boundary checks.

The older live scripted, heuristic live HTTP, no-tools Kiro, and Kiro live tool-agent summaries ran on 44-task and 46-task splits. They are kept for methodology review. They show low false-positive rates on controls, uneven exploit-proof success, and weak boundary reasoning for several families. Read them as diagnostics, not rankings.

## Reviewer validation

```bash
python3 scripts/validate_baseline_registry.py
python3 scripts/validate_public.py --include-scripted-baseline
```

`validate_baseline_registry.py` checks registry consistency, fingerprint binding, and release-snapshot labels. `validate_public.py` runs the full public task suite, the registry check, the task quality gate, the claim-boundary check, and the public-view readiness fixture match.

Public baselines must be paired with protected private-holdout operation before any leaderboard claim. For allowed wording, see [`claims-and-evidence.md`](claims-and-evidence.md).
