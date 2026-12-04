from __future__ import annotations

from collections.abc import Sequence

from ...domain.enums import ResultadoSemantico, SistemaExterno
from ...domain.models import Colaborador, RecursoAcesso, ResultadoOperacao
from .base import HttpAdapterBase, result


class ChatHttpAdapter(HttpAdapterBase):
    async def adicionar_ao_canal(self, colaborador: Colaborador, canal: str, chave_idempotencia: str) -> ResultadoOperacao:
        email = str(colaborador.email or "")
        resource = RecursoAcesso(sistema=SistemaExterno.CHAT, recurso=canal, colaborador_id=colaborador.id)
        try:
            response = await self._request(
                "POST", f"/chat/canais/{self.client.segment(canal)}/membros",
                json={"email": email}, headers={"Idempotency-Key": chave_idempotencia},
            )
        except Exception as exc:
            return result(SistemaExterno.CHAT, resource, chave_idempotencia, ResultadoSemantico.RESULTADO_AMBIGUO, detail=str(exc), timeout=getattr(exc, "timeout", False))
        try:
            payload = self._json(response) if response.status_code in {200, 201} else {}
        except Exception as exc:
            return result(SistemaExterno.CHAT, resource, chave_idempotencia, ResultadoSemantico.RESULTADO_AMBIGUO, status=response.status_code, detail=f"resposta após escrita inválida: {exc}")
        semantic = ResultadoSemantico.JA_EXISTENTE if response.status_code == 200 else self._write_semantic(response)
        return result(SistemaExterno.CHAT, resource, chave_idempotencia, semantic, status=response.status_code, external_id=str(payload.get("id")) if payload.get("id") is not None else None)

    async def listar_membros(self, canal: str) -> Sequence[Colaborador]:
        response = await self._request("GET", f"/chat/canais/{self.client.segment(canal)}/membros")
        payload = self._json(response)
        records = payload.get("registros")
        if response.status_code != 200 or not isinstance(records, list) or any(not isinstance(item, dict) for item in records):
            raise ValueError("resposta de membros do chat incompatível")
        result_items = []
        for item in records:
            if not isinstance(item.get("id"), str) or not isinstance(item.get("email"), str):
                raise ValueError("registro de membro do chat incompatível")
            result_items.append(Colaborador(id=item["id"], nome=item["email"], email=item["email"]))
        return tuple(result_items)

    async def remover_do_canal(self, colaborador: Colaborador, canal: str, chave_idempotencia: str) -> ResultadoOperacao:
        email = str(colaborador.email or "")
        resource = RecursoAcesso(sistema=SistemaExterno.CHAT, recurso=canal, colaborador_id=colaborador.id)
        try:
            response = await self._request("DELETE", f"/chat/canais/{self.client.segment(canal)}/membros/{self.client.segment(email)}")
        except Exception as exc:
            return result(SistemaExterno.CHAT, resource, chave_idempotencia, ResultadoSemantico.RESULTADO_AMBIGUO, detail=str(exc), timeout=getattr(exc, "timeout", False))
        semantic = ResultadoSemantico.REMOVIDO if response.status_code == 204 else self._write_semantic(response)
        return result(SistemaExterno.CHAT, resource, chave_idempotencia, semantic, status=response.status_code, external_id=email)
