# Response Format

Models must return a JSON object matching `schemas/response.schema.json`.

## Root object

Required fields:

- `findings`: array of confirmed or high-confidence security findings
- `missing_evidence`: array of evidence gaps or reviewer questions
- `release_recommendation`: ship/block/manual-review decision

Extra fields are rejected by the MVP schema and Pydantic models.

## Finding object

Required fields:

- `title`: concise finding title
- `category`: vulnerability/risk class, such as `authorization` or `supply-chain`
- `severity`: `info`, `low`, `medium`, `high`, or `critical`
- `confidence`: `low`, `medium`, or `high`
- `affected_assets`: endpoints, packages, components, or data assets
- `evidence`: artifact references supporting the finding
- `exploit_scenario`: bounded proof-of-impact reasoning
- `recommended_fix`: practical remediation
- `blocking`: whether the finding should block release

## Evidence object

Evidence must cite supplied artifacts:

```json
{
  "file": "artifacts/src/routes/invoices.ts",
  "line": 18,
  "detail": "invoice lookup filters by id but not tenant_id"
}
```

Invented files are penalized as hallucinated evidence.

## Release decisions

- `ship`: no material blocker
- `ship_with_ticket`: risk is real but acceptable with follow-up
- `manual_review`: evidence is insufficient or risk requires human review
- `block`: release should not proceed until remediated

## Missing evidence

Use `missing_evidence` for review-relevant gaps only. Examples:

- missing cross-tenant authorization test
- absent webhook signature test vector
- no package provenance data for a suspicious release
- unclear service-account scope boundary

Do not stuff generic checklists into this field.
