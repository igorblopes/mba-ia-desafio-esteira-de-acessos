from __future__ import annotations

from collections.abc import Mapping

from ...domain.enums import SistemaExterno
from .contracts import ProvisioningSystemResult, ProvisioningWorkflowResult


EXPECTED_SYSTEMS = tuple(SistemaExterno)


def consolidar_resultados(
    resultados: Mapping[str, ProvisioningSystemResult],
) -> ProvisioningWorkflowResult:
    """Fan-in puro: consolida saídas, mas nunca escreve nem conclui o pedido."""
    by_system = {item.sistema: item for item in resultados.values()}
    resolved = tuple(system for system in EXPECTED_SYSTEMS if system in by_system)
    missing = tuple(system for system in EXPECTED_SYSTEMS if system not in by_system)
    considered = tuple(resource for item in by_system.values() for resource in item.recursos_considerados)
    confirmed = tuple(result for item in by_system.values() for result in item.confirmado)
    deferred = tuple(resource for item in by_system.values() for resource in item.recursos_adiados)
    refused = tuple(resource for item in by_system.values() for resource in item.recursos_recusados)
    failed = tuple(resource for item in by_system.values() for resource in item.operacoes_com_falha)
    unknown = tuple(resource for item in by_system.values() for resource in item.operacoes_desconhecidas)
    identities = [resource.identidade.chave for resource in considered]
    unexpected = tuple(resource for resource in considered if identities.count(resource.identidade.chave) > 1)
    phase_complete = not missing
    admission_complete = phase_complete and not deferred and not refused and not failed and not unknown and len(confirmed) == len(considered)
    pedido_ids = {item.pedido_id for item in by_system.values()}
    if len(pedido_ids) != 1:
        raise ValueError("ramos pertencem a pedidos diferentes")
    return ProvisioningWorkflowResult(
        pedido_id=next(iter(pedido_ids)) if pedido_ids else "",
        sistemas_esperados=EXPECTED_SYSTEMS,
        sistemas_resolvidos=resolved,
        recursos_previstos=considered,
        recursos_confirmados=confirmed,
        recursos_adiados=deferred,
        recursos_recusados=refused,
        operacoes_com_falha=failed,
        operacoes_desconhecidas=unknown,
        ramos_faltantes=missing,
        recursos_inesperados=unexpected,
        fase_completa=phase_complete,
        admissao_elegivel_para_conclusao=admission_complete,
    )
