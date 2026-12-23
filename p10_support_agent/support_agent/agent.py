"""Customer support agent using OpenAI via LiteLlm with lifecycle callbacks."""

import os

from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

from .callbacks import (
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
    before_agent_callback=init_session_state,
    before_model_callback=[competitor_guardrail, personalize_prompt],
    before_tool_callback=[authorize_tool_call, rate_limit_tickets, cache_lookup],
    after_tool_callback=[cache_store, count_tickets, log_tool_call],
)
