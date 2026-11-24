# AuthZBench-SaaS Kaggle / Harbor Onboarding Specification

Status: the pilot is verified locally with Harbor 0.27.0. Kaggle-hosted
execution has not started. See `docs/kaggle-benchmark-design-contract.md` for
current state and `docs/harbor-integration-runbook.md` for the adapter.

## Purpose

Produce one Kaggle benchmark design contract and one three-task Harbor pilot
with real NOP, Oracle, and protected verifier evidence. Run that pilot on Kaggle
from a pinned Kaggle Dataset version. Track Model Proxy, Kaggle execution,
scaled-cohort, independent-review, organization, and launch evidence
separately.

## User Scenarios

- **Kaggle reviewer.** From the design contract, a reviewer can find the
  measured capability, task and dataset strategy, runtime, interaction flow,
  scoring, anti-gaming controls, maintenance owner, and open platform
  questions.
- **Maintainer.** From the generated public pilot, the maintainer can validate
  the digest-backed dataset manifest, run NOP and Oracle, and inspect trial,
  CTRF, score, and reward artifacts for the exact task digests.
- **Maintainer on Kaggle.** The maintainer can stage and upload the pilot as a
  private Kaggle Dataset, register one benchmark task per Harbor task, and
  schedule model runs (`scripts/kaggle_harbor_tasks.py`).
- **Launch owner.** The owner can tell pilot mechanics apart from scaled-cohort
  validity, independent review, organization approval, private
  synchronization, and public launch.

## Functional Requirements

- **FR-001**: Name one exact implementation source.
- **FR-002**: Decide each design topic or record it as a question for Kaggle:
  capability, harness, data, contamination, runtime, interaction, scoring,
  verifier isolation, Model Proxy, maintenance, and launch.
- **FR-003**: Map pilot tasks to Harbor environment, instruction, solution,
  tests, and task metadata. Cover vulnerable, secure-denial, and
  authorized-allow behavior.
- **FR-004**: Give every pilot task a substantive public reference solution.
  A placeholder or sentinel-only script is not enough.
- **FR-005**: Show NOP `0.0` and Oracle `1.0` for every pilot task, and repeat
  both.
- **FR-006**: Fail closed on malformed, forged, wrong-actor, wrong-boundary, or
  superficial evidence. Keep verifier inputs out of the agent environment.
- **FR-007**: Validate generated artifacts for public safety and
  inspectability.
- **FR-008**: Generate a Harbor dataset manifest with `[dataset]`,
  `[[dataset.authors]]`, and digest-backed `[[tasks]]` entries. The digests
  must match Harbor's own content hash for the generated task trees.
- **FR-009**: Make every generated verifier write a CTRF report next to the
  score and reward artifacts, including the NOP path.
- **FR-010**: Run the agent in a `python:3.11-slim` environment with public
  network access for agent install and Model Proxy calls. Run the verifier in a
  separate no-network environment.
- **FR-011**: Keep provider credentials out of the dataset, images, logs, and
  artifacts. Record Model Proxy evidence separately from other evidence.
- **FR-012**: Require a reviewed minimum scored-cohort size, a cluster-disjoint
  public and private strategy, contamination controls, and independent
  methodology, AppSec, agent and tooling, and SaaS-provider review before any
  leaderboard claim.
- **FR-013**: Track backup maintenance, organization approval, launch tier and
  date, privacy review, and publication as separate launch gates.
- **FR-014**: Treat private GitHub-to-Kaggle synchronization as depending on the
  chosen private-dataset design, never as a default credential step.

## Success Criteria

- **SC-001**: The exact source is recorded.
- **SC-002**: Every design topic is a decision with an observable check or a
  named question.
- **SC-003**: Each pilot task repeats its NOP and Oracle reward.
- **SC-004**: Adversarial verifier controls fail closed.
- **SC-005**: Dataset digests match Harbor 0.27.0's content hash.
- **SC-006**: Fresh NOP and Oracle jobs have `trial.log`, `verifier/ctrf.json`,
  score, and reward files.
- **SC-007**: Kaggle-hosted execution, Model Proxy runs, scaled cohort,
  independent review, organization approval, and launch each keep their own
  status. None is folded into a single readiness flag.

## Non-Goals

Paid or full model matrices, private holdout inspection, committing credentials,
organization changes, publication, and any acceptance or launch claim.
