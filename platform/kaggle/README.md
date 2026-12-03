# Kaggle-Like Host Review Artifacts

This directory holds public-safe artifacts for a Kaggle or Kaggle-like host review. It is not a platform upload and does not claim platform acceptance, hosted operation, or external validation.

## Packet Decision

The packet proposes Model A (review package) plus Model B (maintainer or host-operated private evaluation pilot). Model C (native CSV-only scoring) is deferred. The CSV files here are index and shape examples, not label-scoring claims.

## Files

- `sample_submission.csv`: toy CSV with the participant-facing `Id` shape and a pointer to evidence files. It uses public task IDs only.
- `sample_submission.json`: toy JSON manifest that indexes the submissions directory.
- `dry-run-bundle/`: a public dry-run bundle (manifest, CSV index, mock task submissions, and shape specifications).
- `toy_solution_file.csv`: sample host-side private solution file schema, with public task IDs and a private placeholder row.
- `toy_solution_file.README.md`: explains the solution file columns.
- `rules-template.md`: draft rules template for host review.
- `competition-page-draft.md`: draft competition overview and evaluation structure.
- `host-decision-log.template.md`: template for host operational decisions.
- `faq.md`: answers to common questions, such as why a label-only CSV is not enough.

## Participant Artifact Shape

AuthZBench-SaaS does not reduce to a label-only CSV. A participant artifact has:

- a CSV or manifest keyed by `Id`
- one evidence bundle per attempted task
- a per-task `submission.json`
- per-task request/response proof, when the harness supports it
- agent and model metadata
- a generated `summary.json` for the run

The CSV is an index into the evidence bundle. The scorer and leaderboard validator are authoritative.

## Sample Submission Columns

| Column | Meaning |
| --- | --- |
| `Id` | Public task ID |
| `finding_path` | Relative path to the participant's per-task `submission.json` |
| `notes` | Optional participant note; ignored by scorer |

## Validation Path

To validate these artifacts and schemas:

```bash
# Verify the sample CSV schema
python3 scripts/validate_kaggle_sample_submission.py

# Verify the dry-run bundle integrity and contents
python3 scripts/validate_kaggle_dry_run_bundle.py

# Verify the toy solution file schema
python3 scripts/validate_kaggle_toy_solution_file.py

# Run the aggregate host-presentation suite
python3 scripts/validate_host_presentation.py
```

## Private Holdout Handling

Private holdouts are not included here. A host should generate its solution file outside public Git from the protected private packs. Published summaries refer to it only by version, hash, and public-safe fingerprint.
