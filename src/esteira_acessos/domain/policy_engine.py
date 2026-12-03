from __future__ import annotations

from collections import OrderedDict

from .enums import SistemaExterno
from .models import (
    PedidoAdmissaoValidado, PlanoAcessos, PoliticaAcessos, RecursoAcesso, RecursoPolitica,
)
from .value_objects import EmailCorporativo


class PolicyCalculationError(ValueError):
    pass


SYSTEM_ORDER = {
    SistemaExterno.EMAIL: 0,
    SistemaExterno.GITHUB: 1,
    SistemaExterno.CHAT: 2,
    SistemaExterno.NUVEM: 3,
}


class PolicyEngine:
    """Calcula acessos somente a partir da política e de um pedido validado."""

    def __init__(self, policy: PoliticaAcessos):
        self.policy = policy
        self._sensitive = frozenset(item.chave for item in policy.sensiveis)

    def calcular(
        self,
        pedido: PedidoAdmissaoValidado,
        pedido_id: str,
        policy_hash: str | None = None,
    ) -> PlanoAcessos:
        if not pedido_id.strip():
            raise PolicyCalculationError("pedido_id é obrigatório")
        if not pedido.colaborador.id or not pedido.time.id or not pedido.cargo.id or not pedido.nivel.strip():
            raise PolicyCalculationError("pedido de admissão não contém perfil canônico completo")

        candidates: list[tuple[RecursoPolitica, str]] = []
        candidates.extend((item, "todos") for item in self.policy.todos)
        candidates.extend((item, "por_time") for item in self.policy.por_time.get(pedido.time.id, ()))
        candidates.extend((item, "por_nivel") for item in self.policy.por_nivel.get(pedido.nivel, ()))

        collaborator_id = pedido.colaborador.id
        try:
            email = EmailCorporativo.a_partir_do_nome(pedido.colaborador.nome).valor
        except ValueError as exc:
            raise PolicyCalculationError("nome não permite gerar e-mail corporativo") from exc

        deduplicated: OrderedDict[tuple[str, str], RecursoAcesso] = OrderedDict()
        for definition, origin in candidates:
            key = definition.chave
            sensitive = key in self._sensitive
            current = deduplicated.get(key)
            if current is None:
                deduplicated[key] = RecursoAcesso(
                    sistema=definition.sistema,
                    recurso=definition.recurso,
                    colaborador_id=collaborator_id,
                    sensivel=sensitive,
                    origem_politica=origin,
                    identificador_externo=email if definition.sistema == SistemaExterno.EMAIL else None,
                )
            elif origin not in (current.origem_politica or "").split("+"):
                deduplicated[key] = current.model_copy(
                    update={"origem_politica": "+".join(filter(None, [current.origem_politica, origin]))}
                )

        ordered = sorted(
            deduplicated.values(),
            key=lambda item: (SYSTEM_ORDER[item.sistema], item.recurso),
        )
        non_sensitive = tuple(item for item in ordered if not item.sensivel)
        sensitive = tuple(item for item in ordered if item.sensivel)
        return PlanoAcessos(
            pedido_id=pedido_id,
            colaborador_id=collaborator_id,
            nao_sensiveis=non_sensitive,
            sensiveis=sensitive,
            politica_hash=policy_hash,
        )

    def catalogo_recursos(self) -> tuple[RecursoPolitica, ...]:
        """Retorna o universo lógico da política para a futura revogação."""
        values: OrderedDict[tuple[str, str], RecursoPolitica] = OrderedDict()
        groups = [self.policy.todos, self.policy.sensiveis]
        groups.extend(self.policy.por_time.values())
        groups.extend(self.policy.por_nivel.values())
        for item in (resource for group in groups for resource in group):
            values.setdefault(item.chave, item)
        return tuple(sorted(values.values(), key=lambda item: (SYSTEM_ORDER[item.sistema], item.recurso)))
