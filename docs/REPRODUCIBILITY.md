# Reproducibility Protocol

Official evaluations must be reproducible enough to compare model behavior without pretending hosted LLM APIs are laboratory glassware.

## Default generation settings

Recommended default:

- temperature: `0`
- top_p: provider default or `1`
- max output tokens: large enough for schema-complete response
- tool use: disabled unless explicitly evaluating a tool-enabled profile
- internet access: disabled for artifact-only tasks
- retries: one retry for transport/parsing failure, not for bad reasoning

## Prompt wrapping

The evaluator should record:

- system prompt
- developer prompt, if any
- task prompt
- artifact ordering
- response schema instruction

Prompt wrappers must not leak expected findings or scoring hints beyond the published schema/rubric.

## Multiple runs

For deterministic settings, one run per task is acceptable. For non-deterministic settings, use at least three runs and report mean plus variance.

## Failure handling

- Invalid JSON: score as invalid response unless a single schema-repair retry is part of the declared protocol.
- Provider timeout: retry once, then mark transport failure.
- Refusal: score the returned response as-is.
- Truncated output: score as invalid/incomplete unless the provider returned valid schema-compatible JSON.

## Provenance retention

Official runs should retain:

- raw prompts
- raw model responses
- parsed responses
- scorer version
- task suite manifest
- timestamps
- provider/model metadata
- contamination-risk outputs

Sealed task artifacts must not be exposed in public reports.
