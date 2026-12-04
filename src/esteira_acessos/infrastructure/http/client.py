from __future__ import annotations

import os
from dataclasses import dataclass
from urllib.parse import quote

import httpx


class HttpIntegrationError(RuntimeError):
    pass


class HttpConfigurationError(HttpIntegrationError):
    pass


class HttpTransportError(HttpIntegrationError):
    def __init__(self, message: str, *, timeout: bool = False):
        super().__init__(message)
        self.timeout = timeout


@dataclass(frozen=True)
class HttpSettings:
    base_url: str = "http://localhost:8100"
    connect_timeout: float = 5.0
    read_timeout: float = 15.0
    write_timeout: float = 15.0
    pool_timeout: float = 5.0

    @classmethod
    def from_environment(cls) -> "HttpSettings":
        values = {}
        for field, env_name in (
            ("connect_timeout", "NIMBUS_HTTP_CONNECT_TIMEOUT"),
            ("read_timeout", "NIMBUS_HTTP_READ_TIMEOUT"),
            ("write_timeout", "NIMBUS_HTTP_WRITE_TIMEOUT"),
            ("pool_timeout", "NIMBUS_HTTP_POOL_TIMEOUT"),
        ):
            raw = os.getenv(env_name)
            if raw is not None:
                try:
                    values[field] = float(raw)
                except ValueError as exc:
                    raise HttpConfigurationError(f"{env_name} deve ser numérico") from exc
        settings = cls(base_url=os.getenv("NIMBUS_SISTEMAS_BASE_URL", cls.base_url), **values)
        if not settings.base_url.startswith(("http://", "https://")):
            raise HttpConfigurationError("NIMBUS_SISTEMAS_BASE_URL deve ser HTTP ou HTTPS")
        if any(value <= 0 for value in (
            settings.connect_timeout, settings.read_timeout,
            settings.write_timeout, settings.pool_timeout,
        )):
            raise HttpConfigurationError("timeouts HTTP devem ser positivos")
        return settings


class HttpClient:
    """Cliente assíncrono compartilhável; não faz retry automático."""

    def __init__(self, settings: HttpSettings | None = None):
        self.settings = settings or HttpSettings.from_environment()
        self._client: httpx.AsyncClient | None = None

    async def __aenter__(self) -> "HttpClient":
        await self.open()
        return self

    async def __aexit__(self, exc_type, exc, traceback) -> None:
        await self.close()

    async def open(self) -> None:
        if self._client is None:
            timeout = httpx.Timeout(
                connect=self.settings.connect_timeout,
                read=self.settings.read_timeout,
                write=self.settings.write_timeout,
                pool=self.settings.pool_timeout,
            )
            self._client = httpx.AsyncClient(base_url=self.settings.base_url, timeout=timeout)

    async def close(self) -> None:
        if self._client is not None:
            await self._client.aclose()
        self._client = None

    async def request(self, method: str, path: str, **kwargs) -> httpx.Response:
        temporary = self._client is None
        if temporary:
            await self.open()
        assert self._client is not None
        try:
            return await self._client.request(method, path, **kwargs)
        except httpx.TimeoutException as exc:
            raise HttpTransportError("timeout na comunicação HTTP", timeout=True) from exc
        except httpx.TransportError as exc:
            raise HttpTransportError("falha de transporte HTTP") from exc
        finally:
            if temporary:
                await self.close()

    @staticmethod
    def segment(value: str) -> str:
        return quote(value, safe="")
