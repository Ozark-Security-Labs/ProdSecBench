from __future__ import annotations
from datetime import datetime, timezone
from pydantic import Field
from prodsecbench.models import StrictModel


class SealedSuitePublicManifest(StrictModel):
    schema_version: str = "prodsecbench.sealed-manifest.v1"
    suite_id: str
    suite_version: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    task_count: int
    tracks: list[str]
    difficulty_mix: dict[str, int]
    pack_sha256: str
    canary_count: int
    notes: list[str] = Field(default_factory=list)
