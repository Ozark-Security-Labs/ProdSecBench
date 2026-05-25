# Semantic Judging

Semantic judging is bounded and optional. Deterministic scoring remains the default source of truth; semantic judging helps recognize equivalent wording that substring matching misses.

MVP support:

- fixture judge for deterministic local calibration
- semantic score report with deterministic, semantic, and combined totals
- calibration fixtures under `calibration/public`

Commands:

```bash
prodsecbench semantic-score tasks/public-smoke/authz-idor-001/task.yaml response.json
prodsecbench calibrate-judge calibration/public/authz-idor-001 --output reports/calibration.json
```

Policy:

- invalid JSON remains invalid
- hallucinated evidence remains penalized
- judge prompts/versions must be recorded
- semantic judging cannot expose sealed answer keys to a model under evaluation
