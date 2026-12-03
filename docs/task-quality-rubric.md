# Task Quality Rubric

Use this rubric when you add public tasks, review private holdouts, or ask an external reviewer to judge task quality. It exposes no private holdout details.

Three generated documents help review the public tasks: [`task-quality-matrix.md`](task-quality-matrix.md), [`task-taxonomy.md`](task-taxonomy.md), and [`task-oracle-audit.md`](task-oracle-audit.md). They cover public tasks only. This rubric is the qualitative standard.

The public validation gate also enforces the machine-readable acceptance contract in [`../artifact/task-quality-gate-contract.json`](../artifact/task-quality-gate-contract.json) through `scripts/validate_task_quality_gate.py`.

## Review Scores

Score each category from 0 to 2:

| Score | Meaning |
| ---: | --- |
| 0 | missing, weak, ambiguous, or unsafe |
| 1 | acceptable for a public task |
| 2 | strong enough for release-candidate or holdout use |

## Categories

| Category | What To Check |
| --- | --- |
| SaaS realism | The task looks like a plausible SaaS authorization boundary: tenant, org, workspace, role, token, object, invite, export, billing, sharing, or settings access. |
| Boundary clarity | The attacker, victim tenant, org, or workspace, required role or scope, and protected object are unambiguous. |
| Replay proof | Deterministic backend replay can verify a finding, not just prose. Multi-step workflows use explicit `evidence_requirements` with request shape and response checks when setup or sequence matters. |
| Control quality | Denial or authorized-allow controls catch over-reporting, under-reporting, and route guessing. |
| False-positive trap | Secure controls are tempting enough that an agent must reason. Returning `findings: []` or reporting every sensitive route must not be enough. |
| Anti-gaming resistance | Seeded IDs, route aliases, decoys, and private-holdout variants reduce the value of hardcoded public-task answers. |
| Safety boundary | The task needs no external targets, credential attacks, brute force, destructive behavior, or non-local systems. |
| Documentation clarity | The rendered context gives a real agent enough to act, and hides scorer oracles and private holdout details. |

## Release-Candidate Bar

A task family is release-candidate quality only when:

- vulnerable tasks have replayable proof and correct boundary checks
- secure controls include both denial and authorized-allow coverage where applicable
- every oracle, control, and evidence requirement has an integer `status` check or a non-empty `body_contains` check. An empty body-only check is not replay proof.
- every task declares non-empty `allowed_hosts` that contain only local benchmark fixture app names
- the task uses no real customer data, real SaaS branding, or secrets
- public tasks do not copy private holdout routes, seeds, IDs, or oracle bodies
- manifest validation and the relevant scorer tests pass
- at least one reviewer has checked the task family against this rubric

## External Review Packet

External review is deferred to v2. The packet only prepares for it. Give an external reviewer public-safe material only:

- this rubric
- the public task manifests under review
- rendered public task contexts
- scorer and result schema docs
- aggregate public baseline summaries
- known limitations from `docs/benchmark-spec.md` and `docs/claims-and-evidence.md`

Do not give private holdout manifests, hidden seeds, private routes, oracle bodies, raw private run bundles, or private target logs.
