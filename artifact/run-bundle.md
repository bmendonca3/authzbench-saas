# Run bundles

This guide describes what a run bundle should contain before it is treated as comparable benchmark evidence. The validators remain the authority.

`docs/v1-community-submission-governance.md` covers states, eligibility, rotation, hosted or containerized execution, appeals, and publication rules.

## Bundle Contents

A reviewable run bundle should include:

- run `summary.json`;
- per-task `score.json`;
- per-task `submission.json`;
- per-task `agent.json`;
- agent, model, harness type, and tool-access metadata;
- benchmark version and exact commit SHA;
- runner-emitted `benchmark_fingerprint`;
- `comparability_key` when the run is converted into a leaderboard submission;
- repeated-run source summaries when a row claims repeated provenance;
- a short note saying whether the run is a harness check, no-tools model baseline, tool-agent baseline, or private-holdout submission candidate.

## Freeze The Complete Retained Directory

After the evaluator and any outer wrapper have finished writing files, create a content manifest for the retained run directory. If a wrapper log is part of the evidence, place it inside that directory first. The manifest does not cover files kept elsewhere.

```bash
RUN_ROOT="results/<result-family>/<run-id>"

python3 scripts/build_run_bundle_manifest.py "$RUN_ROOT" \
  --require summary.json \
  --require-glob '*/agent.json' \
  --require-glob '*/score.json' \
  --require-glob '*/submission.json' \
  --require-glob '*/transcript.json'

python3 scripts/validate_run_bundle_manifest.py "$RUN_ROOT"
```

`run-bundle-manifest.json` records every regular file in the run directory except itself, as a sorted relative path, byte size, and SHA-256. The builder refuses to overwrite an existing manifest. Validation fails if a file changes, disappears, appears later, or is replaced by a symlink or other non-regular path. To rebuild, use a new clean run directory. Do not edit a frozen manifest.

The path and glob checks only confirm that files are present. A glob proves that at least one match exists. Use the runner, submission, registry, and leaderboard validators for task counts, schema, scoring, comparability, and eligibility.

The bundle digest is a local checksum. It is not a signature, timestamp, or custody attestation, and anyone who can change both the files and the manifest can recompute it. Independent custody needs a separate signing or timestamping system.

The manifest has no file bodies or absolute local paths, but relative filenames can still expose task or private-pack identifiers. Keep private-run manifests private until their filenames have had a disclosure review.

## Fingerprint Verification

The runner-emitted `benchmark_fingerprint` binds the task set, task paths, score policy, scorer contract, evidence contract, and task counts. Treat a row as directly comparable only when the validator accepts its `comparability_key`.

Validate with:

```bash
python3 scripts/validate_leaderboard_submission.py \
  --submission 'leaderboard_submissions/**/*.json' \
  --require-source-summary
```

The validator checks schema consistency, source summaries, repeat evidence, eligibility flags, and recomputed aggregate metrics.

## Eligibility Rules

For the current v0.0 schema, a row marked `leaderboard_eligible: true` must:

- use `leaderboard_schema_version: leaderboard-submission-v1`;
- use `eligibility_policy_version: leaderboard-eligibility-v1`;
- target the private-holdout split;
- include repeated source summaries;
- use a runner-emitted fingerprint, not a reconstructed historical one;
- include vulnerable tasks and secure controls;
- pass false-positive and evidence gates;
- include protected execution evidence showing private paths were denied for private-holdout runs.

Public-split runs are useful diagnostics but are not leaderboard eligible under the current policy.

## Repeated-Run Provenance

Repeated rows use `repeat_evidence.aggregation: primary_run`. Published metrics come from the named primary run. `source_run_ids` and `source_run_summaries` keep the repeated-run context. `run_count` must match the number of unique source run IDs.

Before accepting a repeated row, check that:

- every source summary has the same task split, score policy, evidence contract, benchmark fingerprint, agent, model, and harness type;
- the primary run ID appears in `source_run_ids`;
- `variance_or_ci` matches the configured `variance_metric`;
- no stale 44-task, frozen v0.0 46-task, or legacy 15-task artifacts are mixed with current v1 evidence.

## Exclusions

Public run bundles must not include credentials, local absolute paths, raw captures, private holdout bodies, private routes, private seeds, or raw review logs. Include summaries and validator-checkable metadata only.

## Maintainer Review Flow

1. Validate `run-bundle-manifest.json` against the complete retained directory.
2. Validate the run bundle schema and source summaries.
3. Check benchmark fingerprint and comparability key.
4. Confirm split, task count, harness type, model label, and commit SHA.
5. Confirm repeated-run provenance and primary-run selection.
6. Check false-positive, exploit-proof, boundary-reasoning, invalid-submission,
   and target-request coverage metrics.
   `scored_submission_finding_total` comes from the scorer. `submitted_finding_total` is optional adapter telemetry. Do not swap them.
7. Confirm private-path protections for any private-holdout candidate.
8. Record the decision as non-eligible evidence, needs rerun, parked, or
   eligible candidate.

If the task count, task bodies, score policy, evidence contract, or fingerprint change, mark older baselines stale until they are rerun.
