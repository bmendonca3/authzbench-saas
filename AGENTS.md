# Contributor and Agent Rules

These rules apply to everyone who changes this repository, human or automated.

- Never read, copy, or expose `tasks_private/holdout/`, private task IDs, seeds,
  routes, oracle bodies, or raw private results.
- Never commit credentials, tokens, browser profiles, caches, or ignored
  evidence.
- Keep claim boundaries. Local evidence, Kaggle executor evidence, external
  review, platform acceptance, hosted operation, and launch are separate claims.
  Do not state one on the strength of another.
- Do not weaken tests or validators to make a check pass.
- Do not reset, clean, stash, or delete other people's changes.
- Do not commit, push, publish, or upload without explicit approval.
- Run the validators that match your change before you finish:
  `python3 scripts/validate_public.py --include-scripted-baseline`,
  `python3 scripts/check_claim_boundary.py`, and
  `python3 scripts/check_markdown_links.py`.
- Report the result of a direct check. Do not report effort or adjacent passing
  checks as proof.
