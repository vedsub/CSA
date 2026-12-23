"""Lifecycle callbacks for the customer support agent."""

from __future__ import annotations

from google.genai import types

from .data import ORDERS, USERS

DENIED = {
    "status": "error",
    "error_message": "Access denied: you can only view your own data.",
}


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


def _append_instruction(llm_request, text: str) -> None:
    """Append an instruction line to llm_request using ADK's helper or config fallback."""
    append_fn = getattr(llm_request, "append_instructions", None)
    if callable(append_fn):
        append_fn([text])
        return

    config = llm_request.config
    existing = getattr(config, "system_instruction", None) or ""
    config.system_instruction = f"{existing}\n{text}".strip() if existing else text


def personalize_prompt(callback_context, llm_request) -> None:
    """Feature 2: Personalise the prompt with customer identity and tier tone."""
    state = callback_context.state
    user_name = state.get("user_name")
    if not user_name:
        return None

    user_id = state.get("user_id")
    user_tier = state.get("user_tier", "standard")
    if user_tier == "gold":
        tone = "Use a warm, appreciative, priority-support tone."
    else:
        tone = "Use a concise, friendly, and helpful tone."

    instruction = (
        f"Customer: {user_name} (user_id={user_id}, tier={user_tier}). "
        f"Never ask the customer for their user_id. {tone}"
    )
    _append_instruction(llm_request, instruction)
    return None


def authorize_tool_call(tool, args: dict, tool_context) -> dict | None:
    """Feature 3: Enforce authorisation and data privacy before tool execution."""
    state = tool_context.state
    uid = state.get("user_id")
    if not state.get("authenticated") or not uid:
        return dict(DENIED)

    if tool.name == "get_order_status":
        order_id = str(args.get("order_id") or "").strip().upper()
        order = ORDERS.get(order_id)
        if order is not None and order["user_id"] != uid:
            return dict(DENIED)

    if tool.name == "get_account_info" and args.get("user_id") != uid:
        return dict(DENIED)

    return None
