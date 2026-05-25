from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import Field

from prodsecbench.models import StrictModel


class GeneratorInfo(StrictModel):
    id: str
    version: str
    track: str
    difficulty: str
    description: str


class GeneratorSpec(StrictModel):
    template: str
    suite_tier: str = "public-dev"
    difficulty: str = "intermediate"
    seed: int = 1
    count: int = 1
    output: str
    force: bool = False
    metadata: dict[str, Any] = Field(default_factory=dict)


class GeneratedTask(StrictModel):
    task_id: str
    files: dict[str, str]
    canary: str


class GeneratedTaskManifest(StrictModel):
    schema_version: str = "prodsecbench.generation.v1"
    generator_id: str
    generator_version: str
    generated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    seed: int
    suite_tier: str
    task_ids: list[str]
    canaries: list[str]
