from __future__ import annotations

from datetime import datetime, timezone

from ...domain.models import PendenciaDadoFaltante, ProblemaValidacao
from ...domain.value_objects import novo_id


def construir_pergunta(problemas: tuple[ProblemaValidacao, ...], pessoa: str | None = None) -> str:
    problemas = tuple(p for p in problemas if p.tipo.value != "falha_tecnica")
    if not problemas:
        raise ValueError("falha técnica não gera pergunta ao RH")
    first = problemas[0]
    if first.campo == "tipo":
        return "O pedido é de admissão ou desligamento?"
    if first.tipo.value == "entidade_inexistente":
        return f"{first.mensagem}\nQual é o valor correto?"
    if len(problemas) == 1:
        alvo = pessoa or "a pessoa"
        labels = {"pessoa": "o nome da pessoa", "time": f"o time de {alvo}",
                  "cargo": f"o cargo de {alvo}", "nivel": f"o nível de {alvo}"}
        return f"Qual é {labels.get(first.campo, first.campo)}?"
    campos = ", ".join(p.campo for p in problemas)
    return f"Informe os seguintes dados: {campos}."


def criar_pendencia(
    pedido_id: str,
    problemas: tuple[ProblemaValidacao, ...],
    pessoa: str | None = None,
    adk_interrupt_id: str | None = None,
) -> PendenciaDadoFaltante:
    if not problemas:
        raise ValueError("pendência exige ao menos um problema")
    return PendenciaDadoFaltante(
        pendencia_id=novo_id("pendencia"), pedido_id=pedido_id,
        mensagem=construir_pergunta(problemas, pessoa),
        campo=problemas[0].campo, criada_em=datetime.now(timezone.utc),
        adk_interrupt_id=adk_interrupt_id,
    )
