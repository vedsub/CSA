"""Offline unit tests for support_agent.tools."""

from types import SimpleNamespace

import pytest

from support_agent import tools


@pytest.fixture(autouse=True)
def reset_tool_state():
    """Clear module-level state before each test."""
    tools.TICKETS.clear()
    tools.EXECUTIONS.clear()
    yield
    tools.TICKETS.clear()
    tools.EXECUTIONS.clear()


def test_get_order_status_found():
    result = tools.get_order_status("ORD-1")

    assert result["status"] == "ok"
    assert result["order"]["order_id"] == "ORD-1"
    assert result["order"]["user_id"] == "U1001"
    assert tools.EXECUTIONS == [("get_order_status", "ORD-1")]


def test_get_order_status_not_found():
    result = tools.get_order_status("ORD-999")

    assert result["status"] == "error"
    assert "ORD-999" in result["error"]
    assert tools.EXECUTIONS == [("get_order_status", "ORD-999")]


def test_get_account_info_found():
    result = tools.get_account_info("U1002")

    assert result["status"] == "ok"
    assert result["account"]["name"] == "Ravi Kumar"
    assert result["account"]["tier"] == "standard"
    assert tools.EXECUTIONS == [("get_account_info", "U1002")]


def test_get_account_info_not_found():
    result = tools.get_account_info("U9999")

    assert result["status"] == "error"
    assert "U9999" in result["error"]
    assert tools.EXECUTIONS == [("get_account_info", "U9999")]


def test_create_support_ticket_sequential_ids():
    ctx = SimpleNamespace(state={"user_id": "U1001"})

    first = tools.create_support_ticket(
        subject="Late delivery",
        description="ORD-3 has not shipped yet.",
        tool_context=ctx,
    )
    second = tools.create_support_ticket(
        subject="Billing question",
        description="Need invoice copy.",
        tool_context=ctx,
    )

    assert first["status"] == "ok"
    assert first["ticket"]["ticket_id"] == "TCK-001"
    assert first["ticket"]["user_id"] == "U1001"
    assert second["status"] == "ok"
    assert second["ticket"]["ticket_id"] == "TCK-002"
    assert len(tools.TICKETS) == 2
    assert tools.EXECUTIONS == [
        ("create_support_ticket", "Late delivery"),
        ("create_support_ticket", "Billing question"),
    ]
