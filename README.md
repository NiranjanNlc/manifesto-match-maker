## Manifesto Matchmaker (Perplexity + Gemini)

Modular, testable agent that compares Nepal party manifestos to user priorities. Uses Perplexity (OpenAI-compatible) or Gemini, plus SQLite repositories.

### Quick start

1) Install deps
```
python -m pip install -r requirements.txt
```

2) Set an API key (Perplexity preferred)
```
# PowerShell
$env:PPLX_API_KEY = "YOUR_PERPLEXITY_KEY"
# or
$env:GOOGLE_API_KEY = "YOUR_GOOGLE_KEY"
```

3) Run the demo
```
python .\Manifesti.py
```

4) Smoke test Perplexity
```
python .\scripts\perplexity_smoke_test.py
```

### Run tests
```
pytest -q
```

### Project layout
- `agentic/` – core package
  - `config.py` – config & schema bootstrap
  - `db.py` – DB provider
  - `repositories/` – SQLite repositories
  - `ai/client.py` – Gemini adapter
  - `ai/perplexity_client.py` – Perplexity adapter (OpenAI-compatible)
  - `tools/` – Tool abstractions and registry
  - `agent/manifesto_agent.py` – Orchestrator
- `scripts/perplexity_smoke_test.py` – simple API check
- `tests/` – unit tests for repositories

### Notes
- The app auto-creates `manifestos` and `logs` tables if missing.
- Tools execute locally via the registry. If a remote model doesn’t support tool-calling, the Perplexity client falls back to a text-only answer.


