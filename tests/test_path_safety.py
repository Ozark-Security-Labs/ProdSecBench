from pathlib import Path

import pytest
import yaml

from prodsecbench.task_loader import load_task, read_artifact_bundle


def _write_task(tmp_path: Path, artifact_path: str) -> Path:
    task_dir = tmp_path / "task"
    task_dir.mkdir(exist_ok=True)
    (task_dir / "prompt.md").write_text("prompt OSL-CANARY-test-path-safety")
    data = {
        "id": "path-safety-001",
        "title": "path safety",
        "track": "authz",
        "difficulty": "intro",
        "prompt_file": "prompt.md",
        "artifacts": [{"path": artifact_path, "kind": "source"}],
        "expected_release_decision": "manual_review",
        "expected_findings": [],
    }
    (task_dir / "task.yaml").write_text(yaml.safe_dump(data))
    return task_dir / "task.yaml"


def test_load_task_rejects_absolute_artifact_path(tmp_path):
    task_file = _write_task(tmp_path, "/etc/passwd")
    with pytest.raises(ValueError, match="Unsafe task-relative path"):
        load_task(task_file)


def test_load_task_rejects_parent_traversal_artifact_path(tmp_path):
    task_file = _write_task(tmp_path, "../secret.txt")
    with pytest.raises(ValueError, match="Unsafe task-relative path"):
        load_task(task_file)


def test_read_artifact_bundle_rejects_escaped_artifact_after_load(tmp_path):
    safe = tmp_path / "task" / "artifacts"
    safe.mkdir(parents=True)
    (safe / "x.txt").write_text("x")
    task_file = _write_task(tmp_path, "artifacts/x.txt")
    task = load_task(task_file)
    task.artifacts[0].path = "../secret.txt"
    with pytest.raises(ValueError, match="Unsafe task-relative path"):
        read_artifact_bundle(task_file, task)
