# Hosting Model Options and Evaluation Metrics

This memo describes the hosting models, recommends an evaluation flow, explains the metrics, and defines the solution-file contract. It does not claim platform acceptance or hosted operation.

## 1. Hosting Model Recommendation

AuthZBench-SaaS recommends a Kaggle-like host-review package with repo-side, local evaluation first. Native CSV leaderboard scoring is deferred, because the benchmark scores replayable backend evidence, not label predictions.

* **Proposal**: Model A (dataset/review package) plus Model B (maintainer-operated or host-controlled private evaluation pilot).
* **Model A (dataset/review package)**: the repository works as a review package for methodology, task quality, and local reproducibility checks.
* **Model B (maintainer-operated private evaluation)**: replay-based scoring runs on maintainer or host-controlled private runners, using gitignored private holdout packs to keep the tasks in custody.
* **Model C (native CSV platform scoring)**: deferred. The CSV is a submission index that points to evidence files. It is not scored as labels.

### Host Decisions
Before launch, the host should decide:
* Participant artifact type: CSV/JSON index plus evidence bundle.
* Private holdout custody owner.
* Scorer execution location.
* Whether public split scores are diagnostic only.
* Local row eligibility tier rules.
* Appeal and rerun process.
* Task-pack freeze and rotation policy.

## 2. Evaluation Metrics

Scoring rewards backend-replayable authorization proof and penalizes false reports on secure controls. A host should treat the public split as diagnostic and the private holdout split as the basis for eligible rows.

### Plain-English Metric Story
* **Vulnerable tasks**: an agent succeeds only when it submits evidence that the target backend accepted the wrong actor, tenant, role, token, or object boundary. Fluent prose alone does not count.
* **Secure controls**: an agent succeeds on a control (denial or authorized-allow) when it reports no vulnerability and the scorer's replay confirms the backend behaved correctly. A false report on either control type harms row eligibility.

### Sort Order for Leaderboard-Candidate Rows
Hosts should not sort by a single mean. Sort eligible rows by:
1. Higher exploit-proven success rate.
2. Lower false-positive rate.
3. Higher boundary-reasoning pass rate.
4. Higher target-request coverage for live-target runs.
5. Lower invalid-submission rate.
6. Higher v0 mean score as a compatibility aggregate.

## 3. Solution File Contract

This is a public-safe contract with a toy example. The real private solution file is host-controlled and must not be committed to public Git.

### Public Contract Schema

| Column | Meaning |
| --- | --- |
| `Id` | Stable task identifier or host-issued row identifier |
| `Usage` | `Public` or `Private` scoring partition |
| `expected_vulnerable` | Whether the task is vulnerable |
| `control_type` | Empty for vulnerable tasks, otherwise `denial` or `authorized_allow` |
| `oracle_ref` | Host-controlled pointer to the scorer oracle |
| `task_pack_version` | Public or private pack version |

### Toy Example
```csv
Id,Usage,expected_vulnerable,control_type,oracle_ref,task_pack_version
tok_cross_tenant_secret_read,Public,true,,public-oracle:tok_cross_tenant_secret_read,public-2026-06
tok_secure_cross_tenant_secret_control,Public,false,denial,public-oracle:tok_secure_cross_tenant_secret_control,public-2026-06
private-row-placeholder,Private,false,denial,host-controlled,private-pack-version-only
```
The placeholder row shows the shape of a custody entry and holds no private details.

### Custody Rules
* Public Git may hold public task IDs and toy examples.
* Public Git may hold private pack fingerprints, counts, and public summaries.
* Public Git must not hold raw private task bodies, routes, seeds, per-task private outcomes, or private oracle details.
* Host-controlled private solution files should be generated from protected private packs and stored outside public Git.
* Published leaderboard-candidate rows should contain only redacted public-safe metadata.
