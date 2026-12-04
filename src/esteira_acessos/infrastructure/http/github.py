from __future__ import annotations

from collections.abc import Sequence

from ...domain.enums import ResultadoSemantico, SistemaExterno
from ...domain.models import Colaborador, RecursoAcesso, ResultadoOperacao
from .base import HttpAdapterBase, result


class GitHubHttpAdapter(HttpAdapterBase):
    async def adicionar_ao_time(self, colaborador: Colaborador, time_id: str, chave_idempotencia: str) -> ResultadoOperacao:
        email = str(colaborador.email or "")
        resource = RecursoAcesso(sistema=SistemaExterno.GITHUB, recurso=time_id, colaborador_id=colaborador.id)
        try:
            response = await self._request("PUT", f"/github/times/{self.client.segment(time_id)}/membros/{self.client.segment(email)}")
        except Exception as exc:
            return result(SistemaExterno.GITHUB, resource, chave_idempotencia, ResultadoSemantico.RESULTADO_AMBIGUO, detail=str(exc), timeout=getattr(exc, "timeout", False))
        try:
            payload = self._json(response) if response.status_code == 200 else {}
        except Exception as exc:
            return result(SistemaExterno.GITHUB, resource, chave_idempotencia, ResultadoSemantico.RESULTADO_AMBIGUO, status=response.status_code, detail=f"resposta após escrita inválida: {exc}")
        semantic = ResultadoSemantico.JA_EXISTENTE if payload.get("ja_era_membro") is True else self._write_semantic(response)
        return result(SistemaExterno.GITHUB, resource, chave_idempotencia, semantic, status=response.status_code, external_id=email)

    async def listar_membros(self, time_id: str) -> Sequence[Colaborador]:
        response = await self._request("GET", f"/github/times/{self.client.segment(time_id)}/membros")
        payload = self._json(response)
        members = payload.get("membros")
        if response.status_code != 200 or not isinstance(members, list) or any(not isinstance(e, str) for e in members):
            raise ValueError("resposta de membros GitHub incompatível")
        return tuple(Colaborador(id=f"github:{time_id}:{email}", nome=email, email=email, time_id=time_id) for email in members)

    async def remover_do_time(self, colaborador: Colaborador, time_id: str, chave_idempotencia: str) -> ResultadoOperacao:
        email = str(colaborador.email or "")
        resource = RecursoAcesso(sistema=SistemaExterno.GITHUB, recurso=time_id, colaborador_id=colaborador.id)
        try:
            response = await self._request("DELETE", f"/github/times/{self.client.segment(time_id)}/membros/{self.client.segment(email)}")
        except Exception as exc:
            return result(SistemaExterno.GITHUB, resource, chave_idempotencia, ResultadoSemantico.RESULTADO_AMBIGUO, detail=str(exc), timeout=getattr(exc, "timeout", False))
        semantic = ResultadoSemantico.REMOVIDO if response.status_code == 204 else self._write_semantic(response)
        return result(SistemaExterno.GITHUB, resource, chave_idempotencia, semantic, status=response.status_code, external_id=email)
