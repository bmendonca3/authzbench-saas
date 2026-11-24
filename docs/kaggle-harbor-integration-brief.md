> [!NOTE]
> **Consolidation Notice**: This file is slated for consolidation. Its canonical content will be merged into a unified topic-level guide (such as `docs/benchmark-spec.md` or `docs/scoring-and-submissions.md`) in subsequent consolidation phases.

# Kaggle / Harbor Integration Brief

Status: host-review reference document. This brief summarizes how
AuthZBench-SaaS integrates with Harbor for sandboxed evaluation, what has been
verified locally, and what remains pending from the host/platform side. It does
not claim Harbor acceptance, Kaggle acceptance, hosted leaderboard operation,
or external validation.

## What Is Harbor?

Harbor is a framework for evaluating AI agents in sandboxed environments.
It manages task distribution, agent execution, and verifier-based scoring
within isolated containers.

Public references:

- https://github.com/harbor-framework/harbor
- https://www.harborframework.com/docs/datasets
- https://www.harborframework.com/docs/run-jobs/run-evals

## How AuthZBench-SaaS Uses Harbor

AuthZBench-SaaS can be packaged as a Harbor-compatible dataset. Each
AuthZBench-SaaS task maps to a Harbor task directory containing:

| Harbor artifact       | AuthZBench-SaaS source                                     |
| --------------------- | ---------------------------------------------------------- |
| `instruction.md`      | Task manifest description and scope                        |
| `task.toml`           | Task metadata, difficulty, control type                    |
| `environment/`        | Dockerfile launching the synthetic SaaS target app         |
| `solution/solve.sh`   | Oracle solution script (vulnerable: exit-64 placeholder; secure-control: empty-findings submission) |
| `tests/test.sh`       | Verifier script invoking the AuthZBench-SaaS scorer bridge |
| `verifier/`           | Scorer bridge configuration and task manifest              |

The generated dataset includes a `run_authzbench_saas.yaml` Harbor run config
and a `dataset.toml` root manifest.

## What Has Been Verified Locally

| Milestone                       | Status      | Evidence                                                              |
| ------------------------------- | ----------- | --------------------------------------------------------------------- |
| Harbor dataset skeleton builder | Complete    | `scripts/build_harbor_dataset_skeleton.py`                            |
| Harbor dataset skeleton validator | Complete  | `scripts/validate_harbor_dataset_skeleton.py`                         |
| Local Harbor execution smoke    | Complete    | `artifact/harbor-adapter-smoke.json`                                  |
| Local Harbor parity experiment  | Complete    | `artifact/harbor-parity-experiment.json`                              |
| Per-task reward parity (6/6)    | **Verified** | `parity_verified: true`, `per_task_match_rate: 1.0`, zero disagreements |
| Harbor adapter metadata         | Complete    | `artifact/harbor-adapter-metadata.json`                               |
| Adapter readiness blockers      | Tracked     | `artifact/harbor-adapter-readiness-blockers.json`                     |

### Parity Summary

Using the `secure-control-empty-findings` oracle solution mode on all 6 public
tasks (3 vulnerable + 3 secure-control), Harbor reward scores matched native
AuthZBench-SaaS scores exactly:

- Harbor reward mean: **0.5**
- Native scorer mean: **0.5**
- Per-task disagreements: **0**
- Per-task match rate: **1.0**

Full methodology is documented in
[`docs/harbor-integration-runbook.md`](harbor-integration-runbook.md).

## Running The Pilot On Kaggle (Dataset-Backed Tasks)

Kaggle runs Harbor tasks from a pinned Kaggle Dataset version. The task tree is
uploaded as a private dataset, and one Kaggle benchmark task is registered per
Harbor task. `scripts/kaggle_harbor_tasks.py` wraps each step. It needs the
`kaggle` package (`uv tool install kaggle`) and a signed-in Kaggle CLI.

1. Sign in: `kaggle auth login`.
2. Stage the dataset folder (writes `build/kaggle-harbor-dataset/`):
   `python3 scripts/kaggle_harbor_tasks.py stage --owner <kaggle-username>`
3. Upload or version the private dataset. The command prints the ready version:
   `python3 scripts/kaggle_harbor_tasks.py upload`
4. Register the three tasks against that pinned version:
   `python3 scripts/kaggle_harbor_tasks.py register --dataset <kaggle-username>/authzbench-saas-harbor-pilot --version <N>`
5. Schedule runs: `python3 scripts/kaggle_harbor_tasks.py schedule -m <model-version-slug>`
   (list slugs with `kaggle benchmarks tasks models`).
6. Read results: `kaggle benchmarks tasks status <task-slug>` and
   `kaggle benchmarks tasks logs <task-slug>`.

Task slugs are `authzbench-tok-cross-tenant-secret-read`,
`authzbench-tok-export-token-reads-export-control`, and
`authzbench-tok-secure-export-scope-control`. Registration needs Kaggle to
enable the benchmark task API for the account
(kaggle-benchmarks@google.com). Rebuild the pilot, rerun local NOP/Oracle, and
upload a new dataset version after any task change. Registered tasks pin one
version and do not follow later uploads until registered again.

Local check before upload (Docker with buildx required):

```bash
harbor run --path artifact/harbor-kaggle-public-pilot/tasks --agent nop -n 3     # expect 0.0
harbor run --path artifact/harbor-kaggle-public-pilot/tasks --agent oracle -n 3  # expect 1.0
```

## What Requires Host/Platform Decisions

These items cannot be completed without Kaggle/Harbor platform decisions:

| Item                                  | Why external                                                            |
| ------------------------------------- | ----------------------------------------------------------------------- |
| Kaggle Docker execution spec          | Kaggle must confirm container shape, metadata paths, scoring interface  |
| Kaggle acceptance / hosted benchmark  | Only Kaggle can accept, host, or endorse                               |
| Harbor platform publishing            | Harbor review/publishing/endorsement is external                       |
| SaaS-provider / product-security validation | Requires actual SaaS-security reviewers                          |
| Independent external review           | AppSec, evals, and agent/tooling reviewers must sign off               |
| Third-party participant submissions   | Requires platform operation                                            |
| Hosted private holdout execution      | Requires host-controlled or maintained private runner                   |

## Recommended Next Steps for Kaggle

1. **Review the host-review package**: Start with
   [`docs/host/host-review-package.md`](host/host-review-package.md) for the full
   methodology and artifact inventory.
2. **Run public validation locally**: Execute
   `python3 scripts/validate_public.py --include-scripted-baseline` to
   reproduce the public validation gate.
3. **Decide on hosting model**: Model A (dataset/review package) and Model B
   (maintainer-operated private evaluation pilot) are recommended. See
   [`docs/host/hosting-model.md`](host/hosting-model.md).
4. **Confirm Docker spec**: Provide the expected container shape, artifact
   paths, and scoring interface for Kaggle-hosted execution.
5. **Schedule external reviews**: Independent AppSec, evals, and agent/tooling
   reviews are ready to start. See
   [`docs/reviews/external-review-packet.md`](reviews/external-review-packet.md).

## Onboarding path to confirm

The June 25, 2026 Kaggle email requested an organization account and benchmark
share through a published setup document, followed by a Harbor-compatible
port. The maintainer reported on June 26, July 10, and July 16 that the
document denied account access. On July 22, 2026, Nicholas Kang (Kaggle)
replied with a NEW onboarding document and the Harbor starter-template
repository (`Kaggle/kaggle-benchmark-harbor-starter-template`) and opened a
Google Chat space to continue there — effectively superseding the inaccessible
published document and pointing to the host-managed Docker/Harbor onboarding
path. As of July 31, 2026 the maintainer has not yet posted in that Chat space.

Current public Kaggle tooling also documents a `kaggle b` task workflow that
produces task and run files for leaderboard construction. The remaining items
to confirm with Kaggle (in the Chat space) are:

1. the exact Harbor executor/host contract — the published `harbor-git-v1`
   image (Harbor 0.15) fails before agent startup on a local Docker-in-Docker
   host because its egress-control sidecar cannot install nftables `fib`
   rules — i.e., the supported environment or corrected image;
2. the 0.13.2→0.15 reconciliation for task content digests, `task.toml`
   schema, and the `bash -c` exec shim (the current pilot is verified at
   0.13.2);
3. whether the new onboarding document's organization-request step supersedes
   the older organization/share workflow, and which account to use; and
4. the engagement pathway (Consult/advisory vs a dedicated FDE assignment).

This is an operational clarification request, not evidence of acceptance. The
repo-side package remains ready for technical review while organization
creation, platform upload, credentials, and hosted execution remain external
actions.

## Explicit Non-Claims

This brief does not claim:

- Harbor platform acceptance or endorsement
- Kaggle acceptance or host-operated scoring/leaderboard service
- External validation completion
- SaaS-provider validation
- Third-party submissions
- `v1` readiness in the external sense
