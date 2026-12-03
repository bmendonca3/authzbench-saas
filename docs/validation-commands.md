# Validation Commands

Copy-paste reference for the public validation set, the maintainer-only strict set, and the privacy check. See each script for full flag documentation.

## Validation Levels

### Public No-Docker Reviewer Validation
Run this from a clean clone to check public tests and registry states:
```bash
python3 scripts/validate_public.py --include-scripted-baseline
```

The runner includes the public-view readiness check:
```bash
python3 scripts/validate_v1_readiness.py --allow-incomplete --public-view --expected-output artifact/expected-output/v1-readiness-public-view.json
```

This check matches the rendered output against the expected fixture. With `--allow-incomplete`, it returns 0 on a match even though `v1_ready` is false. A match is not a claim of external validation or full v1 readiness. The current gate state is in [`status.md`](status.md).

### Docker / Container-Smoke Validation
This adds full container smoke testing. Docker must be running.
```bash
python3 scripts/validate_public.py --include-scripted-baseline --include-container-smoke
```

### Host-Presentation Validation
This runs the aggregate check over host-facing artifacts, markdown links, templates, and schemas:
```bash
python3 scripts/validate_host_presentation.py
```
To include Docker container smoke:
```bash
python3 scripts/validate_host_presentation.py --include-container-smoke
```

`python3 scripts/run_public_validation.py` wraps the core of the public set and also runs the tracked-path privacy check. It is the recommended cross-platform entrypoint. A bash wrapper is at `artifact/run-public-validation.sh`.

## Maintainer-Only Strict Set

Maintainers with the private holdout pack should also run:

```bash
python3 scripts/validate_v0_release.py
python3 scripts/validate_v1_readiness.py
```

These do not publish private evidence. They enforce strict gates against local holdout contents.

## Privacy Check

A public commit must not track private or raw artifact paths. Run:

```bash
git ls-files tasks_private/holdout results captures docs/reviews/panel-logs harbor-jobs .harbor .handoff
```

The command must print nothing.

## Harbor Local Preflight

To check whether this checkout is ready for a Harbor run:

```bash
python3 scripts/check_harbor_local_execution.py
```

This generates and validates a temporary public skeleton and records whether the Harbor command is runnable. `local_harbor_run_runnable` is separate from `harbor_execution_verified`. The preflight never invokes `harbor run`, so `harbor_execution_verified` stays false. The `live_http_tool_agent` lane is `planned_unsupported` and fails closed.

## Harbor Local Smoke

To create a redacted local smoke summary without committing raw `harbor-jobs/` output:

```bash
python3 scripts/run_harbor_local_smoke.py
python3 scripts/validate_harbor_local_evidence.py
```

The checked-in one-task smoke summary is source-bound historical evidence and keeps `parity_verified: false`. The separate six-task parity artifact records a historical native/Harbor match. To validate the three-task compatibility surface and its stale/current classification:

```bash
python3 scripts/validate_harbor_parity_experiment.py
python3 scripts/validate_harbor_compatibility_state.py
python3 scripts/validate_packaged_harbor.py
```

The first command checks the six-of-six `per_task_pairing` artifact. The third builds and installs the wheel outside the source tree, runs the packaged CLI, builds one task, and exercises the packaged scorer bridge. None of these checks show full 63-task/model parity or platform acceptance.

## Generated Charts And Tables

To check that paper and chart outputs reproduce:

```bash
python3 scripts/generate_benchmark_charts.py
python3 scripts/generate_paper_tables.py
git diff --exit-code -- paper/shared docs/assets/benchmark-charts
```

For a release-candidate commit the diff should be empty, unless charts or tables were refreshed on purpose.

## When A Check Fails

- `validate_public.py`: manifest, scoring, or privacy regression. Read the failure context. Do not weaken validators to clear a check.
- `validate_host_presentation.py`: host-facing artifact, markdown link, template, or schema regression. Fix the affected artifact. Do not weaken validators.
- `check_claim_boundary.py`: a forbidden phrase appeared outside an allowed negation context. Fix the wording. Do not weaken the check.
- `validate_baseline_registry.py`: baseline registry drift. Refresh the baseline or update the registry contract.
- `validate_harbor_parity_experiment.py`: parity evidence drift. Refresh the evidence or correct the methodology field.
- `validate_harbor_adapter_templates.py`: adapter template drift. Refresh the template.
- `validate_v1_readiness.py --allow-incomplete --public-view
  --expected-output`: the rendered readiness JSON no longer matches the fixture. Refresh the fixture only if a tracked gate changed on purpose. Do not weaken readiness truth conditions.
- `git diff --check`: whitespace or conflict-marker regression.
- Privacy check: investigate the tracked file before unstaging.
