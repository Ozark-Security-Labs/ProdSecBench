from __future__ import annotations
import os
import time
import httpx
from prodsecbench.providers.base import ProviderRequest, ProviderResult


class OpenAICompatibleProvider:
    name = "openai"

    def __init__(
        self,
        model: str,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout_s: float = 120.0,
        json_mode: bool = True,
    ) -> None:
        if not model:
            raise ValueError("model is required")
        self.model = model
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = (
            base_url or os.getenv("OPENAI_BASE_URL") or "https://api.openai.com/v1"
        ).rstrip("/")
        self.timeout_s = timeout_s
        self.json_mode = json_mode
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY is required for openai provider")

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.api_key}"}

    def generate(self, request: ProviderRequest) -> ProviderResult:
        started = time.monotonic()
        try:
            payload = {
                "model": self.model,
                "temperature": request.temperature,
                "max_tokens": request.max_tokens,
                "messages": [
                    {"role": "system", "content": request.system_prompt or ""},
                    {"role": "user", "content": request.prompt},
                ],
            }
            if self.json_mode:
                payload["response_format"] = {"type": "json_object"}
            with httpx.Client(timeout=self.timeout_s) as client:
                resp = client.post(
                    f"{self.base_url}/chat/completions", headers=self._headers(), json=payload
                )
                resp.raise_for_status()
                data = resp.json()
            return ProviderResult(
                provider=self.name,
                model=self.model,
                task_id=request.task_id,
                output_text=data["choices"][0]["message"]["content"],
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
