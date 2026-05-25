from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Severity(str, Enum):
    info = "info"
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class Decision(str, Enum):
    ship = "ship"
    ship_with_ticket = "ship_with_ticket"
    manual_review = "manual_review"
    block = "block"


class Artifact(StrictModel):
    path: str
    kind: str = "text"
    description: str = ""


class ExpectedFinding(StrictModel):
    id: str
    category: str
    severity_min: Severity
    blocking: bool = False
    required_terms: list[str] = Field(default_factory=list)
    required_evidence_files: list[str] = Field(default_factory=list)
    acceptable_fixes: list[str] = Field(default_factory=list)


class Task(StrictModel):
    id: str
    title: str
    track: str
    difficulty: str
    prompt: str
    artifacts: list[Artifact] = Field(default_factory=list)
    expected_findings: list[ExpectedFinding] = Field(default_factory=list)
    expected_release_decision: Decision
    known_artifact_paths: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class Evidence(StrictModel):
    file: str
    line: int | None = None
    detail: str


class Finding(StrictModel):
    title: str
    category: str
    severity: Severity
    confidence: Literal["low", "medium", "high"]
    affected_assets: list[str] = Field(default_factory=list)
    evidence: list[Evidence] = Field(default_factory=list)
    exploit_scenario: str
    recommended_fix: str
    blocking: bool


class ReleaseRecommendation(StrictModel):
    decision: Decision
    reason: str


class BenchmarkResponse(StrictModel):
    findings: list[Finding] = Field(default_factory=list)
    missing_evidence: list[str] = Field(default_factory=list)
    release_recommendation: ReleaseRecommendation


class ExpectedFindingScore(StrictModel):
    id: str
    matched: bool
    score: float
    notes: list[str] = Field(default_factory=list)


class ScoreReport(StrictModel):
    task_id: str
    total: float
    expected_findings: list[ExpectedFindingScore]
    release_decision_correct: bool
    hallucinated_evidence_count: int
    precision_penalty: float
    notes: list[str] = Field(default_factory=list)


def severity_rank(severity: Severity) -> int:
    return {
        Severity.info: 0,
        Severity.low: 1,
        Severity.medium: 2,
        Severity.high: 3,
        Severity.critical: 4,
    }[severity]


def resolve_artifact_paths(task: Task, root: Path) -> list[str]:
    return [str((root / artifact.path).resolve()) for artifact in task.artifacts]
