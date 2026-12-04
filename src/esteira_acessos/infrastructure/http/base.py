from __future__ import annotations

import hashlib
from datetime import datetime, timezone

from ...domain.enums import ResultadoSemantico, SistemaExterno
from ...domain.models import RecursoAcesso, ResultadoOperacao
from .client import HttpClient, HttpIntegrationError, HttpTransportError


def agora() -> datetime:
    return datetime.now(timezone.utc)


def operation_id(system: str, key: str) -> str:
    digest = hashlib.sha256(f"{system}:{key}".encode()).hexdigest()[:32]
    return f"http_{digest}"


def result(
    system: SistemaExterno,
    resource: RecursoAcesso,
    key: str,
    semantic: ResultadoSemantico,
    *,
    status: int | None = None,
    external_id: str | None = None,
    detail: str | None = None,
    timeout: bool = False,
) -> ResultadoOperacao:
    now = agora()
    return ResultadoOperacao(
        sistema=system, operacao_id=operation_id(system.value, key), recurso=resource,
        semantico=semantic, codigo_http=status, identificador_externo=external_id,
        iniciou_em=now, terminou_em=now, detalhe=detail,
        requer_reconciliacao=semantic == ResultadoSemantico.RESULTADO_AMBIGUO,
        timeout_local=timeout,
    )


class HttpAdapterBase:
    def __init__(self, client: HttpClient | None = None):
        self.client = client or HttpClient()
        self._owns_client = client is None

    async def __aenter__(self):
        await self.client.open()
        return self

    async def __aexit__(self, exc_type, exc, traceback):
        if self._owns_client:
            await self.client.close()

    async def _request(self, method: str, path: str, **kwargs):
        return await self.client.request(method, path, **kwargs)

    @staticmethod
    def _json(response):
        try:
            value = response.json()
        except ValueError as exc:
            raise HttpIntegrationError("resposta HTTP não contém JSON válido") from exc
        if not isinstance(value, dict):
            raise HttpIntegrationError("resposta HTTP não contém objeto JSON")
        return value

    @staticmethod
    def _write_semantic(response, *, timeout: bool = False) -> ResultadoSemantico:
        if timeout or response.status_code == 504:
            return ResultadoSemantico.RESULTADO_AMBIGUO
        if response.status_code == 503:
            return ResultadoSemantico.FALHA_TRANSITORIA_SEM_EFEITO
        if 200 <= response.status_code < 300:
            return ResultadoSemantico.CRIADO
        return ResultadoSemantico.FALHA_PERMANENTE
