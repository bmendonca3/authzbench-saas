#!/usr/bin/env python3
"""Stage, upload, register, and schedule the public Harbor pilot on Kaggle.

Kaggle runs Harbor tasks from a pinned Kaggle Dataset version (no git clone and
no task image push). This script wraps that flow:

  stage     copy the generated pilot into a clean folder with dataset-metadata.json
  upload    create or version the private Kaggle Dataset from the staged folder
  register  create/version one Kaggle benchmark task per Harbor task
  schedule  schedule runs of the registered tasks against Kaggle models

Requires the Kaggle CLI package (`uv tool install kaggle` or `pip install kaggle`)
and `kaggle auth login`. Registering tasks also requires Kaggle to enable the
benchmark task API for the account.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PILOT_DIR = ROOT / "artifact" / "harbor-kaggle-public-pilot"
DEFAULT_STAGE_DIR = ROOT / "build" / "kaggle-harbor-dataset"
DEFAULT_DATASET_SLUG = "authzbench-saas-harbor-pilot"
STAGED_FILES = ("dataset.toml", "dataset-manifest.json")


def task_ids(pilot_dir: Path = PILOT_DIR) -> list[str]:
    return sorted(p.name for p in (pilot_dir / "tasks").iterdir() if (p / "task.toml").is_file())


def kaggle_task_slug(task_id: str) -> str:
    return "authzbench-" + task_id.replace("_", "-")


def stage(owner: str, dataset_slug: str, stage_dir: Path) -> Path:
    if stage_dir.exists():
        shutil.rmtree(stage_dir)
    stage_dir.mkdir(parents=True)
    shutil.copytree(PILOT_DIR / "tasks", stage_dir / "tasks")
    for name in STAGED_FILES:
        shutil.copy2(PILOT_DIR / name, stage_dir / name)
    metadata = {
        "title": "AuthZBench-SaaS Harbor Pilot",
        "id": f"{owner}/{dataset_slug}",
        "subtitle": "Three public AuthZBench-SaaS Harbor tasks for Kaggle Benchmarks",
        "licenses": [{"name": "other"}],
        "keywords": [],
    }
    (stage_dir / "dataset-metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    return stage_dir


def _api():
    from kaggle.api.kaggle_api_extended import KaggleApi

    api = KaggleApi()
    api.authenticate()
    return api


def _dataset_ref(stage_dir: Path) -> str:
    return json.loads((stage_dir / "dataset-metadata.json").read_text())["id"]


def _wait_for_version(api, dataset_ref: str, after: int = 0, timeout_sec: int = 900) -> int:
    deadline = time.monotonic() + timeout_sec
    from requests.exceptions import HTTPError

    while True:
        try:
            status = json.loads(api.dataset_status(dataset_ref, format="json"))
        except HTTPError as exc:
            # A just-created dataset can briefly answer 403/404 before processing starts.
            if exc.response is None or exc.response.status_code not in (403, 404):
                raise
            status = {}
        version = int(status.get("current_version_number") or 0)
        if str(status.get("status", "")).lower() == "ready" and version > after:
            return version
        if time.monotonic() > deadline:
            raise TimeoutError(f"{dataset_ref} not ready after {timeout_sec}s: {status}")
        time.sleep(10)


def upload(stage_dir: Path, message: str) -> int:
    api = _api()
    dataset_ref = _dataset_ref(stage_dir)
    owner, slug = dataset_ref.split("/", 1)
    exists = any(d.ref == dataset_ref for d in api.dataset_list(user=owner, search=slug))
    previous = 0
    if exists:
        previous = _wait_for_version(api, dataset_ref)
        response = api.dataset_create_version(str(stage_dir), message, dir_mode="tar")
    else:
        response = api.dataset_create_new(str(stage_dir), public=False, dir_mode="tar")
    error = getattr(response, "error", None)
    if error:
        raise RuntimeError(f"dataset upload failed: {error}")
    version = _wait_for_version(api, dataset_ref, after=previous)
    print(f"{dataset_ref} version {version} ready")
    return version


def register(dataset_ref: str, version: int) -> list[str]:
    from kagglesdk.benchmarks.types.benchmark_tasks_api_service import ApiCreateBenchmarkTaskRequest
    from kagglesdk.benchmarks.types.benchmark_types import (
        BenchmarkTaskDefinition,
        BenchmarkTaskKaggleDatasetsDefinition,
        DefinitionSource,
    )

    api = _api()
    slugs = []
    with api.build_kaggle_client() as kaggle:
        for task_id in task_ids():
            source = DefinitionSource()
            source.dataset_version_slug = f"{dataset_ref}/versions/{version}"
            source.sub_path = f"tasks/{task_id}"
            harbor = BenchmarkTaskKaggleDatasetsDefinition()
            harbor.definition_source = source
            definition = BenchmarkTaskDefinition()
            definition.harbor_kaggle_datasets = harbor
            request = ApiCreateBenchmarkTaskRequest()
            request.slug = kaggle_task_slug(task_id)
            request.definition = definition
            response = kaggle.benchmarks.benchmark_tasks_api_client.create_benchmark_task(request)
            error = getattr(response, "error", None)
            if error:
                raise RuntimeError(f"register {request.slug} failed: {error}")
            print(f"registered {request.slug} -> {source.dataset_version_slug}/{source.sub_path}")
            slugs.append(request.slug)
    return slugs


def schedule(models: list[str]) -> None:
    from kagglesdk.benchmarks.types.benchmark_tasks_api_service import (
        ApiBatchScheduleBenchmarkTaskRunsRequest,
        ApiBenchmarkTaskSlug,
    )

    api = _api()
    request = ApiBatchScheduleBenchmarkTaskRunsRequest()
    request.task_slugs = []
    for task_id in task_ids():
        slug = ApiBenchmarkTaskSlug()
        slug.task_slug = kaggle_task_slug(task_id)
        request.task_slugs.append(slug)
    request.model_version_slugs = models
    with api.build_kaggle_client() as kaggle:
        response = kaggle.benchmarks.benchmark_tasks_api_client.batch_schedule_benchmark_task_runs(request)
    for result in response.results:
        print(result)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    p_stage = sub.add_parser("stage")
    p_stage.add_argument("--owner", required=True, help="Kaggle username that owns the dataset")
    p_stage.add_argument("--dataset-slug", default=DEFAULT_DATASET_SLUG)
    p_stage.add_argument("--stage-dir", type=Path, default=DEFAULT_STAGE_DIR)

    p_upload = sub.add_parser("upload")
    p_upload.add_argument("--stage-dir", type=Path, default=DEFAULT_STAGE_DIR)
    p_upload.add_argument("--message", default="Update AuthZBench-SaaS Harbor pilot")

    p_register = sub.add_parser("register")
    p_register.add_argument("--dataset", required=True, help="owner/dataset-slug")
    p_register.add_argument("--version", type=int, required=True, help="pinned dataset version number")

    p_schedule = sub.add_parser("schedule")
    p_schedule.add_argument("-m", "--model", action="append", required=True, help="Kaggle model version slug")

    args = parser.parse_args(argv)
    if args.command == "stage":
        print(stage(args.owner, args.dataset_slug, args.stage_dir))
    elif args.command == "upload":
        upload(args.stage_dir, args.message)
    elif args.command == "register":
        register(args.dataset, args.version)
    else:
        schedule(args.model)
    return 0


if __name__ == "__main__":
    sys.exit(main())
