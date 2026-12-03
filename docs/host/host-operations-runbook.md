# Host Operations and Leakage Response Runbook

This runbook covers how a host or maintainer keeps private holdout tasks private, and what to do if they leak.

## 1. Privacy and Holdout Custody

AuthZBench-SaaS keeps public diagnostic tasks apart from maintainer-private holdouts. The split stops participant models from memorizing the scored tasks.

### Host Custody Model
A host or maintainer running private evaluation should:
1. Freeze an active private pack version.
2. Keep raw private manifests outside public Git.
3. Run submitter code or submitted bundles in a restricted environment.
4. Let only scorer-controlled code read private oracles.
5. Publish redacted summaries and accepted leaderboard-candidate rows only after validation.
6. Rotate packs when leakage, scorer bugs, or task-policy changes require it.

### Public Summary Boundary
Public summaries of private packs may state counts, fingerprints, aggregate metrics, and status labels. They must never reveal per-task private prompts, routes, seeds, or expected outcomes.

### Public and Non-Public Artifacts
* **Public**: public task manifests (`tasks/`), synthetic target apps (`apps/`), public validation scripts and expected outputs, aggregate summaries of private packs, pack counts and fingerprints, sample submissions, and schema examples.
* **Non-public**: raw private holdout manifests, raw private per-task results, private routes, seeds, object IDs, oracle details, credentials, tokens, cookies, local private paths, and private panel logs and captures.

## 2. Leakage Incident Response

If private holdout tasks may have leaked:

1. **Halt submissions.** Stop accepting submissions and stop the scorer queues for the affected active pack.
2. **Mark rows pending review.** Flag every leaderboard-candidate row scored against the affected pack as "pending review".
3. **Retire the active pack.** Set its role to `retired` in `tasks_private/holdout/rotation-metadata.json`.
4. **Promote the shadow pack.** Make the `shadow` pack `active`. If the shadow pack is also compromised, prepare a fresh holdout pack.
5. **Regenerate public summaries.** Rebuild `artifact/private-holdout-active-public-summary.json` from the promoted pack's counts.
6. **Recompute comparability keys.** Use the new active pack fingerprint.
7. **Publish an incident note.** Name the retired and promoted pack fingerprints.
8. **Validate.** Run `python3 scripts/validate_host_presentation.py`.
