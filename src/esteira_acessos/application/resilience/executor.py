from __future__ import annotations

import asyncio
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone

from ...application.contracts import OperacaoRepository
from ...application.audit import AuditEventDraft, AuditService
from ...domain.enums import EtapaAuditoria, EstadoOperacao, EstadoTentativa, ResultadoSemantico
from ...domain.models import OperacaoAcesso, ResultadoOperacao, TentativaOperacao
from ...domain.value_objects import novo_id


@dataclass(frozen=True)
class RetryPolicy:
    """Limites explícitos: quatro chamadas totais cobrem os cenários oficiais."""

    max_attempts: int = 4
    initial_backoff_seconds: float = 0.05
    max_backoff_seconds: float = 0.5
    max_duration_seconds: float = 30.0
    retryable: frozenset[ResultadoSemantico] = field(
        default_factory=lambda: frozenset({ResultadoSemantico.FALHA_TRANSITORIA_SEM_EFEITO})
    )

    def __post_init__(self) -> None:
        if self.max_attempts < 1 or self.initial_backoff_seconds < 0 or self.max_backoff_seconds < 0 or self.max_duration_seconds <= 0:
            raise ValueError("política de retry inválida")

    def backoff(self, attempt_number: int) -> float:
        return min(self.initial_backoff_seconds * (2 ** max(0, attempt_number - 1)), self.max_backoff_seconds)


class ResilientOperationExecutor:
    def __init__(self, repository: OperacaoRepository | None = None, policy: RetryPolicy | None = None, sleep: Callable[[float], Awaitable[None]] = asyncio.sleep, audit: AuditService | None = None):
        self.repository = repository
        self.policy = policy or RetryPolicy()
        self._sleep = sleep
        self.audit = audit

    async def executar(
        self,
        operacao: OperacaoAcesso,
        tentativa: Callable[[OperacaoAcesso], Awaitable[ResultadoOperacao]],
        reconciliar: Callable[[OperacaoAcesso], Awaitable[ResultadoOperacao | None]] | None = None,
    ) -> ResultadoOperacao:
        existing = await self.repository.obter(operacao.operacao_id) if self.repository else None
        if existing and existing.estado == EstadoOperacao.CONCLUIDA and existing.resultado:
            return existing.resultado
        if existing:
            operacao = existing
        started = time.monotonic()
        for number in range(1, self.policy.max_attempts + 1):
            if time.monotonic() - started > self.policy.max_duration_seconds:
                return await self._finalizar(operacao, None, EstadoOperacao.FALHOU, "orçamento de recuperação esgotado")
            now = datetime.now(timezone.utc)
            attempt = TentativaOperacao(tentativa_id=novo_id("tentativa"), numero=number, iniciada_em=now)
            operacao.tentativas = operacao.tentativas + (attempt,)
            operacao.estado = EstadoOperacao.EM_EXECUCAO
            await self._save(operacao)
            await self._audit(operacao, "chamada_externa_iniciada", attempt)
            try:
                outcome = await tentativa(operacao)
            except Exception as exc:
                outcome = None
                detail = f"falha inesperada na tentativa: {exc}"
            else:
                detail = outcome.detalhe
            self._close_attempt(operacao, number, outcome, detail)
            await self._audit(operacao, "chamada_externa_concluida" if outcome else "chamada_externa_falhou", operacao.tentativas[-1], outcome)
            if outcome is None:
                return await self._finalizar(operacao, None, EstadoOperacao.FALHOU, detail)
            if outcome.semantico in {ResultadoSemantico.CRIADO, ResultadoSemantico.JA_EXISTENTE,
                                     ResultadoSemantico.REMOVIDO, ResultadoSemantico.JA_AUSENTE}:
                return await self._finalizar(operacao, outcome, EstadoOperacao.CONCLUIDA)
            if outcome.semantico == ResultadoSemantico.RESULTADO_AMBIGUO:
                operacao.estado = EstadoOperacao.AGUARDANDO_RECONCILIACAO
                await self._save(operacao)
                await self._audit(operacao, "reconciliacao_iniciada", operacao.tentativas[-1], outcome)
                if reconciliar:
                    resolved = await reconciliar(operacao)
                    if resolved is not None:
                        await self._audit(operacao, "reconciliacao_concluida", operacao.tentativas[-1], resolved)
                    if resolved and resolved.semantico in {ResultadoSemantico.CRIADO, ResultadoSemantico.JA_EXISTENTE,
                                                           ResultadoSemantico.REMOVIDO, ResultadoSemantico.JA_AUSENTE}:
                        return await self._finalizar(operacao, resolved, EstadoOperacao.CONCLUIDA)
                return outcome
            if outcome.semantico not in self.policy.retryable or number >= self.policy.max_attempts:
                return await self._finalizar(operacao, outcome, EstadoOperacao.FALHOU)
            operacao.estado = EstadoOperacao.AGUARDANDO_RETENTATIVA
            await self._save(operacao)
            await self._audit(operacao, "retentativa_programada", operacao.tentativas[-1])
            await self._sleep(self.policy.backoff(number))
        raise AssertionError("executor terminou sem resultado")

    async def _finalizar(self, operacao, outcome, state, detail=None):
        operacao.estado = state
        if outcome is not None:
            operacao.resultado = outcome
        elif detail:
            operacao.resultado = None
        await self._save(operacao)
        return outcome or ResultadoOperacao(
            sistema=operacao.sistema, operacao_id=operacao.operacao_id,
            recurso=operacao.recurso, semantico=ResultadoSemantico.FALHA_PERMANENTE,
            iniciou_em=datetime.now(timezone.utc), terminou_em=datetime.now(timezone.utc), detalhe=detail,
        )

    def _close_attempt(self, operacao, number, outcome, detail):
        current = operacao.tentativas[-1]
        operacao.tentativas = operacao.tentativas[:-1] + (current.model_copy(update={
            "finalizada_em": datetime.now(timezone.utc),
            "estado": EstadoTentativa.CONCLUIDA if outcome else EstadoTentativa.FALHOU,
            "resultado": outcome.semantico if outcome else ResultadoSemantico.FALHA_PERMANENTE,
            "detalhe": detail,
        }),)

    async def _save(self, operacao):
        if self.repository:
            await self.repository.salvar(operacao)

    async def _audit(self, operacao, event_type: str, attempt, outcome=None) -> None:
        if self.audit is None:
            return
        try:
            await self.audit.emit(AuditEventDraft(
                pedido_id=operacao.pedido_id, etapa=EtapaAuditoria.RECONCILIACAO if "reconcil" in event_type else EtapaAuditoria.OPERACAO,
                tipo=event_type,
                detalhe={
                    "evento": event_type,
                    "sistema": operacao.sistema.value,
                    "recurso": operacao.recurso.recurso,
                    "operacao_id": operacao.operacao_id,
                    "tentativa_id": attempt.tentativa_id,
                    "tentativa": attempt.numero,
                    "resultado": outcome.semantico.value if outcome else None,
                    "codigo_http": outcome.codigo_http if outcome else None,
                    "identificador_externo": outcome.identificador_externo if outcome else None,
                    "timeout_local": outcome.timeout_local if outcome else False,
                    "detalhe": getattr(outcome, "detalhe", None),
                },
                fonte="resilient_executor", sistema=operacao.sistema,
                operacao_id=operacao.operacao_id, tentativa_id=attempt.tentativa_id,
                tentativa=attempt.numero, resultado=getattr(outcome, "semantico", None),
            ))
        except Exception:
            return
