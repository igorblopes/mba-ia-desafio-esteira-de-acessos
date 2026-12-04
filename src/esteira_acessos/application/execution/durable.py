from __future__ import annotations

from datetime import datetime, timezone

from ...domain.enums import EstadoExecucaoWorkflow
from ...domain.models import ReferenciaExecucaoWorkflow
from ...infrastructure.persistence.repositories import WorkflowExecutionSqliteRepository


class ExecutionCorrelationError(ValueError):
    pass


class DurableExecutionService:
    """Mantém o checkpoint mínimo necessário para reconstruir a execução ADK."""

    def __init__(self, repository: WorkflowExecutionSqliteRepository):
        self.repository = repository

    async def register(
        self,
        *,
        pedido_id: str,
        app_name: str,
        user_id: str,
        session_id: str,
        workflow_name: str,
        node_name: str | None = None,
    ) -> ReferenciaExecucaoWorkflow:
        existing = await self.repository.obter_por_pedido(pedido_id)
        if existing is not None and existing.session_id != session_id:
            raise ExecutionCorrelationError("pedido já possui outra sessão de workflow")
        reference = ReferenciaExecucaoWorkflow(
            pedido_id=pedido_id,
            app_name=app_name,
            user_id=user_id,
            session_id=session_id,
            workflow_name=workflow_name,
            estado=existing.estado if existing else EstadoExecucaoWorkflow.EXECUTANDO,
            interrupt_id=existing.interrupt_id if existing else None,
            invocation_id=existing.invocation_id if existing else None,
            node_name=node_name or (existing.node_name if existing else None),
            atualizado_em=datetime.now(timezone.utc),
        )
        await self.repository.salvar(reference)
        return reference

    async def suspend(
        self, pedido_id: str, *, interrupt_id: str, invocation_id: str | None, node_name: str,
    ) -> ReferenciaExecucaoWorkflow:
        reference = await self._required(pedido_id)
        updated = reference.model_copy(update={
            "estado": EstadoExecucaoWorkflow.SUSPENSA,
            "interrupt_id": interrupt_id,
            "invocation_id": invocation_id,
            "node_name": node_name,
            "atualizado_em": datetime.now(timezone.utc),
        })
        await self.repository.salvar(updated)
        return updated

    async def resume(self, pedido_id: str, *, interrupt_id: str) -> ReferenciaExecucaoWorkflow:
        reference = await self._required(pedido_id)
        if reference.estado != EstadoExecucaoWorkflow.SUSPENSA:
            raise ExecutionCorrelationError("execução não está suspensa")
        if reference.interrupt_id != interrupt_id:
            raise ExecutionCorrelationError("interrupt não pertence ao pedido")
        updated = reference.model_copy(update={
            "estado": EstadoExecucaoWorkflow.RETOMADA,
            "atualizado_em": datetime.now(timezone.utc),
        })
        await self.repository.salvar(updated)
        return updated

    async def complete(self, pedido_id: str) -> ReferenciaExecucaoWorkflow:
        reference = await self._required(pedido_id)
        updated = reference.model_copy(update={
            "estado": EstadoExecucaoWorkflow.CONCLUIDA,
            "atualizado_em": datetime.now(timezone.utc),
        })
        await self.repository.salvar(updated)
        return updated

    async def recover(self, pedido_id: str) -> ReferenciaExecucaoWorkflow:
        return await self._required(pedido_id)

    async def _required(self, pedido_id: str) -> ReferenciaExecucaoWorkflow:
        reference = await self.repository.obter_por_pedido(pedido_id)
        if reference is None:
            raise ExecutionCorrelationError("execução do pedido não encontrada")
        return reference
