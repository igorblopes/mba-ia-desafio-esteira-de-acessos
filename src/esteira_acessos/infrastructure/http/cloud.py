from __future__ import annotations

from collections.abc import Sequence

from ...domain.enums import ResultadoSemantico, SistemaExterno
from ...domain.models import Colaborador, RecursoAcesso, ResultadoOperacao
from .base import HttpAdapterBase, result


class CloudHttpAdapter(HttpAdapterBase):
    async def criar_atribuicao(self, colaborador: Colaborador, papel: str, chave_idempotencia: str) -> ResultadoOperacao:
        email = str(colaborador.email or "")
        resource = RecursoAcesso(sistema=SistemaExterno.NUVEM, recurso=papel, colaborador_id=colaborador.id)
        try:
            response = await self._request("POST", "/nuvem/papeis", json={"email": email, "papel": papel})
        except Exception as exc:
            return result(SistemaExterno.NUVEM, resource, chave_idempotencia, ResultadoSemantico.RESULTADO_AMBIGUO, detail=str(exc), timeout=getattr(exc, "timeout", False))
        if response.status_code == 504:
            return result(SistemaExterno.NUVEM, resource, chave_idempotencia, ResultadoSemantico.RESULTADO_AMBIGUO, status=504, detail="resposta ambígua; consultar atribuições antes de repetir")
        semantic = self._write_semantic(response)
        try:
            payload = self._json(response) if response.status_code == 201 else {}
        except Exception as exc:
            return result(SistemaExterno.NUVEM, resource, chave_idempotencia, ResultadoSemantico.RESULTADO_AMBIGUO, status=response.status_code, detail=f"resposta após escrita inválida: {exc}")
        external_id = payload.get("id")
        if response.status_code == 201 and not isinstance(external_id, str):
            return result(SistemaExterno.NUVEM, resource, chave_idempotencia, ResultadoSemantico.RESULTADO_AMBIGUO, status=response.status_code, detail="criação sem identificador externo")
        return result(SistemaExterno.NUVEM, resource, chave_idempotencia, semantic, status=response.status_code, external_id=external_id)

    async def listar_atribuicoes(self, colaborador: Colaborador) -> Sequence[ResultadoOperacao]:
        email = str(colaborador.email or "")
        response = await self._request("GET", "/nuvem/papeis", params={"email": email})
        payload = self._json(response)
        assignments = payload.get("atribuicoes")
        if response.status_code != 200 or not isinstance(assignments, list) or any(not isinstance(item, dict) for item in assignments):
            raise ValueError("resposta de atribuições da nuvem incompatível")
        values = []
        for item in assignments:
            if not all(isinstance(item.get(key), str) for key in ("id", "email", "papel")):
                raise ValueError("atribuição da nuvem sem identidade completa")
            resource = RecursoAcesso(sistema=SistemaExterno.NUVEM, recurso=item["papel"], colaborador_id=colaborador.id, identificador_externo=item["id"])
            values.append(result(SistemaExterno.NUVEM, resource, f"lookup:{item['id']}", ResultadoSemantico.JA_EXISTENTE, status=200, external_id=item["id"]))
        return tuple(values)

    async def remover_atribuicao(self, identificador_externo: str, chave_idempotencia: str) -> ResultadoOperacao:
        resource = RecursoAcesso(sistema=SistemaExterno.NUVEM, recurso="atribuicao", colaborador_id="desconhecido", identificador_externo=identificador_externo)
        try:
            response = await self._request("DELETE", f"/nuvem/papeis/{self.client.segment(identificador_externo)}")
        except Exception as exc:
            return result(SistemaExterno.NUVEM, resource, chave_idempotencia, ResultadoSemantico.RESULTADO_AMBIGUO, detail=str(exc), timeout=getattr(exc, "timeout", False))
        semantic = ResultadoSemantico.JA_AUSENTE if response.status_code == 404 else (
            ResultadoSemantico.REMOVIDO if response.status_code == 204 else self._write_semantic(response)
        )
        return result(SistemaExterno.NUVEM, resource, chave_idempotencia, semantic, status=response.status_code, external_id=identificador_externo)
