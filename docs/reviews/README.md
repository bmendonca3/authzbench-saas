# Review Artifacts

This directory holds the review trail for the benchmark.

- [`v0-section-reviews.md`](v0-section-reviews.md) records the six internal
  reviews that gated v0.0. The maintainer ran them with LLM reviewer panels.
  Task counts there are from the time of each review.
- [`review-registry.json`](review-registry.json) lists those sections for the
  v0 release validator.
- [`public-task-quality-evaluation.md`](public-task-quality-evaluation.md)
  scores the public tasks against the
  [task quality rubric](../task-quality-rubric.md).
- The external review files prepare for independent review, which is v2 work.
  No external review has been completed.

Keep raw model, CLI, account, and local-system logs out of the repo. Summaries
should keep the useful findings without private metadata.

For external v1/community readiness review, use
`external-review-intake.md` as the human-facing response form and
`external-review-response.template.json` only as the machine-shape starting
point for real reviewer responses. The template is public-safe scaffolding, not
review evidence, and the v1 readiness validator rejects it if it is copied
unchanged into `external-review-summary.json`.
The same validator also rejects unresolved placeholders embedded in pending or
completed review fields, including `TBD`, `TODO`, `pending`, `unknown`, `n/a`,
and angle-bracket placeholders, and scans completed external-review evidence
for sensitive private-path markers, sensitive private-evidence keys, and local
absolute paths.
