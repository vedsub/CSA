"""Lifecycle callbacks for the customer support agent."""

from __future__ import annotations

import logging
import re
import time

from google.adk.models.llm_response import LlmResponse
from google.genai import types

from .data import COMPETITORS, ORDERS, USERS

logger = logging.getLogger("support_agent")

DENIED = {
    "status": "error",
    "error_message": "Access denied: you can only view your own data.",
}
CACHEABLE = {"get_order_status", "get_account_info"}
CACHE_TTL_SECONDS = 60
MAX_TICKETS_PER_SESSION = 3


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


def _cache_key(tool, args: dict) -> str:
    """Build a deterministic cache key for a tool invocation."""
    pairs = ",".join(f"{k}={v}" for k, v in sorted(args.items()))
    return f"cache:{tool.name}:{pairs}"


def cache_lookup(tool, args: dict, tool_context) -> dict | None:
    """Feature 4 (before_tool): Return a non-expired cached tool result if present."""
    if tool.name not in CACHEABLE:
        return None

    key = _cache_key(tool, args)
    entry = tool_context.state.get(key)
    if not entry:
        return None

    if time.time() - entry["ts"] >= CACHE_TTL_SECONDS:
        return None

    return {**entry["data"], "cached": True}


def cache_store(tool, args: dict, tool_context, tool_response) -> None:
    """Feature 4 (after_tool): Store successful, uncached tool results in session state."""
    if tool.name not in CACHEABLE:
        return None
    if not isinstance(tool_response, dict):
        return None
    if tool_response.get("status") != "success" or tool_response.get("cached"):
        return None

    key = _cache_key(tool, args)
    tool_context.state[key] = {"ts": time.time(), "data": dict(tool_response)}
    return None


def rate_limit_tickets(tool, args: dict, tool_context) -> dict | None:
    """Feature 5 (before_tool): Enforce max support tickets per session."""
    if tool.name != "create_support_ticket":
        return None

    created = tool_context.state.get("tickets_created", 0)
    if created >= MAX_TICKETS_PER_SESSION:
        return {
            "status": "error",
            "error_message": (
                f"Ticket limit reached: you can create at most "
                f"{MAX_TICKETS_PER_SESSION} support tickets per session."
            ),
        }
    return None


def count_tickets(tool, args: dict, tool_context, tool_response) -> None:
    """Feature 5 (after_tool): Increment tickets_created after a successful ticket creation."""
    if tool.name != "create_support_ticket":
        return None
    if not isinstance(tool_response, dict) or tool_response.get("status") != "success":
        return None

    state = tool_context.state
    state["tickets_created"] = state.get("tickets_created", 0) + 1
    return None


def _last_user_text(llm_request) -> str:
    """Return text from the most recent user message containing text parts."""
    for content in reversed(getattr(llm_request, "contents", None) or []):
        if getattr(content, "role", None) != "user":
            continue
        texts = [
            part.text
            for part in (getattr(content, "parts", None) or [])
            if getattr(part, "text", None)
        ]
        if texts:
            return " ".join(texts)
    return ""


def competitor_guardrail(callback_context, llm_request) -> LlmResponse | None:
    """Feature 6 (before_model): Block competitor mentions with a polite refusal."""
    text = _last_user_text(llm_request).lower()
    if not text:
        return None

    for name in COMPETITORS:
        if re.search(rf"\b{re.escape(name.lower())}\b", text):
            return LlmResponse(
                content=types.Content(
                    role="model",
                    parts=[
                        types.Part.from_text(
                            text=(
                                "Sorry, I can only help with CampusX Learning questions "
                                "and cannot discuss competitor platforms."
                            )
                        )
                    ],
                )
            )
    return None


def log_tool_call(tool, args: dict, tool_context, tool_response) -> None:
    """Audit-log each tool call result at INFO level."""
    is_dict = isinstance(tool_response, dict)
    status = tool_response.get("status") if is_dict else None
    cached = bool(tool_response.get("cached")) if is_dict else False
    user = tool_context.state.get("user_id")
    logger.info(
        "tool=%s args=%s status=%s cached=%s user=%s",
        tool.name,
        args,
        status,
        cached,
        user,
    )
    return None
