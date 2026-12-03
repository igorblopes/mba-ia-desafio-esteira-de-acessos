from __future__ import annotations

import re
import unicodedata
from typing import Annotated
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

PedidoId = Annotated[str, StringConstraints(min_length=1, max_length=100)]
SessionId = Annotated[str, StringConstraints(min_length=1, max_length=200)]
PendenciaId = Annotated[str, StringConstraints(min_length=1, max_length=100)]
OperacaoId = Annotated[str, StringConstraints(min_length=1, max_length=100)]
TentativaId = Annotated[str, StringConstraints(min_length=1, max_length=100)]
EventoId = Annotated[str, StringConstraints(min_length=1, max_length=100)]
ChaveIdempotencia = Annotated[str, StringConstraints(min_length=1, max_length=255)]
Email = Annotated[str, StringConstraints(min_length=3, max_length=320)]


def novo_id(prefixo: str) -> str:
    return f"{prefixo}_{uuid4().hex}"


class EmailCorporativo(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    valor: Email

    @field_validator("valor")
    @classmethod
    def validar_formato(cls, valor: str) -> str:
        if not re.fullmatch(r"[a-z0-9]+(?:\.[a-z0-9]+)+@nimbus\.dev", valor):
            raise ValueError("e-mail corporativo inválido")
        return valor

    def __str__(self) -> str:
        return self.valor

    @classmethod
    def a_partir_do_nome(cls, nome: str) -> "EmailCorporativo":
        partes = [p for p in _sem_acento(nome).lower().split() if p]
        if len(partes) < 2:
            raise ValueError("nome precisa conter primeiro nome e sobrenome")
        return cls(valor=f"{partes[0]}.{partes[-1]}@nimbus.dev")


def _sem_acento(valor: str) -> str:
    normalizado = unicodedata.normalize("NFKD", valor)
    return "".join(c for c in normalizado if not unicodedata.combining(c))


class IdentidadeAcesso(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    sistema: str
    recurso: str
    colaborador_id: str

    @field_validator("sistema", "recurso", "colaborador_id")
    @classmethod
    def nao_vazio(cls, valor: str) -> str:
        if not valor.strip():
            raise ValueError("identidade de acesso não pode ser vazia")
        return valor

    @property
    def chave(self) -> str:
        return f"{self.sistema}:{self.colaborador_id}:{self.recurso}"


class ReferenciaExterna(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    sistema: str
    identificador: str

