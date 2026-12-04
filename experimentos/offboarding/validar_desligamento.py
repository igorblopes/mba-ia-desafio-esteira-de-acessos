"""Valida os cenários oficiais de desligamento contra MCP e simuladores HTTP."""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from pathlib import Path

from esteira_acessos.application.offboarding import OffboardingInput, OffboardingService
from esteira_acessos.application.policy import PolicyLoader
from esteira_acessos.application.resilience import (
    ChatResilientStrategy, CloudResilientStrategy, EmailResilientStrategy,
    GitHubResilientStrategy, ResilientOperationExecutor, RetryPolicy,
)
from esteira_acessos.domain.enums import SistemaExterno
from esteira_acessos.domain.models import Pedido, PedidoDesligamentoValidado
from esteira_acessos.domain.policy_engine import PolicyEngine
from esteira_acessos.infrastructure.http import (
    ChatHttpAdapter, CloudHttpAdapter, EmailHttpAdapter, GitHubHttpAdapter,
    HttpClient, HttpSettings,
)
from esteira_acessos.infrastructure.mcp import DiretorioMcpAdapter, McpSettings, NimbusMcpClient
from esteira_acessos.infrastructure.persistence import (
    Database, DatabaseSettings, OperacaoSqliteRepository, PedidoSqliteRepository,
)


async def main() -> None:
    database = Database(DatabaseSettings(Path("var/pass18-validation-run3.sqlite3")))
    database.initialize()
    loaded = PolicyLoader().carregar()
    catalog = OffboardingService.construir_catalogo(PolicyEngine(loaded.policy), loaded.content_hash)
    executor = ResilientOperationExecutor(
        OperacaoSqliteRepository(database), RetryPolicy(initial_backoff_seconds=0, max_duration_seconds=10),
    )
    async with NimbusMcpClient(McpSettings(url="http://localhost:8765/mcp")) as mcp:
        async with DiretorioMcpAdapter(mcp) as directory, HttpClient(HttpSettings(base_url="http://localhost:8100")) as client:
            adapters = {
                SistemaExterno.EMAIL: EmailHttpAdapter(client),
                SistemaExterno.GITHUB: GitHubHttpAdapter(client),
                SistemaExterno.CHAT: ChatHttpAdapter(client),
                SistemaExterno.NUVEM: CloudHttpAdapter(client),
            }
            strategies = {
                SistemaExterno.EMAIL: EmailResilientStrategy(adapters[SistemaExterno.EMAIL], executor),
                SistemaExterno.GITHUB: GitHubResilientStrategy(adapters[SistemaExterno.GITHUB], executor),
                SistemaExterno.CHAT: ChatResilientStrategy(adapters[SistemaExterno.CHAT], executor),
                SistemaExterno.NUVEM: CloudResilientStrategy(adapters[SistemaExterno.NUVEM], executor),
            }
            service = OffboardingService(adapters, strategies)
            results = {}
            priscila_before = (await client.request(
                "GET", "/admin/estado", params={"email": "priscila.alencar@nimbus.dev"},
            )).json()
            priscila_after_marcos = None
            for pedido_id, name, failures in (
                ("off-marcos", "Marcos Vieira", None),
                ("off-priscila", "Priscila Alencar", {"email": {"modo": "indisponivel", "vezes": 2}}),
            ):
                if failures:
                    response = await client.request("POST", "/admin/falhas", json=failures)
                    response.raise_for_status()
                status, collaborator = await directory.consultar_colaborador(name)
                if collaborator is None:
                    raise RuntimeError(f"colaborador não encontrado: {name}")
                validated = PedidoDesligamentoValidado(colaborador=collaborator)
                now = datetime.now(timezone.utc)
                await PedidoSqliteRepository(database).salvar(Pedido(
                    pedido_id=pedido_id, texto_original=f"Desligamento {name}",
                    pedido_validado=validated, criado_em=now, atualizado_em=now,
                ))
                result = await service.revogar_todos(OffboardingInput(
                    pedido_id=pedido_id, pedido=validated, catalogo=catalog,
                ))
                state = (await client.request(
                    "GET", "/admin/estado", params={"email": str(collaborator.email)},
                )).json()
                results[name] = {
                    "directory": status.value, "email": str(collaborator.email),
                    "complete": result.completo, "discovered": len(result.acessos_descobertos),
                    "revoked": len(result.acessos_revogados), "residuals": len(result.acessos_residuais),
                    "state": state,
                }
                if name == "Marcos Vieira":
                    priscila_after_marcos = (await client.request(
                        "GET", "/admin/estado", params={"email": "priscila.alencar@nimbus.dev"},
                    )).json()
            priscila = (await client.request(
                "GET", "/admin/estado", params={"email": "priscila.alencar@nimbus.dev"},
            )).json()
            print({
                "catalog": {"github": len(catalog.times_github), "chat": len(catalog.canais_chat)},
                "results": results, "priscila_before": priscila_before,
                "priscila_after_marcos": priscila_after_marcos, "priscila_final": priscila,
            })


if __name__ == "__main__":
    asyncio.run(main())
