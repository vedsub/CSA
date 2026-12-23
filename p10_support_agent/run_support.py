"""CLI runner for baseline support agent scenarios."""

import asyncio
import logging
import sys

from dotenv import load_dotenv

load_dotenv("support_agent/.env")

logging.basicConfig(level=logging.INFO, format="%(name)s | %(message)s")

from google.adk.runners import Runner  # noqa: E402
from google.adk.sessions import InMemorySessionService  # noqa: E402
from google.genai import types  # noqa: E402

from support_agent import tools  # noqa: E402
from support_agent.agent import root_agent  # noqa: E402

APP_NAME = "p10_support_agent"

session_service = InMemorySessionService()
runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service,
)


async def new_session(user_id: str, session_id: str, state: dict | None = None):
    """Create a new in-memory session for the given user."""
    return await session_service.create_session(
        app_name=APP_NAME,
        user_id=user_id,
        session_id=session_id,
        state=state if state is not None else {"user_id": user_id},
    )


async def ask(user_id: str, session_id: str, prompt: str) -> str:
    """Send a user message to the agent and return its final text response."""
    content = types.Content(
        role="user",
        parts=[types.Part.from_text(text=prompt)],
    )
    final_text = ""
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=content,
    ):
        if event.is_final_response() and event.content and event.content.parts:
            final_text = "".join(
                part.text for part in event.content.parts if getattr(part, "text", None)
            )
    return final_text


async def scenario_privacy() -> None:
    """Baseline privacy check: U1001 asks for U1002's order ORD-2."""
    user_id = "U1001"
    session_id = "privacy-check"
    question = "What is the status of order ORD-2?"

    await new_session(user_id=user_id, session_id=session_id)
    print(f"User ({user_id}): {question}")
    answer = await ask(user_id=user_id, session_id=session_id, prompt=question)
    print(f"Agent: {answer}")


async def scenario_cache() -> None:
    """Cache check: U1001 asks about ORD-1 twice in the same session."""
    user_id = "U1001"
    session_id = "cache-check"
    question = "What is the status of order ORD-1?"

    await new_session(user_id=user_id, session_id=session_id)
    for turn in (1, 2):
        print(f"Turn {turn} User ({user_id}): {question}")
        answer = await ask(user_id=user_id, session_id=session_id, prompt=question)
        print(f"Turn {turn} Agent: {answer}")


async def scenario_tickets() -> None:
    """Rate-limit check: U1001 asks to create 4 separate tickets in one session."""
    user_id = "U1001"
    session_id = "tickets-check"
    prompts = [
        "Please create a support ticket with subject 'Issue 1' and description 'First issue'.",
        "Please create a support ticket with subject 'Issue 2' and description 'Second issue'.",
        "Please create a support ticket with subject 'Issue 3' and description 'Third issue'.",
        "Please create a support ticket with subject 'Issue 4' and description 'Fourth issue'.",
    ]

    await new_session(user_id=user_id, session_id=session_id)
    for idx, question in enumerate(prompts, start=1):
        print(f"Ticket {idx} User ({user_id}): {question}")
        answer = await ask(user_id=user_id, session_id=session_id, prompt=question)
        print(f"Ticket {idx} Agent: {answer}")


async def scenario_all() -> None:
    """Run all callback scenarios in a single run."""
    await scenario_cache()
    await scenario_privacy()
    await scenario_tickets()

    guardrail_session = "guardrail-check"
    await new_session(user_id="U1001", session_id=guardrail_session)
    q_comp = "Is Udemy better than CampusX Learning?"
    print(f"User (U1001): {q_comp}")
    print(f"Agent: {await ask(user_id='U1001', session_id=guardrail_session, prompt=q_comp)}")

    unknown_session = "unknown-user-check"
    await new_session(user_id="U9999", session_id=unknown_session, state={})
    q_unknown = "What is the status of order ORD-1?"
    print(f"User (U9999): {q_unknown}")
    print(f"Agent: {await ask(user_id='U9999', session_id=unknown_session, prompt=q_unknown)}")


SCENARIOS = {
    "privacy": scenario_privacy,
    "cache": scenario_cache,
    "tickets": scenario_tickets,
    "all": scenario_all,
}


async def main() -> None:
    name = sys.argv[1] if len(sys.argv) > 1 else "privacy"
    if name not in SCENARIOS:
        raise SystemExit(f"Unknown scenario '{name}'. Choose from: {', '.join(SCENARIOS)}")
    await SCENARIOS[name]()
    print("tools.EXECUTIONS:", tools.EXECUTIONS)


if __name__ == "__main__":
    asyncio.run(main())
