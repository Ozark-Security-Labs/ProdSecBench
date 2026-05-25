from __future__ import annotations
import os
from prodsecbench.providers.openai_compat import OpenAICompatibleProvider


class OpenRouterProvider(OpenAICompatibleProvider):
    name = "openrouter"

    def __init__(
        self,
        model: str,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout_s: float = 120.0,
        json_mode: bool = True,
        app_url: str | None = None,
        app_title: str = "ProdSecBench",
    ) -> None:
        super().__init__(
            model=model,
            api_key=api_key or os.getenv("OPENROUTER_API_KEY"),
            base_url=base_url or os.getenv("OPENROUTER_BASE_URL") or "https://openrouter.ai/api/v1",
            timeout_s=timeout_s,
            json_mode=json_mode,
        )
        self.app_url = app_url or os.getenv("OPENROUTER_APP_URL")
        self.app_title = app_title

    def _headers(self) -> dict[str, str]:
        headers = super()._headers()
        headers["X-Title"] = self.app_title
        if self.app_url:
            headers["HTTP-Referer"] = self.app_url
        return headers
