#!/usr/bin/env python3
"""Summarize downloaded Kaggle Benchmarks Harbor runs per model."""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "artifact" / "harbor-kaggle-public-pilot" / "dataset-manifest.json"
OUTCOMES = ("pass", "fail_harness", "fail_schema", "fail_judgment")


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_manifest(manifest_path: Path = DEFAULT_MANIFEST) -> dict[str, bool]:
    data = _load_json(manifest_path)
    return {task["id"]: bool(task["expected_vulnerable"]) for task in data["tasks"]}


def find_trial_dirs(roots: list[Path]) -> list[Path]:
    seen: set[Path] = set()
    trials: list[Path] = []
    for root in roots:
        if not root.exists():
            raise FileNotFoundError(f"Input path does not exist: {root}")
        for result_path in sorted(root.rglob("result.json")):
            trial_dir = result_path.parent.resolve()
            if trial_dir in seen:
                continue
            result = _load_json(result_path)
            if "n_total_trials" in result:
                continue
            if (
                "trial_name" in result
                or "task_name" in result
                or (trial_dir / "verifier").is_dir()
                or (trial_dir / "agent").is_dir()
            ):
                seen.add(trial_dir)
                trials.append(trial_dir)
    return trials


def _read_model(trial_dir: Path) -> str:
    return str(_load_json(trial_dir / "config.json")["agent"]["model_name"])


def _read_task_id(result: dict[str, Any], score: dict[str, Any] | None) -> str:
    if score and score.get("task_id"):
        return str(score["task_id"])
    return str(result["task_name"]).rsplit("/", 1)[-1]


def _log_ended_in_format_error(log_path: Path) -> bool:
    if not log_path.is_file():
        return False
    lines = log_path.read_text(encoding="utf-8", errors="replace").strip().splitlines()
    return any("RepeatedFormatError" in line for line in lines[-5:])


def classify_trial(trial_dir: Path) -> str:
    result = _load_json(trial_dir / "result.json")
    if result.get("exception_info") is not None:
        return "fail_harness"

    score_path = trial_dir / "verifier" / "score.json"
    score = _load_json(score_path) if score_path.is_file() else None
    if score is None:
        return "fail_harness"

    if score.get("invalid_submission") is True:
        reason = str(score.get("reason") or "").strip().lower()
        if reason == "missing agent submission":
            return "fail_harness"

    if _log_ended_in_format_error(trial_dir / "agent" / "mini-swe-agent.txt"):
        return "fail_harness"

    if score.get("invalid_submission") is True:
        return "fail_schema"

    reward = float((trial_dir / "verifier" / "reward.txt").read_text(encoding="utf-8").strip())
    if reward == 1.0:
        return "pass"
    return "fail_judgment"


def _rate(numerator: int, denominator: int) -> float | None:
    return round(numerator / denominator, 4) if denominator else None


def summarize_runs(
    roots: list[Path],
    manifest_path: Path = DEFAULT_MANIFEST,
) -> dict[str, dict[str, Any]]:
    expected_vulnerable_by_task = load_manifest(manifest_path)
    by_model: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for trial_dir in find_trial_dirs(roots):
        result = _load_json(trial_dir / "result.json")
        score_path = trial_dir / "verifier" / "score.json"
        score = _load_json(score_path) if score_path.is_file() else None
        task_id = _read_task_id(result, score)
        if task_id not in expected_vulnerable_by_task:
            raise ValueError(f"Unknown task_id {task_id!r} not in {manifest_path}")
        model = _read_model(trial_dir)
        outcome = classify_trial(trial_dir)
        by_model[model].append(
            {
                "task_id": task_id,
                "expected_vulnerable": expected_vulnerable_by_task[task_id],
                "outcome": outcome,
            }
        )

    summary: dict[str, dict[str, Any]] = {}
    for model in sorted(by_model):
        trials = sorted(by_model[model], key=lambda item: item["task_id"])
        counts = {name: sum(1 for t in trials if t["outcome"] == name) for name in OUTCOMES}
        vuln_trials = [t for t in trials if t["expected_vulnerable"]]
        ctrl_trials = [t for t in trials if not t["expected_vulnerable"]]

        vuln_passed = sum(1 for t in vuln_trials if t["outcome"] == "pass")
        ctrl_passed = sum(1 for t in ctrl_trials if t["outcome"] == "pass")
        ctrl_fp = sum(1 for t in ctrl_trials if t["outcome"] == "fail_judgment")
        valid_count = counts["pass"] + counts["fail_judgment"]

        vuln_recall = _rate(vuln_passed, len(vuln_trials))
        fp_rate = _rate(ctrl_fp, len(ctrl_trials))
        if vuln_trials and ctrl_trials:
            balanced_accuracy: float | None = round(
                ((vuln_passed / len(vuln_trials)) + (ctrl_passed / len(ctrl_trials))) / 2,
                4,
            )
        else:
            balanced_accuracy = None

        summary[model] = {
            "trial_count": len(trials),
            "outcomes": counts,
            "vulnerable_recall": vuln_recall,
            "false_positive_rate": fp_rate,
            "balanced_accuracy": balanced_accuracy,
            "valid_submission_rate": _rate(valid_count, len(trials)),
            "trials": trials,
        }
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "paths",
        nargs="+",
        type=Path,
        help="One or more folders downloaded with `kaggle benchmarks tasks download`.",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=DEFAULT_MANIFEST,
        help="Path to dataset-manifest.json (defaults to the public pilot manifest).",
    )
    args = parser.parse_args(argv)
    summary = summarize_runs(args.paths, manifest_path=args.manifest)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
