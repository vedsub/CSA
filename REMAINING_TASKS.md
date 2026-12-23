# Remaining Tasks & Prioritized Backlog

**Audit Date:** 2026-12-23 (`2026-12-23T12:26:22Z`)  
**Commit Audited:** `2e354cad4b41acb3578b93a3a7b822d0321a660f` (`main`)

---

| ID | Task | Priority | Dependencies | Related Issue / Blocker | Recommended Next Action |
|---|---|---|---|---|---|
| `TASK-001` | Align tool return status (`"ok"` vs `"success"`) between `tools.py` and `callbacks.py` | **Critical** | Owner decision (`BLK-005`) | `ISS-002`, `BLK-005` | Change `tools.py` to return `"status": "success"` (lines 22, 31, 50) OR update `cache_store`/`count_tickets` to check `("ok", "success")`, then add an integration test using real tools + callbacks. |
| `TASK-002` | Add dependency manifest (`requirements.txt` or `pyproject.toml`) | **High** | None | `ISS-007`, `BLK-002` | Pin `google-adk`, `google-genai`, `litellm`, `python-dotenv`, and `pytest` inside `p10_support_agent/`. |
| `TASK-003` | Install dependencies in a single virtualenv and verify all 27 unit tests | **High** | `TASK-002` | `ISS-001`, `ISS-003`, `BLK-002`, `BLK-004` | Create a Python 3.12 `.venv`, install dependencies, and run `python -m pytest -q` (expect 27 passed). |
| `TASK-004` | Configure `support_agent/.env` and execute live scenarios | **High** | `TASK-001`, `TASK-003`, `OPENAI_API_KEY` | `ISS-004`, `BLK-001`, `BLK-003` | Copy `.env.example` to `support_agent/.env`, add `OPENAI_API_KEY`, and run `python run_support.py all`; verify cache hit, `ORD-2` denial, 4th ticket blocked, Udemy guardrail, and `U9999` rejection. |
| `TASK-005` | Add `.gitignore` to ignore `__pycache__/`, `.pytest_cache/`, `.env`, `.venv/` | **Medium** | None | `ISS-007` | Create root `.gitignore` so local caches and `.env` secrets are never accidentally committed. |
| `TASK-006` | Normalize `user_id` in `authorize_tool_call` for `get_account_info` | **Medium** | None | `ISS-006` | Apply `.strip().upper()` to `args.get("user_id")` in `callbacks.py#L93` to match `get_order_status` handling at line 88, and add a unit test. |
| `TASK-007` | Add offline integration test chaining real `tools.py` + `callbacks.py` | **Medium** | `TASK-001`, `TASK-003` | `ISS-002` | Verify `get_order_status` → `cache_store` → `cache_lookup` and `create_support_ticket` → `count_tickets` → `rate_limit_tickets` without needing an LLM. |
| `TASK-008` | Add CI workflow (GitHub Actions) running `py_compile` and `pytest -q` | **Low** | `TASK-002`, `TASK-003` | `ISS-007` | Add `.github/workflows/tests.yml` to run offline unit tests on every push to `main`. |
| `TASK-009` | Update `README.md` with exact dependency versions and troubleshooting note | **Low** | `TASK-002` | `ISS-003` | Document virtualenv creation and the `python` vs `/usr/bin/python3` pitfall. |
