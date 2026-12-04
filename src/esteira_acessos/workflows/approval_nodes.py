from __future__ import annotations

from google.adk.events import RequestInput
from google.adk.workflow import FunctionNode
from pydantic import BaseModel, ConfigDict

from ..application.approval import ApprovalService
from ..domain.models import Colaborador, PedidoAdmissaoValidado, PlanoAcessos


class ApprovalNodeInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pedido: PedidoAdmissaoValidado
    plano: PlanoAcessos
    gestor: Colaborador
    session_id: str | None = None


def create_approval_request_node(service: ApprovalService) -> FunctionNode:
    """Persiste a pendência antes de emitir a interrupção real do ADK."""

    async def solicitar_aprovacao(node_input: ApprovalNodeInput) -> RequestInput:
        prepared = await service.preparar(
            node_input.pedido, node_input.plano, node_input.gestor,
            session_id=node_input.session_id,
        )
        if prepared is None:
            raise ValueError("nó de aprovação recebeu plano sem recursos sensíveis")
        return RequestInput(
            message=prepared.pending.mensagem,
            responseSchema={
                "type": "OBJECT",
                "properties": {"aprovado": {"type": "BOOLEAN"}},
                "required": ["aprovado"],
                "additionalProperties": False,
            },
        )

    solicitar_aprovacao.__name__ = "solicitar_aprovacao"
    return FunctionNode(func=solicitar_aprovacao, name="solicitar_aprovacao")


__all__ = ["ApprovalNodeInput", "create_approval_request_node"]
