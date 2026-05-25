from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from prodsecbench.contamination.canaries import build_recall_probes, extract_canaries
from prodsecbench.models import BenchmarkResponse
from prodsecbench.scoring.deterministic import score_response
from prodsecbench.task_loader import discover_tasks, load_task, read_artifact_bundle

app = typer.Typer(help="ProdSecBench: product-security LLM benchmark harness.")
console = Console()


@app.command()
def list_tasks(suite: Annotated[Path, typer.Argument(help="Suite directory or task.yaml")]) -> None:
    """List benchmark tasks in a suite."""
    for task_path in discover_tasks(suite):
        task = load_task(task_path)
        console.print(f"{task.id}\t{task.track}\t{task.difficulty}\t{task.title}")


@app.command()
def show_task(task_file: Annotated[Path, typer.Argument(help="Path to task.yaml")]) -> None:
    """Render the prompt and artifact bundle for one task."""
    task = load_task(task_file)
    console.rule(task.title)
    console.print(task.prompt)
    for path, content in read_artifact_bundle(task_file, task).items():
        console.rule(path)
        console.print(content)


@app.command()
def score(
    task_file: Annotated[Path, typer.Argument(help="Path to task.yaml")],
    response_file: Annotated[Path, typer.Argument(help="Model response JSON")],
) -> None:
    """Score a model response JSON against one task."""
    task = load_task(task_file)
    response = BenchmarkResponse.model_validate_json(response_file.read_text(encoding="utf-8"))
    report = score_response(task, response)
    console.print_json(report.model_dump_json(indent=2))


@app.command()
def canary_probes(task_dir: Annotated[Path, typer.Argument(help="Task directory")]) -> None:
    """Emit contamination recall probes for canaries found in a task directory."""
    canaries = extract_canaries(task_dir)
    payload = {canary: build_recall_probes(canary) for canary in canaries}
    console.print_json(json.dumps(payload, indent=2))


if __name__ == "__main__":
    app()
