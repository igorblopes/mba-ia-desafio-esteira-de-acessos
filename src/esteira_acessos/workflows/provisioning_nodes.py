from __future__ import annotations

from google.adk.workflow import FunctionNode

from ..application.provisioning import (
    DeterministicProvisioningService, ProvisioningInput, ProvisioningSystemResult,
)
from ..domain.enums import SistemaExterno


def create_provisioning_nodes(service: DeterministicProvisioningService) -> dict[str, FunctionNode]:
    """Registra nós reais do ADK sem transformar escrita em ferramenta LLM."""

    def make(name: str, system: SistemaExterno) -> FunctionNode:
        async def run(node_input: ProvisioningInput) -> ProvisioningSystemResult:
            return await service.provisionar(node_input, system)

        run.__name__ = name
        return FunctionNode(func=run, name=name)

    return {
        "provisionar_email": make("provisionar_email", SistemaExterno.EMAIL),
        "provisionar_github": make("provisionar_github", SistemaExterno.GITHUB),
        "provisionar_chat": make("provisionar_chat", SistemaExterno.CHAT),
        "provisionar_nuvem": make("provisionar_nuvem", SistemaExterno.NUVEM),
    }


__all__ = ["create_provisioning_nodes"]
