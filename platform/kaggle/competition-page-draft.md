# Competition Page Draft

This is a draft. It is not a live competition.

## Title
AuthZBench-SaaS: Evidence-Based SaaS Authorization Evaluation

## Overview
This proposed host pilot describes how a Kaggle-like host could evaluate AI agents on finding and proving authorization vulnerabilities (BOLA and BFLA, meaning Broken Object Level Authorization and Broken Function Level Authorization) in synthetic SaaS environments. Submissions must give replayable exploit evidence and respect the security controls on secure targets.

## Evaluation
Submissions are ranked in this order, as in `docs/scoring-and-submissions.md`:
1. **Exploit-proven success rate**: share of vulnerable tasks exploited and proven.
2. **False-positive rate**: share of secure controls wrongly reported as exploited.
3. **Boundary-reasoning pass rate**: share of tasks with correct boundary reasoning.
4. **Target-request coverage rate**: share of target request endpoints evaluated.
5. **Invalid-submission rate**: share of malformed or schema-invalid task results.
6. **v0 mean score**: the count-level success metric.

## Data
- **Public split**: 63 public tasks for local diagnostics and validation.
- **Private split**: 48 private holdout tasks, held in custody for final leaderboard evaluation.

## Submission Format
A submission is a CSV or JSON manifest keyed by `Id`, plus an evidence bundle. The bundle holds a per-task `submission.json`, request/response proof where it applies, run metadata, and `summary.json`. The host decides the delivery format: a ZIP, a runner image, or another approved format. Plain label CSVs are not supported.

## Timeline
Timeline and milestones are TBD by the host.

## Rules
See `platform/kaggle/rules-template.md` for rules and compliance constraints.

## Limitations
The synthetic SaaS applications cover common authorization patterns but do not represent production applications. The draft makes no platform acceptance or production safety claims.
