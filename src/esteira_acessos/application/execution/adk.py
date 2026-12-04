from __future__ import annotations

import json
import logging
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from google.adk import Runner
from google.adk.apps import App
from google.adk.events import Event
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.adk.workflow import Workflow
from google.genai import types

from ...application.audit import AuditEventDraft, AuditService
from ...domain.enums import EtapaAuditoria
from ...domain.models import Pedido, Pendencia
from ...infrastructure.persistence.repositories import (
    PendenciaSqliteRepository, SessaoPedidoSqliteRepository,
)
from ...workflows.main_graph import MainWorkflowInput
from ...infrastructure.adk import AuditPlugin
from .durable import DurableExecutionService, ExecutionCorrelationError


logger = logging.getLogger(__name__)


class ADKExecutionError(RuntimeError):
    pass


class ADKExecutionSuspended(ADKExecutionError):
    pass


@dataclass(frozen=True)
class ExecutionObservation:
    events: tuple[Event, ...]
    output: object | None
    interrupt_id: str | None
    invocation_id: str | None

    @property
    def suspended(self) -> bool:
        return self.interrupt_id is not None


ResultProjector = Callable[[Pedido, object | None, ExecutionObservation], Awaitable[Pedido]]


@dataclass(frozen=True)
class ADKExecutionSettings:
    app_name: str = "grafo_principal_nimbus"
    user_id: str = "rh"
    workflow_name: str = "grafo_principal_nimbus"


class ADKWorkflowExecution:
    """Adaptador durável entre o serviço de aplicação e o Runner ADK."""

    def __init__(
        self,
        *,
        workflow: Workflow,
        session_service: SqliteSessionService,
        sessions: SessaoPedidoSqliteRepository,
        executions: DurableExecutionService,
        pendencias: PendenciaSqliteRepository | None = None,
        settings: ADKExecutionSettings | None = None,
        project_result: ResultProjector | None = None,
        audit: AuditService | None = None,
        plugins: list | None = None,
    ):
        self.workflow = workflow
        self.session_service = session_service
        self.sessions = sessions
        self.executions = executions
        self.pendencias = pendencias
        self.settings = settings or ADKExecutionSettings()
        self.project_result = project_result or self._missing_projector
        configured_plugins = list(plugins or ())
        if audit is not None:
            configured_plugins.append(AuditPlugin(audit, sessions))
        self.app = App(name=self.settings.app_name, root_agent=workflow, plugins=configured_plugins)
        self.audit = audit

    def _runner(self) -> Runner:
        return Runner(app=self.app, session_service=self.session_service)

    async def abrir(self, pedido: Pedido) -> Pedido:
        session_id = await self._ensure_session(pedido.pedido_id)
        await self.executions.register(
            pedido_id=pedido.pedido_id,
            app_name=self.settings.app_name,
            user_id=self.settings.user_id,
            session_id=session_id,
            workflow_name=self.settings.workflow_name,
        )
        entrada = MainWorkflowInput(
            pedido_id=pedido.pedido_id,
            texto=pedido.texto_original,
            user_id=self.settings.user_id,
            session_id=session_id,
        )
        observation = await self._run(
            session_id=session_id,
            new_message=types.Content(
                role="user", parts=[types.Part.from_text(text=entrada.model_dump_json())],
            ),
        )
        await self._persist_observation(pedido.pedido_id, session_id, observation)
        return await self.project_result(pedido, observation.output, observation)

    async def responder(self, pedido: Pedido, pendencia: Pendencia, resposta: object) -> Pedido:
        association = await self.sessions.obter_por_pedido(pedido.pedido_id)
        if association is None:
            raise ADKExecutionError("associação persistida entre pedido e sessão não encontrada")
        reference = await self.executions.recover(pedido.pedido_id)
        interrupt_id = getattr(pendencia, "adk_interrupt_id", None) or reference.interrupt_id
        if not interrupt_id:
            raise ADKExecutionError("pendência não possui interrupt ADK recuperável")
        if reference.interrupt_id != interrupt_id:
            raise ExecutionCorrelationError("interrupt da pendência diverge da execução persistida")
        if await self.session_service.get_session(
            app_name=self.settings.app_name,
            user_id=association["user_id"],
            session_id=association["session_id"],
        ) is None:
            raise ADKExecutionError("sessão ADK persistida não foi encontrada")
        await self.executions.resume(pedido.pedido_id, interrupt_id=interrupt_id)
        await self._audit(
            pedido.pedido_id, "workflow_retomado", EtapaAuditoria.OPERACAO,
            {"interrupt_id": interrupt_id, "session_id": association["session_id"]},
            session_id=association["session_id"], invocation_id=reference.invocation_id,
        )
        payload = self._response_payload(resposta)
        response = types.Content(
            role="user",
            parts=[types.Part(function_response=types.FunctionResponse(
                name="adk_request_input", id=interrupt_id, response=payload,
            ))],
        )
        observation = await self._run(session_id=association["session_id"], new_message=response)
        await self._persist_observation(pedido.pedido_id, association["session_id"], observation)
        return await self.project_result(pedido, observation.output, observation)

    async def _ensure_session(self, pedido_id: str) -> str:
        existing = await self.sessions.obter_por_pedido(pedido_id)
        if existing is not None:
            restored = await self.session_service.get_session(
                app_name=self.settings.app_name,
                user_id=existing["user_id"],
                session_id=existing["session_id"],
            )
            if restored is None:
                raise ADKExecutionError("associação existe, mas a sessão ADK não foi encontrada")
            return existing["session_id"]
        session_id = f"sessao-{pedido_id}"
        await self.session_service.create_session(
            app_name=self.settings.app_name,
            user_id=self.settings.user_id,
            session_id=session_id,
        )
        await self.sessions.associar(
            pedido_id, session_id, self.settings.app_name, self.settings.user_id,
        )
        return session_id

    async def _run(self, *, session_id: str, new_message: types.Content) -> ExecutionObservation:
        events: list[Event] = []
        logger.debug("Iniciando Runner ADK para sessão %s", session_id)
        try:
            async for event in self._runner().run_async(
                user_id=self.settings.user_id,
                session_id=session_id,
                new_message=new_message,
            ):
                events.append(event)
        except Exception as exc:
            raise ADKExecutionError("falha durante a execução do workflow ADK") from exc
        logger.debug("Runner ADK finalizado para sessão %s com %s eventos", session_id, len(events))
        interrupt_id = next(
            (identifier for event in events for identifier in (event.long_running_tool_ids or ())),
            None,
        )
        invocation_id = next(
            (event.invocation_id for event in reversed(events) if event.invocation_id), None,
        )
        output = next((event.output for event in reversed(events) if event.output is not None), None)
        return ExecutionObservation(tuple(events), output, interrupt_id, invocation_id)

    async def _persist_observation(
        self, pedido_id: str, session_id: str, observation: ExecutionObservation,
    ) -> None:
        if observation.suspended:
            await self.executions.suspend(
                pedido_id,
                interrupt_id=observation.interrupt_id,
                invocation_id=observation.invocation_id,
                node_name=self._node_name(observation),
            )
            if self.pendencias is not None:
                pending = await self.pendencias.obter_ativa(pedido_id)
                if pending is not None:
                    await self.pendencias.associar_interrupcao(
                        pending.pendencia_id, observation.interrupt_id, session_id=session_id,
                    )
            await self._audit(
                pedido_id, "request_input_emitido", EtapaAuditoria.PENDENCIA,
                {"interrupt_id": observation.interrupt_id}, session_id=session_id,
                invocation_id=observation.invocation_id,
            )
            await self._audit(
                pedido_id, "workflow_suspenso", EtapaAuditoria.OPERACAO,
                {"interrupt_id": observation.interrupt_id}, session_id=session_id,
                invocation_id=observation.invocation_id,
            )
        else:
            await self.executions.complete(pedido_id)
            await self._audit(
                pedido_id, "workflow_concluido", EtapaAuditoria.CONCLUSAO,
                {"output_present": observation.output is not None}, session_id=session_id,
                invocation_id=observation.invocation_id,
            )

    async def _audit(
        self, pedido_id: str, event_type: str, etapa: EtapaAuditoria, detail: object,
        *, session_id: str | None = None, invocation_id: str | None = None,
    ) -> None:
        if self.audit is None:
            return
        await self.audit.emit(AuditEventDraft(
            pedido_id=pedido_id, etapa=etapa, tipo=event_type, detalhe=detail,
            fonte="adk_execution", session_id=session_id, invocation_id=invocation_id,
        ))

    @staticmethod
    def _node_name(observation: ExecutionObservation) -> str:
        for event in reversed(observation.events):
            node = getattr(event.node_info, "node_name", None)
            if node:
                return node
        return "desconhecido"

    @staticmethod
    def _response_payload(response: object) -> dict[str, object]:
        if hasattr(response, "aprovado"):
            return {"aprovado": bool(response.aprovado)}
        if hasattr(response, "texto"):
            return {"texto": response.texto}
        raise ADKExecutionError("resposta de pendência sem formato suportado")

    @staticmethod
    async def _missing_projector(pedido: Pedido, output: object | None, observation: ExecutionObservation) -> Pedido:
        raise ADKExecutionError("projeção do resultado ADK para o estado de negócio não foi configurada")


__all__ = [
    "ADKExecutionError", "ADKExecutionSettings", "ADKExecutionSuspended",
    "ADKWorkflowExecution", "ExecutionObservation",
]
