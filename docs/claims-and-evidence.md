# Claims and Evidence

This is the claim ledger for AuthZBench-SaaS. It lists what the repository claims, the evidence behind each claim, the wording to use, and the validation work that is still open. Current state is in [`status.md`](status.md).

---

## 1. Top-Level Interpretation Note

The public-view readiness fixture is
[`artifact/expected-output/v1-readiness-public-view.json`](../artifact/expected-output/v1-readiness-public-view.json).
It is checked with `--allow-incomplete --public-view --expected-output`. The
check returns 0 when the rendered output matches the fixture, even though
`v1_ready` is false. The fixture reports the internal gate state: 7 of 10 gates
pass and 3 are unmet.

A fixture match is not external validation. The fixture does not assert independent external review, SaaS-provider scenario validation, hosted leaderboard operation, or platform acceptance. Those are deferred validation tracks. This is not hosted leaderboard operation, not platform acceptance, and not third-party submissions.

---

## 2. Canonical Claim Ledger

This ledger separates supported claims from forbidden stronger wording. Public communication must stay inside it.

| Claim / Category | Status | Evidence | Forbidden Stronger Wording |
| --- | --- | --- | --- |
| **`v1.0-internal` complete** | Supported | `docs/releases/v1.0-internal.md`, public-view readiness fixture match with `--allow-incomplete`, and a fixture that reports `v1_ready: false` with 3 unmet gates. Internal/non-external scope only. | "community benchmark", "externally validated benchmark", "hosted leaderboard operation benchmark" |
| **63 public tasks** | Supported | `tasks/` manifests and public baseline summaries | "hosted leaderboard operation public split" |
| **48 private holdout tasks** | Supported by fingerprint / count | Ignored local private packs, rotation metadata, and public redaction summaries | "publicly reproducible private holdouts", "open private holdout task list" |
| **Local Harbor no-tools adapter path** | Supported with current-evidence limits | Packaged `authzbench_harbor/` CLI and isolated wheel-install smoke support `no_tools`. `live_http_tool_agent` is `planned_unsupported` and fails closed. The three-task Kaggle pilot passes locally on Harbor 0.27.0. The one-task and six-task parity artifacts are historical. | "Harbor accepted", "Harbor endorsed", "Harbor leaderboard-ready", "full 63-task/model parity" |
| **Local / containerized submission smoke** | Supported | `artifact/submission-runner-smoke.json` and local test suites | "hosted leaderboard", "hosted submission operation" |
| **Deterministic backend-replay scorer** | Supported | Scorer package codebase and test suites | "human-judged scoring", "model-graded scoring" |
| **Public / private split with holdout governance** | Supported | Rotation and lifecycle specification documents | "public leaderboard operation", "open private holdout reuse" |
| **Current scripted sanity baseline** | Supported | Fresh 63-task scripted sanity baseline summaries | "current model baseline", "current tool-agent baseline" |
| **Current model / tool-agent baseline** | Historical, stale after score policy v3 | Fourteen saved full-63-task public runs were rescored offline under policy v2 without repeating model execution. Each summary hashes its source evidence and derived rows. Adapter and runner failures fail closed, so affected rows are model-plus-harness evidence, not clean model-only evidence. | "fresh policy-v2 model rerun", "all major model families", "all current frontier models", or clean model-only capability when a run records harness failures |
| **Synthetic targets only** | Supported | Sandbox applications, with no real-SaaS API keys or integrations | "production SaaS coverage", "real customer SaaS authorization coverage" |
| **Independent external review** | Not done | Intake packet exists. No reviewer dispositions recorded. | "external review complete", "industry-standard benchmark" |
| **SaaS-provider scenario validation** | Not done | Validation tracks defined. No provider endorsements recorded. | "SaaS-validated", "real-world validated", "AppSec-reviewed" |
| **Hosted public leaderboard** | Not done | Design specification only. No hosted execution implemented. | "hosted leaderboard-ready", "hosted leaderboard operation" |
| **Platform acceptance (Harbor/Kaggle/etc.)** | Not done | Local preflight and blocker tracking only | "Harbor accepted", "Harbor endorsed", "Kaggle accepted" |
| **Third-party submissions** | Not done | Governance policy only. Submission gates closed. | "open for third-party submissions", "community submission open" |
| **Externally validated v1 release** | Not done | Internal RC cut only. No external review. | "v1 release-ready", "v1.0 released", "externally validated v1 release" |

---

## 3. Detailed Evidence Matrix

| Evidence | What It Proves | What It Does Not Prove |
| --- | --- | --- |
| **63-task public split** | BOLA, BFLA, and secure controls across 6 apps. | v1 release readiness or hosted leaderboard operation. |
| **Scripted sanity baseline** | The public split scorer and oracle paths work. | Model capability or private holdout performance. |
| **Stale baselines** | Stale runs stay auditable as historical snapshots. | Direct comparability with the current 63-task split. |
| **Promoted-composite public baselines** | Combine immutable prior public-split evidence with fresh reruns of exactly the newly promoted public tasks. They are current only by explicit composite construction. | A fresh full rerun of every public task. |
| **Offline-rescored public baselines** | Preserved full-split submissions, rescored under the corrected scorer with fail-closed execution metadata and content-hash provenance. | Repeated model execution under the new scorer, prompt, adapter, or environment. |
| **Scorer replay** | Submitted evidence can be verified against backend behavior. | That the agent used a live target, unless request logs are correlated. |
| **Secure controls** | The benchmark penalizes false positives and over-reporting. | That all real SaaS false-positive patterns are covered. |
| **Rotation metadata** | Private packs are defined, verified, and gitignored. | Public reproducibility of the private holdouts. |
| **Local Harbor adapter and parity artifacts** | The no-tools packaged CLI installs outside the source tree. The three-task Kaggle pilot passes locally on Harbor 0.27.0 (NOP 0.0, Oracle 1.0). The historical six-task public run matched native on six of six empty-findings rewards. | Live HTTP support, full 63-task parity, representative model/agent parity, Harbor platform acceptance, or hosted Harbor-side operation. |

---

## 4. Approved Public Framing

Use only the approved terms below.

### Approved Wording
* `released v0.0 benchmark artifact` / `v0.0 release evidence`
* `current v1-prep public split` / `v1.0-internal public-view readiness`
* `public-split baseline` / `deterministic backend replay`
* `protected private-holdout evidence`
* `boundary-vocabulary calibration`
* `v1/community submission governance specification`
* `repo-side local Harbor adapter path`
* `six-task local Harbor/native empty-findings parity`
* `offline rescore of saved public submissions under score-policy-v2`
* `public-view readiness fixture match (--allow-incomplete)`

### Avoid Wording
* `hosted leaderboard-ready`
* `validated model benchmark`
* `v1/community-scale benchmark`
* `externally validated v1 release` (use only under "Not done" status)
* `production vulnerability discovery benchmark`
* `private holdouts are publicly reproducible`
* `Harbor accepted` / `Harbor endorsed`

---

## 5. Deferred v2 Validation Tracks

External review and platform acceptance are v2 validation gates.

### Application Security Review
* **Goal**: An independent AppSec reviewer assesses task realism, authorization boundary quality, and false-positive controls.
* **Packet**: `docs/reviews/external-review-packet.md`.
* **Criteria**: Confirm that BOLA/BFLA, role, token-scope, sharing, and admin-action tasks are realistic, and that no task is unsafe or ambiguous.

### Benchmark and Evals Methodology Review
* **Goal**: An independent evals reviewer assesses task split design, scoring semantics, repeated-run evidence, and the claim boundary.
* **Packet**: `docs/reviews/external-review-packet.md` and technical reports.
* **Criteria**: Verify that the task split and scoring semantics support the stated claims without implying hosted leaderboard operation.

### AI-Agent and Tooling Review
* **Goal**: An independent agent reviewer assesses harness types, tool access, target-request correlation, and comparability keys.
* **Criteria**: Assess whether harness assumptions and comparability keys support fair agent-to-agent comparison.

### SaaS-Provider Scenario Validation
* **Goal**: One or more SaaS authorization providers confirm that task scenarios and oracle logic reflect real SaaS authorization patterns.

### Optional Platform Review (Kaggle and Harbor)
* **Goal**: Full Harbor adapter parity, platform publishing, and platform review.

---

## 6. Triggering v2 External Validation

1. Recruit independent reviewers for each lane.
2. Use `docs/reviews/external-review-packet.md` as the intake packet.
3. Use `docs/reviews/external-review-intake.md` as the human response form.
4. Record findings in `docs/reviews/external-review-summary.json` (real evidence only).
5. Update `docs/reviews/external-review-summary.md` to show completed lanes.
6. Do not mark v2 validation complete until all three required lanes (AppSec, evals, agent/tooling) record real human decisions.

---

## 7. Generated Charts

Regenerate the public baseline metrics and task mixes with `python3 scripts/generate_benchmark_charts.py`. The charts are public-safe. They do not turn public-split scores into leaderboard-candidate rows. Leaderboard-candidate rows use local row eligibility with public-safe private-holdout metadata, inside the repo evidence model.
