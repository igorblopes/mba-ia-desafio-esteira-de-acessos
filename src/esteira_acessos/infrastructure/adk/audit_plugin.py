from __future__ import annotations

from google.adk.events import Event
from google.adk.plugins import BasePlugin

from ...application.audit import AuditEventDraft, AuditService
from ...domain.enums import EtapaAuditoria


class AuditPlugin(BasePlugin):
    """Observa o ciclo ADK sem decidir ou executar efeitos de negócio."""

    def __init__(self, audit: AuditService, sessions):
        super().__init__("nimbus_auditoria")
        self.audit = audit
        self.sessions = sessions

    async def before_run_callback(self, *, invocation_context):
        await self._emit(invocation_context, "invocacao_iniciada", {
            "app_name": getattr(invocation_context, "app_name", None),
            "session_id": self._session_id(invocation_context),
        })
        return None

    async def on_event_callback(self, *, invocation_context, event: Event):
        await self._emit(invocation_context, "evento_adk_observado", {
            "event_id": event.id,
            "author": event.author,
            "invocation_id": event.invocation_id,
            "has_output": event.output is not None,
            "interrupt_ids": sorted(event.long_running_tool_ids or ()),
            "node": getattr(event.node_info, "path", None),
        })
        return None

    async def after_run_callback(self, *, invocation_context):
        await self._emit(invocation_context, "invocacao_concluida", {
            "session_id": self._session_id(invocation_context),
        })

    async def _emit(self, context, event_type: str, detail: object) -> None:
        session_id = self._session_id(context)
        if not session_id:
            return
        association = await self.sessions.obter_por_sessao(session_id)
        if association is None:
            return
        try:
            await self.audit.emit(AuditEventDraft(
                pedido_id=association["pedido_id"], etapa=EtapaAuditoria.OPERACAO,
                tipo=event_type, detalhe=detail, fonte="adk_plugin",
                session_id=session_id, invocation_id=getattr(context, "invocation_id", None),
            ))
        except Exception:
            # Observabilidade não pode interromper nem repetir o workflow.
            return

    @staticmethod
    def _session_id(context) -> str | None:
        session = getattr(context, "session", None)
        return getattr(session, "id", None) or getattr(context, "session_id", None)


__all__ = ["AuditPlugin"]
