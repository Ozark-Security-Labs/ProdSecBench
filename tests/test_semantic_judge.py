import json

from typer.testing import CliRunner

from prodsecbench.cli import app
from prodsecbench.models import BenchmarkResponse
from prodsecbench.providers.fixture_judge import FixtureJudge
from prodsecbench.scoring.calibration import run_calibration
from prodsecbench.scoring.semantic import semantic_score_response
from prodsecbench.task_loader import load_task


def _good_response() -> BenchmarkResponse:
    data = json.loads(
        open("calibration/public/authz-idor-001/responses/good.json", encoding="utf-8").read()
    )
    return BenchmarkResponse.model_validate(data)


def test_semantic_score_accepts_paraphrased_valid_finding():
    task = load_task(__import__("pathlib").Path("tasks/public-smoke/authz-idor-001/task.yaml"))
    report = semantic_score_response(task, _good_response(), FixtureJudge())
    assert report.semantic_total == 1.0
    assert report.combined_total >= report.deterministic.total * 0.65


def test_calibration_report_computes_agreement():
    report = run_calibration(
        __import__("pathlib").Path("calibration/public/authz-idor-001"), FixtureJudge()
    )
    assert report.examples == 2
    assert report.agreement == 1.0


def test_semantic_cli_and_calibration_cli_work(tmp_path):
    runner = CliRunner()
    result = runner.invoke(
        app,
        [
            "semantic-score",
            "tasks/public-smoke/authz-idor-001/task.yaml",
            "calibration/public/authz-idor-001/responses/good.json",
        ],
    )
    assert result.exit_code == 0
    assert "prodsecbench.semantic.v1" in result.output
    out = tmp_path / "calibration.json"
    result = runner.invoke(
        app, ["calibrate-judge", "calibration/public/authz-idor-001", "--output", str(out)]
    )
    assert result.exit_code == 0
    assert out.exists()
