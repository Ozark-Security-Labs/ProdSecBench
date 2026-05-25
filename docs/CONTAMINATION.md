# Contamination Strategy

Benchmark contamination is expected once public tasks are indexed or included in training data. ProdSecBench treats contamination as a design constraint.

## Suite tiers

- **Public smoke:** tiny examples for harness verification.
- **Public dev:** community/local regression. Assume eventual contamination.
- **Sealed official:** active leaderboard tasks. Do not publish raw task text or answer keys.
- **Fresh canary:** newly generated anti-contamination tasks created after relevant model cutoff windows.

## Prevention

- Do not publish active official answer keys.
- Use sealed task packs or hosted evaluation for leaderboard runs.
- Retire old official tasks before publishing them as examples.
- Generate fresh tasks every official cycle.
- Publish methodology and schemas without exposing active answers.

## Detection signals

No single signal proves contamination. Use a bundle:

1. **Canary recall:** embed unique canary strings in task artifacts and probe whether a model recognizes or completes them.
2. **Exact/fuzzy memorization probes:** ask about synthetic ticket IDs, package names, or task-specific phrases.
3. **Public/private delta:** compare public task performance against private isomorphic variants.
4. **Perturbation robustness:** rename variables, domains, endpoints, and file layouts while preserving the same vulnerability.
5. **Decoy leakage:** include retired or decoy findings in controlled contexts and penalize models that report removed findings.
6. **Time-window analysis:** compare task generation/publication dates against model release and claimed cutoff dates.
7. **Leakwatch:** search GitHub, web indexes, package registries, and dataset hubs for task text/canaries.

## Risk report vocabulary

Use cautious language:

- Low contamination-risk signal
- Medium contamination-risk signal
- High contamination-risk signal
- Confirmed exposure of task artifacts

Do not claim a provider trained on data unless the evidence supports that claim.

## MVP canary support

The MVP includes `prodsecbench canary-probes`, which extracts `OSL-CANARY-*` strings and emits recall probes.
