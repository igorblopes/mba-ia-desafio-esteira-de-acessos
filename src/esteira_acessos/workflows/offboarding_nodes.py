from __future__ import annotations

from google.adk.workflow import FunctionNode, JoinNode, START, Workflow

from ..application.offboarding import (
    OffboardingInput, OffboardingService, OffboardingWorkflowResult,
    RevocationSystemResult,
)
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

    async def consolidar(node_input: dict) -> OffboardingWorkflowResult:
        parsed = {
            name: RevocationSystemResult.model_validate(value)
            for name, value in node_input.items()
        }
        ordered = tuple(parsed[name] for name in branches)
        expected = tuple(SistemaExterno)
        resolved = tuple(item.sistema for item in ordered)
        discovered = tuple(resource for item in ordered for resource in item.descobertos)
        revoked = tuple(
            result for item in ordered for result in item.resultados
        )
        residuals = tuple(resource for item in ordered for resource in item.residuais)
        failures = tuple(
            message
            for item in ordered
            for message in (
                ([item.falha_descoberta] if item.falha_descoberta else [])
                + [result.motivo or "revogação não confirmada"
                   for result in item.resultados if not result.confirmado_ausente]
            )
        )
        complete = (
            len(resolved) == len(expected)
            and not residuals
            and not failures
        )
        return OffboardingWorkflowResult(
            pedido_id=ordered[0].pedido_id,
            sistemas_esperados=expected,
            sistemas_resolvidos=resolved,
            acessos_descobertos=discovered,
            acessos_revogados=revoked,
            acessos_residuais=residuals,
            falhas=failures,
            completo=complete,
        )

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
