from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, model_validator

from ..domain.enums import SistemaExterno, SituacaoPublica, TipoPedido


class AbrirPedidoRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    texto: str = Field(min_length=1)

    @model_validator(mode="after")
    def texto_nao_vazio(self) -> "AbrirPedidoRequest":
        if not self.texto.strip():
            raise ValueError("texto não pode ser vazio")
        return self


class PedidoPublico(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tipo: TipoPedido | None = None
    pessoa: str | None = None
    time: str | None = None
    cargo: str | None = None
    nivel: str | None = None


class AcessoPublico(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sistema: SistemaExterno
    recurso: str
    colaborador_id: str | None = None
    identificador_externo: str | None = None


class PendenciaPublica(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    tipo: Literal["dado_faltante", "aprovacao"]
    mensagem: str
    campo: str | None = None
    gestor: str | None = None
    acessos_sensiveis: list[AcessoPublico] = Field(default_factory=list)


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


class RespostaTexto(BaseModel):
    model_config = ConfigDict(extra="forbid")
    texto: str = Field(min_length=1)

    @model_validator(mode="after")
    def texto_nao_vazio(self) -> "RespostaTexto":
        if not self.texto.strip():
            raise ValueError("texto não pode ser vazio")
        return self


class RespostaAprovacao(BaseModel):
    model_config = ConfigDict(extra="forbid")
    aprovado: StrictBool


class RespostaPedidoRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pendencia_id: str = Field(min_length=1)
    resposta: RespostaTexto | RespostaAprovacao

    @model_validator(mode="after")
    def resposta_unica(self) -> "RespostaPedidoRequest":
        return self


class AuditoriaPublica(BaseModel):
    model_config = ConfigDict(extra="forbid")
    horario: datetime
    etapa: str
    detalhe: str
