"""Offline unit tests for support_agent.callbacks."""

from types import SimpleNamespace

from support_agent.callbacks import (
    DENIED,
    authorize_tool_call,
    init_session_state,
    personalize_prompt,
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
