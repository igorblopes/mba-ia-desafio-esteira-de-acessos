from __future__ import annotations

from typing import Final

from .enums import EstadoPedido, EstadoPendencia, TipoPedido
from .exceptions import TransicaoInvalida
from .models import Pedido, PendenciaBase


TRANSICOES: Final[dict[EstadoPedido, frozenset[EstadoPedido]]] = {
    EstadoPedido.RECEBIDO: frozenset({EstadoPedido.INTERPRETANDO}),
    EstadoPedido.INTERPRETANDO: frozenset({EstadoPedido.VALIDANDO, EstadoPedido.FALHOU}),
    EstadoPedido.VALIDANDO: frozenset({
        EstadoPedido.AGUARDANDO_INFORMACOES, EstadoPedido.VALIDADO, EstadoPedido.FALHOU,
    }),
    EstadoPedido.AGUARDANDO_INFORMACOES: frozenset({EstadoPedido.VALIDANDO, EstadoPedido.FALHOU}),
    EstadoPedido.VALIDADO: frozenset({
        EstadoPedido.PROVISIONANDO, EstadoPedido.REVOGANDO, EstadoPedido.AGUARDANDO_APROVACAO,
    }),
    EstadoPedido.PROVISIONANDO: frozenset({
        EstadoPedido.AGUARDANDO_APROVACAO, EstadoPedido.CONCLUIDO, EstadoPedido.FALHOU,
    }),
    EstadoPedido.AGUARDANDO_APROVACAO: frozenset({EstadoPedido.PROVISIONANDO, EstadoPedido.FALHOU}),
    EstadoPedido.REVOGANDO: frozenset({EstadoPedido.CONCLUIDO, EstadoPedido.FALHOU}),
    EstadoPedido.CONCLUIDO: frozenset(),
    EstadoPedido.FALHOU: frozenset(),
}


def transicionar(pedido: Pedido, destino: EstadoPedido) -> Pedido:
    if destino not in TRANSICOES[pedido.estado]:
        raise TransicaoInvalida(f"{pedido.estado} -> {destino} não é permitida")
    if destino == EstadoPedido.PROVISIONANDO:
        pedido.validar_para_execucao()
    if destino == EstadoPedido.REVOGANDO:
        if pedido.pedido_validado is None or pedido.pedido_validado.tipo != TipoPedido.DESLIGAMENTO:
            raise TransicaoInvalida("somente desligamento pode iniciar revogação")
        if not pedido.pedido_validado.colaborador.id or not pedido.pedido_validado.colaborador.email:
            raise TransicaoInvalida("desligamento exige identidade canônica")
    if destino == EstadoPedido.AGUARDANDO_APROVACAO:
        if not pedido.plano_acessos or not pedido.plano_acessos.sensiveis:
            raise TransicaoInvalida("aprovação sem recursos sensíveis")
    pedido.estado = destino
    return pedido


def consumir_pendencia(pendencia: PendenciaBase, pedido_id: str) -> None:
    if pendencia.pedido_id != pedido_id:
        raise TransicaoInvalida("pendência pertence a outro pedido")
    if pendencia.estado == EstadoPendencia.CONSUMIDA:
        pendencia.consumir()
    pendencia.consumir()
