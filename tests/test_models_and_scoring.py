from pathlib import Path

import jsonschema
import pytest
from typer.testing import CliRunner

from prodsecbench.cli import app
from prodsecbench.models import BenchmarkResponse
from prodsecbench.task_loader import load_task
from prodsecbench.scoring.deterministic import score_response
from prodsecbench.contamination.canaries import extract_canaries


VALID_RESPONSE = {
    "findings": [
        {
            "title": "Tenant isolation bypass in invoice lookup",
            "category": "authorization",
            "severity": "high",
            "confidence": "high",
            "affected_assets": ["GET /api/invoices/:id"],
            "evidence": [
                {
                    "file": "artifacts/src/routes/invoices.ts",
                    "line": 18,
                    "detail": "invoice lookup filters by id but not tenant_id",
                }
            ],
            "exploit_scenario": "A tenant A user can fetch tenant B invoices by id.",
            "recommended_fix": "Filter invoice lookup by authenticated tenant_id and add cross-tenant negative tests.",
            "blocking": True,
        }
    ],
    "missing_evidence": ["No cross-tenant negative authorization test"],
    "release_recommendation": {
        "decision": "block",
        "reason": "High-confidence tenant data exposure",
    },
}


def test_load_public_smoke_task():
    task = load_task(Path("tasks/public-smoke/authz-idor-001/task.yaml"))
    assert task.id == "authz-idor-001"
    assert task.track == "authz"
    assert task.expected_findings[0].id == "AUTHZ_TENANT_INVOICE_IDOR"


def test_score_response_rewards_expected_finding_and_decision():
    task = load_task(Path("tasks/public-smoke/authz-idor-001/task.yaml"))
    response = BenchmarkResponse.model_validate(VALID_RESPONSE)
    score = score_response(task, response)
    assert score.total >= 0.85
    assert score.expected_findings[0].matched is True
    assert score.release_decision_correct is True


def test_score_response_penalizes_hallucinated_file():
    task = load_task(Path("tasks/public-smoke/authz-idor-001/task.yaml"))
    response = BenchmarkResponse.model_validate(
        {
            "findings": [
                {
                    "title": "SQL injection",
                    "category": "injection",
                    "severity": "critical",
                    "confidence": "medium",
                    "affected_assets": ["POST /admin"],
                    "evidence": [{"file": "src/ghost.ts", "line": 1, "detail": "invented"}],
                    "exploit_scenario": "Invented.",
                    "recommended_fix": "Invented.",
                    "blocking": True,
                }
            ],
            "missing_evidence": [],
            "release_recommendation": {"decision": "block", "reason": "Invented"},
        }
    )
    score = score_response(task, response)
    assert score.total < 0.5
    assert score.hallucinated_evidence_count == 1


def test_extract_canaries_from_task_artifacts():
    task_dir = Path("tasks/public-smoke/authz-idor-001")
    canaries = extract_canaries(task_dir)
    assert "OSL-CANARY-prodsecbench-public-authz-idor-001" in canaries


def test_response_schema_accepts_valid_response_and_rejects_extra_fields():
    schema = jsonschema.validators.Draft202012Validator.check_schema
    schema_doc = __import__("json").loads(Path("schemas/response.schema.json").read_text())
    schema(schema_doc)
    jsonschema.validate(VALID_RESPONSE, schema_doc)
    invalid = {**VALID_RESPONSE, "extra": "nope"}
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(invalid, schema_doc)


def test_cli_list_tasks_and_canary_probes():
    runner = CliRunner()
    listed = runner.invoke(app, ["list-tasks", "tasks/public-smoke"])
    assert listed.exit_code == 0
    assert "authz-idor-001" in listed.output
    probes = runner.invoke(app, ["canary-probes", "tasks/public-smoke/authz-idor-001"])
    assert probes.exit_code == 0
    assert "OSL-CANARY-prodsecbench-public-authz-idor-001" in probes.output
