from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime, timezone
from typing import Protocol

from ..api.schemas import (
    AcessoPublico, AcessosPublicos, AuditoriaPublica, PendenciaPublica,
    PedidoEstadoResponse, PedidoPublico, RespostaAprovacao, RespostaTexto,
)
from .audit import AuditEventDraft, AuditService
from ..domain.enums import EtapaAuditoria
from ..domain.enums import EstadoPendencia
from ..domain.models import (
    EventoAuditoria, Pedido, Pendencia, PendenciaAprovacao, PendenciaDadoFaltante,
    RespostaAprovacao as DomainApproval, RespostaInformacao,
)
from ..domain.value_objects import novo_id
from .contracts import AuditoriaRepository, PedidoRepository, PendenciaRepository


class PedidoNaoEncontrado(LookupError):
    pass


class PendenciaConflito(ValueError):
    pass


class ExecucaoNaoConfigurada(RuntimeError):
    pass


class WorkflowExecutionPort(Protocol):
    async def abrir(self, pedido: Pedido) -> Pedido: ...

    async def responder(self, pedido: Pedido, pendencia: Pendencia, resposta: object) -> Pedido: ...


def _acesso_from_resource(resource) -> AcessoPublico:
    return AcessoPublico(
        sistema=resource.sistema, recurso=resource.recurso,
        colaborador_id=resource.colaborador_id,
        identificador_externo=resource.identificador_externo,
    )


def _acesso_from_result(resultado) -> AcessoPublico:
    return AcessoPublico(
        sistema=resultado.sistema,
        recurso=resultado.recurso.recurso,
        colaborador_id=resultado.recurso.colaborador_id,
        identificador_externo=resultado.identificador_externo or resultado.recurso.identificador_externo,
    )


def _pedido_publico(pedido: Pedido) -> PedidoPublico | None:
    if pedido.pedido_estruturado is None:
        return None
    return PedidoPublico.model_validate(pedido.pedido_estruturado.model_dump(mode="json"))


def _pendencia_publica(pendencia: Pendencia | None) -> PendenciaPublica | None:
    if pendencia is None or pendencia.estado != EstadoPendencia.AGUARDANDO_RESPOSTA:
        return None
    if isinstance(pendencia, PendenciaDadoFaltante):
        return PendenciaPublica(
            id=pendencia.pendencia_id, tipo="dado_faltante", mensagem=pendencia.mensagem,
            campo=pendencia.campo,
        )
    assert isinstance(pendencia, PendenciaAprovacao)
    return PendenciaPublica(
        id=pendencia.pendencia_id, tipo="aprovacao", mensagem=pendencia.mensagem,
        gestor=pendencia.gestor_nome,
        acessos_sensiveis=[_acesso_from_resource(resource) for resource in pendencia.recursos_sensiveis],
    )


def map_pedido(pedido: Pedido) -> PedidoEstadoResponse:
    return PedidoEstadoResponse(
        pedido_id=pedido.pedido_id,
        situacao=pedido.situacao,
        pendencia=_pendencia_publica(pedido.pendencia),
        pedido=_pedido_publico(pedido),
        acessos=AcessosPublicos(
            criados=[_acesso_from_result(result) for result in pedido.acessos_criados],
            revogados=[_acesso_from_result(result) for result in pedido.acessos_revogados],
        ),
    )


def map_trilha(eventos: Sequence[EventoAuditoria]) -> list[AuditoriaPublica]:
    return [AuditoriaPublica(horario=e.ocorrido_em, etapa=e.etapa.value, detalhe=e.detalhe) for e in eventos]


class HttpWorkflowService:
    """Casos de uso HTTP; não contém política nem execução de sistemas externos."""

    def __init__(
        self,
        pedidos: PedidoRepository,
        pendencias: PendenciaRepository,
        auditoria: AuditoriaRepository,
        executor: WorkflowExecutionPort | None = None,
        audit: AuditService | None = None,
    ):
        self.pedidos = pedidos
        self.pendencias = pendencias
        self.auditoria = auditoria
        self.executor = executor
        self.audit = audit

    async def abrir_pedido(self, texto: str) -> PedidoEstadoResponse:
        if self.executor is None:
            raise ExecucaoNaoConfigurada("executor do workflow ainda não foi configurado")
        now = datetime.now(timezone.utc)
        pedido = Pedido(
            pedido_id=novo_id("pedido"), texto_original=texto,
            criado_em=now, atualizado_em=now,
        )
        await self.pedidos.salvar(pedido)
        result = await self.executor.abrir(pedido)
        if result.pendencia is not None:
            await self._audit(
                result.pedido_id,
                "aprovacao_solicitada" if result.pendencia.__class__.__name__ == "PendenciaAprovacao" else "esclarecimento_solicitado",
                EtapaAuditoria.APROVACAO if result.pendencia.__class__.__name__ == "PendenciaAprovacao" else EtapaAuditoria.PENDENCIA,
                {"pendencia_id": result.pendencia.pendencia_id, "mensagem": result.pendencia.mensagem},
                pendencia_id=result.pendencia.pendencia_id,
            )
        return map_pedido(result)

    async def responder_pendencia(
        self, pedido_id: str, pendencia_id: str, resposta: RespostaTexto | RespostaAprovacao,
    ) -> PedidoEstadoResponse:
        pedido = await self.pedidos.obter(pedido_id)
        if pedido is None:
            raise PedidoNaoEncontrado(pedido_id)
        pendencia = await self.pendencias.obter_ativa(pedido_id)
        if pendencia is None or pendencia.pendencia_id != pendencia_id:
            await self._audit(
                pedido_id, "resposta_repetida_rejeitada", EtapaAuditoria.PENDENCIA,
                {"pendencia_id": pendencia_id}, pendencia_id=pendencia_id,
            )
            raise PendenciaConflito("pendência inexistente, consumida ou pertencente a outro pedido")
        if self.executor is None:
            raise ExecucaoNaoConfigurada("executor do workflow ainda não foi configurado")

        now = datetime.now(timezone.utc)
        await self._audit(
            pedido_id, "resposta_rh_recebida", EtapaAuditoria.PENDENCIA,
            resposta.model_dump(mode="json"), pendencia_id=pendencia_id,
        )
        if isinstance(pendencia, PendenciaDadoFaltante):
            if not isinstance(resposta, RespostaTexto):
                raise PendenciaConflito("pendência de dados exige resposta textual")
            domain_response = RespostaInformacao(
                pendencia_id=pendencia_id, texto=resposta.texto, recebida_em=now,
            )
            if not await self.pendencias.consumir_atomica(pendencia_id, domain_response):
                raise PendenciaConflito("pendência já consumida")
        elif isinstance(pendencia, PendenciaAprovacao):
            if not isinstance(resposta, RespostaAprovacao):
                raise PendenciaConflito("pendência de aprovação exige booleano explícito")
            domain_response = DomainApproval(
                pendencia_id=pendencia_id, aprovado=resposta.aprovado, recebida_em=now,
            )
            consume = getattr(self.pendencias, "consumir_aprovacao_atomica", None)
            if consume is None or await consume(pedido_id, domain_response) is None:
                raise PendenciaConflito("pendência já consumida")
        else:
            raise PendenciaConflito("tipo de pendência incompatível")

        await self._audit(
            pedido_id, "pendencia_consumida", EtapaAuditoria.PENDENCIA,
            {"pendencia_id": pendencia_id}, pendencia_id=pendencia_id,
        )
        result = await self.executor.responder(pedido, pendencia, domain_response)
        if isinstance(resposta, RespostaAprovacao):
            await self._audit(
                pedido_id, "decisao_gestor_registrada", EtapaAuditoria.APROVACAO,
                {"aprovado": resposta.aprovado}, pendencia_id=pendencia_id,
            )
        return map_pedido(result)

    async def consultar_pedido(self, pedido_id: str) -> PedidoEstadoResponse:
        pedido = await self.pedidos.obter(pedido_id)
        if pedido is None:
            raise PedidoNaoEncontrado(pedido_id)
        return map_pedido(pedido)

    async def consultar_trilha(self, pedido_id: str) -> list[AuditoriaPublica]:
        if await self.pedidos.obter(pedido_id) is None:
            raise PedidoNaoEncontrado(pedido_id)
        return map_trilha(await self.auditoria.listar_por_pedido(pedido_id))

    async def _audit(self, pedido_id: str, event_type: str, etapa: EtapaAuditoria, detail: object, **kwargs) -> None:
        if self.audit is None:
            return
        try:
            await self.audit.emit(AuditEventDraft(
                pedido_id=pedido_id, etapa=etapa, tipo=event_type, detalhe=detail,
                fonte="http_workflow", **kwargs,
            ))
        except Exception:
            return


__all__ = [
    "ExecucaoNaoConfigurada", "HttpWorkflowService", "PendenciaConflito",
    "PedidoNaoEncontrado", "WorkflowExecutionPort", "map_pedido", "map_trilha",
]
