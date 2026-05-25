from __future__ import annotations
from prodsecbench.models import BenchmarkResponse


def strip_json_fences(text: str) -> str:
    stripped = text.strip()
    if stripped.startswith("```"):
        lines = stripped.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        return "\n".join(lines).strip()
    return stripped


def parse_benchmark_response(text: str) -> BenchmarkResponse:
    return BenchmarkResponse.model_validate_json(strip_json_fences(text))
