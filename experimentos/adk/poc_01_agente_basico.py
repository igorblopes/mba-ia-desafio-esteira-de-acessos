import asyncio
import os
import time

from google.adk import Runner
from google.adk.agents import LlmAgent
from google.adk.sessions import InMemorySessionService
from google.genai import types


async def main() -> None:
    if not os.getenv("GOOGLE_API_KEY"):
        print("BLOCKED_NO_API_KEY")
        return
    model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    agent = LlmAgent(name="basic", model=model, instruction="Responda em português.")
    service = InMemorySessionService()
    runner = Runner(agent=agent, app_name="poc01", session_service=service)
    session = await service.create_session(app_name="poc01", user_id="poc")
    started = time.perf_counter()
    events = [event async for event in runner.run_async(user_id="poc", session_id=session.id, new_message=types.Content(role="user", parts=[types.Part.from_text(text="Identifique a pessoa: A Carla Mendes começa na próxima semana.")]))]
    print({"model": model, "seconds": round(time.perf_counter() - started, 3), "events": len(events), "last": events[-1].content.model_dump() if events and events[-1].content else None})


asyncio.run(main())
