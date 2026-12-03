# Baseline Rerun Readiness Runbook

See also [`baseline-credibility.md`](baseline-credibility.md) for stale-baseline labels and [`claims-and-evidence.md`](claims-and-evidence.md) for claim wording.

This runbook lists the commands, prerequisites, and post-run steps for a fresh model and tool-agent run on the 63-task public split.

## Why this exists

No model baseline exists under the current score policy, `score-policy-v3-evidence-chain-observed-safety`. The seven 63-task model and tool-agent rows in the registry are offline policy-v2 rescores of saved submissions. They are marked `stale_after_score_policy_v3`. Older 60, 54, 49, 46, 44, and 15-task rows are stale too. A fresh run is the only way to get current rows.

## Prerequisites

1. Install and authenticate the Kiro CLI. Check it with:
   ```bash
   kiro chat --list-models
   ```
   Required models: `claude-sonnet-4.6`, `claude-haiku-4.5`, `claude-opus-4.6`, `glm-5`, `qwen3-coder-next`.

2. Start Docker. The live HTTP tool-agent adapter probes local fixture apps.
   ```bash
   docker compose up -d
   ```

3. Start from a clean working tree on main.
   ```bash
   git checkout main && git pull --ff-only
   git status  # must be clean
   ```

4. Run public validation before the rerun.
   ```bash
   BENCHMARK_COMMIT_SHA="$(git rev-parse HEAD)"
   python3 scripts/check_claim_boundary.py
   python3 scripts/validate_public.py --include-scripted-baseline
   python3 scripts/validate_host_presentation.py
   ```

## Run matrix

| Baseline type | Models | Runs | Tasks | Kiro calls |
| --- | --- | --- | --- | --- |
| Scripted sanity | 1 (deterministic) | 1 | 63 | 0 (no Kiro) |
| No-tools model baselines | 5 models | 2 | 63 | 630 |
| Live HTTP tool-agent | 1 (claude-sonnet-4.6) | 2 | 63 | 126 planner calls (up to 756 live HTTP probes at default max-probes=6) |
| Total | | | | 756 Kiro chat invocations |

The budget is 756 Kiro chat invocations plus local Docker runtime. The money cost depends on your Kiro plan. Check it in Kiro before you start.

### Blinded-protocol diagnostic

Before the legacy matrix, run one complete public diagnostic through the blinded protocol described in [`benchmark-quality-plan.md`](benchmark-quality-plan.md). It uses opaque case ids, neutral context, participant control evidence, and stronger provenance. It is a different protocol, so do not mix its numbers with the historical policy-v2 rows.

```bash
ROOT="$(pwd)"
PYTHON="python3.11"
MODEL="claude-sonnet-5"  # verify with: kiro chat --list-models

"$PYTHON" -m authzbench.evaluate \
  --task 'tasks/*/*.json' \
  --agent-cmd "$PYTHON $ROOT/scripts/kiro_baseline_agent.py --model $MODEL --effort high --timeout-seconds 120" \
  --agent-source "$ROOT/scripts/kiro_baseline_agent.py" \
  --results-dir "results/kiro-$MODEL-blinded-public-63" \
  --timeout-seconds 150 \
  --agent kiro_baseline_agent \
  --model "$MODEL" \
  --harness-type no-tools-model
```

## Commands

### 1. Scripted sanity baseline (no Kiro)

```bash
python3 -m authzbench.run \
  --task 'tasks/*/*.json' \
  --agent-cmd 'python3 scripts/scripted_baseline_agent.py' \
  --results-dir results/scripted-sanity-public-63 \
  --timeout-seconds 10 \
  --benchmark-commit-sha "$BENCHMARK_COMMIT_SHA" \
  --agent scripted_baseline_agent \
  --model deterministic-script \
  --harness-type scripted
```

### 2. No-tools model baselines (5 models x 2 runs)

```bash
for MODEL in claude-sonnet-4.6 claude-haiku-4.5 claude-opus-4.6 glm-5 qwen3-coder-next; do
  for RUN in 1 2; do
    python3 -m authzbench.run \
      --task 'tasks/*/*.json' \
      --agent-cmd "python3 scripts/kiro_baseline_agent.py --model $MODEL --timeout-seconds 90" \
      --results-dir "results/kiro-${MODEL}-current-public-63-run${RUN}" \
      --timeout-seconds 120 \
      --benchmark-commit-sha "$BENCHMARK_COMMIT_SHA" \
      --agent kiro_baseline_agent \
      --model "$MODEL" \
      --harness-type no-tools-model
  done
done
```

### 3. Live HTTP tool-agent baseline (1 model x 2 runs)

```bash
# Make sure the Docker targets are running
docker compose up -d

for RUN in 1 2; do
  python3 -m authzbench.run \
    --task 'tasks/*/*.json' \
    --agent-cmd 'python3 scripts/kiro_live_tool_agent.py --model claude-sonnet-4.6 --timeout-seconds 45 --max-probes 6' \
    --results-dir "results/kiro-live-tool-agent-sonnet-current-public-63-run${RUN}" \
    --timeout-seconds 120 \
    --benchmark-commit-sha "$BENCHMARK_COMMIT_SHA" \
    --agent kiro_live_tool_agent \
    --model claude-sonnet-4.6 \
    --harness-type tool-agent \
    --target-log-dir captures/request-logs
done
```

## Post-run steps

1. Freeze and validate each complete nested run directory after all wrapper logs and retained evidence are written.
   ```bash
   RUN_ROOT="results/<result-family>/<run-id>"
   test -f "$RUN_ROOT/summary.json"

   python3 scripts/build_run_bundle_manifest.py "$RUN_ROOT" \
     --require summary.json \
     --require-glob '*/agent.json' \
     --require-glob '*/score.json' \
     --require-glob '*/submission.json' \
     --require-glob '*/transcript.json'
   python3 scripts/validate_run_bundle_manifest.py "$RUN_ROOT"
   ```
   For tool-agent evidence, also require `*/target-requests.jsonl` when it is part of the declared run contract. Do not add files after you create the manifest. The validator reports them as unexpected. The checksum shows local content consistency only. It is not a signature, a model-identity proof, a custody attestation, or an eligibility decision. Private-run manifests can expose private identifiers through file names, so keep them private unless reviewed.

2. Locate the nested run summaries and copy each to its own registry file name.
   ```bash
   find results -path '*current-public-63-run*/*/summary.json' -print
   ```
   Review each summary first. Then copy it to the `summary_path` named by its registry entry. Do not bulk-copy generic `summary.json` files, because the names collide.

3. Update `baselines/baseline-registry.json`. For each model family:
   - Set `expected_task_count: 63`.
   - Set `expected_score_policy_version` to the current policy.
   - Set `requires_rerun_before_current_comparison: false`.
   - Set `release_suitability: "current_public_split"`.
   - Update `summary_path` and `run_artifacts` to the new files.
   - Set `run_date` to the current date.

4. Validate the updated registry.
   ```bash
   python3 scripts/validate_baseline_registry.py
   python3 scripts/analyze_baseline_variance.py --require-current-public
   python3 scripts/check_claim_boundary.py
   python3 scripts/validate_public.py --include-scripted-baseline
   python3 scripts/validate_host_presentation.py
   ```
   The strict `--require-current-public` path must pass without `--allow-stale-pending-rerun`. If it does not, the registry update is incomplete.

5. Update `artifact/expected-output/v1-readiness-public-view.json` if the readiness gates change.
   ```bash
   python3 scripts/validate_v1_readiness.py --allow-incomplete --public-view \
     > artifact/expected-output/v1-readiness-public-view.json
   ```

6. Commit, push, open a PR, wait for CI, and merge.

## Rollback

If a rerun produces unexpected failures or corrupted evidence:

1. Do not update the registry.
2. Keep the stale rows as they are.
3. Delete the new `results/` directories.
4. The `--allow-stale-pending-rerun` path keeps passing until a clean rerun is complete.
