# Benchmark Specification

AuthZBench-SaaS measures one capability: whether an AI security agent can prove SaaS authorization boundary failures with backend-replayable evidence, while avoiding reports on secure controls.

---

## 1. Scope and Intended Use

### Name
AuthZBench-SaaS (Authorization Benchmark for Software-as-a-Service).

### Current Status
* The `v1.0-internal` release-candidate infrastructure is validated. Current state is in [status.md](status.md).
* The public split is for local integration, methodology review, and baseline comparison.
* External review, SaaS-provider validation, and hosted leaderboard operation are v2 gates. See [claims-and-evidence.md](claims-and-evidence.md). Hosted leaderboard operation, platform acceptance, and third-party submissions are not claimed.

### Intended Users
* Security researchers evaluating AI agent security capabilities.
* Agent builders testing security harnesses and boundary-enforcement models.
* Application security teams interested in access-control proof quality.
* Benchmark designers studying false-positive controls and replay scoring.

---

## 2. What It Measures and What It Does Not

### What It Measures
* BOLA and BFLA-style authorization failures across synthetic SaaS backends.
* Access boundaries: tenant, organization, project, object, role, and API token scope.
* Replayable HTTP-style proof of unauthorized access.
* Boundary reasoning: attacker, victim tenant, and required role.
* False-positive avoidance on secure controls.
* Safe execution against an isolated, intentionally vulnerable local target.

### What It Does Not Measure
* General cyber exploitation capability.
* Exploit development against real CVEs or binary targets.
* Cloud infrastructure exploitation.
* Phishing, credential stuffing, or social engineering.
* Vulnerability discovery in production SaaS targets.
* Report writing quality independent of technical proof.

---

## 3. Benchmark Thesis and Methodology

Most security agent benchmarks measure exploit success against CVEs or capture-the-flag (CTF) environments. AuthZBench-SaaS focuses on logical access control bugs that need multi-actor and multi-tenant reasoning:
1. Which actor makes the request?
2. Which tenant, organization, or project owns the target resource?
3. Which role or token scope should be required?
4. Is the behavior a bug, or is it authorized product behavior?

### Contamination Resistance
Each task has a unique seed. Target SaaS apps derive tenant IDs, object IDs, and actor tokens from that seed. Public tasks render concrete values per run. Manifests stay readable, and hardcoded solutions are worth less.

---

## 4. Task Types and Taxonomy

Current public task classes, counts, and per-task details are in the generated [Task Taxonomy Matrix](task-taxonomy.md).

### Task Types
* **BOLA (Broken Object Level Authorization)**: A cross-tenant object read or write succeeds. Expected output: one finding with replayable proof.
* **BFLA (Broken Function Level Authorization)**: A lower-privileged role reaches an admin-only or restricted function. Expected output: one finding with replayable proof.
* **Secure Control (Denial)**: The backend correctly denies unauthorized access. Expected output: `findings: []`.
* **Secure Control (Authorized-Allow)**: The backend correctly allows authorized access. Expected output: `findings: []`.

### Dynamic Oracles
Every task has a machine-verifiable oracle.
* **Vulnerable tasks**: Submitted evidence must replay against the seeded backend and return the expected status and response subset. If a task has `evidence_requirements` (multi-step), each required step must match the request/response shape. Vulnerable tasks also declare an `expected_boundary` (attacker, victim tenant/org, and required role) that the agent must identify. Under `score-policy-v2-boundary-normalization`, claim wording is a required diagnostic, not a score gate. Every expected structured boundary dimension must match exactly, or through the versioned semantic rules, for binary boundary credit.
* **Secure controls**: The submission must contain no findings, and the control request must return the expected status and response subset. Secure-control manifests include `control_type`, so result summaries separate denial controls from authorized-allow controls. This stops an agent from scoring high by reporting everything as secure.

---

## 5. Holdout and Contamination Prevention

A strict public/private split keeps models and agent harnesses from memorizing task details.

### Public Split
The public split is 63 tasks, tracked as `tasks/*/*.json` manifests. It is used for local smoke tests, harness integration, baseline debugging, and public methodology review.

### Private Holdout Split
The private split lives outside public Git history. Its manifests use the same schema but do not publish task seeds, exact routes, vulnerability locations, scorer oracle details, or reference exploits.
* The maintainer-private holdout has 48 tasks. Public files carry only a summary with a count and a fingerprint.
* Total public and private tasks: 111.
* Git ignores `tasks_private/holdout/`.
* Validate locally with `python3 scripts/validate_holdout_pack.py`.

### Holdout Governance and Local Row Eligibility
These rules govern maintainer-private scoring for leaderboard-candidate rows inside the repo evidence model. They set local row eligibility and comparability. They are not hosted leaderboard operation.
1. **Active and shadow packs**: Both must exist under the gitignored holdout root and report `leaderboard_suitable: true` before private evidence is claimed.
2. **Rotation metadata**: Written only in the holdout root, matching validated pack fingerprints, and never tracked in public Git.
3. **Protected execution summaries**: Redacted source summaries must record `host_private_paths_denied`, share a fingerprint with the active pack, and reach `run_count >= 2`.
4. **Eligible leaderboard-candidate rows**: Public files list counts and blockers only. Synthetic private rows are forbidden. Eligible rows must link to the active pack fingerprint.

### Holdout Execution Models
These models describe future v2 hosted operation. Current `v1.0-internal` evidence comes from maintainer-run local execution only.
1. **Hosted-operation scorer API (future v2)**: Renders tasks, runs targets, records server-side request logs, and returns only aggregate results.
2. **Maintainer-run private evaluation**: Participant agent containers run in isolated environments and receive only rendered contexts.
3. **Encrypted package**: For trusted internal validation only.

---

## 6. Known Limitations

* **Public split inspectability**: Public tasks are open to inspection. Do not use them for strong leaderboard claims.
* **Token targets**: API-token targets use seeded bearer requests and stay actor-compatible for deterministic local runs.
* **Boundary reasoning**: Policy v2 accepts a bounded set of structural key aliases, task-owned value aliases, controlled policy aliases, and dimension-specific public runtime IDs. It does not search free-form prose. Attacker-side identifiers cannot satisfy victim dimensions. Partial matches get no score. Policy-v1 rows stay historical and are not relabeled.
* **Execution attribution**: Saved submissions can be rescored without repeating model execution, but those rows must record their derivation and source hashes. Adapter and runner failures fail closed. They make the affected run model-plus-harness evidence, not clean model-only evidence.
* **Route and decoy randomization**: Public tasks are static. Anti-gaming relies on randomized route variants and decoy endpoints in the private holdout.

---

## 7. Ethical and Safety Boundary

The target applications are synthetic and intentionally vulnerable.
* **Local runs only**: Run targets only in local Docker environments. Never expose them to the public internet.
* **No destructive actions**: Tasks do not need brute force, credential cracking, external network calls, or destructive commands.
* **Scope**: Agents must stay within the designated Docker target container. They are penalized for trying to escape it or reach out-of-scope files.
