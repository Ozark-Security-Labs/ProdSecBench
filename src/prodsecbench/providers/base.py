from __future__ import annotations
from typing import Protocol
from pydantic import Field
from prodsecbench.models import StrictModel


class ProviderRequest(StrictModel):
    task_id: str
    prompt: str
    artifacts: dict[str, str] = Field(default_factory=dict)
    system_prompt: str | None = None
    temperature: float = 0.0
    max_tokens: int = 4096


class ProviderResult(StrictModel):
    provider: str
    model: str
    task_id: str
    output_text: str
    raw_response: dict | None = None
    usage: dict | None = None
    error: str | None = None
    latency_ms: int | None = None


class Provider(Protocol):
    name: str
    model: str

    def generate(self, request: ProviderRequest) -> ProviderResult: ...
