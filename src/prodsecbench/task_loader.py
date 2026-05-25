from __future__ import annotations

from pathlib import Path

import yaml

from prodsecbench.models import Artifact, ExpectedFinding, Task


def load_task(path: Path) -> Task:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Task file {path} did not contain a mapping")
    task_dir = path.parent
    artifacts = [Artifact.model_validate(item) for item in data.get("artifacts", [])]
    expected = [ExpectedFinding.model_validate(item) for item in data.get("expected_findings", [])]
    known_paths = {artifact.path for artifact in artifacts}
    for artifact in artifacts:
        candidate = _safe_task_relative_path(task_dir, artifact.path)
        if not candidate.exists():
            raise FileNotFoundError(
                f"Task {data.get('id')} references missing artifact {artifact.path}"
            )
    prompt = data.get("prompt", "")
    prompt_path = data.get("prompt_file")
    if prompt_path:
        full_prompt_path = _safe_task_relative_path(task_dir, str(prompt_path))
        if not full_prompt_path.exists():
            raise FileNotFoundError(
                f"Task {data.get('id')} references missing prompt_file {prompt_path}"
            )
        prompt = full_prompt_path.read_text(encoding="utf-8")
        known_paths.add(str(prompt_path))
    normalized = {key: value for key, value in data.items() if key != "prompt_file"}
    return Task.model_validate(
        {
            **normalized,
            "prompt": prompt,
            "artifacts": [artifact.model_dump() for artifact in artifacts],
            "expected_findings": [item.model_dump() for item in expected],
            "known_artifact_paths": sorted(
                known_paths | _discover_artifact_paths(task_dir / "artifacts")
            ),
        }
    )


def discover_tasks(suite: Path) -> list[Path]:
    if suite.is_file():
        return [suite]
    return sorted(suite.glob("**/task.yaml"))


def read_artifact_bundle(task_path: Path, task: Task) -> dict[str, str]:
    task_dir = task_path.parent
    bundle: dict[str, str] = {}
    for artifact in task.artifacts:
        full_path = _safe_task_relative_path(task_dir, artifact.path)
        bundle[artifact.path] = full_path.read_text(encoding="utf-8")
    return bundle


def _discover_artifact_paths(root: Path) -> set[str]:
    if not root.exists():
        return set()
    return {str(path.relative_to(root.parent)) for path in root.rglob("*") if path.is_file()}


def _safe_task_relative_path(task_dir: Path, rel_path: str) -> Path:
    candidate_rel = Path(rel_path)
    if candidate_rel.is_absolute() or ".." in candidate_rel.parts:
        raise ValueError(f"Unsafe task-relative path: {rel_path}")
    root = task_dir.resolve()
    candidate = (task_dir / candidate_rel).resolve()
    try:
        candidate.relative_to(root)
    except ValueError as exc:
        raise ValueError(f"Task path escapes task directory: {rel_path}") from exc
    return candidate
