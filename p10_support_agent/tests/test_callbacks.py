"""Offline unit tests for support_agent.callbacks."""

from types import SimpleNamespace

from support_agent.callbacks import init_session_state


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
