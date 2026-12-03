from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts import kaggle_harbor_tasks as kht


class _StatusError(Exception):
    def __init__(self, status_code: int) -> None:
        super().__init__(f"HTTP {status_code}")
        self.response = SimpleNamespace(status_code=status_code)


class _FakeApi:
    def __init__(self, answers: list[object]) -> None:
        self.answers = list(answers)

    def dataset_status(self, dataset_ref: str, format: str) -> str:
        answer = self.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return json.dumps(answer)


class KaggleHarborTasksTests(unittest.TestCase):
    def test_task_slugs_cover_the_three_pilot_tasks(self) -> None:
        self.assertEqual(
            [kht.kaggle_task_slug(task_id) for task_id in kht.task_ids()],
            [
                "authzbench-tok-cross-tenant-secret-read",
                "authzbench-tok-export-token-reads-export-control",
                "authzbench-tok-secure-export-scope-control",
            ],
        )

    def test_stage_copies_the_pilot_and_writes_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            stage_dir = Path(tmp) / "stage"
            kht.stage("example-owner", "example-slug", stage_dir)
            kht.stage("example-owner", "example-slug", stage_dir)  # restaging is allowed

            metadata = json.loads((stage_dir / "dataset-metadata.json").read_text(encoding="utf-8"))
            self.assertEqual(metadata["id"], "example-owner/example-slug")
            self.assertEqual(sorted(p.name for p in (stage_dir / "tasks").iterdir()), kht.task_ids())
            for name in kht.STAGED_FILES:
                self.assertEqual((stage_dir / name).read_bytes(), (kht.PILOT_DIR / name).read_bytes())
            self.assertFalse((stage_dir / "local-harbor-evidence.json").exists())

    def test_stage_refuses_to_delete_a_folder_it_did_not_create(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            keep = Path(tmp) / "notes.txt"
            keep.write_text("keep me", encoding="utf-8")
            with self.assertRaises(SystemExit):
                kht.stage("example-owner", "example-slug", Path(tmp))
            self.assertEqual(keep.read_text(encoding="utf-8"), "keep me")

    def test_wait_returns_only_a_ready_version_above_the_previous_one(self) -> None:
        api = _FakeApi(
            [
                {"status": "ready", "current_version_number": 2},
                {"status": "pending", "current_version_number": 3},
                {"status": "ready", "current_version_number": 3},
            ]
        )
        with mock.patch.object(kht.time, "sleep"):
            self.assertEqual(kht._wait_for_version(api, "o/d", after=2), 3)
        self.assertEqual(api.answers, [])

    def test_wait_tolerates_early_403_only_inside_the_grace_window(self) -> None:
        ready = {"status": "ready", "current_version_number": 1}
        with mock.patch.object(kht.time, "sleep"):
            self.assertEqual(kht._wait_for_version(_FakeApi([_StatusError(403), ready]), "o/d", grace_sec=60), 1)
            with self.assertRaises(_StatusError):
                kht._wait_for_version(_FakeApi([_StatusError(403), ready]), "o/d")
            with self.assertRaises(_StatusError):
                kht._wait_for_version(_FakeApi([_StatusError(500), ready]), "o/d", grace_sec=60)

    def test_wait_times_out(self) -> None:
        api = _FakeApi([{"status": "pending", "current_version_number": 1}] * 3)
        with mock.patch.object(kht.time, "sleep"), self.assertRaises(TimeoutError):
            kht._wait_for_version(api, "o/d", timeout_sec=-1)

    def test_unscheduled_runs_are_reported(self) -> None:
        results = [
            SimpleNamespace(run_scheduled=True, run_skipped_reason=None),
            SimpleNamespace(run_scheduled=False, run_skipped_reason="quota exceeded"),
            SimpleNamespace(run_scheduled=False, run_skipped_reason=None),
        ]
        self.assertEqual(
            kht.unscheduled_runs(results),
            ["run not scheduled: quota exceeded", "run not scheduled: no reason given"],
        )
        self.assertEqual(kht.unscheduled_runs(results[:1]), [])


if __name__ == "__main__":
    unittest.main()
