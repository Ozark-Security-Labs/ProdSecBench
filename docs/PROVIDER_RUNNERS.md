# Provider Runners

ProdSecBench can run suites against model providers with `prodsecbench run-suite`.

Supported MVP providers:

- `echo`: offline deterministic smoke provider
- `openai`: OpenAI-compatible `/chat/completions`, using `OPENAI_API_KEY` and optional `OPENAI_BASE_URL`
- `openrouter`: OpenRouter-compatible chat completions, using `OPENROUTER_API_KEY`
- `anthropic`: Anthropic Messages API, using `ANTHROPIC_API_KEY`

Example:

```bash
prodsecbench run-suite tasks/public-dev --provider echo --output results/echo-public-dev.json
OPENAI_API_KEY=... prodsecbench run-suite tasks/public-smoke --provider openai --model gpt-4o-mini
```

The run artifact records raw model text, parsed response when valid, deterministic score, provider/model metadata, usage when available, errors, and latency. Provider prompts never include expected findings or answer keys.
