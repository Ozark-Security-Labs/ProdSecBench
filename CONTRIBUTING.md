# Contributing

Thanks for helping build ProdSecBench.

## Ground rules

- Keep tasks defensive and evidence-bound.
- Do not submit active real-world secrets, customer data, or proprietary code.
- Do not add weaponized exploit workflows.
- Add tests for harness/scoring changes.
- Update docs when behavior or methodology changes.

## Local checks

```bash
pip install -e '.[dev]'
ruff check .
pytest -q
```

## Task contributions

Public task contributions should target `tasks/public-dev` once that suite exists. Active sealed leaderboard tasks are maintainer-managed.
