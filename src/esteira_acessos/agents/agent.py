from __future__ import annotations

from google.adk.agents import LlmAgent
from google.genai import types

from .config import AgentSettings
from .instructions import SYSTEM_INSTRUCTION


GEMINI_OUTPUT_SCHEMA = types.Schema(
    type=types.Type.OBJECT,
    properties={
        "tipo": types.Schema(
            type=types.Type.STRING,
            enum=["admissao", "desligamento"],
            nullable=True,
        ),
        "pessoa": types.Schema(type=types.Type.STRING, nullable=True),
        "time": types.Schema(type=types.Type.STRING, nullable=True),
        "cargo": types.Schema(type=types.Type.STRING, nullable=True),
        "nivel": types.Schema(type=types.Type.STRING, nullable=True),
    },
    required=[],
)


def create_interpretation_agent(settings: AgentSettings | None = None) -> LlmAgent:
    config = settings or AgentSettings.from_environment()
    generation = types.GenerateContentConfig(
        temperature=config.temperature,
        max_output_tokens=config.max_output_tokens,
        response_mime_type="application/json",
    )
    return LlmAgent(
        name="interpretador_rh",
        description="Extrai intenção e fatos linguísticos de pedidos de RH.",
        model=config.model,
        instruction=SYSTEM_INSTRUCTION,
        output_schema=GEMINI_OUTPUT_SCHEMA,
        generate_content_config=generation,
        tools=[],
        mode="chat",
        include_contents="none",
    )
