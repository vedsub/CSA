# Blockers, Permissions, and External Requirements

**Audit Date:** 2026-12-23 (`2026-12-23T12:26:22Z`)  
**Commit Audited:** `2e354cad4b41acb3578b93a3a7b822d0321a660f` (`main`)  
**Security Note:** No secrets, tokens, or API keys are included in this document.

---

## A. Permissions and Access

### BLK-001: Missing `OPENAI_API_KEY` (`p10_support_agent/support_agent/.env`)
- **What is blocked:** All live/E2E scenario runs (`python run_support.py privacy|cache|tickets|all`).
- **Why it is blocked:** `p10_support_agent/support_agent/.env` does not exist (`VERIFIED`: `ENV_MISSING`).
- **Required:** Create `p10_support_agent/support_agent/.env` from `.env.example` with a valid OpenAI API key and optional `OPENAI_MODEL` (default `openai/gpt-4o-mini`).
- **Provider:** Project owner / OpenAI account holder.
- **Workaround:** None for live OpenAI runs; unit tests run offline once Python packages are installed.
- **Status:** `BLOCKED`

*(Note: Git push permissions to `https://github.com/vedsub/CSA.git` `origin/main` are **NOT** blocked — verified by 10 successful pushes.)*

---

## B. External Dependencies

### BLK-002: Missing Python Packages (`google-adk`, `google-genai`, `litellm`)
- **What is blocked:** Pytest collection (`tests/test_tools.py`, `tests/test_callbacks.py`), importing `support_agent`, and running `run_support.py`.
- **Why it is blocked:** Neither `/home/vedant/miniconda3/bin/python` (3.14.7) nor `/usr/bin/python3` (3.12.3) has `google-adk`, `google-genai`, or `litellm` installed (`VERIFIED`).
- **Required:** Install `google-adk`, `google-genai`, `litellm`, `python-dotenv`, and `pytest` into a single Python environment (ideally a dedicated virtualenv using Python 3.12).
- **Provider:** Local developer / CI environment with PyPI access.
- **Workaround:** For offline unit tests only, mocking `google.adk`/`google.genai` in `conftest.py` would bypass imports, but installing real packages is strongly recommended.
- **Status:** `BLOCKED`

### BLK-003: OpenAI API Availability & Quota
- **What is blocked:** Live LLM responses in `run_support.py`.
- **Why it is blocked:** Depends on external OpenAI API connectivity, valid billing/quota, and `BLK-001`.
- **Required:** Active OpenAI API account with available quota for `gpt-4o-mini`.
- **Provider:** OpenAI / account holder.
- **Workaround:** None for live scenarios.
- **Status:** `BLOCKED`

---

## C. Environment Restrictions

### BLK-004: Split Python Environments (`python` vs `/usr/bin/python3`)
- **What is blocked:** Running documented command `python -m pytest -q` directly.
- **Why it is blocked:** `python` on `PATH` points to `/home/vedant/miniconda3/bin/python` (3.14.7), which does **not** have `pytest`. `/home/vedant/.local/bin/pytest` is bound to `/usr/bin/python3` (3.12.3) (`VERIFIED`).
- **Required:** Standardize on one virtual environment (recommended Python 3.12) containing both runtime and test dependencies.
- **Provider:** Developer / environment setup.
- **Workaround:** Use `/usr/bin/python3 -m pytest -q` (still blocked by `BLK-002`).
- **Status:** `BLOCKED`

---

## D. Pending Decisions and Requirements

### BLK-005: Status String Contract Mismatch (`"ok"` vs `"success"`)
- **What is blocked:** Accurate end-to-end tool caching (`cache_store`) and ticket rate-limiting (`count_tickets`).
- **Why it is blocked:** `support_agent/tools.py` returns `"status": "ok"` (lines 22, 31, 50), whereas `support_agent/callbacks.py` checks `status == "success"` (lines 133, 161) (`VERIFIED`).
- **Required:** Decision from project owner on canonical status value: update `tools.py` to return `"status": "success"` **or** update `callbacks.py` to accept `"ok"` (and update matching unit tests).
- **Provider:** Project owner.
- **Workaround:** None without changing source code (excluded from this audit-only task).
- **Status:** Pending decision (`ISS-002`).
