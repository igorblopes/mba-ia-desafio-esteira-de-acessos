from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, StrictBool

from ...domain.enums import EstadoAprovacao
from ...domain.models import Colaborador, PendenciaAprovacao, PlanoAcessos, RecursoAcesso


class ApprovalRequest(BaseModel):
    """Snapshot persistível da autorização submetida ao gestor."""

    model_config = ConfigDict(extra="forbid")
    aprovacao_id: str = Field(min_length=1)
    pedido_id: str = Field(min_length=1)
    pendencia_id: str = Field(min_length=1)
    colaborador_id: str = Field(min_length=1)
    time_id: str = Field(min_length=1)
    gestor: Colaborador
    recursos_sensiveis: tuple[RecursoAcesso, ...]
    plano_chaves: tuple[str, ...]
    estado: EstadoAprovacao = EstadoAprovacao.PENDENTE
    criada_em: datetime
    session_id: str | None = None
    adk_interrupt_id: str | None = None

    @classmethod
    def from_pending(
        cls,
        pending: PendenciaAprovacao,
        plano: PlanoAcessos,
        gestor: Colaborador,
        aprovacao_id: str,
        session_id: str | None = None,
    ) -> "ApprovalRequest":
        return cls(
            aprovacao_id=aprovacao_id,
            pedido_id=pending.pedido_id,
            pendencia_id=pending.pendencia_id,
            colaborador_id=plano.colaborador_id,
            time_id=gestor.time_id or "desconhecido",
            gestor=gestor,
            recursos_sensiveis=pending.recursos_sensiveis,
            plano_chaves=tuple(resource.identidade.chave for resource in plano.todos),
            criada_em=pending.criada_em,
            session_id=session_id,
            adk_interrupt_id=pending.adk_interrupt_id,
        )


class ApprovalResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pendencia_id: str = Field(min_length=1)
    aprovado: StrictBool


class ApprovalPreparation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    request: ApprovalRequest
    pending: PendenciaAprovacao
    needs_approval: bool = True
