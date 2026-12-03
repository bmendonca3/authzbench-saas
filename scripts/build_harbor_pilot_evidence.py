#!/usr/bin/env python3
"""Build the three-task pilot evidence file from raw Harbor job directories.

Every run-derived field (rewards, run ids, checksums, digests, timestamps,
Harbor version) is read from the `result.json` and `lock.json` files Harbor
writes. Nothing is typed in by hand. Raw job directories stay outside the
repository; only this compact summary is tracked.

Run one fresh NOP job, one fresh Oracle job, and two repeat jobs per agent:

  harbor run --path artifact/harbor-kaggle-public-pilot/tasks --agent nop \
      -n 3 --max-retries 0 --jobs-dir <jobs> --job-name fresh-nop --yes

then:

  python3 scripts/build_harbor_pilot_evidence.py \
      --fresh-nop <jobs>/fresh-nop --fresh-oracle <jobs>/fresh-oracle \
      --repeat-nop <jobs>/repeat1-nop --repeat-nop <jobs>/repeat2-nop \
      --repeat-oracle <jobs>/repeat1-oracle --repeat-oracle <jobs>/repeat2-oracle
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from authzbench.core import dump_json

PILOT_DIR = ROOT / "artifact" / "harbor-kaggle-public-pilot"
EVIDENCE_PATH = PILOT_DIR / "local-harbor-evidence.json"
SCHEMA_VERSION = "authzbench-harbor-local-evidence-v2"
CLAIM_BOUNDARY = (
    "Local Harbor NOP/Oracle evidence for the Kaggle dataset-backed pilot only; "
    "not Kaggle-hosted execution, Model Proxy evidence, platform acceptance, "
    "independent review, or launch evidence."
)


def _load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_job(job_dir: Path, agent: str, task_ids: set[str]) -> dict[str, Any]:
    """Return the per-task trial facts of one Harbor job for ``agent``."""

    result = _load(job_dir / "result.json")
    lock = _load(job_dir / "lock.json")
    stats = result["stats"]
    trials: dict[str, dict[str, Any]] = {}
    for trial_result_path in sorted(job_dir.glob("*/result.json")):
        trial_dir = trial_result_path.parent
        trial = _load(trial_result_path)
        trial_lock = _load(trial_dir / "lock.json")
        task_id = trial["task_name"].rsplit("/", 1)[-1]
        if trial["config"]["agent"]["name"] != agent:
            raise ValueError(f"{trial_dir.name}: expected agent {agent}")
        if task_id in trials:
            raise ValueError(f"{job_dir.name}: more than one trial for {task_id}")
        reward = (trial.get("verifier_result") or {}).get("rewards", {}).get("reward")
        reward_json = _load(trial_dir / "verifier" / "reward.json")
        if reward_json.get("reward") != reward:
            raise ValueError(f"{trial_dir.name}: reward.json disagrees with result.json")
        _load(trial_dir / "verifier" / "score.json")
        _load(trial_dir / "verifier" / "ctrf.json")
        if not (trial_dir / "trial.log").is_file():
            raise ValueError(f"{trial_dir.name}: trial.log is missing")
        submission = trial_dir / "artifacts" / "logs" / "artifacts" / "submission.json"
        if agent == "oracle":
            _load(submission)
        elif submission.exists():
            raise ValueError(f"{trial_dir.name}: NOP must not write a submission")
        trials[task_id] = {
            "run_id": trial["id"],
            "reward": reward,
            "errored": trial.get("exception_info") is not None,
            "task_checksum": trial["task_checksum"],
            "content_digest": trial_lock["task"]["digest"],
            "verifier_environment_mode": trial_lock["verifier"]["environment_mode"],
            "environment": trial_lock["environment"]["type"],
            "task_root": str(Path(trial_lock["task"]["path"]).parent),
            "finished_at": trial["finished_at"],
        }
    if set(trials) != task_ids:
        raise ValueError(f"{job_dir.name}: trials do not cover the pilot tasks exactly")
    return {
        "trials": trials,
        "errored": stats["n_errored_trials"],
        "retries": stats["n_retries"],
        "harbor_version": lock["harbor"]["version"],
        "max_retries": lock["retry"]["max_retries"],
        "n_concurrent": lock["n_concurrent_trials"],
    }


def _single(values: set[Any], label: str) -> Any:
    if len(values) != 1:
        raise ValueError(f"{label} differs across runs: {sorted(map(str, values))}")
    return next(iter(values))


def build_evidence(
    fresh_nop: Path,
    fresh_oracle: Path,
    repeat_nop: list[Path],
    repeat_oracle: list[Path],
    pilot_dir: Path = PILOT_DIR,
) -> dict[str, Any]:
    manifest = _load(pilot_dir / "dataset-manifest.json")
    manifest_tasks = {task["id"]: task for task in manifest["tasks"]}
    task_ids = set(manifest_tasks)
    if len(repeat_nop) != 2 or len(repeat_oracle) != 2:
        raise ValueError("exactly two repeat jobs per agent are required")

    fresh = {"nop": read_job(fresh_nop, "nop", task_ids), "oracle": read_job(fresh_oracle, "oracle", task_ids)}
    repeats = {
        "nop": [read_job(path, "nop", task_ids) for path in repeat_nop],
        "oracle": [read_job(path, "oracle", task_ids) for path in repeat_oracle],
    }
    jobs = [*fresh.values(), *repeats["nop"], *repeats["oracle"]]
    all_trials = [trial for job in jobs for trial in job["trials"].values()]
    fresh_trials = [trial for job in fresh.values() for trial in job["trials"].values()]
    repeat_trials = [trial for agent in repeats.values() for job in agent for trial in job["trials"].values()]

    tasks = []
    digest_matches = 0
    for task_id in sorted(task_ids):
        rows = [job["trials"][task_id] for job in jobs]
        digest = _single({row["content_digest"] for row in rows}, f"{task_id} content digest")
        digest_matches += digest == manifest_tasks[task_id]["harbor_content_digest"]
        tasks.append(
            {
                "task_id": task_id,
                "pilot_behavior": manifest_tasks[task_id]["pilot_behavior"],
                "harbor_content_digest": digest,
                "task_checksum": _single({row["task_checksum"] for row in rows}, f"{task_id} task_checksum"),
                "fresh_nop_reward": fresh["nop"]["trials"][task_id]["reward"],
                "fresh_oracle_reward": fresh["oracle"]["trials"][task_id]["reward"],
                "prior_nop_rewards": [job["trials"][task_id]["reward"] for job in repeats["nop"]],
                "prior_oracle_rewards": [job["trials"][task_id]["reward"] for job in repeats["oracle"]],
            }
        )

    if _single({trial["verifier_environment_mode"] for trial in all_trials}, "verifier mode") != "separate":
        raise ValueError("every trial must use a separate verifier environment")
    harbor_version = _single({job["harbor_version"] for job in jobs}, "Harbor version")
    finished = max(datetime.fromisoformat(trial["finished_at"].replace("Z", "+00:00")) for trial in all_trials)
    current = digest_matches == len(task_ids)
    return {
        "schema_version": SCHEMA_VERSION,
        "claim_boundary": CLAIM_BOUNDARY,
        "generated_by": "scripts/build_harbor_pilot_evidence.py",
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "execution_verified_at": finished.astimezone().isoformat(timespec="seconds"),
        "benchmark_source_sha": manifest["benchmark_source_sha"],
        "dataset_manifest_sha256": _sha256(pilot_dir / "dataset-manifest.json"),
        "run_config_sha256": _sha256(pilot_dir / "run_authzbench_saas.yaml"),
        "evidence_status": "current_source_compatible" if current else "historical_stale_requires_rebuild",
        "current_claim_eligible": current,
        "requires_rebuild_before_current_claim": not current,
        "harbor_run_ids": sorted(trial["run_id"] for trial in fresh_trials),
        "artifact_contract": {
            "agent_artifact_note": (
                "NOP emits no agent submission; deterministic Oracle writes the benchmark "
                "submission. Model Proxy evidence is tracked separately."
            ),
            "ctrf_inspected": True,
            "oracle_submission_inspected": True,
            "result_json_inspected": True,
            "reward_json_inspected": True,
            "score_json_inspected": True,
            "trial_log_inspected": True,
        },
        "fresh_current_starter_validation": {
            "total_runs": len(fresh_trials),
            "completed_runs": sum(not trial["errored"] for trial in fresh_trials),
            "errored_runs": sum(trial["errored"] for trial in fresh_trials),
            "nop_zero_count": sum(trial["reward"] == 0.0 for trial in fresh["nop"]["trials"].values()),
            "oracle_one_count": sum(trial["reward"] == 1.0 for trial in fresh["oracle"]["trials"].values()),
            "trial_log_count": len(fresh_trials),
            "ctrf_count": len(fresh_trials),
        },
        "prior_repeat_matrix": {
            "total_cells": len(repeat_trials),
            "completed_cells": sum(not trial["errored"] for trial in repeat_trials),
            "errored_cells": sum(trial["errored"] for trial in repeat_trials),
            "repeats_per_agent": 2,
            "retries": sum(job["retries"] for agent in repeats.values() for job in agent),
            "distinct_task_roots": len({trial["task_root"] for trial in repeat_trials}),
        },
        "manifest_contract": {
            "format": "dataset-authors-digest-tasks",
            "task_count": len(task_ids),
            "digest_match_count": digest_matches,
            "all_digests_match": current,
            "harbor_add_version": harbor_version,
            "publish_attempted": False,
        },
        "runtime": {
            "environment": _single({trial["environment"] for trial in all_trials}, "environment"),
            "harbor_version": harbor_version,
            "max_retries": _single({job["max_retries"] for job in jobs}, "max_retries"),
            "n_concurrent": _single({job["n_concurrent"] for job in jobs}, "n_concurrent"),
            "job_roots_redacted": True,
            "raw_jobs_retained_outside_repository": True,
            "verifier_source_set_sha256": manifest["verifier_source_set_sha256"],
        },
        "tasks": tasks,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--fresh-nop", type=Path, required=True)
    parser.add_argument("--fresh-oracle", type=Path, required=True)
    parser.add_argument("--repeat-nop", type=Path, action="append", required=True)
    parser.add_argument("--repeat-oracle", type=Path, action="append", required=True)
    parser.add_argument("--output", type=Path, default=EVIDENCE_PATH)
    args = parser.parse_args(argv)
    for job_dir in (args.fresh_nop, args.fresh_oracle, *args.repeat_nop, *args.repeat_oracle):
        if ROOT in job_dir.resolve().parents:
            parser.error(f"raw Harbor job directories must stay outside the repository: {job_dir}")
    evidence = build_evidence(args.fresh_nop, args.fresh_oracle, args.repeat_nop, args.repeat_oracle)
    args.output.write_text(dump_json(evidence) + "\n", encoding="utf-8")
    print(f"wrote {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
