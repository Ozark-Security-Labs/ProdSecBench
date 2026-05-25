from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from prodsecbench.contamination.canaries import build_recall_probes, extract_canaries
from prodsecbench.generators.models import GeneratorSpec
from prodsecbench.generators.templates import list_generators as list_generator_infos
from prodsecbench.generators.writer import write_generated_tasks
from prodsecbench.models import BenchmarkResponse
from prodsecbench.providers.factory import build_provider
from prodsecbench.providers.fixture_judge import FixtureJudge
from prodsecbench.runs.harness import run_suite as run_suite_harness
from prodsecbench.scoring.calibration import run_calibration
from prodsecbench.scoring.deterministic import score_response
from prodsecbench.scoring.semantic import SemanticJudgeConfig, semantic_score_response
from prodsecbench.sealed.models import SealedSuitePublicManifest
from prodsecbench.sealed.pack import seal_suite as seal_suite_pack
from prodsecbench.sealed.pack import unpack_pack, verify_pack
from prodsecbench.task_loader import discover_tasks, load_task, read_artifact_bundle
from prodsecbench.validation import validate_suite as validate_suite_impl
from prodsecbench.validation import validate_task as validate_task_impl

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
def run_suite(
    suite: Annotated[Path, typer.Argument(help="Suite directory or task.yaml")],
    provider: Annotated[
        str, typer.Option("--provider", help="echo, openai, anthropic, openrouter")
    ] = "echo",
    model: Annotated[str, typer.Option("--model")] = "echo",
    output: Annotated[Path | None, typer.Option("--output", "-o")] = None,
    base_url: Annotated[str | None, typer.Option("--base-url")] = None,
    api_key: Annotated[str | None, typer.Option("--api-key")] = None,
    temperature: Annotated[float, typer.Option("--temperature")] = 0.0,
    max_tokens: Annotated[int, typer.Option("--max-tokens")] = 4096,
    timeout_s: Annotated[float, typer.Option("--timeout-s")] = 120.0,
    limit: Annotated[int | None, typer.Option("--limit")] = None,
) -> None:
    """Run a suite through a model provider and score responses."""
    runner = build_provider(
        provider=provider, model=model, base_url=base_url, api_key=api_key, timeout_s=timeout_s
    )
    result = run_suite_harness(
        suite=suite, provider=runner, temperature=temperature, max_tokens=max_tokens, limit=limit
    )
    text = result.model_dump_json(indent=2)
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text + "\n", encoding="utf-8")
        console.print(f"Wrote {output}")
    else:
        console.print_json(text)


@app.command()
def canary_probes(task_dir: Annotated[Path, typer.Argument(help="Task directory")]) -> None:
    """Emit contamination recall probes for canaries found in a task directory."""
    canaries = extract_canaries(task_dir)
    payload = {canary: build_recall_probes(canary) for canary in canaries}
    console.print_json(json.dumps(payload, indent=2))


@app.command()
def list_generators() -> None:
    """List built-in synthetic task generators."""
    for gen in list_generator_infos():
        console.print(f"{gen.id}\t{gen.track}\t{gen.difficulty}\t{gen.description}")


@app.command()
def generate_task(
    output: Annotated[Path, typer.Option("--output", "-o")],
    template: Annotated[str, typer.Option("--template")],
    count: Annotated[int, typer.Option("--count")] = 1,
    seed: Annotated[int, typer.Option("--seed")] = 1,
    suite_tier: Annotated[str, typer.Option("--suite-tier")] = "public-dev",
    difficulty: Annotated[str, typer.Option("--difficulty")] = "intermediate",
    dry_run: Annotated[bool, typer.Option("--dry-run")] = False,
    force: Annotated[bool, typer.Option("--force")] = False,
) -> None:
    """Generate synthetic benchmark tasks from a deterministic template."""
    spec = GeneratorSpec(
        template=template,
        suite_tier=suite_tier,
        difficulty=difficulty,
        seed=seed,
        count=count,
        output=str(output),
        force=force,
    )
    manifest = write_generated_tasks(spec, dry_run=dry_run)
    console.print_json(manifest.model_dump_json(indent=2))


@app.command()
def validate_task(task_file: Annotated[Path, typer.Argument(help="Path to task.yaml")]) -> None:
    """Validate one task."""
    issues = validate_task_impl(task_file)
    if issues:
        for issue in issues:
            console.print(f"ERROR: {issue}")
        raise typer.Exit(1)
    console.print("OK")


@app.command()
def validate_suite(suite: Annotated[Path, typer.Argument(help="Suite directory")]) -> None:
    """Validate task IDs, canaries, artifacts, and expected evidence for a suite."""
    issues = validate_suite_impl(suite)
    if issues:
        for issue in issues:
            console.print(f"ERROR: {issue}")
        raise typer.Exit(1)
    console.print("OK")


@app.command()
def semantic_score(task_file: Path, response_file: Path, judge: str = "fixture") -> None:
    """Run bounded semantic scoring with a calibrated judge client."""
    if judge != "fixture":
        raise typer.BadParameter("Only fixture judge is available in the MVP")
    task = load_task(task_file)
    response = BenchmarkResponse.model_validate_json(response_file.read_text(encoding="utf-8"))
    report = semantic_score_response(
        task, response, FixtureJudge(), SemanticJudgeConfig(judge_id=judge)
    )
    console.print_json(report.model_dump_json(indent=2))


@app.command()
def calibrate_judge(root: Path, judge: str = "fixture", output: Path | None = None) -> None:
    """Run semantic judge calibration fixtures."""
    if judge != "fixture":
        raise typer.BadParameter("Only fixture judge is available in the MVP")
    report = run_calibration(root, FixtureJudge(), SemanticJudgeConfig(judge_id=judge))
    text = report.model_dump_json(indent=2)
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text + "\n", encoding="utf-8")
        console.print(f"Wrote {output}")
    else:
        console.print_json(text)


@app.command()
def seal_suite(
    suite: Path,
    output_pack: Path,
    suite_id: Annotated[str, typer.Option("--suite-id")],
    suite_version: Annotated[str, typer.Option("--suite-version")] = "0.1",
    passphrase_env: Annotated[
        str, typer.Option("--passphrase-env")
    ] = "PRODSECBENCH_SEAL_PASSPHRASE",
) -> None:
    """Create a passphrase-protected sealed suite pack and public manifest."""
    manifest = seal_suite_pack(
        suite=suite,
        output_pack=output_pack,
        suite_id=suite_id,
        suite_version=suite_version,
        passphrase_env=passphrase_env,
    )
    console.print_json(manifest.model_dump_json(indent=2))


@app.command()
def inspect_pack(manifest_file: Path) -> None:
    """Inspect a public sealed-suite manifest."""
    manifest = SealedSuitePublicManifest.model_validate_json(
        manifest_file.read_text(encoding="utf-8")
    )
    console.print_json(manifest.model_dump_json(indent=2))


@app.command()
def verify_sealed_pack(pack: Path, manifest_file: Path) -> None:
    """Verify a sealed pack SHA-256 against its public manifest."""
    manifest = SealedSuitePublicManifest.model_validate_json(
        manifest_file.read_text(encoding="utf-8")
    )
    if not verify_pack(pack, manifest):
        console.print("ERROR: pack hash does not match manifest")
        raise typer.Exit(1)
    console.print("OK")


@app.command()
def unpack_sealed_pack(
    pack: Path,
    output: Path,
    passphrase_env: str = "PRODSECBENCH_SEAL_PASSPHRASE",
    force: bool = False,
) -> None:
    """Unpack a sealed suite pack into a local directory."""
    suite_dir = unpack_pack(
        pack=pack, output_dir=output, passphrase_env=passphrase_env, force=force
    )
    console.print(str(suite_dir))


if __name__ == "__main__":
    app()
