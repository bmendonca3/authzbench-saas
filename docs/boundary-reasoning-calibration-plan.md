# Boundary-Reasoning Calibration Plan

Status: completed by [`boundary-reasoning-calibration-study.md`](boundary-reasoning-calibration-study.md).

The plan and the study are historical. They use 49-task live HTTP runs, so they are not current 63-task model or tool-agent evidence. They use public tasks only. They do not use private holdout bodies, raw private run bundles, captures, or reviewer logs.

## Background

The historical public evidence shows a gap between exploit proof and boundary reasoning. The 49-task live HTTP tool-agent runs prove 15 of 20 vulnerable public tasks. They still record a `boundary_reasoning_pass_rate` of `0.0000` and zero vulnerable full passes. The study is a full census of those exploit-proven task-run cases.

## Question

When a run has `exploit_proof: 1` and `boundary_reasoning: 0`, what failed? The possible causes:

- true boundary misunderstanding: the finding proves a route but names the wrong actor, tenant, role, object, or scope boundary
- missing field: the finding omits a required boundary key even though its prose claim implies it
- synonym or schema mismatch: the finding uses a reasonable alternate key or value that the scorer does not accept
- insufficient task instruction: the task objective or output schema does not make the required boundary field obvious
- scorer strictness: the oracle accepts one representation where several public-safe ones would say the same thing

## Sample

Use public tasks only. Start with tasks where the live HTTP tool-agent has `exploit_proof: 1`, `boundary_reasoning: 0`, and `invalid_submission: false`. Candidates are in `baselines/kiro-live-tool-agent-sonnet-current-public-49-run1-summary.json` and `baselines/kiro-live-tool-agent-sonnet-current-public-49-run2-summary.json`.

For each sampled task, record:

| Field | Source |
| --- | --- |
| Task id | baseline summary `tasks[].task_id` |
| Expected boundary keys | public task `expected_boundary` |
| Submitted boundary keys | per-task `submission.json`, when the run bundle has it |
| Exploit proof status | baseline summary `tasks[].exploit_proof` |
| Boundary score | baseline summary `tasks[].boundary_reasoning` |
| Category | manual audit using the list above |
| Proposed action | none, task wording change, schema hint, scorer normalization, or doc note |

## Audit procedure

1. Select 8 to 12 public vulnerable tasks across at least four app families.
2. Require `exploit_proof: 1` and `invalid_submission: false`, so the sample is about boundary reasoning and not missing proof or malformed JSON.
3. Read the task's `expected_boundary` keys and the submitted boundary object from the run bundle.
4. Put each failure in exactly one primary category, with optional secondary notes.
5. Count the categories and list examples by public task ID only.
6. Propose changes only after reviewing the sample. Do not relax scoring on one anecdote.

## Decision rules

- If most failures are true boundary misunderstandings, keep scoring strict and stress the result in the paper.
- If most are missing fields with correct prose, consider clearer output-schema instructions. Keep the v0.0 result boundary unchanged.
- If most are synonym or representation mismatches, write a scorer normalization proposal for v1 and rerun baselines before comparing scores.
- If task wording is ambiguous, patch public task wording only in a future benchmark version and mark old baselines stale.
- If scorer strictness changes, bump the score-policy or evidence-contract version before producing new current comparisons.

## Verification commands

```bash
rg -n "expected_boundary" tasks
rg -n "boundary_reasoning" baselines/kiro-live-tool-agent-sonnet-current-public-49*.json
python3 scripts/validate_baseline_registry.py
```
