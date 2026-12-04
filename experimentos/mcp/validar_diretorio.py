"""Validação real do adaptador contra o servidor MCP oficial local."""
from __future__ import annotations

import asyncio
import json

from esteira_acessos.domain.enums import ResultadoConsulta
from esteira_acessos.infrastructure.mcp import DiretorioMcpAdapter, McpSettings, NimbusMcpClient


async def main() -> None:
    settings = McpSettings(url="http://127.0.0.1:8765/mcp", timeout_seconds=5, sse_read_timeout_seconds=10)
    async with DiretorioMcpAdapter(NimbusMcpClient(settings)) as directory:
        tools = await directory.client.listar_ferramentas()
        assert {"listar_times", "consultar_time", "listar_cargos", "consultar_colaborador"} <= tools
        teams = await directory.listar_times()
        status_platform, platform = await directory.consultar_time("Plataforma")
        status_missing, missing = await directory.consultar_time("Jurídico")
        catalog = await directory.listar_cargos()
        status_marcos, marcos = await directory.consultar_colaborador("Marcos Vieira")
        status_priscila, priscila = await directory.consultar_colaborador("priscila.alencar@nimbus.dev")
        status_sofia, sofia = await directory.consultar_colaborador("Sofia Arantes")
        manager_status, manager = await directory.consultar_gestor("plataforma")

        assert len(teams) == 4
        assert status_platform == ResultadoConsulta.ENCONTRADO and platform.gestor_nome == "Sofia Arantes"
        assert status_missing == ResultadoConsulta.INEXISTENTE and missing is None
        assert len(catalog.cargos) == 3 and set(catalog.niveis) == {"junior", "pleno", "senior"}
        assert status_marcos == ResultadoConsulta.ENCONTRADO and marcos.id == "c1"
        assert status_priscila == ResultadoConsulta.ENCONTRADO and priscila.id == "c2"
        assert status_sofia == ResultadoConsulta.INEXISTENTE and sofia is None
        assert manager_status == ResultadoConsulta.ENCONTRADO and manager.nome == "Sofia Arantes"

        print(json.dumps({
            "status": "VALIDADO",
            "tools": sorted(tools),
            "teams": len(teams),
            "cargos": len(catalog.cargos),
            "niveis": list(catalog.niveis),
            "juridico": status_missing.value,
            "marcos_id": marcos.id,
            "priscila_id": priscila.id,
            "plataforma_gestor": manager.nome,
        }, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(main())
