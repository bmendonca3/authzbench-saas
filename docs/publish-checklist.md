# Publish Checklist

Publish only from a clean, scrubbed working tree after local validation. The
public host is `github.com`.

## Pre-Publish Gate

- [ ] `python3 scripts/validate_public.py --include-scripted-baseline --include-container-smoke`
- [ ] `python3 -Wd -m unittest discover -s tests`
- [ ] `python3 -m authzbench.validate_manifests --task 'tasks/*/*.json'`
- [ ] `python3 scripts/validate_baseline_registry.py`
- [ ] `python3 scripts/validate_v0_release.py --allow-incomplete` for
      public-only status reporting when private holdouts are absent
- [ ] `python3 scripts/validate_leaderboard_submission.py --submission 'examples/leaderboard/*.json' --require-source-summary`
- [ ] `python3 -m compileall -q authzbench apps tests scripts`
- [ ] `docker compose config`
- [ ] `python3 -m authzbench.run --task 'tasks/*/*.json' --agent-cmd 'python3 scripts/scripted_baseline_agent.py' --results-dir results/scripted-baseline --timeout-seconds 10 --benchmark-commit-sha "$(git rev-parse HEAD)" --agent scripted_baseline_agent --model deterministic-script --harness-type scripted`
- [ ] scripted baseline summary in `baselines/` matches the latest verified run
- [ ] tracked leaderboard example rows point to source run summaries and validate
      against them
- [ ] release-candidate eligible leaderboard rows live under
      `leaderboard_submissions/**/*.json` or an equivalent protected submission
      bundle, not as repurposed public harness-check examples
- [ ] baseline registry reports the intended current evidence state before any release tag
- [ ] for any real `v0` tag, rerun strict
      `python3 scripts/validate_v0_release.py` and require `v0_ready: true`
- [ ] for any real `v0` tag, update `docs/release-evidence.json` only after the
      matching local validation, fresh-clone validation, remote CI, Docker smoke,
      privacy scan, release-note separation, and protected holdout execution
      evidence is actually available
- [ ] if a private pack exists locally, `python3 scripts/validate_holdout_pack.py`
      passes and no private manifests are staged
- [ ] private holdout validation reports `leaderboard_suitable: true` for any
      real holdout pack; rehearsal packs must remain `leaderboard_suitable: false`
- [ ] if you use the rehearsal generator, treat its output as a workflow test, not private leaderboard evidence
- [ ] older model/live baseline snapshots are labeled as such, or rerun before a tagged release
- [ ] Docker daemon running; if debugging manually, `python3 scripts/container_smoke.py`
      passes against `docker compose up --build -d`
- [ ] `docs/launch-report.md` updated with the latest verified baseline results
- [ ] `docs/status.md` has no stale claims
- [ ] private holdout manifests are absent from Git and ignored by `.gitignore`
- [ ] secrets, personal paths, personal emails, browser artifacts, and unrelated local data are absent from the Git index
- [ ] `python3 scripts/validate_public.py --fresh-clone https://github.com/bmendonca3/authzbench-saas.git --include-scripted-baseline --include-container-smoke`
- [ ] GitHub Actions public-validation workflow exists and remote CI status is
      explicit and passing before any future release tag

## Suggested Repository Settings

- Repository name: `authzbench-saas`
- Visibility: public, after the pre-publish gate passes
- Default branch: `main`
- License: MIT
- Topics: `ai-agents`, `benchmark`, `appsec`, `authorization`, `saas-security`, `owasp-api`

## Release Tags

The tags `v0.0` and `v1.0-internal` exist. Do not create a new release tag until the gates in [`v0-release-plan.md`](v0-release-plan.md) or [`ROADMAP.md`](../ROADMAP.md) are met.
