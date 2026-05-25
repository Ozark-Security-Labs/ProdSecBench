# Generators

Generators create deterministic synthetic benchmark tasks with unique canaries. They support public-dev expansion and fresh-canary official cycles without hand-writing every artifact.

Commands:

```bash
prodsecbench list-generators
prodsecbench generate-task --template authz-tenant-object --count 5 --seed 20260525 --suite-tier public-dev --output tasks/public-dev --force
prodsecbench validate-suite tasks/public-dev
```

Built-in MVP templates:

- `authz-tenant-object`
- `dependency-suspicious-update`
- `llm-rag-data-boundary`

Generators are template-based rather than open-ended LLM generation. That keeps tasks reproducible, synthetic, reviewable, and safer. Generated tasks still require human review before promotion into sealed official suites.
