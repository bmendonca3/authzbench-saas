# v0 Section Reviews

The v0.0 release was gated on six review sections. This file records, for each
section, what was reviewed, the decision, and what stayed open. Task counts in
this file are from the time of each review. For current counts, see
[`../status.md`](../status.md). The machine-readable list is
[`review-registry.json`](review-registry.json).

These were internal reviews, not independent review. The maintainer ran each
one with a panel of LLM reviewers (Gemini 3.5 Flash, Gemini 3.1 Pro, Claude
Sonnet 4.6, Claude Opus 4.6, and for some sections Claude Opus 4.8 or DeepSeek
3.2 through Kiro) plus a read-only local inspection, then applied the fixes.
No external reviewer took part. External review is tracked in
[`external-review-summary.md`](external-review-summary.md).

## 1. Goal, roadmap, and release criteria

Reviewed: the project goal, the roadmap, the v0 release plan, the v0 task build
matrix, the v0.0 release notes, and the v0.0 technical report.

Decision: ready for v0.0. Review found three problems and all were fixed. The
secure-control threshold in the release plan did not match the 40 percent bar.
The release notes used shipped-release wording before the tag existed. The
launch report left two model families out of its baseline table.

Open: hosted submission infrastructure and v1-scale community work stay future
work.

## 2. Task realism and the vulnerability and control mix

Reviewed: the six public SaaS target apps (project management, billing,
support, file sharing, API tokens, audit settings), their vulnerable tasks and
secure controls, the first multi-step project-management tasks, the generated
task-quality matrix, and the public task-quality evaluation in
[`public-task-quality-evaluation.md`](public-task-quality-evaluation.md).

Decision: ready. Each new app added a distinct workflow and both denial and
authorized-allow controls. Fixes from review included wrong-method and
invalid-JSON handling in the support app, seeded bearer-token handling in the
API-token app, seed-derived secret values, neutral wording for protected
paths, and body-level checks for control replay.

Open: public manifests are inspectable, so public results cannot rank models.
Route aliases hide some structure but are not randomized in the public split.

## 3. Scorer, runner, request logs, and live proof

Reviewed: the v0 runner metrics, bearer-token replay in the scorer, target-side
request logging, runner correlation of target logs, Docker runtime smoke in
CI, the live HTTP baseline refresh, protected private tool-agent execution, tool-agent
artifact telemetry, and the split between scorer-derived and adapter-reported
finding totals.

Decision: ready. Review corrected the denominator for
`control_execution_pass_rate` (it counts secure-control tasks, not requests),
added a test for backend replay failure on a secure control, kept control
replay as an integrity gate for vulnerable tasks, and added a settle window so
late log flushes do not mark a task uncorrelated. CI now runs the container
smoke check. Fallback probes are GET-only and cannot create findings.

Open: live correlation depends on a working Docker daemon.

## 4. Baseline methodology and leaderboard schema

Reviewed: the baseline registry, leaderboard submission and artifact
validation, benchmark fingerprints, chart readability, repeated public
no-tools baselines for five model families, repeated public live HTTP
tool-agent baselines, and later evidence reviews on the 54-task split (raw to
promoted metric fidelity, run provenance, adapter failure diagnostics, and
registry current or stale status).

Decision: ready for Level 1 baseline credibility. The heuristic live HTTP
prober is a harness check and does not count as the tool-agent baseline.
Adapter fallbacks that return empty findings stay in the scored denominator and
are now recorded as task-level failure counts. Fingerprint matches show
comparability only. They do not show leaderboard eligibility.

Open: baselines on older task splits are marked stale. Cross-model comparison
on the current split is not established.

## 5. Holdout contamination and anti-gaming

Reviewed: structural-copy detection between public and private tasks, holdout
rehearsal, route alias and decoy checks, the redacted private-holdout summary
tool, protected private execution from an empty workspace, private live
tool-agent execution with request correlation, host-isolated private evidence,
and the private-holdout overlap check.

Decision: ready. Public artifacts contain aggregate counts and metrics only.
They hold no private task IDs, seeds, routes, oracle bodies, prompts, or raw
logs. One private no-tools row is leaderboard eligible. The private tool-agent
run covers 24 of 24 tasks with request correlation. It shows that execution
works but is not a repeated, eligible row. The Haiku no-tools row shows the
submission pipeline works. It is weak model evidence.

Open: authoring an independent shadow holdout pack and hosting private
evaluation remain open. Route randomization is future work.

## 6. Privacy, packaging, and final release readiness

Reviewed: the CI workflow, the release-gate audit, privacy scan, release
evidence metadata, release wiring, and the technical report framing.

Decision: ready for the strict maintainer gate. CI triggers, read-only
permissions, and the public validation command were confirmed, and the
workflow test now asserts the trigger set. Release evidence keeps the evidence
checkpoint, the latest checked head, and the final tag target separate.
Promotion did not create the tag.

Open: no hosted leaderboard exists. Only one private no-tools row is eligible.
No private model-ranking claim is supported.
