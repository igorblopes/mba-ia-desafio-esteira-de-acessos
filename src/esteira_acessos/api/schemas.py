from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool

from ..domain.enums import SistemaExterno, SituacaoPublica, TipoPedido


class AbrirPedidoRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    texto: str = Field(min_length=1)


class PedidoPublico(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tipo: TipoPedido | None = None
    pessoa: str | None = None
    time: str | None = None
    cargo: str | None = None
    nivel: str | None = None


class PendenciaPublica(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pendencia_id: str
    tipo: Literal["dado_faltante", "aprovacao"]
    mensagem: str
    campo: str | None = None
    gestor: str | None = None
    recursos_sensiveis: list[str] = Field(default_factory=list)


class AcessoPublico(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sistema: SistemaExterno
    recurso: str
    colaborador_id: str | None = None
    identificador_externo: str | None = None


class AcessosPublicos(BaseModel):
    model_config = ConfigDict(extra="forbid")
    criados: list[AcessoPublico] = Field(default_factory=list)
    revogados: list[AcessoPublico] = Field(default_factory=list)


class PedidoEstadoResponse(BaseModel):
    """Contrato público: os cinco campos oficiais permanecem sempre presentes."""

    model_config = ConfigDict(extra="forbid")
    pedido_id: str
    situacao: SituacaoPublica
    pendencia: PendenciaPublica | None
    pedido: PedidoPublico | None
    acessos: AcessosPublicos


class RespostaInformacaoRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pendencia_id: str
    resposta: dict[Literal["texto"], str]


class RespostaAprovacaoRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pendencia_id: str
    resposta: dict[Literal["aprovado"], StrictBool]


class AuditoriaPublica(BaseModel):
    model_config = ConfigDict(extra="forbid")
    horario: datetime
    etapa: str
    detalhe: str
