from pathlib import Path

import pytest
from typer.testing import CliRunner

from prodsecbench.cli import app
from prodsecbench.models import BenchmarkResponse
from prodsecbench.providers.factory import build_provider
from prodsecbench.providers.mock import EchoProvider
from prodsecbench.runs.harness import run_suite


def test_echo_provider_returns_valid_response():
    result = EchoProvider().generate(
        __import__("prodsecbench.providers.base", fromlist=["ProviderRequest"]).ProviderRequest(
            task_id="t", prompt="p"
        )
    )
    parsed = BenchmarkResponse.model_validate_json(result.output_text)
    assert parsed.release_recommendation.decision == "manual_review"


def test_provider_factory_builds_echo_and_rejects_unknown():
    assert build_provider("echo").name == "echo"
    with pytest.raises(ValueError):
        build_provider("nope")


def test_external_providers_require_api_keys(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        build_provider("openai", model="x")
    with pytest.raises(ValueError, match="ANTHROPIC_API_KEY"):
        build_provider("anthropic", model="x")
    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        build_provider("openrouter", model="x")


def test_run_suite_echo_public_smoke():
    result = run_suite(Path("tasks/public-smoke"), EchoProvider())
    assert result.task_count == 1
    assert result.results[0].parsed_response is not None
    assert result.results[0].score is not None


def test_run_suite_empty(tmp_path):
    result = run_suite(tmp_path, EchoProvider())
    assert result.task_count == 0
    assert result.scores_mean is None


def test_cli_run_suite_echo_writes_output(tmp_path):
    out = tmp_path / "run.json"
    result = CliRunner().invoke(
        app, ["run-suite", "tasks/public-smoke", "--provider", "echo", "--output", str(out)]
    )
    assert result.exit_code == 0
    assert out.exists()
    assert "prodsecbench.run.v1" in out.read_text()
