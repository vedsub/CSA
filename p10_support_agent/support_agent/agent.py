"""Baseline customer support agent using OpenAI via LiteLlm (no callbacks yet)."""

import os

from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

from .prompts import INSTRUCTION
from .tools import create_support_ticket, get_account_info, get_order_status

root_agent = Agent(
    name="support_agent",
    model=LiteLlm(model=os.getenv("OPENAI_MODEL", "openai/gpt-4o-mini")),
    description="Customer support agent for order status, account info, and support tickets.",
    instruction=INSTRUCTION,
    tools=[
        get_order_status,
        get_account_info,
        create_support_ticket,
    ],
)
