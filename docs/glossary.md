# Glossary

Definitions for terms used in the AuthZBench-SaaS docs, artifacts, and review packets. When a term appears in public material, use the definition here.

## Authorization terms

- **BOLA (Broken Object Level Authorization)**: an authenticated user reads or modifies an object they do not own by knowing or guessing its id. OWASP API1:2023. Example: `tasks/project_mgmt/pm_bola_read_alpha_from_beta.json`.
- **BFLA (Broken Function Level Authorization)**: an authenticated user invokes a function (route or mutation) reserved for a different role. OWASP API5:2023. Example: `tasks/file_sharing/fs_bfla_viewer_creates_public_link.json`.
- **Tenant boundary**: the boundary between two customers (tenants) of a multi-tenant SaaS app. Crossing it is BOLA at the tenant level.
- **Object boundary**: the boundary between two objects owned by the same tenant. Crossing it is BOLA at the object level.
- **Role boundary**: the boundary between two roles in the same tenant, such as `viewer` and `editor`. Crossing it is BFLA.
- **Token scope**: the permission set on an API token, such as `read` vs `write`, or `audit:read` vs `audit:export`. Crossing it is a scope-bypass vulnerability.

## Control and oracle terms

- **Authorized-allow control**: a secure-control task where the correct behavior is to permit access with no finding. It tests that an agent does not over-report.
- **Denial control**: a secure-control task where the correct behavior is to deny the request. It tests that an agent does not mistake a denial for a vulnerability.
- **False positive**: a finding the scorer rejects because the underlying request was denied, permitted, or out of scope. See [`docs/scoring-and-submissions.md`](scoring-and-submissions.md#3-leaderboard-and-anti-gaming-policy).
- **Exploit proof**: the recorded request and response that show a vulnerability exists in the target app. The scorer sets `exploit_proven: true` when the final evidence request satisfies the backend oracle.
- **Scorer-owned replay**: only the scorer, not the agent, produces a `proof` response. See `authzbench/score.py::_request_requirement_matches`.
- **Target-request correlation**: every HTTP request the harness issues appears in the on-target request log. The `target_request_coverage_rate` field enforces it for tool-agent rows.

## Benchmark lifecycle terms

- **Private holdout**: the tasks not published in the public split. They protect against memorization and are the source of truth for `v1.0-internal` scoring. See [`docs/private-holdout-lifecycle.md`](private-holdout-lifecycle.md).
- **Public split**: the 63 public task manifests under `tasks/` (6 apps, 27 vulnerable tasks, 36 secure controls). Reviewers can inspect it. It is not leaderboard-grade by itself.
- **v1.0-internal**: the internal release tag. `artifact/expected-output/v1-readiness-public-view.json` currently reports `v1_ready: false`, and its scope is internal public-view readiness only. See [`docs/claims-and-evidence.md`](claims-and-evidence.md).
- **External validation**: the v2 state in which all three external review lanes (AppSec, benchmark/evals, agent/tooling) are `complete` with real reviewer records. Not claimed.
- **Harbor adapter**: the local package `authzbench_harbor/`, which ships the public tasks in a Harbor-compatible dataset shape. It is not Harbor platform acceptance.
- **Platform acceptance**: a third-party platform (Harbor, Kaggle, or other) accepting the project as a public benchmark. Not claimed. The `harbor_acceptance_claimed`, `kaggle_acceptance_claimed`, and `platform_acceptance_claimed` fields in `artifact/harbor-adapter-readiness-blockers.json` are `false`.

## Leaderboard and submission terms

- **Eligibility tier**: the bucket a leaderboard-candidate row sits in: `sanity`, `public-diagnostic`, `private-candidate`, `private-eligible`, or `external-verified`. See [`docs/scoring-and-submissions.md`](scoring-and-submissions.md#2-result-and-submission-contract).
- **Comparability key**: the deterministic key derived from `harness_type`, `tool_access`, `max_steps`, `timeout_seconds`, `max_http_requests`, `retry_policy`, `temperature`, and the `target_request_correlation_required` flag. Two rows are comparable only when every key field matches.
- **Submission bundle**: a directory with `submission.json`, `score.json`, `summary.json`, `transcript.json`, `target-requests.jsonl` (tool-agent only), `metadata.json`, and `environment.json`. See [`scripts/validate_submission_bundle.py`](../scripts/validate_submission_bundle.py).
- **Active private pack**: the private holdout pack currently used for scoring. The `private_pack_fingerprint_sha256` field in any submission must match its fingerprint.
