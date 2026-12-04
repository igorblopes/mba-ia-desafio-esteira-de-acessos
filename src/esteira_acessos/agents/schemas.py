from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from ..domain.models import PedidoInterpretado


class InterpretationContext(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pedido_anterior: PedidoInterpretado | None = None
    campo_solicitado: Literal["tipo", "pessoa", "time", "cargo", "nivel"] | None = None
    valor_anterior: str | None = None
    motivo: str | None = None


class InterpretationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pedido_id: str | None = None
    texto: str = Field(min_length=1)
    modalidade: Literal["inicial", "complementar"] = "inicial"
    contexto: InterpretationContext | None = None
    user_id: str = "rh"
    session_id: str | None = None


class InterpretationMetrics(BaseModel):
    model_config = ConfigDict(extra="forbid")
    model: str
    session_id: str
    event_count: int = Field(ge=0)
    latency_ms: float = Field(ge=0)
    output_tokens: int | None = Field(default=None, ge=0)


class InterpretationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pedido: PedidoInterpretado
    metrics: InterpretationMetrics


__all__ = [
    "InterpretationContext",
    "InterpretationMetrics",
    "InterpretationRequest",
    "InterpretationResult",
    "PedidoInterpretado",
]

__all__ = ["PedidoInterpretado"]
