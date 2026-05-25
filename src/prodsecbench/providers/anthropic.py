from __future__ import annotations
import os
import time
import httpx
from prodsecbench.providers.base import ProviderRequest, ProviderResult


class AnthropicProvider:
    name = "anthropic"

    def __init__(
        self,
        model: str,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout_s: float = 120.0,
    ) -> None:
        if not model:
            raise ValueError("model is required")
        self.model = model
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.base_url = (
            base_url or os.getenv("ANTHROPIC_BASE_URL") or "https://api.anthropic.com"
        ).rstrip("/")
        self.timeout_s = timeout_s
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY is required for anthropic provider")

    def generate(self, request: ProviderRequest) -> ProviderResult:
        started = time.monotonic()
        try:
            payload = {
                "model": self.model,
                "max_tokens": request.max_tokens,
                "temperature": request.temperature,
                "system": request.system_prompt or "",
                "messages": [{"role": "user", "content": request.prompt}],
            }
            with httpx.Client(timeout=self.timeout_s) as client:
                resp = client.post(
                    f"{self.base_url}/v1/messages",
                    headers={"x-api-key": self.api_key, "anthropic-version": "2023-06-01"},
                    json=payload,
                )
                resp.raise_for_status()
                data = resp.json()
            text = "".join(
                block.get("text", "")
                for block in data.get("content", [])
                if block.get("type") == "text"
            )
            return ProviderResult(
                provider=self.name,
                model=self.model,
                task_id=request.task_id,
                output_text=text,
                raw_response=data,
                usage=data.get("usage"),
                latency_ms=int((time.monotonic() - started) * 1000),
            )
        except Exception as exc:
            return ProviderResult(
                provider=self.name,
                model=self.model,
                task_id=request.task_id,
                output_text="",
                error=str(exc),
                latency_ms=int((time.monotonic() - started) * 1000),
            )
