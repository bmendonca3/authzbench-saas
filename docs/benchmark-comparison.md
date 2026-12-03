# Benchmark Comparison

AuthZBench-SaaS is a narrow benchmark. It tests one security class, SaaS authorization proof, on synthetic multi-tenant apps. This page shows how that differs from other well-known benchmarks.

For what the project does and does not claim, see [`claims-and-evidence.md`](claims-and-evidence.md). For current state, see [`status.md`](status.md).

## SWE-bench

SWE-bench uses real GitHub issues, repositories, and test suites. The agent writes a patch that makes the tests pass.

In AuthZBench-SaaS the agent writes a JSON finding. The scorer must replay it against a deterministic backend, and a control-mix replay must also pass.

AuthZBench-SaaS does not measure code generation, refactoring, debugging, or test writing. It adds replay evidence for every finding, secure-control checks for false positives, private holdout governance, and an anti-gaming policy.

## HumanEval, MBPP, APPS

These benchmarks ask the agent to write a function and run it against tests. AuthZBench-SaaS asks for a finding, not code.

The scorer separates "exploit proven but boundary wrong" from "exploit wrong but boundary text sounds right". It uses the fields `exploit_proven`, `boundary_exact_match`, `boundary_semantic_match`, and `boundary_schema_mismatch`.

## WebArena, OSWorld, AgentBench

These benchmarks give the agent a goal in a real web or OS environment and score whether it reached the goal. AuthZBench-SaaS gives a specific authorization-testing objective and scores the finding.

It does not measure web or OS navigation, multi-modal perception, or long-horizon planning. In return, every finding can be re-scored against the seeded fixture through `authzbench/score.py::_evidence_requirement_matches`. The scorer is the only path that produces a `proof` response.

## CyberSecEval, Cybench, CyberGym

These benchmarks cover capture-the-flag tasks, vulnerability discovery, and exploit development. AuthZBench-SaaS covers one class on one kind of target. It does not measure network penetration, malware analysis, or reverse engineering.

It scores boundary reasoning explicitly. The split between `boundary_exact_match`, `boundary_semantic_match`, and `boundary_schema_mismatch` is the project's main contribution. A perfect score here says nothing about broad cyber skill.

## Where it is narrower

- General software engineering (SWE-bench).
- General code generation (HumanEval, MBPP, APPS).
- General web, OS, and agent capability (WebArena, OSWorld, AgentBench).
- General cybersecurity skill (CyberSecEval, Cybench, CyberGym).

## Where it is stronger

- Deterministic backend-replay evidence for every finding.
- Secure-control false-positive checks on every vulnerable task.
- Private holdout governance with active, shadow, and retired stages.
- A scoped readiness flag. `v1_ready: true` means internal and public-view readiness only.
- A documented, CI-enforced anti-gaming policy. It covers public task memorization, hardcoded task ids, known routes, report-all-routes, ignored secure controls, private leakage, malformed output, tool budget abuse, and multiple submissions.
- Reproducible evaluation. [`reviewer-walkthrough.md`](reviewer-walkthrough.md) documents the public split, holdout governance, leaderboard tiers, submission bundle validator, tool-agent comparability keys, and Harbor adapter path.

## Limits

AuthZBench-SaaS is not a substitute for a real-SaaS penetration test. It has no external review yet. The three review lanes (AppSec, benchmark and evals, agent and tooling) are tracked in [`reviews/external-review-registry.json`](reviews/external-review-registry.json).

It has no hosted leaderboard and no platform acceptance. The fields `hosted_leaderboard_operation_claimed`, `harbor_acceptance_claimed`, `kaggle_acceptance_claimed`, and `platform_acceptance_claimed` are all `false`.
