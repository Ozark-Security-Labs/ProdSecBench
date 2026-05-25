from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
from prodsecbench.providers.base import Provider, ProviderRequest
from prodsecbench.providers.prompting import DEFAULT_SYSTEM_PROMPT, build_user_prompt
from prodsecbench.runs.models import SuiteRunResult, TaskRunResult
from prodsecbench.runs.parsing import parse_benchmark_response
from prodsecbench.scoring.deterministic import score_response
from prodsecbench.task_loader import discover_tasks, load_task, read_artifact_bundle


def run_suite(
    suite: Path,
    provider: Provider,
    temperature: float = 0.0,
    max_tokens: int = 4096,
    limit: int | None = None,
) -> SuiteRunResult:
    task_paths = discover_tasks(suite)
    if limit is not None:
        task_paths = task_paths[:limit]
    results = []
    for task_path in task_paths:
        task = load_task(task_path)
        artifacts = read_artifact_bundle(task_path, task)
        provider_result = provider.generate(
            ProviderRequest(
                task_id=task.id,
                prompt=build_user_prompt(task.prompt, artifacts),
                artifacts=artifacts,
                system_prompt=DEFAULT_SYSTEM_PROMPT,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        )
        parsed = None
        score = None
        error = provider_result.error
        if not error:
            try:
                parsed = parse_benchmark_response(provider_result.output_text)
                score = score_response(task, parsed)
            except Exception as exc:
                error = f"Failed to parse/score response: {exc}"
        results.append(
            TaskRunResult(
                task_id=task.id,
                task_file=str(task_path),
                provider=provider_result.provider,
                model=provider_result.model,
                response_text=provider_result.output_text,
                parsed_response=parsed,
                score=score,
                error=error,
                raw_provider_response=provider_result.raw_response,
                usage=provider_result.usage,
                latency_ms=provider_result.latency_ms,
            )
        )
    scored = [r.score.total for r in results if r.score is not None]
    return SuiteRunResult(
        provider=provider.name,
        model=provider.model,
        suite=str(suite),
        task_count=len(results),
        completed_at=datetime.now(timezone.utc).isoformat(),
        scores_mean=round(sum(scored) / len(scored), 4) if scored else None,
        results=results,
    )
