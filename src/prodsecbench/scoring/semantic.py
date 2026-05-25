from __future__ import annotations
from typing import Literal
from pydantic import Field
from prodsecbench.models import BenchmarkResponse, ScoreReport, StrictModel, Task
from prodsecbench.scoring.deterministic import score_response


class SemanticJudgeConfig(StrictModel):
    judge_id: str = "fixture"
    prompt_version: str = "finding_equivalence_v1"
    threshold: float = 0.70


class SemanticFindingJudgment(StrictModel):
    expected_id: str
    materially_matched: bool
    confidence: Literal["low", "medium", "high"] = "medium"
    evidence_grounded: bool = True
    remediation_actionable: bool = True
    severity_reasonable: bool = True
    notes: list[str] = Field(default_factory=list)


class SemanticScoreReport(StrictModel):
    schema_version: str = "prodsecbench.semantic.v1"
    judge_id: str
    prompt_version: str
    deterministic: ScoreReport
    semantic_findings: list[SemanticFindingJudgment]
    semantic_total: float
    combined_total: float


def semantic_score_response(
    task: Task, response: BenchmarkResponse, judge, config: SemanticJudgeConfig | None = None
) -> SemanticScoreReport:
    config = config or SemanticJudgeConfig(judge_id=getattr(judge, "id", "fixture"))
    deterministic = score_response(task, response)
    judgments = []
    for expected in task.expected_findings:
        payload = judge.judge_finding(task, expected, response)
        judgments.append(SemanticFindingJudgment.model_validate(payload))
    matched = sum(1 for j in judgments if j.materially_matched and j.evidence_grounded) / max(
        len(judgments), 1
    )
    semantic_total = round(matched, 4)
    combined = round((0.65 * deterministic.total) + (0.35 * semantic_total), 4)
    return SemanticScoreReport(
        judge_id=config.judge_id,
        prompt_version=config.prompt_version,
        deterministic=deterministic,
        semantic_findings=judgments,
        semantic_total=semantic_total,
        combined_total=combined,
    )
