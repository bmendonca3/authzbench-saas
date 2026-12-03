from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.build_harbor_pilot_evidence import build_evidence
from scripts.validate_harbor_compatibility_state import PILOT_DIR, validate_harbor_compatibility_state

MANIFEST = json.loads((PILOT_DIR / "dataset-manifest.json").read_text(encoding="utf-8"))


def _write(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def _write_job(root: Path, name: str, agent: str, task_root: str = "/work/tasks") -> Path:
    """Write the subset of a Harbor 0.27 job directory that the builder reads."""
    job = root / name
    reward = 1.0 if agent == "oracle" else 0.0
    for index, task in enumerate(MANIFEST["tasks"]):
        trial = job / f"{task['id']}__{name}"
        _write(
            trial / "result.json",
            {
                "id": f"{name}-run-{index}",
                "task_name": task["harbor_task_name"],
                "task_checksum": f"checksum-{task['id']}",
                "config": {"agent": {"name": agent}},
                "verifier_result": {"rewards": {"reward": reward}},
                "exception_info": None,
                "finished_at": f"2026-01-02T03:04:0{index}.000000Z",
            },
        )
        _write(
            trial / "lock.json",
            {
                "task": {"digest": task["harbor_content_digest"], "path": f"{task_root}/{task['id']}"},
                "verifier": {"environment_mode": "separate"},
                "environment": {"type": "docker"},
            },
        )
        _write(trial / "verifier" / "reward.json", {"reward": reward})
        _write(trial / "verifier" / "score.json", {"score": reward})
        _write(trial / "verifier" / "ctrf.json", {"results": {}})
        (trial / "trial.log").write_text("log\n", encoding="utf-8")
        if agent == "oracle":
            _write(trial / "artifacts" / "logs" / "artifacts" / "submission.json", {"findings": []})
    _write(job / "result.json", {"stats": {"n_errored_trials": 0, "n_retries": 0}})
    _write(
        job / "lock.json",
        {"harbor": {"version": "0.27.0"}, "retry": {"max_retries": 0}, "n_concurrent_trials": 3},
    )
    return job


def _jobs(root: Path) -> dict[str, object]:
    return {
        "fresh_nop": _write_job(root, "fresh-nop", "nop"),
        "fresh_oracle": _write_job(root, "fresh-oracle", "oracle"),
        "repeat_nop": [_write_job(root, "r1-nop", "nop"), _write_job(root, "r2-nop", "nop", "/staged/tasks")],
        "repeat_oracle": [
            _write_job(root, "r1-oracle", "oracle"),
            _write_job(root, "r2-oracle", "oracle", "/staged/tasks"),
        ],
    }


class BuildHarborPilotEvidenceTests(unittest.TestCase):
    def test_evidence_is_derived_from_job_output_and_validates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            evidence = build_evidence(**_jobs(Path(tmp)))
            path = Path(tmp) / "evidence.json"
            path.write_text(json.dumps(evidence), encoding="utf-8")
            result = validate_harbor_compatibility_state(evidence_path=path)

        self.assertTrue(result["passed"], result)
        self.assertTrue(result["active_compatibility_verified"], result)
        self.assertEqual(
            evidence["harbor_run_ids"],
            sorted(f"fresh-{agent}-run-{index}" for agent in ("nop", "oracle") for index in range(3)),
        )
        self.assertEqual(
            {row["task_id"]: row["task_checksum"] for row in evidence["tasks"]},
            {task["id"]: f"checksum-{task['id']}" for task in MANIFEST["tasks"]},
        )
        self.assertEqual(evidence["execution_verified_at"][:5], "2026-")
        self.assertEqual(evidence["runtime"]["harbor_version"], "0.27.0")
        self.assertEqual(evidence["prior_repeat_matrix"]["total_cells"], 12)
        self.assertEqual(evidence["prior_repeat_matrix"]["distinct_task_roots"], 2)
        self.assertNotIn("/work/tasks", json.dumps(evidence))

    def test_a_digest_that_differs_from_the_manifest_is_not_current(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            jobs = _jobs(Path(tmp))
            for lock_path in Path(tmp).glob("*/*/lock.json"):
                lock = json.loads(lock_path.read_text(encoding="utf-8"))
                if lock["task"]["path"].endswith(MANIFEST["tasks"][0]["id"]):
                    lock["task"]["digest"] = "sha256:" + "0" * 64
                    lock_path.write_text(json.dumps(lock), encoding="utf-8")
            evidence = build_evidence(**jobs)

        self.assertEqual(evidence["evidence_status"], "historical_stale_requires_rebuild")
        self.assertFalse(evidence["current_claim_eligible"])
        self.assertEqual(evidence["manifest_contract"]["digest_match_count"], 2)

    def test_inconsistent_raw_output_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            jobs = _jobs(Path(tmp))
            reward_path = next(jobs["fresh_oracle"].glob("*/verifier/reward.json"))
            reward_path.write_text(json.dumps({"reward": 0.0}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "reward.json disagrees"):
                build_evidence(**jobs)

        with tempfile.TemporaryDirectory() as tmp:
            jobs = _jobs(Path(tmp))
            jobs["fresh_nop"] = jobs["fresh_oracle"]
            with self.assertRaisesRegex(ValueError, "expected agent nop"):
                build_evidence(**jobs)


if __name__ == "__main__":
    unittest.main()
