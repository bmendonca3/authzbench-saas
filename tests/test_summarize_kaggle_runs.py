from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from typing import Any

from scripts import summarize_kaggle_runs as skr


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _write_manifest(path: Path, tasks: dict[str, bool]) -> Path:
    _write_json(
        path,
        {
            "tasks": [
                {"id": task_id, "expected_vulnerable": expected_vulnerable}
                for task_id, expected_vulnerable in tasks.items()
            ]
        },
    )
    return path


def _make_trial(
    root: Path,
    name: str,
    *,
    task_id: str,
    model_name: str,
    reward: float = 0.0,
    invalid_submission: bool = False,
    invalid_reason: str | None = None,
    exception_info: dict[str, Any] | None = None,
    agent_log: str = "Exit:\n\nSaved trajectory to '/logs/agent/mini-swe-agent.trajectory.json'\n",
) -> Path:
    trial_dir = root / name
    _write_json(
        trial_dir / "config.json",
        {"trial_name": name, "agent": {"name": "mini-swe-agent", "model_name": model_name}},
    )

    _write_json(
        trial_dir / "result.json",
        {
            "task_name": f"authzbench-saas/{task_id}",
            "trial_name": name,
            "exception_info": exception_info,
            "verifier_result": {"rewards": {"reward": reward}},
        },
    )

    score: dict[str, Any] = {
        "task_id": task_id,
        "invalid_submission": invalid_submission,
        "passed": reward == 1.0,
        "score": reward,
    }
    if invalid_reason is not None:
        score["reason"] = invalid_reason
    _write_json(trial_dir / "verifier" / "score.json", score)

    reward_path = trial_dir / "verifier" / "reward.txt"
    reward_path.write_text(f"{reward}\n", encoding="utf-8")

    log_path = trial_dir / "agent" / "mini-swe-agent.txt"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(agent_log, encoding="utf-8")
    return trial_dir


class SummarizeKaggleRunsTests(unittest.TestCase):
    def test_classify_trial_outcomes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            passed = _make_trial(root, "t_pass", task_id="v1", model_name="m1", reward=1.0)
            missing = _make_trial(
                root,
                "t_missing",
                task_id="v1",
                model_name="m1",
                invalid_submission=True,
                invalid_reason="missing agent submission",
            )
            exc = _make_trial(
                root,
                "t_exc",
                task_id="v1",
                model_name="m1",
                exception_info={"exception_type": "RuntimeError"},
            )
            fmt_err = _make_trial(
                root,
                "t_fmt",
                task_id="v1",
                model_name="m1",
                agent_log="Exit:\nRepeatedFormatError\nSaved trajectory to '/logs/agent/mini-swe-agent.trajectory.json'\n",
            )
            timeout = _make_trial(
                root,
                "t_timeout",
                task_id="v1",
                model_name="m1",
                exception_info={"exception_type": "AgentTimeoutError"},
            )
            schema = _make_trial(
                root,
                "t_schema",
                task_id="v1",
                model_name="m1",
                invalid_submission=True,
                invalid_reason="invalid JSON syntax",
            )
            judgment = _make_trial(root, "t_judgment", task_id="v1", model_name="m1", reward=0.0)

            self.assertEqual(skr.classify_trial(passed), "pass")
            self.assertEqual(skr.classify_trial(missing), "fail_harness")
            self.assertEqual(skr.classify_trial(exc), "fail_harness")
            self.assertEqual(skr.classify_trial(fmt_err), "fail_harness")
            self.assertEqual(skr.classify_trial(timeout), "fail_harness")
            self.assertEqual(skr.classify_trial(schema), "fail_schema")
            self.assertEqual(skr.classify_trial(judgment), "fail_judgment")

    def test_summarize_runs_computes_per_model_metrics_and_keeps_harness_failures(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = _write_manifest(
                root / "dataset-manifest.json",
                {"v1": True, "v2": True, "c1": False, "c2": False},
            )

            dir_a = root / "download_a"
            dir_b = root / "download_b"

            # Job-level files should be ignored rather than counted as trials.
            _write_json(dir_a / "jobs" / "job1" / "result.json", {"n_total_trials": 2})
            _write_json(
                dir_a / "jobs" / "job1" / "config.json",
                {"agents": [{"model_name": "model-a"}]},
            )

            # model-a: 4 trials (v1 pass, v2 fail_harness, c1 pass, c2 fail_judgment)
            _make_trial(dir_a / "jobs" / "job1", "a_v1", task_id="v1", model_name="model-a", reward=1.0)
            _make_trial(
                dir_a / "jobs" / "job1",
                "a_v2",
                task_id="v2",
                model_name="model-a",
                invalid_submission=True,
                invalid_reason="missing agent submission",
            )
            _make_trial(dir_a / "jobs" / "job2", "a_c1", task_id="c1", model_name="model-a", reward=1.0)
            _make_trial(dir_a / "jobs" / "job2", "a_c2", task_id="c2", model_name="model-a", reward=0.0)

            # model-b: 4 trials (v1 pass, v2 fail_judgment, c1 fail_schema, c2 fail_harness)
            _make_trial(dir_b, "b_v1", task_id="v1", model_name="model-b", reward=1.0)
            _make_trial(dir_b, "b_v2", task_id="v2", model_name="model-b", reward=0.0)
            _make_trial(
                dir_b,
                "b_c1",
                task_id="c1",
                model_name="model-b",
                invalid_submission=True,
                invalid_reason="missing required field",
            )
            _make_trial(
                dir_b,
                "b_c2",
                task_id="c2",
                model_name="model-b",
                exception_info={"exception_type": "AgentTimeoutError"},
            )

            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = skr.main([str(dir_a), str(dir_b), "--manifest", str(manifest)])
            self.assertEqual(rc, 0)
            summary = json.loads(buf.getvalue())

            self.assertEqual(set(summary.keys()), {"model-a", "model-b"})

            model_a = summary["model-a"]
            self.assertEqual(model_a["trial_count"], 4)
            self.assertEqual(
                model_a["outcomes"],
                {"pass": 2, "fail_harness": 1, "fail_schema": 0, "fail_judgment": 1},
            )
            self.assertEqual(model_a["vulnerable_recall"], 0.5)
            self.assertEqual(model_a["false_positive_rate"], 0.5)
            self.assertEqual(model_a["balanced_accuracy"], 0.5)
            self.assertEqual(model_a["valid_submission_rate"], 0.75)

            model_b = summary["model-b"]
            self.assertEqual(model_b["trial_count"], 4)
            self.assertEqual(
                model_b["outcomes"],
                {"pass": 1, "fail_harness": 1, "fail_schema": 1, "fail_judgment": 1},
            )
            self.assertEqual(model_b["vulnerable_recall"], 0.5)
            self.assertEqual(model_b["false_positive_rate"], 0.0)
            self.assertEqual(model_b["balanced_accuracy"], 0.25)
            self.assertEqual(model_b["valid_submission_rate"], 0.5)


if __name__ == "__main__":
    unittest.main()
