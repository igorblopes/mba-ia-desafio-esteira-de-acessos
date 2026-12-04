from __future__ import annotations

from ...domain.enums import EstadoOperacao, ResultadoSemantico, SistemaExterno, TipoOperacao
from ...domain.models import Colaborador, OperacaoAcesso, ResultadoOperacao
from ...infrastructure.http.base import result
from ...infrastructure.http.chat import ChatHttpAdapter
from ...infrastructure.http.cloud import CloudHttpAdapter
from ...infrastructure.http.email import EmailHttpAdapter
from ...infrastructure.http.github import GitHubHttpAdapter
from .executor import ResilientOperationExecutor


def _same_operation(outcome: ResultadoOperacao, operation: OperacaoAcesso) -> ResultadoOperacao:
    return outcome.model_copy(update={"operacao_id": operation.operacao_id})


class EmailResilientStrategy:
    def __init__(self, adapter: EmailHttpAdapter, executor: ResilientOperationExecutor):
        self.adapter, self.executor = adapter, executor

    async def criar(self, operation: OperacaoAcesso, collaborator: Colaborador) -> ResultadoOperacao:
        async def reconcile(op):
            for item in await self.adapter.listar_contas():
                if str(item.email) == str(collaborator.email):
                    return _same_operation(result(SistemaExterno.EMAIL, operation.recurso, operation.chave_idempotencia, ResultadoSemantico.JA_EXISTENTE, external_id=str(item.email)), operation)
            return None
        return await self.executor.executar(operation, lambda op: self.adapter.criar_conta(collaborator, op.chave_idempotencia), reconcile)

    async def remover(self, operation: OperacaoAcesso, email: str) -> ResultadoOperacao:
        async def reconcile(op):
            if not any(str(item.email) == email for item in await self.adapter.listar_contas()):
                return _same_operation(result(SistemaExterno.EMAIL, operation.recurso, operation.chave_idempotencia, ResultadoSemantico.JA_AUSENTE, external_id=email), operation)
            return None
        return await self.executor.executar(operation, lambda op: self.adapter.remover_conta(email, op.chave_idempotencia), reconcile)


class GitHubResilientStrategy:
    def __init__(self, adapter: GitHubHttpAdapter, executor: ResilientOperationExecutor):
        self.adapter, self.executor = adapter, executor

    async def adicionar(self, operation: OperacaoAcesso, collaborator: Colaborador, time_id: str) -> ResultadoOperacao:
        async def reconcile(op):
            if any(str(item.email) == str(collaborator.email) for item in await self.adapter.listar_membros(time_id)):
                return _same_operation(result(SistemaExterno.GITHUB, operation.recurso, operation.chave_idempotencia, ResultadoSemantico.JA_EXISTENTE, external_id=str(collaborator.email)), operation)
            return None
        return await self.executor.executar(operation, lambda op: self.adapter.adicionar_ao_time(collaborator, time_id, op.chave_idempotencia), reconcile)

    async def remover(self, operation: OperacaoAcesso, collaborator: Colaborador, time_id: str) -> ResultadoOperacao:
        async def reconcile(op):
            if not any(str(item.email) == str(collaborator.email) for item in await self.adapter.listar_membros(time_id)):
                return _same_operation(result(SistemaExterno.GITHUB, operation.recurso, operation.chave_idempotencia, ResultadoSemantico.JA_AUSENTE), operation)
            return None
        return await self.executor.executar(operation, lambda op: self.adapter.remover_do_time(collaborator, time_id, op.chave_idempotencia), reconcile)


class ChatResilientStrategy:
    def __init__(self, adapter: ChatHttpAdapter, executor: ResilientOperationExecutor):
        self.adapter, self.executor = adapter, executor

    async def adicionar(self, operation: OperacaoAcesso, collaborator: Colaborador, channel: str) -> ResultadoOperacao:
        async def reconcile(op):
            if any(str(item.email) == str(collaborator.email) for item in await self.adapter.listar_membros(channel)):
                return _same_operation(result(SistemaExterno.CHAT, operation.recurso, operation.chave_idempotencia, ResultadoSemantico.JA_EXISTENTE), operation)
            return None
        return await self.executor.executar(operation, lambda op: self.adapter.adicionar_ao_canal(collaborator, channel, op.chave_idempotencia), reconcile)

    async def remover(self, operation: OperacaoAcesso, collaborator: Colaborador, channel: str) -> ResultadoOperacao:
        async def reconcile(op):
            if not any(str(item.email) == str(collaborator.email) for item in await self.adapter.listar_membros(channel)):
                return _same_operation(result(SistemaExterno.CHAT, operation.recurso, operation.chave_idempotencia, ResultadoSemantico.JA_AUSENTE), operation)
            return None
        return await self.executor.executar(operation, lambda op: self.adapter.remover_do_canal(collaborator, channel, op.chave_idempotencia), reconcile)


class CloudResilientStrategy:
    def __init__(self, adapter: CloudHttpAdapter, executor: ResilientOperationExecutor):
        self.adapter, self.executor = adapter, executor

    async def criar(self, operation: OperacaoAcesso, collaborator: Colaborador, papel: str) -> ResultadoOperacao:
        async def lookup():
            for item in await self.adapter.listar_atribuicoes(collaborator):
                if item.recurso.recurso == papel:
                    return _same_operation(item.model_copy(update={"semantico": ResultadoSemantico.JA_EXISTENTE}), operation)
            return None
        existing = await lookup()
        if existing:
            operation.estado = EstadoOperacao.CONCLUIDA
            operation.resultado = existing
            await self.executor._save(operation)
            return existing
        return await self.executor.executar(operation, lambda op: self.adapter.criar_atribuicao(collaborator, papel, op.chave_idempotencia), lambda op: lookup())

    async def remover(self, operation: OperacaoAcesso, identificador_externo: str, collaborator: Colaborador | None = None) -> ResultadoOperacao:
        async def reconcile(op):
            if collaborator is None:
                return None
            assignments = await self.adapter.listar_atribuicoes(collaborator)
            if not any(item.identificador_externo == identificador_externo for item in assignments):
                return _same_operation(result(SistemaExterno.NUVEM, operation.recurso, operation.chave_idempotencia, ResultadoSemantico.JA_AUSENTE, external_id=identificador_externo), operation)
            return None
        return await self.executor.executar(operation, lambda op: self.adapter.remover_atribuicao(identificador_externo, op.chave_idempotencia), reconcile)
