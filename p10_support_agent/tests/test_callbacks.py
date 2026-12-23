"""Offline unit tests for support_agent.callbacks."""

import logging
from types import SimpleNamespace

from support_agent import callbacks
from support_agent.callbacks import (
    CACHE_TTL_SECONDS,
    DENIED,
    MAX_TICKETS_PER_SESSION,
    _cache_key,
    authorize_tool_call,
    cache_lookup,
    cache_store,
    competitor_guardrail,
    count_tickets,
    init_session_state,
    log_tool_call,
    personalize_prompt,
    rate_limit_tickets,
)


def test_init_session_state_valid_user():
    ctx = SimpleNamespace(user_id="U1001", state={})

    result = init_session_state(ctx)

    assert result is None
    assert ctx.state == {
        "user_id": "U1001",
        "user_name": "Asha Rao",
        "user_tier": "gold",
        "tickets_created": 0,
        "authenticated": True,
    }


def test_init_session_state_uses_invocation_context_fallback():
    ctx = SimpleNamespace(
        _invocation_context=SimpleNamespace(user_id="U1002"),
        state={},
    )

    result = init_session_state(ctx)

    assert result is None
    assert ctx.state["user_id"] == "U1002"
    assert ctx.state["user_name"] == "Ravi Kumar"
    assert ctx.state["user_tier"] == "standard"
    assert ctx.state["tickets_created"] == 0
    assert ctx.state["authenticated"] is True


def test_init_session_state_unknown_user_short_circuits():
    ctx = SimpleNamespace(user_id="U9999", state={})

    result = init_session_state(ctx)

    assert result is not None
    assert ctx.state["authenticated"] is False
    assert "user_id" not in ctx.state
    text = result.parts[0].text
    assert "could not verify your account" in text


def test_init_session_state_idempotent():
    ctx = SimpleNamespace(
        user_id="U1001",
        state={
            "user_id": "U1001",
            "user_name": "Asha Rao",
            "user_tier": "gold",
            "tickets_created": 2,
            "authenticated": True,
        },
    )

    result = init_session_state(ctx)

    assert result is None
    assert ctx.state["tickets_created"] == 2


def test_personalize_prompt_gold_tier():
    appended = []
    ctx = SimpleNamespace(
        state={
            "user_name": "Asha Rao",
            "user_id": "U1001",
            "user_tier": "gold",
        }
    )
    req = SimpleNamespace(append_instructions=appended.extend)

    result = personalize_prompt(ctx, req)

    assert result is None
    assert len(appended) == 1
    assert "Asha Rao" in appended[0]
    assert "U1001" in appended[0]
    assert "gold" in appended[0]
    assert "priority" in appended[0]
    assert "Never ask" in appended[0]


def test_personalize_prompt_fallback_without_append_instructions():
    ctx = SimpleNamespace(
        state={
            "user_name": "Ravi Kumar",
            "user_id": "U1002",
            "user_tier": "standard",
        }
    )
    req = SimpleNamespace(config=SimpleNamespace(system_instruction="Base instruction."))

    result = personalize_prompt(ctx, req)

    assert result is None
    assert req.config.system_instruction.startswith("Base instruction.\n")
    assert "Ravi Kumar" in req.config.system_instruction
    assert "U1002" in req.config.system_instruction
    assert "standard" in req.config.system_instruction
    assert "concise, friendly" in req.config.system_instruction


def test_personalize_prompt_missing_user_name():
    appended = []
    ctx = SimpleNamespace(state={"user_id": "U1001", "user_tier": "gold"})
    req = SimpleNamespace(append_instructions=appended.extend)

    result = personalize_prompt(ctx, req)

    assert result is None
    assert appended == []


def test_authorize_tool_call_own_order_allowed():
    tool = SimpleNamespace(name="get_order_status")
    ctx = SimpleNamespace(state={"authenticated": True, "user_id": "U1001"})

    result = authorize_tool_call(tool, {"order_id": "ORD-1"}, ctx)

    assert result is None


def test_authorize_tool_call_other_users_order_denied():
    tool = SimpleNamespace(name="get_order_status")
    ctx = SimpleNamespace(state={"authenticated": True, "user_id": "U1001"})

    result = authorize_tool_call(tool, {"order_id": " ord-2 "}, ctx)

    assert result == DENIED


def test_authorize_tool_call_other_users_account_denied():
    tool = SimpleNamespace(name="get_account_info")
    ctx = SimpleNamespace(state={"authenticated": True, "user_id": "U1001"})

    result = authorize_tool_call(tool, {"user_id": "U1002"}, ctx)

    assert result == DENIED


def test_authorize_tool_call_unauthenticated_denied():
    tool = SimpleNamespace(name="get_order_status")
    ctx = SimpleNamespace(state={"authenticated": False, "user_id": "U1001"})

    result = authorize_tool_call(tool, {"order_id": "ORD-1"}, ctx)

    assert result == DENIED


def test_cache_roundtrip_and_ttl_expiry(monkeypatch):
    tool = SimpleNamespace(name="get_order_status")
    args = {"order_id": "ORD-1"}
    ctx = SimpleNamespace(state={})
    payload = {"status": "success", "order_id": "ORD-1"}

    now = 1000.0
    monkeypatch.setattr(callbacks.time, "time", lambda: now)

    assert cache_lookup(tool, args, ctx) is None
    assert cache_store(tool, args, ctx, payload) is None
    assert cache_lookup(tool, args, ctx) == {**payload, "cached": True}

    now += CACHE_TTL_SECONDS + 1
    assert cache_lookup(tool, args, ctx) is None


def test_cache_skips_errors_and_write_tools():
    ctx = SimpleNamespace(state={})
    order_tool = SimpleNamespace(name="get_order_status")
    ticket_tool = SimpleNamespace(name="create_support_ticket")

    cache_store(order_tool, {"order_id": "ORD-1"}, ctx, {"status": "error"})
    cache_store(ticket_tool, {"subject": "Help"}, ctx, {"status": "success"})

    assert ctx.state == {}


def test_cache_does_not_restore_cached_result(monkeypatch):
    tool = SimpleNamespace(name="get_order_status")
    args = {"order_id": "ORD-1"}
    ctx = SimpleNamespace(state={})
    key = _cache_key(tool, args)

    monkeypatch.setattr(callbacks.time, "time", lambda: 2000.0)
    cache_store(tool, args, ctx, {"status": "success", "cached": True})

    assert key not in ctx.state


def test_rate_limit_blocks_after_max_tickets():
    tool = SimpleNamespace(name="create_support_ticket")
    ctx = SimpleNamespace(state={"tickets_created": MAX_TICKETS_PER_SESSION})

    result = rate_limit_tickets(tool, {"subject": "Issue 4"}, ctx)

    assert result is not None
    assert result["status"] == "error"
    assert "limit" in result["error_message"].lower()


def test_rate_limit_allows_under_limit_and_other_tools():
    ticket_tool = SimpleNamespace(name="create_support_ticket")
    order_tool = SimpleNamespace(name="get_order_status")
    ctx = SimpleNamespace(state={"tickets_created": MAX_TICKETS_PER_SESSION - 1})

    assert rate_limit_tickets(ticket_tool, {"subject": "Issue 3"}, ctx) is None

    ctx_at_limit = SimpleNamespace(state={"tickets_created": MAX_TICKETS_PER_SESSION})
    assert rate_limit_tickets(order_tool, {"order_id": "ORD-1"}, ctx_at_limit) is None


def test_count_tickets_only_increments_on_success():
    tool = SimpleNamespace(name="create_support_ticket")
    ctx = SimpleNamespace(state={"tickets_created": 0})

    count_tickets(tool, {"subject": "Err"}, ctx, {"status": "error"})
    assert ctx.state["tickets_created"] == 0

    count_tickets(tool, {"subject": "Ok"}, ctx, {"status": "ok"})
    assert ctx.state["tickets_created"] == 0

    count_tickets(tool, {"subject": "Success"}, ctx, {"status": "success"})
    assert ctx.state["tickets_created"] == 1


def _make_llm_request(contents):
    return SimpleNamespace(contents=contents)


def _user_msg(text: str):
    return SimpleNamespace(role="user", parts=[SimpleNamespace(text=text)])


def _tool_result_turn():
    return SimpleNamespace(
        role="user",
        parts=[SimpleNamespace(text=None, function_response={"name": "get_order_status"})],
    )


def test_competitor_guardrail_blocks_competitor():
    ctx = SimpleNamespace(state={})
    req = _make_llm_request([_user_msg("Is Udemy better than this?")])

    result = competitor_guardrail(ctx, req)

    assert result is not None
    assert "CampusX Learning" in result.content.parts[0].text


def test_competitor_guardrail_allows_normal_question():
    ctx = SimpleNamespace(state={})
    req = _make_llm_request([_user_msg("What is the status of ORD-1?")])

    assert competitor_guardrail(ctx, req) is None


def test_competitor_guardrail_word_boundary():
    ctx = SimpleNamespace(state={})
    req = _make_llm_request([_user_msg("Please give me a cursory overview.")])

    assert competitor_guardrail(ctx, req) is None


def test_competitor_guardrail_skips_tool_result_turns():
    ctx = SimpleNamespace(state={})
    req = _make_llm_request(
        [
            _user_msg("Compare with Coursera please."),
            _tool_result_turn(),
        ]
    )

    result = competitor_guardrail(ctx, req)

    assert result is not None
    assert "CampusX Learning" in result.content.parts[0].text


def test_log_tool_call_emits_audit_log(caplog):
    tool = SimpleNamespace(name="get_order_status")
    args = {"order_id": "ORD-1"}
    ctx = SimpleNamespace(state={"user_id": "U1001"})
    response = {"status": "success", "cached": True}

    with caplog.at_level(logging.INFO, logger="support_agent"):
        result = log_tool_call(tool, args, ctx, response)

    assert result is None
    assert (
        "tool=get_order_status args={'order_id': 'ORD-1'} "
        "status=success cached=True user=U1001"
    ) in caplog.text
