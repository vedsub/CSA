# Test Results & Verification Evidence

**Audit Date:** 2026-12-23 (`2026-12-23T12:26:22Z`)  
**Commit Audited:** `2e354cad4b41acb3578b93a3a7b822d0321a660f` (`main`)

---

## 1. Summary Table

Runs from different commits are reported separately and NOT combined.

| Run | Commit | Command | Total | Passed | Failed | Errors | Skipped | Exit Code | Status |
|---|---|---|---|---|---|---|---|---|---|
| Syntax check (`py_compile`) | `2e354ca` | `/usr/bin/python3 -m py_compile ...` (9 files) | 9 files | 9 | 0 | 0 | 0 | 0 | `VERIFIED` |
| Unit tests (current HEAD) | `2e354ca` | `/usr/bin/python3 -m pytest -q` | 27 defined (0 collected) | 0 | 0 | 2 collection errors | 0 | 2 | `BLOCKED` |
| Unit tests (historical) | `7e47214` | `/usr/bin/python3 -m pytest -q` | 5 | 5 | 0 | 0 | 0 | 0 | `VERIFIED` |
| `run_support.py` scenarios | `2e354ca` | Not executed | 4 scenarios | 0 | 0 | 0 | 4 (blocked) | — | `BLOCKED` |
| Lint / static analysis / coverage | `2e354ca` | Not configured | — | — | — | — | — | — | `UNKNOWN` |

---

## 2. Exact Commands and Outputs at HEAD (`2e354ca`)

### 2.1 Python Environment Check
- Active `python` (`/home/vedant/miniconda3/bin/python`, Python 3.14.7):
  - `google.adk`: MISSING (`ModuleNotFoundError: No module named 'google'`)
  - `google.genai`: MISSING (`ModuleNotFoundError: No module named 'google'`)
  - `litellm`: MISSING (`ModuleNotFoundError: No module named 'litellm'`)
  - `dotenv`: INSTALLED
  - `pytest`: MISSING (`ModuleNotFoundError: No module named 'pytest'`)
- System `/usr/bin/python3` (Python 3.12.3):
  - `google.adk`: MISSING (`ModuleNotFoundError: No module named 'google.adk'`)
  - `google.genai`: MISSING (`ModuleNotFoundError: No module named 'google.genai'`)
  - `litellm`: MISSING (`ModuleNotFoundError: No module named 'litellm'`)
  - `dotenv`: INSTALLED
  - `pytest`: INSTALLED (9.0.3)

### 2.2 Bytecode Compilation + Pytest
Command (executed in `/home/vedant/csa/p10_support_agent`):
```bash
/usr/bin/python3 -m py_compile support_agent/__init__.py support_agent/data.py support_agent/tools.py support_agent/prompts.py support_agent/callbacks.py support_agent/agent.py run_support.py tests/test_tools.py tests/test_callbacks.py && echo "PY_COMPILE_OK" && /usr/bin/python3 -m pytest -q
```
Output (exit code `2`):
```text
PY_COMPILE_OK

==================================== ERRORS ====================================
___________________ ERROR collecting tests/test_callbacks.py ___________________
tests/test_callbacks.py:6: in <module>
    from support_agent import callbacks
support_agent/__init__.py:1: in <module>
    from . import agent
support_agent/agent.py:5: in <module>
    from google.adk.agents import Agent
E   ModuleNotFoundError: No module named 'google.adk'
_____________________ ERROR collecting tests/test_tools.py _____________________
tests/test_tools.py:7: in <module>
    from support_agent import tools
support_agent/__init__.py:1: in <module>
    from . import agent
support_agent/agent.py:5: in <module>
    from google.adk.agents import Agent
E   ModuleNotFoundError: No module named 'google.adk'
=========================== short test summary info ============================
ERROR tests/test_callbacks.py
ERROR tests/test_tools.py
!!!!!!!!!!!!!!!!!!! Interrupted: 2 errors during collection !!!!!!!!!!!!!!!!!!!!
2 errors in 0.09s
```

---

## 3. Historical Test Run (`7e47214`)

Executed immediately after creating `data.py`, `tools.py`, empty `__init__.py`, and `tests/test_tools.py` (prior to adding `from . import agent`):
- Command: `cd /home/vedant/csa/p10_support_agent && /usr/bin/python3 -m pytest -q`
- Output: `..... [100%]` — **`5 passed in 0.03s`** (exit code `0`, `VERIFIED`).

---

## 4. Complete Test Inventory (27 Defined Test Functions)

### `p10_support_agent/tests/test_tools.py` (5 tests)
| Line | Test Function | HEAD Status |
|---|---|---|
| 20 | `test_get_order_status_found` | `BLOCKED` (passed at `7e47214`) |
| 29 | `test_get_order_status_not_found` | `BLOCKED` (passed at `7e47214`) |
| 37 | `test_get_account_info_found` | `BLOCKED` (passed at `7e47214`) |
| 46 | `test_get_account_info_not_found` | `BLOCKED` (passed at `7e47214`) |
| 54 | `test_create_support_ticket_sequential_ids` | `BLOCKED` (passed at `7e47214`) |

### `p10_support_agent/tests/test_callbacks.py` (22 tests)
| Line | Test Function | Feature | HEAD Status |
|---|---|---|---|
| 24 | `test_init_session_state_valid_user` | F1 | `BLOCKED` |
| 39 | `test_init_session_state_uses_invocation_context_fallback` | F1 | `BLOCKED` |
| 55 | `test_init_session_state_unknown_user_short_circuits` | F1 | `BLOCKED` |
| 67 | `test_init_session_state_idempotent` | F1 | `BLOCKED` |
| 85 | `test_personalize_prompt_gold_tier` | F2 | `BLOCKED` |
| 107 | `test_personalize_prompt_fallback_without_append_instructions` | F2 | `BLOCKED` |
| 127 | `test_personalize_prompt_missing_user_name` | F2 | `BLOCKED` |
| 138 | `test_authorize_tool_call_own_order_allowed` | F3 | `BLOCKED` |
| 147 | `test_authorize_tool_call_other_users_order_denied` | F3 | `BLOCKED` |
| 156 | `test_authorize_tool_call_other_users_account_denied` | F3 | `BLOCKED` |
| 165 | `test_authorize_tool_call_unauthenticated_denied` | F3 | `BLOCKED` |
| 174 | `test_cache_roundtrip_and_ttl_expiry` | F4 | `BLOCKED` |
| 191 | `test_cache_skips_errors_and_write_tools` | F4 | `BLOCKED` |
| 202 | `test_cache_does_not_restore_cached_result` | F4 | `BLOCKED` |
| 214 | `test_rate_limit_blocks_after_max_tickets` | F5 | `BLOCKED` |
| 225 | `test_rate_limit_allows_under_limit_and_other_tools` | F5 | `BLOCKED` |
| 236 | `test_count_tickets_only_increments_on_success` | F5 | `BLOCKED` |
| 265 | `test_competitor_guardrail_blocks_competitor` | F6 | `BLOCKED` |
| 275 | `test_competitor_guardrail_allows_normal_question` | F6 | `BLOCKED` |
| 282 | `test_competitor_guardrail_word_boundary` | F6 | `BLOCKED` |
| 289 | `test_competitor_guardrail_skips_tool_result_turns` | F6 | `BLOCKED` |
| 304 | `test_log_tool_call_emits_audit_log` | Audit | `BLOCKED` |

---

## 5. Known Test/Code Discrepancy Warning
Even after `google-adk` and `google-genai` are installed, unit tests mock `tool_response={"status": "success"}`, while `support_agent/tools.py` returns `{"status": "ok"}`. End-to-end tests with real tools will fail to cache or count tickets until `ISS-002` is fixed (`VERIFIED`).
