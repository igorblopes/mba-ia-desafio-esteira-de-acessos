from __future__ import annotations

import asyncio
from contextlib import AsyncExitStack
from dataclasses import dataclass
import os
from urllib.parse import urlparse

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


class McpError(RuntimeError):
    pass


class McpConfigurationError(McpError):
    pass


class McpProtocolError(McpError):
    pass


class McpConnectionError(McpError):
    pass


@dataclass(frozen=True)
class McpSettings:
    url: str = "http://localhost:8765/mcp"
    timeout_seconds: float = 10.0
    sse_read_timeout_seconds: float = 30.0

    @classmethod
    def from_environment(cls) -> "McpSettings":
        url = os.getenv("NIMBUS_DIRETORIO_MCP_URL", cls.url)
        try:
            timeout = float(os.getenv("NIMBUS_DIRETORIO_MCP_TIMEOUT_SECONDS", "10"))
            read_timeout = float(os.getenv("NIMBUS_DIRETORIO_MCP_SSE_READ_TIMEOUT_SECONDS", "30"))
        except ValueError as exc:
            raise McpConfigurationError("timeouts MCP devem ser numéricos") from exc
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise McpConfigurationError("NIMBUS_DIRETORIO_MCP_URL deve ser uma URL HTTP válida")
        if timeout <= 0 or read_timeout <= 0:
            raise McpConfigurationError("timeouts MCP devem ser positivos")
        return cls(url=url, timeout_seconds=timeout, sse_read_timeout_seconds=read_timeout)


REQUIRED_TOOLS = frozenset({
    "listar_times",
    "consultar_time",
    "listar_cargos",
    "consultar_colaborador",
})


class NimbusMcpClient:
    def __init__(self, settings: McpSettings | None = None):
        self.settings = settings or McpSettings.from_environment()
        self._stack: AsyncExitStack | None = None
        self._session: ClientSession | None = None
        self._tools: frozenset[str] = frozenset()

    async def __aenter__(self) -> "NimbusMcpClient":
        await self.conectar()
        return self

    async def __aexit__(self, exc_type, exc, traceback) -> None:
        await self.encerrar()

    async def conectar(self) -> None:
        if self._session is not None:
            return
        stack = AsyncExitStack()
        try:
            read, write, _ = await stack.enter_async_context(
                streamablehttp_client(
                    self.settings.url,
                    timeout=self.settings.timeout_seconds,
                    sse_read_timeout=self.settings.sse_read_timeout_seconds,
                )
            )
            session = await stack.enter_async_context(ClientSession(read, write))
            await asyncio.wait_for(session.initialize(), timeout=self.settings.timeout_seconds)
            listed = await asyncio.wait_for(session.list_tools(), timeout=self.settings.timeout_seconds)
            names = frozenset(tool.name for tool in listed.tools)
            missing = REQUIRED_TOOLS - names
            if missing:
                raise McpProtocolError(f"ferramentas MCP obrigatórias ausentes: {sorted(missing)}")
            self._stack, self._session, self._tools = stack, session, names
        except asyncio.CancelledError:
            try:
                await stack.aclose()
            except BaseException:
                pass
            raise
        except Exception as exc:
            try:
                await stack.aclose()
            except BaseException:
                pass
            raise McpConnectionError("não foi possível estabelecer a sessão MCP") from exc

    async def encerrar(self) -> None:
        if self._stack is not None:
            await self._stack.aclose()
        self._stack = None
        self._session = None
        self._tools = frozenset()

    async def listar_ferramentas(self) -> frozenset[str]:
        await self.conectar()
        return self._tools

    async def executar_ferramenta(self, nome: str, argumentos: dict[str, object]) -> dict:
        temporary = self._session is None
        if temporary:
            await self.conectar()
        try:
            if nome not in self._tools:
                raise McpProtocolError(f"ferramenta não descoberta: {nome}")
            result = await self._session.call_tool(nome, argumentos)
            if result.isError:
                raise McpProtocolError(f"servidor retornou erro para {nome}")
            payload = result.structuredContent
            if not isinstance(payload, dict):
                raise McpProtocolError(f"resposta estruturada inválida para {nome}")
            return payload
        finally:
            if temporary:
                await self.encerrar()
