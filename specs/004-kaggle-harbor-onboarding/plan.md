# Implementation Plan

## Source

The pilot is built from branch `kaggle-dataset-port`. Private data,
credentials, and platform or launch claims stay out of the pilot.

## Approach

1. Keep the design contract (`docs/kaggle-benchmark-design-contract.md`) current
   and label unresolved Kaggle decisions.
2. Use one public API-token task for each of vulnerable, denial-control, and
   authorized-allow behavior.
3. Generate a substantive replayable Oracle submission for the vulnerable task
   and correct submissions for the controls. The builder rejects tasks outside
   the pilot in this mode.
4. Generate the digest-backed `dataset.toml` and make each verifier write a
   CTRF report.
5. Run NOP and Oracle with Harbor on the generated tasks. Inspect `trial.log`,
   CTRF, score, and reward files, and repeat the runs.
6. Stage the pilot, upload it as a private Kaggle Dataset, register one task
   per Harbor task against the pinned version, and schedule runs
   (`scripts/kaggle_harbor_tasks.py`).

## Status

Steps 1 to 5 are done and verified locally with Harbor 0.27.0. In step 6 the
private dataset is uploaded. Registration returns `Not found` until Kaggle
enables the dataset-backed task API for the account. Organization setup,
private synchronization, publication, and launch are separate gates.

## Verification

- Unit tests for reference-solution construction and builder modes.
- Controls: NOP `0.0`, Oracle `1.0`, repeated.
- Adversarial: malformed, forged, wrong-actor, wrong-boundary, and unsupported
  task inputs.
- Structure and privacy: the dataset validator and redaction checks.
- Integration: `harbor run --agent nop` and `--agent oracle` on the pilot.
