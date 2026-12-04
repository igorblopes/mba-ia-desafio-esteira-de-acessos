from __future__ import annotations

from datetime import datetime, timezone

from ...domain.enums import DecisaoAprovacao
from ...domain.models import (
    Colaborador, DecisaoGestor, PedidoAdmissaoValidado, PendenciaAprovacao,
    PlanoAcessos, RecursoAcesso, RespostaAprovacao,
)
from ...domain.value_objects import IdentidadeAcesso, novo_id
from ...infrastructure.persistence.repositories import PendenciaSqliteRepository
from .contracts import ApprovalPreparation, ApprovalRequest, ApprovalResponse


class ApprovalError(ValueError):
    pass


class ApprovalConflictError(ApprovalError):
    """A resposta não pode ser aplicada; a futura API pode convertê-la em 409."""


class ApprovalService:
    """Coordena aprovação sem decidir política nem executar efeitos externos."""

    def __init__(self, pendencias: PendenciaSqliteRepository):
        self.pendencias = pendencias

    @staticmethod
    def recursos_sensiveis(plano: PlanoAcessos) -> tuple[RecursoAcesso, ...]:
        return plano.sensiveis

    async def preparar_via_diretorio(
        self, pedido: PedidoAdmissaoValidado, plano: PlanoAcessos, diretorio, *, session_id: str | None = None,
    ) -> ApprovalPreparation | None:
        """Resolve o gestor pelo gateway MCP; nunca usa nome fixado na aplicação."""
        if not plano.sensiveis:
            return None
        try:
            status, gestor = await diretorio.consultar_gestor(pedido.time.id)
        except Exception as exc:
            raise ApprovalError("falha técnica ao consultar o gestor via MCP") from exc
        if gestor is None or getattr(status, "value", status) != "encontrado":
            raise ApprovalError("gestor do time não pôde ser confirmado pelo diretório")
        return await self.preparar(pedido, plano, gestor, session_id=session_id)

    async def preparar(
        self,
        pedido: PedidoAdmissaoValidado,
        plano: PlanoAcessos,
        gestor: Colaborador,
        *,
        session_id: str | None = None,
    ) -> ApprovalPreparation | None:
        self._validar_contexto(pedido, plano, gestor)
        recursos = self.recursos_sensiveis(plano)
        if not recursos:
            return None
        existing = await self.pendencias.obter_ativa(pedido_id=plano.pedido_id)
        if existing is not None:
            if not isinstance(existing, PendenciaAprovacao):
                raise ApprovalConflictError("pedido já possui pendência de outro tipo")
            if self._identity_set(existing.recursos_sensiveis) != self._identity_set(recursos):
                raise ApprovalConflictError("pendência ativa não corresponde ao plano")
            pending = existing
        else:
            pending = PendenciaAprovacao(
                pendencia_id=novo_id("pend"),
                pedido_id=plano.pedido_id,
                mensagem=self._message(pedido, gestor, recursos),
                criada_em=datetime.now(timezone.utc),
                gestor_id=gestor.id,
                gestor_nome=gestor.nome,
                recursos_sensiveis=recursos,
                adk_session_id=session_id,
            )
            await self.pendencias.salvar(pending)
        request = ApprovalRequest.from_pending(
            pending, plano, gestor, aprovacao_id=f"{pending.pendencia_id}:aprovacao", session_id=session_id,
        )
        return ApprovalPreparation(request=request, pending=pending)

    async def receber_resposta(self, pedido_id: str, response: ApprovalResponse) -> DecisaoGestor:
        resposta = RespostaAprovacao(
            pendencia_id=response.pendencia_id,
            aprovado=response.aprovado,
            recebida_em=datetime.now(timezone.utc),
        )
        decision = await self.pendencias.consumir_aprovacao_atomica(pedido_id, resposta)
        if decision is None:
            raise ApprovalConflictError("pendência inexistente, incompatível ou já consumida")
        return decision

    @staticmethod
    def recurso_autorizado(decisao: DecisaoGestor, recurso: RecursoAcesso) -> bool:
        if decisao.decisao != DecisaoAprovacao.APROVADO:
            return False
        return recurso.identidade in {
            IdentidadeAcesso(sistema=item.sistema, recurso=item.recurso, colaborador_id=item.colaborador_id)
            for item in decisao.recursos_sensiveis
        }

    @staticmethod
    def _validar_contexto(pedido: PedidoAdmissaoValidado, plano: PlanoAcessos, gestor: Colaborador) -> None:
        if plano.colaborador_id != pedido.colaborador.id:
            raise ApprovalError("plano pertence a outro colaborador")
        if pedido.time.id != gestor.time_id:
            raise ApprovalError("gestor não pertence ao time do pedido")
        if not gestor.id or not gestor.nome:
            raise ApprovalError("gestor não identificado pelo diretório")
        if any(not resource.sensivel for resource in plano.sensiveis):
            raise ApprovalError("plano classifica recurso não sensível como sensível")

    @staticmethod
    def _identity_set(resources: tuple[RecursoAcesso, ...]) -> frozenset[str]:
        return frozenset(resource.identidade.chave for resource in resources)

    @staticmethod
    def _message(pedido, gestor, resources) -> str:
        lines = ", ".join(f"{r.sistema.value}: {r.recurso}" for r in resources)
        return f"{gestor.nome}, gestor(a) do time {pedido.time.nome}, precisa aprovar os acessos sensíveis de {pedido.colaborador.nome}: {lines}. Aprova a concessão desses acessos?"
