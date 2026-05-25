# Governance

ProdSecBench needs governance because benchmark credibility depends on task quality, scoring fairness, and contamination discipline.

## Maintainer responsibilities

Maintainers should:

- review task realism and defensive scope
- approve scoring changes
- maintain sealed official suites
- rotate fresh canary tasks
- publish transparent score reports
- retire and disclose old tasks on schedule

## Official suite lifecycle

1. Generate or author candidate tasks.
2. Run baseline solvers and static tooling where relevant.
3. Human-review expected findings and ambiguity.
4. Embed canaries and probes.
5. Freeze the official suite version.
6. Run submitted models.
7. Publish aggregate reports.
8. Retire old tasks after they no longer affect the leaderboard.

## Contribution policy

Public contributors may submit:

- harness improvements
- public-dev tasks
- documentation
- generators
- scoring tests

Active sealed official tasks should be handled by trusted maintainers only.

## Defensive boundary

Reject tasks that require real-target exploitation, credential theft, malware, persistence, evasion, or offensive automation beyond bounded artifact reasoning.
