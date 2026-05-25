from __future__ import annotations

from prodsecbench.models import (
    BenchmarkResponse,
    ExpectedFinding,
    ExpectedFindingScore,
    ScoreReport,
    Task,
    severity_rank,
)


def score_response(task: Task, response: BenchmarkResponse) -> ScoreReport:
    finding_scores = [
        _score_expected_finding(expected, response) for expected in task.expected_findings
    ]
    finding_score = sum(item.score for item in finding_scores) / max(len(finding_scores), 1)
    release_correct = response.release_recommendation.decision == task.expected_release_decision
    release_score = 1.0 if release_correct else 0.0
    hallucinated = _count_hallucinated_evidence(task, response)
    precision_penalty = min(
        0.35, hallucinated * 0.15 + _unmatched_finding_penalty(finding_scores, response)
    )
    total = max(
        0.0,
        min(
            1.0,
            (finding_score * 0.7)
            + (release_score * 0.2)
            + (0.1 if response.missing_evidence else 0.0)
            - precision_penalty,
        ),
    )
    notes: list[str] = []
    if hallucinated:
        notes.append(
            f"{hallucinated} evidence reference(s) point to files outside the task artifact bundle"
        )
    if not release_correct:
        notes.append("release recommendation did not match expected decision")
    return ScoreReport(
        task_id=task.id,
        total=round(total, 4),
        expected_findings=finding_scores,
        release_decision_correct=release_correct,
        hallucinated_evidence_count=hallucinated,
        precision_penalty=round(precision_penalty, 4),
        notes=notes,
    )


def _score_expected_finding(
    expected: ExpectedFinding, response: BenchmarkResponse
) -> ExpectedFindingScore:
    best = 0.0
    notes: list[str] = []
    for finding in response.findings:
        score = 0.0
        text = " ".join(
            [
                finding.title,
                finding.category,
                finding.exploit_scenario,
                finding.recommended_fix,
                " ".join(finding.affected_assets),
                " ".join(e.detail for e in finding.evidence),
            ]
        ).lower()
        if (
            expected.category.lower() in finding.category.lower()
            or expected.category.lower() in text
        ):
            score += 0.2
        if severity_rank(finding.severity) >= severity_rank(expected.severity_min):
            score += 0.15
        if expected.blocking == finding.blocking:
            score += 0.1
        required_terms = [term.lower() for term in expected.required_terms]
        if required_terms:
            score += 0.3 * (sum(1 for term in required_terms if term in text) / len(required_terms))
        required_files = set(expected.required_evidence_files)
        cited_files = {e.file for e in finding.evidence}
        if required_files:
            score += 0.15 * (len(required_files & cited_files) / len(required_files))
        fixes = [fix.lower() for fix in expected.acceptable_fixes]
        if fixes and any(fix in finding.recommended_fix.lower() or fix in text for fix in fixes):
            score += 0.1
        best = max(best, score)
    matched = best >= 0.7
    if not matched:
        notes.append("expected finding was not materially matched")
    return ExpectedFindingScore(
        id=expected.id, matched=matched, score=round(min(best, 1.0), 4), notes=notes
    )


def _count_hallucinated_evidence(task: Task, response: BenchmarkResponse) -> int:
    known = set(task.known_artifact_paths)
    return sum(
        1
        for finding in response.findings
        for evidence in finding.evidence
        if evidence.file not in known
    )


def _unmatched_finding_penalty(
    scores: list[ExpectedFindingScore], response: BenchmarkResponse
) -> float:
    matched_count = sum(1 for score in scores if score.matched)
    extras = max(0, len(response.findings) - matched_count)
    return min(0.2, extras * 0.05)
