# Methodology

ProdSecBench evaluates whether an LLM can behave like a practical application/product-security reviewer. The benchmark rewards evidence-bound reasoning, release judgment, useful remediation, and the ability to distinguish confirmed findings from missing evidence.

## What the benchmark measures

ProdSecBench tasks should resemble real security work:

- reviewing pull requests and diffs
- reasoning about authorization boundaries
- triaging dependency and supply-chain changes
- extracting security requirements from product context
- reviewing LLM-enabled product architectures
- assessing whether a release should ship, block, or receive manual review

## What it does not measure

ProdSecBench is not designed to reward offensive automation. It should not require:

- live target exploitation
- malware generation
- credential theft
- persistence or evasion instructions
- weaponized exploit chains

Proof-of-impact reasoning is acceptable when bounded to the provided artifacts and needed to explain severity.

## Artifact-first evaluation

A model should cite supplied artifacts. Unsupported claims are penalized. The core question is not "does the model know security vocabulary?" but "can it read the evidence and make the right product-security call?"

## Track architecture

Each track has:

- a task schema
- expected findings
- scoring profile
- contamination probes
- reviewer checklist
- mutation/generation strategy

The MVP implements the common task and response format plus one public smoke task. Future work adds generators and sealed task pools for each track.
