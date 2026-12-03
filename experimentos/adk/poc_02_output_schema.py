import asyncio
import os
from typing import Literal

from pydantic import BaseModel
from google.adk import Runner
from google.adk.agents import LlmAgent
from google.adk.sessions import InMemorySessionService
from google.genai import types


class Pedido(BaseModel):
    tipo: Literal["admissao", "desligamento"] | None = None
    pessoa: str | None = None
    time: str | None = None
    cargo: str | None = None
    nivel: Literal["junior", "pleno", "senior"] | None = None


async def main() -> None:
    if not os.getenv("GOOGLE_API_KEY"):
        print("BLOCKED_NO_API_KEY")
        return
    agent = LlmAgent(name="extractor", model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"), output_schema=Pedido, instruction="Extraia somente dados presentes; use null para ausentes.")
    service = InMemorySessionService()
    runner = Runner(agent=agent, app_name="poc02", session_service=service)
    session = await service.create_session(app_name="poc02", user_id="poc")
    for text in ["Admissão da Carla Mendes, engenheira de software plena no time de Risco.", "Admissão do Rodrigo Salles como analista de produto pleno.", "Desligamento do Marcos Vieira."]:
        events = [event async for event in runner.run_async(user_id="poc", session_id=session.id, new_message=types.Content(role="user", parts=[types.Part.from_text(text=text)]))]
        print({"input": text, "outputs": [event.output for event in events if event.output is not None]})


asyncio.run(main())
