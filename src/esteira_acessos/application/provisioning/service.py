from __future__ import annotations

from collections.abc import Mapping

from ...application.resilience import (
    ChatResilientStrategy, CloudResilientStrategy, EmailResilientStrategy,
    GitHubResilientStrategy, criar_operacao,
)
from ...domain.enums import DecisaoAprovacao, ResultadoSemantico, SistemaExterno, TipoOperacao
from ...domain.models import RecursoAcesso
from .contracts import ProvisioningInput, ProvisioningResourceResult, ProvisioningStatus, ProvisioningSystemResult


class ExecutionBarrierError(ValueError):
    pass


CONFIRMED = frozenset({ResultadoSemantico.CRIADO, ResultadoSemantico.JA_EXISTENTE})


class DeterministicProvisioningService:
    """Executa somente recursos do plano e sempre através das estratégias resilientes."""

    def __init__(self, strategies: Mapping[SistemaExterno, object] | None = None, decision_repository=None):
        self.strategies = strategies or {}
        self.decision_repository = decision_repository

    async def provisionar(self, entrada: ProvisioningInput, sistema: SistemaExterno) -> ProvisioningSystemResult:
        self._validar_barreira(entrada)
        await self._validar_decisao_persistida(entrada)
        considerados = tuple(r for r in entrada.plano.todos if r.sistema == sistema)
        elegiveis: list[RecursoAcesso] = []
        adiados: list[RecursoAcesso] = []
        recusados: list[RecursoAcesso] = []
        for recurso in considerados:
            if recurso.sensivel:
                if entrada.decisao_aprovacao is None:
                    adiados.append(recurso)
                    continue
                if entrada.decisao_aprovacao.decisao != DecisaoAprovacao.APROVADO:
                    recusados.append(recurso)
                    continue
                autorizados = {item.chave for item in entrada.decisao_aprovacao.recursos_sensiveis}
                if recurso.identidade.chave not in autorizados:
                    recusados.append(recurso)
                    continue
            elegiveis.append(recurso)
        results: list[ProvisioningResourceResult] = []
        failed: list[RecursoAcesso] = []
        unknown: list[RecursoAcesso] = []
        strategy = self.strategies.get(sistema)
        if elegiveis and strategy is None:
            raise ExecutionBarrierError(f"estratégia ausente para {sistema.value}")
        for recurso in elegiveis:
            operation = criar_operacao(entrada.pedido_id, TipoOperacao.CONCEDER, recurso)
            outcome = await self._execute(strategy, sistema, operation, entrada, recurso)
            confirmed = outcome.semantico in CONFIRMED
            ambiguous = outcome.semantico == ResultadoSemantico.RESULTADO_AMBIGUO
            if not confirmed and ambiguous:
                unknown.append(recurso)
            elif not confirmed:
                failed.append(recurso)
            results.append(ProvisioningResourceResult(
                recurso=recurso, resultado=outcome,
                estado_desejado_confirmado=confirmed,
                motivo=None if confirmed else outcome.detalhe,
            ))
        if not considerados:
            status = ProvisioningStatus.SEM_TRABALHO
        elif unknown or failed:
            status = ProvisioningStatus.PARCIAL if results else ProvisioningStatus.FALHOU
        elif adiados:
            status = ProvisioningStatus.AGUARDANDO_APROVACAO
        elif recusados:
            status = ProvisioningStatus.PARCIAL
        else:
            status = ProvisioningStatus.CONCLUIDO
        return ProvisioningSystemResult(
            pedido_id=entrada.pedido_id, sistema=sistema,
            recursos_considerados=considerados, recursos_elegiveis=tuple(elegiveis),
            resultados=tuple(results), recursos_adiados=tuple(adiados),
            recursos_recusados=tuple(recusados), operacoes_com_falha=tuple(failed),
            operacoes_desconhecidas=tuple(unknown), status=status,
        )

    @staticmethod
    def _validar_barreira(entrada: ProvisioningInput) -> None:
        if entrada.plano.pedido_id != entrada.pedido_id:
            raise ExecutionBarrierError("plano não pertence ao pedido")
        if entrada.plano.colaborador_id != entrada.pedido.colaborador.id:
            raise ExecutionBarrierError("identidade do plano diverge do pedido validado")
        if not entrada.pedido.colaborador.email:
            raise ExecutionBarrierError("pedido validado não possui e-mail corporativo")
        for recurso in entrada.plano.todos:
            if recurso.colaborador_id != entrada.pedido.colaborador.id:
                raise ExecutionBarrierError("recurso pertence a outro colaborador")

    async def _validar_decisao_persistida(self, entrada: ProvisioningInput) -> None:
        if not entrada.plano.sensiveis or entrada.decisao_aprovacao is None:
            return
        if self.decision_repository is None:
            return
        persisted = await self.decision_repository.obter(entrada.decisao_aprovacao.pendencia_id)
        if persisted is None or persisted.model_dump() != entrada.decisao_aprovacao.model_dump():
            raise ExecutionBarrierError("decisão sensível não está persistida ou diverge do registro")

    @staticmethod
    async def _execute(strategy, sistema, operation, entrada, recurso):
        collaborator = entrada.pedido.colaborador
        if sistema == SistemaExterno.EMAIL:
            return await strategy.criar(operation, collaborator)
        if sistema == SistemaExterno.GITHUB:
            return await strategy.adicionar(operation, collaborator, recurso.recurso)
        if sistema == SistemaExterno.CHAT:
            return await strategy.adicionar(operation, collaborator, recurso.recurso)
        if sistema == SistemaExterno.NUVEM:
            return await strategy.criar(operation, collaborator, recurso.recurso)
        raise ExecutionBarrierError(f"sistema sem nó determinístico: {sistema}")
