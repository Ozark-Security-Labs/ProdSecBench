from __future__ import annotations

from pathlib import Path

from prodsecbench.contamination.canaries import extract_canaries
from prodsecbench.task_loader import discover_tasks, load_task


class ValidationError(RuntimeError):
    pass


def validate_task(task_file: Path) -> list[str]:
    task = load_task(task_file)
    task_dir = task_file.parent
    issues: list[str] = []
    known = set(task.known_artifact_paths)
    if not extract_canaries(task_dir):
        issues.append(f"{task.id}: no OSL-CANARY found")
    for finding in task.expected_findings:
        for file in finding.required_evidence_files:
            if file not in known:
                issues.append(f"{task.id}: expected evidence file missing from artifacts: {file}")
    return issues


def validate_suite(suite: Path) -> list[str]:
    issues: list[str] = []
    ids: set[str] = set()
    canaries: set[str] = set()
    for task_file in discover_tasks(suite):
        task = load_task(task_file)
        if task.id in ids:
            issues.append(f"duplicate task id: {task.id}")
        ids.add(task.id)
        for canary in extract_canaries(task_file.parent):
            if canary in canaries:
                issues.append(f"duplicate canary: {canary}")
            canaries.add(canary)
        issues.extend(validate_task(task_file))
    return issues
