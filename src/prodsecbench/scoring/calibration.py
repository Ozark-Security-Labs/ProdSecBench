from __future__ import annotations
import json
from pathlib import Path
from pydantic import Field
from prodsecbench.models import BenchmarkResponse, StrictModel
from prodsecbench.scoring.semantic import SemanticJudgeConfig, semantic_score_response
from prodsecbench.task_loader import load_task


class CalibrationExample(StrictModel):
    id: str
    task_file: str
    response_file: str
    expected_matched: bool


class CalibrationReport(StrictModel):
    schema_version: str = "prodsecbench.calibration.v1"
    judge_id: str
    prompt_version: str
    examples: int
    agreement: float
    false_accept_rate: float
    false_reject_rate: float
    mismatches: list[str] = Field(default_factory=list)


def load_calibration_examples(root: Path) -> list[CalibrationExample]:
    data = json.loads((root / "labels.json").read_text(encoding="utf-8"))
    return [CalibrationExample.model_validate(item) for item in data["examples"]]


def run_calibration(
    root: Path, judge, config: SemanticJudgeConfig | None = None
) -> CalibrationReport:
    config = config or SemanticJudgeConfig(judge_id=getattr(judge, "id", "fixture"))
    examples = load_calibration_examples(root)
    mismatches = []
    false_accept = 0
    false_reject = 0
    for ex in examples:
        task = load_task(root / ex.task_file)
        response = BenchmarkResponse.model_validate_json(
            (root / ex.response_file).read_text(encoding="utf-8")
        )
        report = semantic_score_response(task, response, judge, config)
        matched = report.semantic_total >= config.threshold
        if matched != ex.expected_matched:
            mismatches.append(ex.id)
            if matched:
                false_accept += 1
            else:
                false_reject += 1
    total = max(len(examples), 1)
    return CalibrationReport(
        judge_id=config.judge_id,
        prompt_version=config.prompt_version,
        examples=len(examples),
        agreement=round((len(examples) - len(mismatches)) / total, 4),
        false_accept_rate=round(false_accept / total, 4),
        false_reject_rate=round(false_reject / total, 4),
        mismatches=mismatches,
    )
