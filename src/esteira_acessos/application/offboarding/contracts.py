from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ...domain.models import PedidoDesligamentoValidado, RecursoAcesso, ResultadoOperacao
from ...domain.enums import SistemaExterno


class RevocationStatus(StrEnum):
    CONCLUIDO = "concluido"
    SEM_ACESSO = "sem_acesso"
    PARCIAL = "parcial"
    FALHOU = "falhou"


class RevocationCatalog(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    times_github: tuple[str, ...] = ()
    canais_chat: tuple[str, ...] = ()
    politica_hash: str | None = None


class OffboardingInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pedido_id: str = Field(min_length=1)
    pedido: PedidoDesligamentoValidado
    catalogo: RevocationCatalog

    @model_validator(mode="after")
    def identidade_estavel(self) -> "OffboardingInput":
        if not self.pedido.colaborador.id or not self.pedido.colaborador.email:
            raise ValueError("desligamento exige identidade canônica e e-mail")
        return self


class RevocationResourceResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    recurso: RecursoAcesso
    resultado: ResultadoOperacao | None = None
    confirmado_ausente: bool = False
    motivo: str | None = None


class RevocationSystemResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pedido_id: str
    sistema: SistemaExterno
    descobertos: tuple[RecursoAcesso, ...] = ()
    resultados: tuple[RevocationResourceResult, ...] = ()
    falha_descoberta: str | None = None
    residuais: tuple[RecursoAcesso, ...] = ()
    status: RevocationStatus

    @property
    def confirmados(self) -> tuple[RevocationResourceResult, ...]:
        return tuple(item for item in self.resultados if item.confirmado_ausente)


class OffboardingWorkflowResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pedido_id: str
    sistemas_esperados: tuple[SistemaExterno, ...]
    sistemas_resolvidos: tuple[SistemaExterno, ...]
    acessos_descobertos: tuple[RecursoAcesso, ...] = ()
    acessos_revogados: tuple[RevocationResourceResult, ...] = ()
    acessos_residuais: tuple[RecursoAcesso, ...] = ()
    falhas: tuple[str, ...] = ()
    ramos_faltantes: tuple[SistemaExterno, ...] = ()
    completo: bool = False
