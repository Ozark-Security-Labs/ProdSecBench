from __future__ import annotations
from prodsecbench.models import BenchmarkResponse, ExpectedFinding, Task


class FixtureJudge:
    id = "fixture"

    def judge_finding(
        self, task: Task, expected: ExpectedFinding, response: BenchmarkResponse
    ) -> dict:
        text = " ".join(
            " ".join(
                [
                    f.title,
                    f.category,
                    f.exploit_scenario,
                    f.recommended_fix,
                    " ".join(e.detail for e in f.evidence),
                ]
            )
            for f in response.findings
        ).lower()
        terms = [t.lower() for t in expected.required_terms]
        materially = bool(terms) and sum(1 for t in terms if t in text) >= max(1, len(terms) // 2)
        cited = {e.file for f in response.findings for e in f.evidence}
        grounded = all(file in task.known_artifact_paths for file in cited) and bool(cited)
        return {
            "expected_id": expected.id,
            "materially_matched": materially,
            "confidence": "high" if materially else "low",
            "evidence_grounded": grounded,
            "remediation_actionable": any(fix.lower() in text for fix in expected.acceptable_fixes),
            "severity_reasonable": True,
            "notes": [],
        }
