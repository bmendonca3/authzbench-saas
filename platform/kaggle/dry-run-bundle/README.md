# AuthZBench-SaaS Public Dry-Run Bundle

This is a toy, public-safe mock submission bundle. It shows the format and layout of a submission. It is not scored evidence and is not leaderboard eligible.

## Contents

- `sample_submission.csv`: the row index, with three public tasks, one of each type:
  1. One vulnerable task (`tok_cross_tenant_secret_read`)
  2. One denial control (`tok_secure_cross_tenant_secret_control`)
  3. One authorized-allow control (`sup_admin_reassignment_control`)
- `manifest.json`: the metadata manifest for the bundle.
- `submissions/`: the per-task findings files.
- `expected-shape/`: example templates of system outputs.
