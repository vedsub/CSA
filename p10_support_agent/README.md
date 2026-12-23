# Support Agent (`p10_support_agent`)

Customer support agent built with Google ADK, OpenAI via `LiteLlm`, and a full suite of lifecycle callbacks documented in [docs/FEATURES.md](docs/FEATURES.md).

## Setup

1. Install dependencies (`google-adk`, `litellm`, `python-dotenv`, `pytest`).
2. Copy `.env.example` to `support_agent/.env` and set your key:

```bash
cp .env.example support_agent/.env
```

```env
OPENAI_API_KEY=paste-your-openai-key-here
OPENAI_MODEL=openai/gpt-4o-mini
```

## Offline Unit Tests

```bash
python -m pytest -q
```

## Running Scenarios

From inside `p10_support_agent/`:

```bash
python run_support.py privacy
python run_support.py cache
python run_support.py tickets
python run_support.py all
```

- `privacy`: `U1001` requests `U1002`'s order `ORD-2` (denied by `authorize_tool_call`).
- `cache`: `U1001` requests `ORD-1` twice in one session (second call served from cache).
- `tickets`: `U1001` requests 4 tickets in one session (4th blocked by `rate_limit_tickets`).
- `all`: runs cache, privacy, tickets, a competitor guardrail check (Udemy), and an unknown user check (`U9999`).
