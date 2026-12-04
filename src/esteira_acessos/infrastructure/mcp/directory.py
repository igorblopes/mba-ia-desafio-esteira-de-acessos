from __future__ import annotations

from collections.abc import Sequence

from ...domain.enums import ResultadoConsulta
from ...domain.models import Cargo, CatalogoCargos, Colaborador, Time
from .client import McpError, NimbusMcpClient


class DirectoryIntegrationError(RuntimeError):
    pass


class DirectoryResponseError(DirectoryIntegrationError):
    pass


def _object(payload: dict, key: str, tool: str) -> list[dict]:
    value = payload.get(key)
    if not isinstance(value, list) or any(not isinstance(item, dict) for item in value):
        raise DirectoryResponseError(f"{tool} retornou {key} inválido")
    return value


def _found(payload: dict, tool: str) -> bool:
    if not isinstance(payload.get("encontrado"), bool):
        raise DirectoryResponseError(f"{tool} não retornou encontrado booleano")
    return payload["encontrado"]


def _time(item: dict, tool: str) -> Time:
    try:
        manager = item.get("gestor") or {}
        return Time(
            id=item["id"],
            nome=item["nome"],
            gestor_id=manager.get("id"),
            gestor_nome=manager.get("nome"),
            gestor_email=manager.get("email"),
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise DirectoryResponseError(f"{tool} retornou time incompatível") from exc


class DiretorioMcpAdapter:
    """Implementa DiretorioGateway usando somente as quatro ferramentas oficiais."""

    def __init__(self, client: NimbusMcpClient):
        self.client = client

    async def __aenter__(self) -> "DiretorioMcpAdapter":
        try:
            await self.client.conectar()
        except McpError as exc:
            raise DirectoryIntegrationError("falha técnica de comunicação MCP") from exc
        return self

    async def __aexit__(self, exc_type, exc, traceback) -> None:
        await self.client.encerrar()

    async def listar_times(self) -> Sequence[Time]:
        payload = await self._call("listar_times", {})
        return tuple(_time(item, "listar_times") for item in _object(payload, "times", "listar_times"))

    async def consultar_time(self, identificador: str) -> tuple[ResultadoConsulta, Time | None]:
        payload = await self._call("consultar_time", {"nome_ou_id": identificador})
        if not _found(payload, "consultar_time"):
            return ResultadoConsulta.INEXISTENTE, None
        return ResultadoConsulta.ENCONTRADO, _time(payload, "consultar_time")

    async def listar_cargos(self) -> CatalogoCargos:
        payload = await self._call("listar_cargos", {})
        cargos_raw = _object(payload, "cargos", "listar_cargos")
        niveis = payload.get("niveis")
        if not isinstance(niveis, list) or any(not isinstance(level, str) or not level for level in niveis):
            raise DirectoryResponseError("listar_cargos retornou níveis inválidos")
        try:
            cargos = tuple(Cargo(id=item["id"], nome=item["nome"], niveis=tuple(niveis)) for item in cargos_raw)
        except (KeyError, TypeError, ValueError) as exc:
            raise DirectoryResponseError("listar_cargos retornou cargo incompatível") from exc
        return CatalogoCargos(cargos=cargos, niveis=tuple(niveis))

    async def consultar_colaborador(self, identificador: str) -> tuple[ResultadoConsulta, Colaborador | None]:
        payload = await self._call("consultar_colaborador", {"nome_ou_email": identificador})
        if not _found(payload, "consultar_colaborador"):
            return ResultadoConsulta.INEXISTENTE, None
        try:
            return ResultadoConsulta.ENCONTRADO, Colaborador(
                id=payload["id"],
                nome=payload["nome"],
                email=payload["email"],
                time_id=payload.get("time"),
                cargo_id=payload.get("cargo"),
                nivel=payload.get("nivel"),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise DirectoryResponseError("consultar_colaborador retornou colaborador incompatível") from exc

    async def consultar_gestor(self, time_id: str) -> tuple[ResultadoConsulta, Colaborador | None]:
        status, team = await self.consultar_time(time_id)
        if status != ResultadoConsulta.ENCONTRADO or team is None or not team.gestor_id or not team.gestor_nome:
            return status, None
        return ResultadoConsulta.ENCONTRADO, Colaborador(
            id=team.gestor_id,
            nome=team.gestor_nome,
            email=team.gestor_email,
            time_id=team.id,
        )

    async def _call(self, name: str, arguments: dict[str, object]) -> dict:
        try:
            return await self.client.executar_ferramenta(name, arguments)
        except McpError as exc:
            raise DirectoryIntegrationError("falha técnica de comunicação MCP") from exc
        except Exception as exc:
            raise DirectoryIntegrationError(f"falha técnica ao consultar o diretório: {name}") from exc
