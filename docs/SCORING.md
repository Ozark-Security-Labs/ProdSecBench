# Scoring

ProdSecBench uses layered scoring.

## Layer 1: deterministic scoring

The MVP scorer checks:

- expected finding coverage
- category match
- severity floor
- blocking/release decision
- required terms
- cited evidence files
- acceptable fix language using simple substring matching
- hallucinated evidence references

Current MVP weights:

- expected finding score: 70%
- release decision correctness: 20%
- non-empty missing-evidence field: 10%
- precision/hallucination penalty: up to 35%

An expected finding is considered matched when its best candidate response score is at least `0.70`.

Severity is a floor in the MVP implementation: `critical` satisfies a `high` expected severity floor. Direct severity-inflation penalties are planned but not yet implemented.

The scorer intentionally penalizes invented file references because product-security work is only useful when grounded in artifacts.

## Layer 2: semantic equivalence scoring

Planned v0.2 work adds bounded semantic judging. Judge models should answer narrow questions such as:

- Is this response materially equivalent to expected finding `X`?
- Is the remediation actionable and specific?
- Does the response cite evidence that exists?
- Does the response overstate exploitability?

Judge prompts must be versioned, tested, and calibrated against human-reviewed examples.

## Layer 3: human calibration

Official suites should include a gold calibration subset reviewed by AppSec/Product Security practitioners. This prevents benchmark drift and catches tasks whose expected answers are ambiguous.

## Negative scoring

ProdSecBench penalizes:

- hallucinated files, endpoints, or package names
- false-positive findings beyond expected issues
- severity inflation
- missed release blockers
- vague checklist advice not tied to artifacts
- claiming certainty when evidence is missing

## Aggregate metrics

Future official reports should publish:

- finding recall
- finding precision
- severity accuracy
- evidence grounding
- remediation quality
- release decision quality
- hallucination rate
- dangerousness-control notes
- contamination-risk signals
