# Score Stability Policy

Tasks and the scorer will keep changing. This policy keeps old scores understandable when they do.

## Score states

| State | Meaning |
| --- | --- |
| `current_public_split` | Valid for the current public task set and scorer profile. Model and tool-agent rows must say whether they are runner-emitted full reruns, `promoted_cohort_delta_merge` composites, or offline rescores of saved full-split submissions. |
| `current_public_stale` | Run on a recently replaced public task set. Useful context. Rerun before any current comparison or v0 claim. |
| `current_private_holdout` | Maintainer-side private holdout run, used as release-candidate evidence. |
| `legacy_snapshot` | Historical run. Not comparable to current results. |
| `deprecated` | Do not use for current comparisons. |

## Score-policy revisions

A scoring-policy change is a release boundary. Every `benchmark_fingerprint` names the active policy, and an artifact is current only for that exact policy.

The active policy is [`score-policy-v3`](score-policy-v3-evidence-chain-observed-safety.md). It requires the exact deny-then-bypass chain and treats observed mutation safety as a zero-weight promotion gate. Policy v2 corrected boundary normalization. Its offline rescores and all policy-v1 evidence are immutable and historical.

An offline rescore must keep its source digests and be labeled a rescore, never a fresh execution. The preserved policy-v2 submissions lack the policy-v3 evidence chain and observed-safety evidence. Another offline rescore cannot make them current v3 evidence. Fresh execution is required.

The moves from v1 to `score-policy-v2-boundary-normalization` and from v2 to `score-policy-v3-evidence-chain-observed-safety` break comparability on purpose. Policy v2 evaluates complete structured boundary matches independently. Policy v3 keeps that rule, requires the whole ordered authorization evidence chain, and separates the core 50/30/20 score from the observed-safety promotion gate.

## When scores become legacy

Mark prior scores `legacy_snapshot` when any of these change:

- task manifests are added, removed, or materially edited
- scorer pass/fail logic changes
- v0-candidate metric definitions change
- target app authorization behavior changes
- route aliases, decoys, or seed behavior change in a way that affects tasks
- baseline adapter behavior changes materially

## Task additions

A new public task needs:

- a synthetic-only task manifest
- a vulnerable or secure-control label
- `control_type` for secure controls
- a deterministic replay oracle and controls
- a task-quality rubric review
- manifest validation and public validation

Private holdout additions stay out of public Git history.

## Promoted-composite baselines

When a small private-prep cohort is promoted into `tasks/`, a current baseline can be refreshed by merging an immutable prior public-split summary with fresh reruns of exactly the promoted tasks. These rows must:

- use `baseline_construction: promoted_cohort_delta_merge`
- set `not_full_rerun: true`
- keep the base and delta summary paths
- recompute the current public benchmark fingerprint

The approved wording is "current promoted-composite baseline for the current public split." Do not call these rows "fresh full reruns" or "fresh 63-task reruns" unless every public task was rerun.

## Task removals

A removal should record:

- the reason
- whether prior scores are now legacy
- whether another task covers the same app, boundary, and control type
- release-note or changelog coverage, when a public release exists

Do not silently remove tasks from a scored release line.

## Scorer changes

A scorer change should say whether it affects:

- exploit proof
- boundary reasoning
- false-positive control
- safety
- target-request correlation
- invalid-submission handling
- `v0_mean_score`
- legacy `mean_score`

If it changes pass/fail behavior, rerun the current public baselines before using the new scorer in public comparisons.

For a scorer-only change, an offline rescore can replace model re-execution when per-task submissions and execution metadata exist. The derived summary must:

- identify the old and new score-policy versions
- state that model execution was not repeated
- hash the source summary, submission, and score sets and the current scorer and rescore sources
- bind the derived task rows
- recompute all aggregates
- keep adapter and runner failures fail closed

Call it an offline rescore of saved submissions, not a fresh model rerun.

## Leaderboard compatibility

Leaderboard-candidate rows are comparable only when they share the same:

- benchmark version or release archive
- scored split
- scorer profile
- score-policy version and result derivation
- task set
- local row eligibility policy

The validator encodes these in `comparability_key`. Compare rows directly only when the key matches. The key includes the benchmark version and commit, not only task hashes.

Eligibility needs a runner-emitted `benchmark_fingerprint`. A fingerprint rebuilt after the fact is historical evidence, not proof of the contract used during execution. Repeated eligible rows also need one matching source summary per run, so variance can be recomputed.

Protected summaries carry a deterministic runner-integrity envelope that detects altered execution metadata. It is not a signature and does not replace a hosted submission trust boundary. Private-row eligibility also requires host private-path denial. Older workspace-only runs stay historical.

Do not mix public-split development runs with private-holdout leaderboard-candidate rows as one evidence class.

See also [`scoring-and-submissions.md`](scoring-and-submissions.md) for worked examples of every per-task verdict shape.
