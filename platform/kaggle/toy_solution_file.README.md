# Toy Private Solution File README

`toy_solution_file.csv` shows the host-side solution file contract for host review.

## Solution File Schema

The CSV has these columns:

- `Id`: stable public or private task identifier.
- `Usage`: `Public` or `Private` partition.
- `expected_vulnerable`: whether the task is vulnerable.
- `control_type`: empty for vulnerable tasks, otherwise `denial` or `authorized_allow`.
- `oracle_ref`: pointer to the scorer oracle.
- `task_pack_version`: pack version identifier.

## Custody Rules

The real private solution file is generated from gitignored private holdout packs and kept in host-controlled private storage. Never commit it to public Git.
