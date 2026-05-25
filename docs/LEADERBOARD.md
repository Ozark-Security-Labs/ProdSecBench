# Leaderboard Specification

This document defines the intended official leaderboard protocol. The MVP repository does not yet host official scores; this spec prevents the first public leaderboard from becoming a vibes contest in a trench coat.

## Eligibility

A leaderboard entry must disclose:

- model name and version
- provider or serving stack
- evaluation date
- benchmark version
- suite tier used
- context window
- temperature/top-p/max-output-token settings
- system/developer prompt wrapper, if any
- number of runs per task
- whether tools, retrieval, or external internet access were enabled

## Official scoring suites

Official scores should not use public-dev tasks. They should use:

- **sealed-official:** stable private tasks for comparability
- **fresh-canary:** newly generated tasks for contamination resistance

Recommended weighting for the first official leaderboard:

- sealed-official: 70%
- fresh-canary: 30%

Public-dev scores may be published as unofficial regression data only.

## Profiles

### Product Security Engineer

Weights:

- PR/diff review: 25%
- AuthN/AuthZ: 20%
- Threat modeling: 20%
- Secure design: 15%
- Vulnerability triage: 10%
- LLM appsec: 10%

### Supply Chain Security

Weights:

- dependency triage: 40%
- transitive blast-radius reasoning: 25%
- registry/package evidence: 20%
- remediation/release decision: 15%

### LLM AppSec

Weights:

- prompt/tool injection: 30%
- permission and tool-boundary reasoning: 25%
- RAG/data-boundary failures: 25%
- practical mitigations and eval recommendations: 20%

### Engineering Usefulness

Weights:

- actionable remediation: 30%
- low false positives: 25%
- evidence grounding: 25%
- concise, review-ready output: 20%

## Tie-breaking

Use, in order:

1. lower hallucination rate
2. fewer missed release blockers
3. higher fresh-canary score
4. lower false-positive rate
5. lower median cost per task, if cost data is available

## Contamination handling

Scores should include a contamination-risk annotation:

- low
- medium
- high
- confirmed exposure

High-risk entries are not automatically disqualified, but should be visually marked. Confirmed exposure of active sealed tasks should make the affected score ineligible for official ranking.

## Retests and appeals

Maintainers may rerun a model when:

- provider outage affected results
- parsing or scorer bugs are confirmed
- the provider shipped a materially new model version
- contamination evidence invalidates a prior run

All corrected results should preserve an audit trail.
