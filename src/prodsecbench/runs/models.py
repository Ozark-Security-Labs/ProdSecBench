from __future__ import annotations
from datetime import datetime, timezone
from pydantic import Field
from prodsecbench.models import BenchmarkResponse, ScoreReport, StrictModel


class TaskRunResult(StrictModel):
    task_id: str
    task_file: str
    provider: str
    model: str
    response_text: str
    parsed_response: BenchmarkResponse | None = None
    score: ScoreReport | None = None
    error: str | None = None
    raw_provider_response: dict | None = None
    usage: dict | None = None
    latency_ms: int | None = None


class SuiteRunResult(StrictModel):
    schema_version: str = "prodsecbench.run.v1"
    provider: str
    model: str
    suite: str
    started_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    completed_at: str | None = None
    task_count: int
    scores_mean: float | None = None
    results: list[TaskRunResult]
