from __future__ import annotations

from google.adk.workflow import FunctionNode, JoinNode, START, Workflow

from ..application.offboarding import OffboardingInput, OffboardingService, RevocationSystemResult
from ..domain.enums import SistemaExterno


def create_offboarding_nodes(service: OffboardingService) -> dict[str, FunctionNode]:
    def make(name: str, system: SistemaExterno) -> FunctionNode:
        async def run(node_input: OffboardingInput) -> RevocationSystemResult:
            return await service.revogar_sistema(node_input, system)

        run.__name__ = name
        return FunctionNode(func=run, name=name)

    return {
        "revogar_email": make("revogar_email", SistemaExterno.EMAIL),
        "revogar_github": make("revogar_github", SistemaExterno.GITHUB),
        "revogar_chat": make("revogar_chat", SistemaExterno.CHAT),
        "revogar_nuvem": make("revogar_nuvem", SistemaExterno.NUVEM),
    }


def create_offboarding_workflow(service: OffboardingService) -> Workflow:
    async def preparar(node_input: OffboardingInput) -> OffboardingInput:
        service._validar_alvo(node_input.pedido)
        return node_input

    async def consolidar(node_input: dict) -> dict:
        parsed = {
            name: RevocationSystemResult.model_validate(value)
            for name, value in node_input.items()
        }
        return {
            "pedido_id": next(iter(parsed.values())).pedido_id,
            "sistemas": {item.sistema.value: item.status.value for item in parsed.values()},
            "residuais": [resource.model_dump() for item in parsed.values() for resource in item.residuais],
            "completo": all(item.status.value in {"concluido", "sem_acesso"} and not item.residuais for item in parsed.values()),
        }

    preparation = FunctionNode(func=preparar, name="preparar_desligamento")
    branches = create_offboarding_nodes(service)
    join = JoinNode(name="aguardar_revogacoes")
    consolidation = FunctionNode(func=consolidar, name="consolidar_desligamento")
    branch_nodes = tuple(branches.values())
    return Workflow(
        name="grafo_desligamento_paralelo",
        edges=[
            (START, preparation),
            (preparation, branch_nodes),
            (branch_nodes, join),
            (join, consolidation),
        ],
    )


__all__ = ["create_offboarding_nodes", "create_offboarding_workflow"]
