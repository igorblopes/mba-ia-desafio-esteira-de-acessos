"""Validação manual contra o simulador: execute nimbus-sistemas antes deste script."""
from __future__ import annotations

import asyncio
import json

import httpx

from esteira_acessos.application.resilience import (
    ChatResilientStrategy, CloudResilientStrategy, ResilientOperationExecutor, criar_operacao,
)
from esteira_acessos.domain.enums import SistemaExterno, TipoOperacao
from esteira_acessos.domain.models import Colaborador, RecursoAcesso
from esteira_acessos.infrastructure.http import ChatHttpAdapter, CloudHttpAdapter, HttpClient


async def main() -> None:
    async with httpx.AsyncClient() as admin:
        await admin.post("http://localhost:8100/admin/reset")
        await admin.post("http://localhost:8100/admin/falhas", json={"chat": {"modo": "indisponivel", "vezes": 3}})
    collaborator = Colaborador(id="experimento", nome="Teste Resiliente", email="teste.resiliente@nimbus.dev")
    async with HttpClient() as client:
        executor = ResilientOperationExecutor()
        chat = ChatResilientStrategy(ChatHttpAdapter(client), executor)
        chat_operation = criar_operacao(
            "experimento-chat", TipoOperacao.CONCEDER,
            RecursoAcesso(sistema=SistemaExterno.CHAT, recurso="engenharia", colaborador_id=collaborator.id),
        )
        chat_result = await chat.adicionar(chat_operation, collaborator, "engenharia")
        async with httpx.AsyncClient() as admin:
            await admin.post("http://localhost:8100/admin/falhas", json={"nuvem": {"modo": "grava_e_falha", "vezes": 1}})
        cloud = CloudResilientStrategy(CloudHttpAdapter(client), executor)
        cloud_operation = criar_operacao(
            "experimento-nuvem", TipoOperacao.CONCEDER,
            RecursoAcesso(sistema=SistemaExterno.NUVEM, recurso="read-only", colaborador_id=collaborator.id),
        )
        cloud_result = await cloud.criar(cloud_operation, collaborator, "read-only")
    async with httpx.AsyncClient() as admin:
        registro = (await admin.get("http://localhost:8100/admin/registro")).json()
        chat_records = (await admin.get("http://localhost:8100/chat/canais/engenharia/membros")).json()["registros"]
        cloud_records = (await admin.get("http://localhost:8100/nuvem/papeis", params={"email": collaborator.email})).json()["atribuicoes"]
        print(json.dumps({
            "chat_resultado": chat_result.semantico.value,
            "chat_tentativas": len(chat_operation.tentativas),
            "chat_registros": len(chat_records),
            "nuvem_resultado": cloud_result.semantico.value,
            "nuvem_posts": sum(item["sistema"] == "nuvem" and item["operacao"] == "atribuir_papel" for item in registro),
            "nuvem_atribuicoes": len(cloud_records),
        }, ensure_ascii=False))
        await admin.post("http://localhost:8100/admin/reset")


if __name__ == "__main__":
    asyncio.run(main())
