from __future__ import annotations

import hashlib
from datetime import datetime, timezone

from ...domain.enums import SistemaExterno, TipoOperacao
from ...domain.models import OperacaoAcesso, RecursoAcesso
from ...domain.value_objects import novo_id


def identidade_logica(pedido_id: str, tipo: TipoOperacao, recurso: RecursoAcesso, identificador_fisico: str | None = None) -> str:
    parts = [pedido_id, tipo.value, recurso.sistema.value, recurso.colaborador_id, recurso.recurso]
    if identificador_fisico:
        parts.append(identificador_fisico)
    return "operacao:" + hashlib.sha256("|".join(parts).encode()).hexdigest()


def criar_operacao(
    pedido_id: str,
    tipo: TipoOperacao,
    recurso: RecursoAcesso,
    identificador_fisico: str | None = None,
) -> OperacaoAcesso:
    identidade = identidade_logica(pedido_id, tipo, recurso, identificador_fisico)
    chave = hashlib.sha256(identidade.encode()).hexdigest()
    return OperacaoAcesso(
        operacao_id=identidade, pedido_id=pedido_id, tipo=tipo,
        sistema=recurso.sistema, recurso=recurso,
        chave_idempotencia=f"nimbus-{chave}", criada_em=datetime.now(timezone.utc),
    )
