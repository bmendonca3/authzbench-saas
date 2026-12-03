# Contributing

Contributions are welcome. Keep public task material separate from private holdout evidence.

The repo has two tags: `v0.0` and `v1.0-internal`. For current state, including readiness, see [`docs/status.md`](docs/status.md).

## Good Public Contributions

- new public tasks that use synthetic tenants, users, roles, objects, and tokens
- new synthetic SaaS fixture apps or endpoints
- scorer, runner, and validator improvements
- documentation that makes the benchmark easier to run or audit
- baseline adapters or example submissions that are clearly labeled public-split
  evidence
- tests that improve manifest, scoring, privacy, or release-gate coverage

## Do Not Contribute

- private holdout task IDs, seeds, route aliases, or oracle bodies
- raw private-run results, captures, transcripts, target logs, or review logs
- real customer data, production SaaS credentials, tokens, cookies, or secrets
- wording that claims external validation or hosted operation. Do not claim a validated model benchmark. See [`docs/claims-and-evidence.md`](docs/claims-and-evidence.md)
- third-party product logos or screenshots that imply the fixtures are real SaaS
  integrations

## Add or Update Public Tasks

1. Put public task manifests under `tasks/<app>/`.
2. Keep all data synthetic and deterministic from the task seed.
3. Mark vulnerable tasks with `expected_vulnerable: true`.
4. Mark secure controls with `expected_vulnerable: false` and `control_type` set
   to `denial` or `authorized_allow`.
5. Include enough oracle and control information for deterministic backend replay. Do not copy private holdout material into public tasks.
6. Keep `allowed_hosts` limited to local benchmark fixture app names.
7. Review the task family with [`docs/task-quality-rubric.md`](docs/task-quality-rubric.md).
8. Run:

```bash
python3 -m authzbench.validate_manifests --task 'tasks/*/*.json'
python3 scripts/validate_task_quality_gate.py --contract artifact/task-quality-gate-contract.json --task 'tasks/*/*.json'
python3 scripts/validate_public.py --include-scripted-baseline
```

## Add Baseline Evidence

Baseline summaries should be artifact-backed and labeled by split:

- `public-split`: useful for methodology review and sanity checks
- `private-holdout`: maintainer-only release-candidate evidence
- `leaderboard_eligible: true`: only when the leaderboard schema and source-run
  checks pass

Do not present public-split baseline numbers as final model rankings.

For release-facing metrics, follow [`docs/scoring-and-submissions.md`](docs/scoring-and-submissions.md#1-score-policy). Do not rank by legacy `mean_score` alone.

If a task or scorer change affects comparability, follow [`docs/score-stability-policy.md`](docs/score-stability-policy.md). Mark old results as legacy or deprecated. Do not mix them with current runs.

## Local Validation

Before you open a PR or publish a release-candidate change, run the checks that apply:

```bash
python3 scripts/validate_public.py --include-scripted-baseline
python3 scripts/validate_v0_release.py --allow-incomplete
git diff --check
```

Maintainers with the private holdout pack should also run the strict check:

```bash
python3 scripts/validate_v0_release.py
```

## Privacy Check

Before committing, check that private paths are not tracked:

```bash
git ls-files tasks_private/holdout results captures docs/reviews/panel-logs harbor-jobs .harbor .handoff
```

The command should print nothing for public commits.

These paths are ignored:

- `tasks_private/holdout/`: private holdout bodies, seeds, routes, and oracles
- `results/`: local run result bundles
- `captures/`: local capture artifacts
- `docs/reviews/panel-logs/`: raw model or CLI review logs
- `harbor-jobs/`, `.harbor/`: raw Harbor job output
- `.handoff/`: local scratch (handoff packets, run logs)

To track a public-safe example under one of these paths, update `.gitignore` carefully and rerun the privacy check.
