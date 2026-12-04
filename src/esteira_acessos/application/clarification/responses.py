from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from ...agents.schemas import InterpretationContext, InterpretationRequest
from ...domain.models import Pendencia, PedidoInterpretado
from ...domain.value_objects import PendenciaId
from ...application.contracts import PendenciaRepository


class RespostaPendencia(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pendencia_id: PendenciaId
    texto: str = Field(min_length=1)


class RespostaIncompativel(ValueError):
    pass


def combinar_pedido(
    anterior: PedidoInterpretado,
    complemento: PedidoInterpretado,
    campo: str,
) -> PedidoInterpretado:
    if campo not in {"tipo", "pessoa", "time", "cargo", "nivel"}:
        raise RespostaIncompativel("campo de pendência não é atualizável")
    novo_valor = getattr(complemento, campo)
    if novo_valor is None:
        return anterior
    if campo in {"tipo", "pessoa"} and getattr(anterior, campo) not in (None, novo_valor):
        raise RespostaIncompativel(f"resposta contradiz o campo confirmado: {campo}")
    return anterior.model_copy(update={campo: novo_valor})


async def processar_resposta(
    resposta: RespostaPendencia,
    pedido_id: str,
    pendencias: PendenciaRepository,
    interpretar,
    pedido_anterior: PedidoInterpretado,
) -> PedidoInterpretado:
    pendencia = await pendencias.obter_ativa(pedido_id)
    if pendencia is None or pendencia.pendencia_id != resposta.pendencia_id:
        raise RespostaIncompativel("não há pendência ativa correspondente")
    if not hasattr(pendencia, "campo"):
        raise RespostaIncompativel("tipo de pendência incompatível")
    accepted = await pendencias.consumir_atomica(resposta.pendencia_id, resposta)
    if not accepted:
        raise RespostaIncompativel("resposta já consumida ou pendência incompatível")
    interpreted = await interpretar(InterpretationRequest(
        pedido_id=pedido_id, texto=resposta.texto, modalidade="complementar",
        contexto=InterpretationContext(pedido_anterior=pedido_anterior,
                                       campo_solicitado=pendencia.campo),
    ))
    return combinar_pedido(pedido_anterior, interpreted.pedido, pendencia.campo)
