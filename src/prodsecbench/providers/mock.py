from __future__ import annotations
import json
import time
from prodsecbench.providers.base import ProviderRequest, ProviderResult


class EchoProvider:
    name = "echo"

    def __init__(self, model: str = "echo") -> None:
        self.model = model

    def generate(self, request: ProviderRequest) -> ProviderResult:
        started = time.monotonic()
        payload = {
            "findings": [],
            "missing_evidence": ["Echo provider does not analyze tasks"],
            "release_recommendation": {
                "decision": "manual_review",
                "reason": "Offline echo provider placeholder",
            },
        }
        return ProviderResult(
            provider=self.name,
            model=self.model,
            task_id=request.task_id,
            output_text=json.dumps(payload),
            raw_response={"echo": True},
            latency_ms=int((time.monotonic() - started) * 1000),
        )


class StaticJsonProvider:
    name = "static-json"

    def __init__(self, output: dict, model: str = "static-json") -> None:
        self.output = output
        self.model = model

    def generate(self, request: ProviderRequest) -> ProviderResult:
        return ProviderResult(
            provider=self.name,
            model=self.model,
            task_id=request.task_id,
            output_text=json.dumps(self.output),
            raw_response={"static": True},
        )
