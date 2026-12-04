from __future__ import annotations

from dataclasses import dataclass
import os


class AgentConfigurationError(RuntimeError):
    pass


@dataclass(frozen=True)
class AgentSettings:
    model: str = "gemini-3.8-flash"
    temperature: float = 0.0
    max_output_tokens: int = 256
    timeout_seconds: float = 30.0
    app_name: str = "nimbus_interpretacao"
    google_genai_use_vertexai: bool = False

    @classmethod
    def from_environment(cls) -> "AgentSettings":
        model = os.getenv("GEMINI_MODEL", cls.model).strip()
        if not model:
            raise AgentConfigurationError("GEMINI_MODEL não pode ser vazio")
        try:
            temperature = float(os.getenv("GEMINI_TEMPERATURE", "0"))
            max_tokens = int(os.getenv("GEMINI_MAX_OUTPUT_TOKENS", "256"))
            timeout = float(os.getenv("GEMINI_TIMEOUT_SECONDS", "30"))
        except ValueError as exc:
            raise AgentConfigurationError("configuração Gemini numérica inválida") from exc
        if not 0 <= temperature <= 2 or max_tokens <= 0 or timeout <= 0:
            raise AgentConfigurationError("temperatura, tokens e timeout devem ser válidos")
        use_vertex = os.getenv("GOOGLE_GENAI_USE_VERTEXAI", "FALSE").strip().upper() == "TRUE"
        return cls(model=model, temperature=temperature, max_output_tokens=max_tokens,
                   timeout_seconds=timeout, google_genai_use_vertexai=use_vertex)

    def require_credentials(self) -> None:
        if not self.google_genai_use_vertexai and not os.getenv("GOOGLE_API_KEY"):
            raise AgentConfigurationError("GOOGLE_API_KEY ausente; execução Gemini bloqueada")
