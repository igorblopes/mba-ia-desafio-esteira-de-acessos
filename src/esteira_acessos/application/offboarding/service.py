from __future__ import annotations

import asyncio
from collections.abc import Mapping

from ...application.resilience import criar_operacao
from ...domain.enums import ResultadoSemantico, SistemaExterno, TipoOperacao
from ...domain.models import Colaborador, PedidoDesligamentoValidado, RecursoAcesso, ResultadoOperacao
from ...domain.policy_engine import PolicyEngine
from ...application.resilience import (
    ChatResilientStrategy, CloudResilientStrategy, EmailResilientStrategy,
    GitHubResilientStrategy,
)
from .contracts import (
    OffboardingInput, OffboardingWorkflowResult, RevocationCatalog,
    RevocationResourceResult, RevocationStatus, RevocationSystemResult,
)


CONFIRMED_ABSENCE = frozenset({ResultadoSemantico.REMOVIDO, ResultadoSemantico.JA_AUSENTE})
SYSTEMS = tuple(SistemaExterno)


class OffboardingValidationError(ValueError):
    pass


class OffboardingService:
    """Descobre e remove somente acessos do colaborador validado."""

    def __init__(self, adapters: Mapping[SistemaExterno, object], strategies: Mapping[SistemaExterno, object]):
        self.adapters = adapters
        self.strategies = strategies

    @staticmethod
    def construir_catalogo(engine: PolicyEngine, policy_hash: str | None = None) -> RevocationCatalog:
        resources = engine.catalogo_recursos()
        return RevocationCatalog(
            times_github=tuple(dict.fromkeys(r.recurso for r in resources if r.sistema == SistemaExterno.GITHUB)),
            canais_chat=tuple(dict.fromkeys(r.recurso for r in resources if r.sistema == SistemaExterno.CHAT)),
            politica_hash=policy_hash,
        )

    async def revogar_sistema(self, entrada: OffboardingInput, sistema: SistemaExterno) -> RevocationSystemResult:
        self._validar_alvo(entrada.pedido)
        try:
            discovered = await self._discover(entrada, sistema)
        except Exception as exc:
            return RevocationSystemResult(
                pedido_id=entrada.pedido_id, sistema=sistema, falha_descoberta=str(exc),
                status=RevocationStatus.FALHOU,
            )
        results: list[RevocationResourceResult] = []
        for resource in discovered:
            operation = criar_operacao(
                entrada.pedido_id, TipoOperacao.REVOGAR, resource,
                identificador_fisico=resource.identificador_externo,
            )
            try:
                outcome = await self._remove(entrada.pedido.colaborador, sistema, resource, operation)
            except Exception as exc:
                outcome = None
                reason = str(exc)
            else:
                reason = outcome.detalhe if outcome else None
            results.append(RevocationResourceResult(
                recurso=resource, resultado=outcome,
                confirmado_ausente=outcome is not None and outcome.semantico in CONFIRMED_ABSENCE,
                motivo=reason,
            ))
        try:
            residuals = await self._verify_absence(entrada, sistema)
        except Exception as exc:
            return RevocationSystemResult(
                pedido_id=entrada.pedido_id, sistema=sistema,
                descobertos=tuple(discovered), resultados=tuple(results),
                falha_descoberta=f"falha ao confirmar ausência: {exc}",
                status=RevocationStatus.FALHOU,
            )
        has_failure = any(not item.confirmado_ausente for item in results)
        if residuals or has_failure:
            status = RevocationStatus.PARCIAL if results else RevocationStatus.FALHOU
        else:
            status = RevocationStatus.SEM_ACESSO if not discovered else RevocationStatus.CONCLUIDO
        return RevocationSystemResult(
            pedido_id=entrada.pedido_id, sistema=sistema, descobertos=tuple(discovered),
            resultados=tuple(results), residuais=tuple(residuals), status=status,
        )

    async def revogar_todos(self, entrada: OffboardingInput) -> OffboardingWorkflowResult:
        branch_results = await asyncio.gather(
            *(self.revogar_sistema(entrada, system) for system in SYSTEMS),
        )
        results = {result.sistema: result for result in branch_results}
        resolved = tuple(system for system in SYSTEMS if system in results)
        discovered = tuple(item for result in results.values() for item in result.descobertos)
        revoked = tuple(item for result in results.values() for item in result.resultados)
        residuals = tuple(item for result in results.values() for item in result.residuais)
        failures = tuple(
            message for result in results.values()
            for message in ([result.falha_descoberta] if result.falha_descoberta else [])
            + [item.motivo or "revogação não confirmada" for item in result.resultados if not item.confirmado_ausente]
        )
        complete = len(resolved) == len(SYSTEMS) and not residuals and not failures
        return OffboardingWorkflowResult(
            pedido_id=entrada.pedido_id, sistemas_esperados=SYSTEMS, sistemas_resolvidos=resolved,
            acessos_descobertos=discovered, acessos_revogados=revoked,
            acessos_residuais=residuals, falhas=failures, completo=complete,
        )

    async def _discover(self, entrada: OffboardingInput, sistema: SistemaExterno) -> tuple[RecursoAcesso, ...]:
        collaborator = entrada.pedido.colaborador
        email = str(collaborator.email)
        adapter = self.adapters[sistema]
        if sistema == SistemaExterno.EMAIL:
            accounts = await adapter.listar_contas()
            return tuple(RecursoAcesso(sistema=sistema, recurso="conta", colaborador_id=collaborator.id, identificador_externo=email) for item in accounts if str(item.email) == email)
        if sistema == SistemaExterno.GITHUB:
            values = []
            for team in entrada.catalogo.times_github:
                members = await adapter.listar_membros(team)
                if any(str(item.email) == email for item in members):
                    values.append(RecursoAcesso(sistema=sistema, recurso=team, colaborador_id=collaborator.id, identificador_externo=email))
            return tuple(values)
        if sistema == SistemaExterno.CHAT:
            values = []
            for channel in entrada.catalogo.canais_chat:
                members = await adapter.listar_membros(channel)
                if any(str(item.email) == email for item in members):
                    values.append(RecursoAcesso(sistema=sistema, recurso=channel, colaborador_id=collaborator.id, identificador_externo=email))
            return tuple(values)
        assignments = await adapter.listar_atribuicoes(collaborator)
        return tuple(
            item.recurso.model_copy(update={"colaborador_id": collaborator.id})
            for item in assignments
            if item.recurso.identificador_externo and item.identificador_externo
            and item.recurso.colaborador_id == collaborator.id
        )

    async def _remove(self, collaborator: Colaborador, sistema: SistemaExterno, resource: RecursoAcesso, operation):
        strategy = self.strategies[sistema]
        if sistema == SistemaExterno.EMAIL:
            return await strategy.remover(operation, str(collaborator.email))
        if sistema == SistemaExterno.GITHUB:
            return await strategy.remover(operation, collaborator, resource.recurso)
        if sistema == SistemaExterno.CHAT:
            return await strategy.remover(operation, collaborator, resource.recurso)
        return await strategy.remover(operation, resource.identificador_externo, collaborator)

    async def _verify_absence(self, entrada: OffboardingInput, sistema: SistemaExterno) -> tuple[RecursoAcesso, ...]:
        return await self._discover(entrada, sistema)

    @staticmethod
    def _validar_alvo(pedido: PedidoDesligamentoValidado) -> None:
        if not pedido.colaborador.id or not pedido.colaborador.email:
            raise OffboardingValidationError("colaborador não possui identidade canônica")
