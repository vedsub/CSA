"""Lifecycle callbacks for the customer support agent."""

from __future__ import annotations

from google.genai import types

from .data import USERS


def _user_id(ctx) -> str | None:
    """Extract user_id from a callback/tool context."""
    return getattr(ctx, "user_id", None) or ctx._invocation_context.user_id


def init_session_state(callback_context) -> types.Content | None:
    """Feature 1: Initialise user session state before the agent runs."""
    state = callback_context.state
    if state.get("user_id") is not None:
        return None

    uid = _user_id(callback_context)
    user = USERS.get(uid)
    if user is None:
        state["authenticated"] = False
        return types.Content(
            role="model",
            parts=[
                types.Part.from_text(
                    text="Sorry, I could not verify your account. Please log in again."
                )
            ],
        )

    state["user_id"] = user["user_id"]
    state["user_name"] = user["name"]
    state["user_tier"] = user["tier"]
    state["tickets_created"] = 0
    state["authenticated"] = True
    return None
