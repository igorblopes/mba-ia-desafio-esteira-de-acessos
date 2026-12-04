from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from ..domain.enums import EtapaAuditoria, ResultadoSemantico, SistemaExterno
from ..domain.models import EventoAuditoria
from ..domain.value_objects import novo_id


_SENSITIVE = re.compile(
    r"(?i)(google_api_key|api[_-]?key|authorization|bearer|access[_-]?token|refresh[_-]?token|password)"
    r"\s*[:=]\s*((?:Bearer\s+)?[^,;}\]]+)",
)
_BEARER = re.compile(r"(?i)\bBearer\s+[^,;\s}\]]+")


def sanitizar_detalhe(value: Any) -> str:
    """Serializa detalhes sem permitir credenciais ou tokens na trilha."""
    if isinstance(value, str):
        text = value
    else:
        try:
            import json
            text = json.dumps(value, ensure_ascii=False, default=str, sort_keys=True)
        except Exception:
            text = str(value)
    text = _SENSITIVE.sub(lambda match: f"{match.group(1)}=[REDACTED]", text)
    return _BEARER.sub("Bearer [REDACTED]", text)


@dataclass(frozen=True)
class AuditEventDraft:
    pedido_id: str
    etapa: EtapaAuditoria
    tipo: str
    detalhe: Any
    fonte: str = "dominio"
    ocorrido_em: datetime | None = None
    session_id: str | None = None
    execution_id: str | None = None
    invocation_id: str | None = None
    correlation_id: str | None = None
    causation_id: str | None = None
    node_id: str | None = None
    branch_id: str | None = None
    pendencia_id: str | None = None
    sistema: SistemaExterno | None = None
    operacao_id: str | None = None
    tentativa_id: str | None = None
    tentativa: int | None = None
    resultado: ResultadoSemantico | None = None


class AuditService:
    """Emite fatos append-only e delega sequência/concorrência ao repositório."""

    def __init__(self, repository):
        self.repository = repository

    async def emit(self, draft: AuditEventDraft) -> EventoAuditoria:
        event = EventoAuditoria(
            evento_id=novo_id("evento"), pedido_id=draft.pedido_id,
            ocorrido_em=draft.ocorrido_em or datetime.now(timezone.utc), sequencia=0,
            etapa=draft.etapa, tipo=draft.tipo, detalhe=sanitizar_detalhe(draft.detalhe),
            fonte=draft.fonte, session_id=draft.session_id, execution_id=draft.execution_id,
            invocation_id=draft.invocation_id, correlation_id=draft.correlation_id,
            causation_id=draft.causation_id, node_id=draft.node_id, branch_id=draft.branch_id,
            pendencia_id=draft.pendencia_id, sistema=draft.sistema, operacao_id=draft.operacao_id,
            tentativa_id=draft.tentativa_id, tentativa=draft.tentativa, resultado=draft.resultado,
        )
        register = getattr(self.repository, "registrar_novo", None)
        if register is not None:
            return await register(event)
        await self.repository.registrar(event)
        return event


__all__ = ["AuditEventDraft", "AuditService", "sanitizar_detalhe"]
