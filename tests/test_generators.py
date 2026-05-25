import pytest
from typer.testing import CliRunner

from prodsecbench.cli import app
from prodsecbench.generators.models import GeneratorSpec
from prodsecbench.generators.templates import generate, list_generators
from prodsecbench.generators.writer import write_generated_tasks
from prodsecbench.task_loader import discover_tasks, load_task
from prodsecbench.validation import validate_suite


def test_list_generators_includes_builtin_templates():
    ids = {item.id for item in list_generators()}
    assert {"authz-tenant-object", "dependency-suspicious-update", "llm-rag-data-boundary"} <= ids


def test_generate_task_writes_valid_reproducible_task(tmp_path):
    spec = GeneratorSpec(template="authz-tenant-object", output=str(tmp_path), seed=42, count=2)
    manifest = write_generated_tasks(spec)
    assert len(manifest.task_ids) == 2
    assert validate_suite(tmp_path) == []
    first = load_task(next(iter(discover_tasks(tmp_path))))
    assert first.expected_findings
    assert "OSL-CANARY" in (tmp_path / manifest.task_ids[0] / "artifacts/prompt.md").read_text()
    again = generate(spec)
    assert [task.task_id for task in again] == manifest.task_ids


def test_generate_refuses_non_empty_output_without_force(tmp_path):
    (tmp_path / "existing").write_text("x")
    spec = GeneratorSpec(template="authz-tenant-object", output=str(tmp_path), seed=1)
    with pytest.raises(FileExistsError):
        write_generated_tasks(spec)


def test_cli_generate_and_validate_suite(tmp_path):
    runner = CliRunner()
    result = runner.invoke(
        app,
        [
            "generate-task",
            "--output",
            str(tmp_path),
            "--template",
            "llm-rag-data-boundary",
            "--seed",
            "7",
        ],
    )
    assert result.exit_code == 0
    result = runner.invoke(app, ["validate-suite", str(tmp_path)])
    assert result.exit_code == 0
