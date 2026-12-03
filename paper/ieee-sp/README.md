# IEEE S&P Paper Scaffold

This folder is a working scaffold for the paper. The paper describes AuthZBench-SaaS as a released v0.0 benchmark artifact plus the v1-prep methodology. It does not describe a hosted leaderboard or a v1/community benchmark.

## Source Documents

- `docs/authzbench-saas-v0.0-technical-report.md`
- `docs/authzbench-saas-v1-prep-technical-report.md`
- `docs/authzbench-saas-v0.0-evidence-map.md`
- `docs/status.md`
- `docs/benchmark-spec.md`
- `docs/claims-and-evidence.md`
- `baselines/baseline-registry.json`
- `docs/task-quality-matrix.json`

## Tables

Shared tables are generated from repository artifacts:

```bash
python3 scripts/generate_paper_tables.py
```

Afterward, the tracked table files should be unchanged:

```bash
git diff --exit-code -- paper/shared
```

Run both commands before paper commits. A clean diff means the shared LaTeX tables still match the tracked benchmark artifacts.

## Figures

Public-safe chart sources are in `docs/assets/benchmark-charts/`.

Likely paper figures:

- `model-pass-rate`
- `exploit-proven-success`
- `false-positive-rate`
- `boundary-reasoning`
- `task-mix`
- `evidence-readiness`

The draft compiles without converting these charts. No figure is included yet. To add one to `main.tex`, convert its SVG source to PDF under `paper/ieee-sp/figures/` and record the conversion command in this README. The sources are:

- task mix: `docs/assets/benchmark-charts/task-mix.svg`
- exploit proof vs boundary reasoning: `docs/assets/benchmark-charts/exploit-proven-success.svg` and `docs/assets/benchmark-charts/boundary-reasoning.svg`
- false-positive rate: `docs/assets/benchmark-charts/false-positive-rate.svg`
- evidence readiness: `docs/assets/benchmark-charts/evidence-readiness.svg`

Before enabling a figure, check that it is readable in a two-column IEEE layout and does not imply hosted leaderboard operation or private-holdout rankings.

## Build

When a LaTeX toolchain is available:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error paper/ieee-sp/main.tex
```

The class is:

```tex
\documentclass[conference,compsoc]{IEEEtran}
```
