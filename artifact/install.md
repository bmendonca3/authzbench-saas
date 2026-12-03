# Install

Prerequisites:

- Python 3.11 or newer
- Git
- Docker and Docker Compose, for live HTTP targets and container smoke checks. Container smoke also needs registry access if the runner image is not already present locally.

Install from the repository root:

```bash
python3 -m pip install -e .
```

Run the public validation without Docker smoke:

```bash
python3 scripts/validate_public.py --include-scripted-baseline
```

This also runs the task-quality gate, the public readiness fixture check, the Harbor adapter checks, the baseline and leaderboard validators, and the tracked-path privacy scan.

Run it with Docker smoke when Docker is available:

```bash
python3 scripts/validate_public.py --include-scripted-baseline --include-container-smoke
```

Private holdout validation is for maintainers only and is not part of this folder.
