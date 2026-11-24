# Private Holdout Lifecycle

This document describes how a private holdout pack is created, validated,
activated, rotated, and retired. It also says who can inspect private
manifests and what the public repo may publish about a pack. It covers
maintainer-run scoring and leaderboard-candidate rows. Hosted operation and
third-party submissions are v2-deferred.

Private packs exist to test current agent capability, not memorization of old
public or leaked task structure.

## Pack stages

| Stage | Meaning | Public artifact |
| --- | --- | --- |
| `preparation` | Tasks are being drafted and reviewed. The pack is not wired into the runner. | None. |
| `candidate` | The pack is built and validated but not used for scoring. | None. |
| `shadow` | The pack runs alongside the active pack to detect drift or leakage. It does not produce leaderboard-candidate rows. | `private-holdout-shadow-public-summary.json` (count and fingerprint only). |
| `active` | The pack is the current source for maintainer-run scoring. Leaderboard-candidate rows must carry its fingerprint. | `private-holdout-active-public-summary.json` (count and fingerprint only). |
| `retired` | The pack is no longer scored. It is kept for audit and reproducibility. | Summary records retired status. No task bodies, routes, or seeds. |
| `invalidated` | Leakage, a task flaw, or a scorer error made results unreliable. | Redacted incident note. |

## Pack creation

1. Draft tasks under `tasks_private/holdout/drafts/` with the same schema as
   the public tasks. Each draft needs `expected_vulnerable`, `oracle`,
   `expected_boundary`, `controls`, and `evidence_requirements` for multi-step
   tasks.
2. Run `python3 scripts/generate_task_oracle_audit.py --check`. The schema
   gate must pass.
3. Add the draft to a pack directory under `tasks_private/holdout/<pack-id>/`.
   Each pack directory has a `manifest.json` with the pack fingerprint,
   version, `created_at`, `task_count`, `vulnerable_count`, `control_count`,
   and the list of task paths.

## Pack balance

Each active pack should keep the benchmark's core distribution:

- all six app families
- vulnerable tasks and secure controls
- denial controls and authorized-allow controls
- BOLA, BFLA, membership, token-scope, sharing, and admin or settings boundaries
- no single app family or boundary type dominating the score

## Inspection access

| Role | Can see | Cannot see |
| --- | --- | --- |
| Maintainer | All private manifests, seeds, raw transcripts, redacted summaries | n/a |
| External AppSec reviewer (v2) | Active and shadow packs in a controlled environment (see [`private-review-protocol.md`](private-review-protocol.md)) | Raw task files outside that environment |
| Public | Pack role, count, version, fingerprint | Per-task private contents |

## Fingerprints and rotation metadata

`fingerprint_sha256` comes from `authzbench.core.benchmark_fingerprint` over
the sorted list of `(path, manifest)` pairs. Adding, removing, or changing a
task changes the fingerprint. Publish a new summary with the new fingerprint
before any leaderboard-candidate row references it. Rows with different
fingerprints are not comparable.

The ignored file `tasks_private/holdout/rotation-metadata.json` declares each
pack's ID, role, safe relative path, version label, and SHA-256 fingerprint.
It also holds a compatibility object, retirement triggers, and a rerun policy.
The v1 readiness validator recomputes each fingerprint from the private
manifests and requires a match. The schema is in
[`artifact/private-holdout-rotation-metadata.template.json`](../artifact/private-holdout-rotation-metadata.template.json).

## Rotation

Maintainers should keep two private packs: one active and one shadow. Rotation
retires the active pack, promotes the shadow pack, and prepares a new shadow
pack. The default cadence is every `retire_after_submissions` submissions
(default 25), or sooner on a retirement trigger.

Retire a pack when any of these happen:

- private task leakage is suspected or confirmed
- the scorer or an oracle has a defect that affects pack validity
- a major release changes public task families or scorer semantics
- agents begin to overfit a narrow task family
- external review finds a material task-quality issue
- the pack is older than two major benchmark cycles

After rotation:

- mark old rows as `legacy_snapshot`
- label new rows with the active pack version
- rerun both no-tools and tool-agent baselines on the new pack before
  comparing agents
- keep public-split development results separate from private rows
- do not merge scores from different packs unless a release note declares them
  compatible

If a scorer bug affects a pack, mark the affected rows `deprecated` and publish
a short non-sensitive explanation.

## Leakage handling

If a private task body, route, seed, oracle string, raw output, or credential
becomes public:

1. Stop accepting release-facing rows for the affected pack.
2. Move the pack to `invalidated` or `retired`. Flag the leaked task
   `retire_reason: leakage`.
3. Promote the shadow pack to active. If it is also affected, build a new
   candidate pack with different seeds, routes, decoys, and task structure.
4. Rerun baseline agents before reopening current rankings.
5. Add a redacted incident note to the public summary that says what leaked,
   what rotated, and which rows are affected.

## Public summary rules

Public artifacts may publish pack ID, role, version, `created_at`,
`activated_at`, `retired_at`, `fingerprint_sha256`, `task_count`,
`vulnerable_count`, `control_count`, and redacted incident notes.

Public artifacts must never publish:

- private task manifest bodies
- private routes, seeds, oracle strings, expected boundaries, or exploit hints
- raw request transcripts, raw bundles, private logs, or pack archives
- real SaaS credentials, tokens, or customer data
- local absolute paths from the maintainer host

`scripts/validate_public.py` enforces these rules with a forbidden-pattern scan.

## Release evidence

Before a private pack supports leaderboard claims, maintainers need:

- passing `scripts/validate_holdout_pack.py` output
- a redacted count-level summary
- protected execution evidence
- at least one no-tools baseline row
- at least one tool-agent baseline row with target-request coverage
- a privacy check showing private manifests and raw result bundles are untracked

## Reviewer-safe validation

These commands need no access to `tasks_private/`, hosted services, Docker, or
live model APIs:

```bash
python3 scripts/validate_public.py --include-scripted-baseline
python3 scripts/check_claim_boundary.py
```

See [`validation-commands.md`](validation-commands.md) for the full validator
list and [`claims-and-evidence.md`](claims-and-evidence.md) for the claim
ledger. The contamination model is in
[`benchmark-spec.md`](benchmark-spec.md#5-holdout-and-contamination-prevention).
