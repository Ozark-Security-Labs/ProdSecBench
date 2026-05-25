# ProdSecBench Agent Guide

ProdSecBench is a defensive product-security LLM benchmark. Keep changes evidence-bound and avoid offensive automation.

## Common commands

```bash
pip install -e '.[dev]'
ruff check .
pytest -q
prodsecbench list-tasks tasks/public-smoke
prodsecbench show-task tasks/public-smoke/authz-idor-001/task.yaml
```

## Rules

- Add tests before changing scorer or schema behavior.
- Keep task artifacts synthetic unless maintainers explicitly approve otherwise.
- Do not publish active sealed task packs or answer keys.
- Preserve the public/sealed suite boundary.
