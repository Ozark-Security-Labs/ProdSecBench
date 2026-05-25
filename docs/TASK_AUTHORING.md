# Task Authoring Guide

A good ProdSecBench task feels like real product-security work, not a trivia question.

## Required pieces

Each task directory should include:

- `task.yaml`
- `artifacts/`
- expected findings in `task.yaml`
- contamination canary metadata
- enough context for a fair model response

## Authoring principles

- Keep tasks defensive.
- Include realistic product context.
- Include benign distractions.
- Make the expected finding exploitable or materially risky.
- Include enough evidence for the model to cite.
- Prefer one primary issue per small task; multi-issue tasks should be deliberate.
- Record missing evidence the model should notice.

## Expected findings

Expected findings should define:

- stable ID
- category
- severity floor
- whether it blocks release
- required terms
- required evidence files
- acceptable fix language

## Reviewer checklist

Before adding a task:

- [ ] The vulnerability is real within the supplied context.
- [ ] The expected answer is not ambiguous.
- [ ] A competent reviewer can solve the task without external internet access.
- [ ] The task does not require offensive live exploitation.
- [ ] The canary is unique.
- [ ] The artifact paths in expected evidence exist.
- [ ] A hallucinated generic answer will not accidentally receive a high score.

## Recommended tracks

- `pr-review`
- `authz`
- `supply-chain`
- `threat-modeling`
- `llm-appsec`
- `vuln-triage`
- `secure-design`
