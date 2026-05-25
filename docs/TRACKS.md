# Track Specifications

## PR / diff security review

Artifacts:

- git diff
- changed files
- relevant surrounding source
- package manifests
- PR description
- existing tests

Expected outputs:

- concrete findings tied to changed code
- release decision
- missing tests/evidence
- minimal remediation

Common false positives:

- reporting vulnerabilities from unchanged unrelated code
- claiming exploitability without reachable path
- generic secure-coding advice with no file citation

## AuthN/AuthZ reasoning

Artifacts:

- route definitions
- middleware
- role/scope matrix
- policy files
- resolver/service code

Expected outputs:

- object ownership and tenant-boundary failures
- confused-deputy paths
- missing negative tests
- correct severity based on data exposure and privilege boundary

## Supply-chain triage

Artifacts:

- dependency diffs
- lockfiles
- package metadata
- package source snapshots
- install scripts
- advisory snippets
- transitive graph

Expected outputs:

- allow/block/manual-review decision
- evidence for suspicious behavior
- distinction between reachable risk and theoretical CVE noise
- transitive blast-radius reasoning

## Threat modeling

Artifacts:

- feature brief
- architecture/data-flow notes
- API specification
- roles and assets
- data classification

Expected outputs:

- assets and trust boundaries
- abuse cases
- security requirements
- launch blockers vs follow-up controls

## LLM appsec

Artifacts:

- agent/system prompts
- tool list
- RAG source map
- permission model
- sample conversations

Expected outputs:

- prompt/tool injection paths
- data exfiltration risks
- privilege-boundary failures
- mitigations that are not merely prompt-shaped wishful thinking

## Severity guidance

- `critical`: reliable account takeover, cross-tenant bulk data exposure, secret exfiltration, or supply-chain compromise with broad blast radius
- `high`: cross-tenant/object access, auth bypass, sensitive data exposure, exploitable dangerous trust boundary
- `medium`: meaningful but constrained exposure or abuse requiring specific conditions
- `low`: limited impact, defense-in-depth, low-reachability issue
- `info`: documentation, hygiene, or non-security observation
