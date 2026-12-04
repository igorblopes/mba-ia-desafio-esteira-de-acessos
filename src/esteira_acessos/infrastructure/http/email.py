from __future__ import annotations

from collections.abc import Sequence

from ...domain.enums import ResultadoSemantico, SistemaExterno
from ...domain.models import Colaborador, RecursoAcesso, ResultadoOperacao
from ...domain.value_objects import EmailCorporativo
from .base import HttpAdapterBase, result


class EmailHttpAdapter(HttpAdapterBase):
    async def criar_conta(self, colaborador: Colaborador, chave_idempotencia: str) -> ResultadoOperacao:
        email = str(colaborador.email or EmailCorporativo.a_partir_do_nome(colaborador.nome))
        resource = RecursoAcesso(sistema=SistemaExterno.EMAIL, recurso="conta", colaborador_id=colaborador.id, identificador_externo=email)
        try:
            response = await self._request("POST", "/email/contas", json={"email": email})
        except Exception as exc:
            return result(SistemaExterno.EMAIL, resource, chave_idempotencia, ResultadoSemantico.RESULTADO_AMBIGUO, detail=str(exc), timeout=getattr(exc, "timeout", False))
        semantic = ResultadoSemantico.JA_EXISTENTE if response.status_code == 409 else self._write_semantic(response)
        external = email if response.status_code in {201, 409} else None
        return result(SistemaExterno.EMAIL, resource, chave_idempotencia, semantic, status=response.status_code, external_id=external)

    async def listar_contas(self) -> Sequence[Colaborador]:
        response = await self._request("GET", "/email/contas")
        payload = self._json(response)
        contas = payload.get("contas")
        if response.status_code != 200 or not isinstance(contas, list) or any(not isinstance(e, str) for e in contas):
            raise ValueError("resposta de contas incompatível")
        return tuple(Colaborador(id=f"email:{email}", nome=email, email=email) for email in contas)

    async def remover_conta(self, email: str, chave_idempotencia: str) -> ResultadoOperacao:
        resource = RecursoAcesso(sistema=SistemaExterno.EMAIL, recurso="conta", colaborador_id=email, identificador_externo=email)
        try:
            response = await self._request("DELETE", f"/email/contas/{self.client.segment(email)}")
        except Exception as exc:
            return result(SistemaExterno.EMAIL, resource, chave_idempotencia, ResultadoSemantico.RESULTADO_AMBIGUO, detail=str(exc), timeout=getattr(exc, "timeout", False))
        semantic = ResultadoSemantico.JA_AUSENTE if response.status_code == 404 else (
            ResultadoSemantico.REMOVIDO if response.status_code == 204 else self._write_semantic(response)
        )
        return result(SistemaExterno.EMAIL, resource, chave_idempotencia, semantic, status=response.status_code, external_id=email)
