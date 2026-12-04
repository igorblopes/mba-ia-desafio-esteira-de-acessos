from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ...domain.models import DecisaoGestor, PedidoAdmissaoValidado, PlanoAcessos, RecursoAcesso, ResultadoOperacao
from ...domain.enums import DecisaoAprovacao, SistemaExterno


class ProvisioningStatus(StrEnum):
    CONCLUIDO = "concluido"
    SEM_TRABALHO = "sem_trabalho"
    AGUARDANDO_APROVACAO = "aguardando_aprovacao"
    PARCIAL = "parcial"
    FALHOU = "falhou"


class ProvisioningInput(BaseModel):
    """Entrada confiável produzida pela aplicação, nunca diretamente pelo agente."""

    model_config = ConfigDict(extra="forbid")
    pedido_id: str = Field(min_length=1)
    pedido: PedidoAdmissaoValidado
    plano: PlanoAcessos
    decisao_aprovacao: DecisaoGestor | None = None

    @model_validator(mode="after")
    def associacoes(self) -> "ProvisioningInput":
        if self.plano.pedido_id != self.pedido_id:
            raise ValueError("plano pertence a outro pedido")
        if self.plano.colaborador_id != self.pedido.colaborador.id:
            raise ValueError("plano pertence a outro colaborador")
        if self.decisao_aprovacao and self.decisao_aprovacao.pedido_id != self.pedido_id:
            raise ValueError("autorização pertence a outro pedido")
        return self


class ProvisioningResourceResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    recurso: RecursoAcesso
    resultado: ResultadoOperacao | None = None
    estado_desejado_confirmado: bool = False
    adiado: bool = False
    motivo: str | None = None


class ProvisioningSystemResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pedido_id: str
    sistema: SistemaExterno
    recursos_considerados: tuple[RecursoAcesso, ...] = ()
    recursos_elegiveis: tuple[RecursoAcesso, ...] = ()
    resultados: tuple[ProvisioningResourceResult, ...] = ()
    recursos_adiados: tuple[RecursoAcesso, ...] = ()
    recursos_recusados: tuple[RecursoAcesso, ...] = ()
    operacoes_com_falha: tuple[RecursoAcesso, ...] = ()
    operacoes_desconhecidas: tuple[RecursoAcesso, ...] = ()
    status: ProvisioningStatus

    @property
    def confirmado(self) -> tuple[ProvisioningResourceResult, ...]:
        return tuple(item for item in self.resultados if item.estado_desejado_confirmado)


class ProvisioningWorkflowResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pedido_id: str
    sistemas_esperados: tuple[SistemaExterno, ...]
    sistemas_resolvidos: tuple[SistemaExterno, ...]
    recursos_previstos: tuple[RecursoAcesso, ...]
    recursos_confirmados: tuple[ProvisioningResourceResult, ...]
    recursos_adiados: tuple[RecursoAcesso, ...]
    recursos_recusados: tuple[RecursoAcesso, ...]
    operacoes_com_falha: tuple[RecursoAcesso, ...]
    operacoes_desconhecidas: tuple[RecursoAcesso, ...]
    ramos_faltantes: tuple[SistemaExterno, ...] = ()
    recursos_inesperados: tuple[RecursoAcesso, ...] = ()
    fase_completa: bool = False
    admissao_elegivel_para_conclusao: bool = False
