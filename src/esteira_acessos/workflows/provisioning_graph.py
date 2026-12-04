from __future__ import annotations

from google.adk.workflow import FunctionNode, JoinNode, START, Workflow

from ..application.provisioning import (
    DeterministicProvisioningService, ProvisioningInput, ProvisioningSystemResult,
    ProvisioningWorkflowResult, consolidar_resultados,
)
from .provisioning_nodes import create_provisioning_nodes


def create_parallel_provisioning_workflow(
    service: DeterministicProvisioningService,
    *,
    name: str = "grafo_provisionamento_paralelo",
) -> Workflow:
    """Grafo real ADK: preparação → quatro ramos → JoinNode → consolidação."""

    async def preparar(node_input: ProvisioningInput) -> ProvisioningInput:
        return node_input

    async def consolidar(node_input: dict) -> ProvisioningWorkflowResult:
        parsed = {
            name: ProvisioningSystemResult.model_validate(value)
            for name, value in node_input.items()
        }
        return consolidar_resultados(parsed)

    preparation = FunctionNode(func=preparar, name="preparar_provisionamento")
    branches = create_provisioning_nodes(service)
    join = JoinNode(name="aguardar_ramos_provisionamento")
    consolidation = FunctionNode(func=consolidar, name="consolidar_provisionamento")
    branch_nodes = tuple(branches.values())
    return Workflow(
        name=name,
        edges=[
            (START, preparation),
            (preparation, branch_nodes),
            (branch_nodes, join),
            (join, consolidation),
        ],
    )


__all__ = ["create_parallel_provisioning_workflow"]
