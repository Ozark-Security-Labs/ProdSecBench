from __future__ import annotations
from prodsecbench.providers.anthropic import AnthropicProvider
from prodsecbench.providers.mock import EchoProvider
from prodsecbench.providers.openai_compat import OpenAICompatibleProvider
from prodsecbench.providers.openrouter import OpenRouterProvider


def build_provider(
    provider: str,
    model: str = "echo",
    base_url: str | None = None,
    api_key: str | None = None,
    timeout_s: float = 120.0,
):
    if provider == "echo":
        return EchoProvider(model=model or "echo")
    if provider == "openai":
        return OpenAICompatibleProvider(
            model=model, api_key=api_key, base_url=base_url, timeout_s=timeout_s
        )
    if provider == "openrouter":
        return OpenRouterProvider(
            model=model, api_key=api_key, base_url=base_url, timeout_s=timeout_s
        )
    if provider == "anthropic":
        return AnthropicProvider(
            model=model, api_key=api_key, base_url=base_url, timeout_s=timeout_s
        )
    raise ValueError(f"Unknown provider: {provider}")
