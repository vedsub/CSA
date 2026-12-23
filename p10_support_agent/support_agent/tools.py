"""Naive support agent tools with execution tracking."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .data import ORDERS, USERS

if TYPE_CHECKING:
    from google.adk.tools.tool_context import ToolContext

TICKETS: list[dict] = []
EXECUTIONS: list[tuple[str, str]] = []


def get_order_status(order_id: str) -> dict:
    """Return status details for an order ID."""
    EXECUTIONS.append(("get_order_status", order_id))
    order = ORDERS.get(order_id)
    if order is None:
        return {"status": "error", "error": f"Order '{order_id}' not found."}
    return {"status": "ok", "order": dict(order)}


def get_account_info(user_id: str) -> dict:
    """Return account details for a user ID."""
    EXECUTIONS.append(("get_account_info", user_id))
    user = USERS.get(user_id)
    if user is None:
        return {"status": "error", "error": f"User '{user_id}' not found."}
    return {"status": "ok", "account": dict(user)}


def create_support_ticket(
    subject: str,
    description: str,
    tool_context: ToolContext,
) -> dict:
    """Create a support ticket for the current session user."""
    EXECUTIONS.append(("create_support_ticket", subject))
    user_id = tool_context.state.get("user_id")
    ticket_id = f"TCK-{len(TICKETS) + 1:03d}"
    ticket = {
        "ticket_id": ticket_id,
        "user_id": user_id,
        "subject": subject,
        "description": description,
        "status": "open",
    }
    TICKETS.append(ticket)
    return {"status": "ok", "ticket": dict(ticket)}
