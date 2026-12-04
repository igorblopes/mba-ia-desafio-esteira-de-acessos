from __future__ import annotations

import asyncio
import json
import time
from uuid import uuid4

from google.adk.apps import App
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from ..application.audit import AuditEventDraft, AuditService
from ..domain.enums import EtapaAuditoria
from ..domain.models import PedidoInterpretado
from .agent import create_interpretation_agent
from .config import AgentConfigurationError, AgentSettings
from .instructions import prompt_for
from .schemas import InterpretationMetrics, InterpretationRequest, InterpretationResult


class InterpretationError(RuntimeError):
    pass


class StructuredOutputError(InterpretationError):
    pass


class ModelExecutionError(InterpretationError):
    pass


def parse_structured_output(text: str) -> PedidoInterpretado:
    if not text or not text.strip():
        raise StructuredOutputError("modelo retornou saída vazia")
    try:
        raw = json.loads(text)
    except json.JSONDecodeError as exc:
        raise StructuredOutputError("saída do modelo não é JSON estruturado") from exc
    try:
        return PedidoInterpretado.model_validate(raw)
    except Exception as exc:
        raise StructuredOutputError("saída estruturada incompatível com PedidoInterpretado") from exc


class InterpretationService:
    def __init__(
        self, settings: AgentSettings | None = None, runner: Runner | None = None,
        session_service=None, audit: AuditService | None = None,
    ):
        self.settings = settings or AgentSettings.from_environment()
        self.audit = audit
        self._runner = runner
        if runner is None:
            agent = create_interpretation_agent(self.settings)
            app = App(name=self.settings.app_name, root_agent=agent)
            self._runner = Runner(
                app=app,
                session_service=session_service or InMemorySessionService(),
                auto_create_session=True,
            )

    async def interpretar(self, request: InterpretationRequest) -> InterpretationResult:
        self.settings.require_credentials()
        session_id = request.session_id or f"interpretacao-{uuid4().hex}"
        started = time.perf_counter()
        try:
            events = []
            message = types.Content(
                role="user",
                parts=[types.Part(text=prompt_for(request))],
            )
            async with asyncio.timeout(self.settings.timeout_seconds):
                async for event in self._runner.run_async(
                    user_id=request.user_id,
                    session_id=session_id,
                    new_message=message,
                ):
                    events.append(event)
        except AgentConfigurationError:
            raise
        except Exception as exc:
            await self._audit(request, "interpretacao_falhou", {"error": type(exc).__name__})
            raise ModelExecutionError("falha na execução do agente de interpretação") from exc
        pedido = parse_structured_output(self._extract_text(events))
        await self._audit(request, "pedido_estruturado", pedido.model_dump(mode="json"))
        return InterpretationResult(
            pedido=pedido,
            metrics=InterpretationMetrics(
                model=self.settings.model,
                session_id=session_id,
                event_count=len(events),
                latency_ms=(time.perf_counter() - started) * 1000,
            ),
        )

    async def _audit(self, request: InterpretationRequest, event_type: str, detail: object) -> None:
        if self.audit is None:
            return
        try:
            await self.audit.emit(AuditEventDraft(
                pedido_id=request.pedido_id, etapa=EtapaAuditoria.INTERPRETACAO,
                tipo=event_type, detalhe=detail, fonte="interpretation_service",
                session_id=request.session_id,
            ))
        except Exception:
            # Auditoria não deve repetir nem alterar uma chamada ao modelo.
            return

    @staticmethod
    def _extract_text(events) -> str:
        texts: list[str] = []
        for event in events:
            content = getattr(event, "content", None)
            parts = getattr(content, "parts", ()) if content else ()
            for part in parts:
                value = getattr(part, "text", None)
                if value:
                    texts.append(value)
        if not texts:
            raise StructuredOutputError("nenhum texto estruturado encontrado nos eventos")
        return texts[-1]
