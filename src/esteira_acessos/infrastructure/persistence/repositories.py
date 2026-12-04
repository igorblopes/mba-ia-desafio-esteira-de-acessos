from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Sequence

from pydantic import TypeAdapter

from ...domain.models import (
    DecisaoGestor, EventoAuditoria, OperacaoAcesso, Pedido, Pendencia,
    PendenciaAprovacao, PlanoAcessos, ResultadoOperacao, RespostaAprovacao,
    ReferenciaExecucaoWorkflow, TentativaOperacao,
)
from ...domain.enums import DecisaoAprovacao, EstadoAprovacao, EstadoPendencia
from ...domain.value_objects import OperacaoId, PedidoId, PendenciaId, SessionId
from .database import Database, iso
from .errors import ConcurrencyConflict, PersistenceError

_PENDENCIA_ADAPTER = TypeAdapter(Pendencia)


def _json(model) -> str:
    return model.model_dump_json()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class PedidoSqliteRepository:
    def __init__(self, database: Database):
        self.database = database

    async def obter(self, pedido_id: PedidoId) -> Pedido | None:
        with self.database.connection() as connection:
            row = connection.execute("SELECT payload_json FROM pedidos WHERE pedido_id = ?", (pedido_id,)).fetchone()
        return Pedido.model_validate_json(row["payload_json"]) if row else None

    async def salvar(self, pedido: Pedido, expected_version: int | None = None) -> None:
        payload = _json(pedido)
        with self.database.transaction() as connection:
            row = connection.execute("SELECT version FROM pedidos WHERE pedido_id = ?", (pedido.pedido_id,)).fetchone()
            if row is None:
                connection.execute(
                    """INSERT INTO pedidos
                    (pedido_id, texto_original, estado, session_id, payload_json, criado_em, atualizado_em, concluido_em)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        pedido.pedido_id, pedido.texto_original, pedido.estado.value, pedido.session_id,
                        payload, iso(pedido.criado_em), iso(pedido.atualizado_em),
                        iso(pedido.concluido_em) if pedido.concluido_em else None,
                    ),
                )
                return
            current = row["version"]
            if expected_version is not None and expected_version != current:
                raise ConcurrencyConflict(f"versão esperada {expected_version}, atual {current}")
            updated = connection.execute(
                """UPDATE pedidos SET texto_original=?, estado=?, session_id=?, payload_json=?,
                version=version+1, atualizado_em=?, concluido_em=? WHERE pedido_id=? AND version=?""",
                (
                    pedido.texto_original, pedido.estado.value, pedido.session_id, payload,
                    iso(pedido.atualizado_em), iso(pedido.concluido_em) if pedido.concluido_em else None,
                    pedido.pedido_id, current,
                ),
            ).rowcount
            if updated != 1:
                raise ConcurrencyConflict("pedido foi atualizado por outra transação")

    async def atualizar_estado(self, pedido: Pedido, expected_version: int | None = None) -> None:
        await self.salvar(pedido, expected_version=expected_version)


class SessaoPedidoSqliteRepository:
    def __init__(self, database: Database):
        self.database = database

    async def associar(
        self, pedido_id: PedidoId, session_id: SessionId, app_name: str, user_id: str,
    ) -> None:
        with self.database.transaction() as connection:
            owner = connection.execute(
                "SELECT pedido_id FROM pedido_sessoes WHERE session_id = ?", (session_id,)
            ).fetchone()
            if owner and owner["pedido_id"] != pedido_id:
                raise PersistenceError("sessão já associada a outro pedido")
            connection.execute(
                """INSERT INTO pedido_sessoes
                (pedido_id, session_id, app_name, user_id, adk_session_key, associado_em)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(pedido_id) DO UPDATE SET
                session_id=excluded.session_id, app_name=excluded.app_name,
                user_id=excluded.user_id, adk_session_key=excluded.adk_session_key""",
                (pedido_id, session_id, app_name, user_id, f"{app_name}:{user_id}:{session_id}", _now()),
            )

    async def obter_por_pedido(self, pedido_id: PedidoId) -> dict[str, str] | None:
        with self.database.connection() as connection:
            row = connection.execute("SELECT * FROM pedido_sessoes WHERE pedido_id = ?", (pedido_id,)).fetchone()
        return dict(row) if row else None

    async def obter_por_sessao(self, session_id: SessionId) -> dict[str, str] | None:
        with self.database.connection() as connection:
            row = connection.execute("SELECT * FROM pedido_sessoes WHERE session_id = ?", (session_id,)).fetchone()
        return dict(row) if row else None


class WorkflowExecutionSqliteRepository:
    def __init__(self, database: Database):
        self.database = database

    async def salvar(self, reference: ReferenciaExecucaoWorkflow) -> None:
        with self.database.transaction() as connection:
            connection.execute(
                """INSERT INTO workflow_execucoes
                (pedido_id, app_name, user_id, session_id, workflow_name, estado,
                 interrupt_id, invocation_id, node_name, atualizado_em)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(pedido_id) DO UPDATE SET
                app_name=excluded.app_name, user_id=excluded.user_id,
                session_id=excluded.session_id, workflow_name=excluded.workflow_name,
                estado=excluded.estado, interrupt_id=excluded.interrupt_id,
                invocation_id=excluded.invocation_id, node_name=excluded.node_name,
                atualizado_em=excluded.atualizado_em""",
                (
                    reference.pedido_id, reference.app_name, reference.user_id,
                    reference.session_id, reference.workflow_name, reference.estado.value,
                    reference.interrupt_id, reference.invocation_id, reference.node_name,
                    iso(reference.atualizado_em),
                ),
            )

    async def obter_por_pedido(self, pedido_id: PedidoId) -> ReferenciaExecucaoWorkflow | None:
        with self.database.connection() as connection:
            row = connection.execute(
                "SELECT * FROM workflow_execucoes WHERE pedido_id=?", (pedido_id,)
            ).fetchone()
        return ReferenciaExecucaoWorkflow.model_validate(dict(row)) if row else None

    async def obter_por_interrupt(self, interrupt_id: str) -> ReferenciaExecucaoWorkflow | None:
        with self.database.connection() as connection:
            row = connection.execute(
                "SELECT * FROM workflow_execucoes WHERE interrupt_id=?", (interrupt_id,)
            ).fetchone()
        return ReferenciaExecucaoWorkflow.model_validate(dict(row)) if row else None


class PendenciaSqliteRepository:
    def __init__(self, database: Database):
        self.database = database

    async def obter_ativa(self, pedido_id: PedidoId) -> Pendencia | None:
        with self.database.connection() as connection:
            row = connection.execute(
                "SELECT payload_json FROM pendencias WHERE pedido_id = ? AND estado = 'aguardando_resposta'",
                (pedido_id,),
            ).fetchone()
        return _PENDENCIA_ADAPTER.validate_json(row["payload_json"]) if row else None

    async def obter_por_interrupcao(self, pedido_id: PedidoId, interrupt_id: str) -> Pendencia | None:
        """Recupera a pendência correlacionada ao interrupt, inclusive consumida."""
        with self.database.connection() as connection:
            rows = connection.execute(
                "SELECT payload_json FROM pendencias WHERE pedido_id=? ORDER BY criada_em DESC",
                (pedido_id,),
            ).fetchall()
        for row in rows:
            pending = _PENDENCIA_ADAPTER.validate_json(row["payload_json"])
            if pending.adk_interrupt_id == interrupt_id:
                return pending
        return None

    async def salvar(self, pendencia: Pendencia) -> None:
        payload = _json(pendencia)
        with self.database.transaction() as connection:
            connection.execute(
                """INSERT INTO pendencias
                (pendencia_id, pedido_id, tipo, estado, payload_json, criada_em)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(pendencia_id) DO UPDATE SET
                estado=excluded.estado, payload_json=excluded.payload_json,
                version=pendencias.version+1""",
                (
                    pendencia.pendencia_id, pendencia.pedido_id, pendencia.tipo.value,
                    pendencia.estado.value, payload, iso(pendencia.criada_em),
                ),
            )

    async def consumir_atomica(self, pendencia_id: PendenciaId, resposta: object) -> bool:
        pendencia_ref = getattr(resposta, "pendencia_id", None)
        if pendencia_ref != pendencia_id:
            return False
        payload = resposta.model_dump_json() if hasattr(resposta, "model_dump_json") else json.dumps(resposta)
        with self.database.transaction() as connection:
            row = connection.execute(
                """SELECT pedido_id FROM pendencias
                WHERE pendencia_id = ? AND estado = 'aguardando_resposta'""",
                (pendencia_id,),
            ).fetchone()
            if row is None:
                return False
            received = _now()
            connection.execute(
                """INSERT INTO respostas_humanas(pendencia_id, pedido_id, payload_json, recebida_em)
                VALUES (?, ?, ?, ?)""",
                (pendencia_id, row["pedido_id"], payload, received),
            )
            updated = connection.execute(
                """UPDATE pendencias SET estado='consumida', resposta_em=?, consumida_em=?,
                version=version+1 WHERE pendencia_id=? AND estado='aguardando_resposta'""",
                (received, received, pendencia_id),
            ).rowcount
            if updated != 1:
                raise ConcurrencyConflict("pendência mudou durante o consumo")
            return True

    async def consumir_aprovacao_atomica(
        self, pedido_id: PedidoId, resposta: RespostaAprovacao,
    ) -> DecisaoGestor | None:
        """Consome, registra a resposta e grava a decisão numa única transação."""
        if resposta.pendencia_id is None:
            return None
        with self.database.transaction() as connection:
            row = connection.execute(
                """SELECT pedido_id, payload_json FROM pendencias
                WHERE pendencia_id=? AND pedido_id=? AND tipo='aprovacao'
                AND estado='aguardando_resposta'""",
                (resposta.pendencia_id, pedido_id),
            ).fetchone()
            if row is None:
                return None
            pending = _PENDENCIA_ADAPTER.validate_json(row["payload_json"])
            if not isinstance(pending, PendenciaAprovacao):
                return None
            received = resposta.recebida_em.isoformat()
            response_payload = resposta.model_dump_json()
            connection.execute(
                """INSERT INTO respostas_humanas(pendencia_id, pedido_id, payload_json, recebida_em)
                VALUES (?, ?, ?, ?)""",
                (resposta.pendencia_id, pedido_id, response_payload, received),
            )
            decision = DecisaoGestor(
                pedido_id=pedido_id,
                pendencia_id=pending.pendencia_id,
                gestor_id=pending.gestor_id,
                decisao=DecisaoAprovacao.APROVADO if resposta.aprovado else DecisaoAprovacao.RECUSADO,
                recursos_sensiveis=tuple(resource.identidade for resource in pending.recursos_sensiveis),
                decidida_em=resposta.recebida_em,
                estado=(EstadoAprovacao.APROVADA if resposta.aprovado else EstadoAprovacao.RECUSADA),
            )
            connection.execute(
                """INSERT INTO decisoes(pendencia_id, pedido_id, payload_json, decidida_em)
                VALUES (?, ?, ?, ?)""",
                (pending.pendencia_id, pedido_id, _json(decision), received),
            )
            updated = connection.execute(
                """UPDATE pendencias SET estado='consumida', resposta_em=?, consumida_em=?, version=version+1
                WHERE pendencia_id=? AND estado='aguardando_resposta'""",
                (received, received, pending.pendencia_id),
            ).rowcount
            if updated != 1:
                raise ConcurrencyConflict("pendência mudou durante o consumo")
            return decision

    async def resposta_registrada(self, pendencia_id: PendenciaId) -> bool:
        with self.database.connection() as connection:
            return connection.execute(
                "SELECT 1 FROM respostas_humanas WHERE pendencia_id = ?", (pendencia_id,)
            ).fetchone() is not None

    async def associar_interrupcao(
        self, pendencia_id: PendenciaId, interrupt_id: str, session_id: str | None = None,
    ) -> bool:
        """Registra a referência ADK depois que RequestInput emite o evento."""
        with self.database.transaction() as connection:
            row = connection.execute(
                "SELECT payload_json FROM pendencias WHERE pendencia_id=? AND estado='aguardando_resposta'",
                (pendencia_id,),
            ).fetchone()
            if row is None:
                return False
            pending = _PENDENCIA_ADAPTER.validate_json(row["payload_json"])
            updated_pending = pending.model_copy(update={
                "adk_interrupt_id": interrupt_id,
                "adk_session_id": session_id or pending.adk_session_id,
            })
            connection.execute(
                "UPDATE pendencias SET payload_json=?, version=version+1 WHERE pendencia_id=? AND estado='aguardando_resposta'",
                (_json(updated_pending), pendencia_id),
            )
            return True


class PlanoSqliteRepository:
    def __init__(self, database: Database):
        self.database = database

    async def salvar(self, plano: PlanoAcessos) -> None:
        with self.database.transaction() as connection:
            connection.execute(
                """INSERT INTO planos(pedido_id, payload_json, salvo_em) VALUES (?, ?, ?)
                ON CONFLICT(pedido_id) DO UPDATE SET payload_json=excluded.payload_json, salvo_em=excluded.salvo_em""",
                (plano.pedido_id, _json(plano), _now()),
            )

    async def obter(self, pedido_id: PedidoId) -> PlanoAcessos | None:
        with self.database.connection() as connection:
            row = connection.execute("SELECT payload_json FROM planos WHERE pedido_id=?", (pedido_id,)).fetchone()
        return PlanoAcessos.model_validate_json(row["payload_json"]) if row else None


class DecisaoSqliteRepository:
    def __init__(self, database: Database):
        self.database = database

    async def salvar(self, decisao: DecisaoGestor) -> None:
        with self.database.transaction() as connection:
            connection.execute(
                """INSERT INTO decisoes(pendencia_id, pedido_id, payload_json, decidida_em)
                VALUES (?, ?, ?, ?) ON CONFLICT(pendencia_id) DO UPDATE SET
                payload_json=excluded.payload_json, decidida_em=excluded.decidida_em""",
                (decisao.pendencia_id, decisao.pedido_id, _json(decisao), iso(decisao.decidida_em)),
            )

    async def obter(self, pendencia_id: PendenciaId) -> DecisaoGestor | None:
        with self.database.connection() as connection:
            row = connection.execute(
                "SELECT payload_json FROM decisoes WHERE pendencia_id=?", (pendencia_id,)
            ).fetchone()
        return DecisaoGestor.model_validate_json(row["payload_json"]) if row else None


class OperacaoSqliteRepository:
    def __init__(self, database: Database):
        self.database = database

    async def salvar(self, operacao: OperacaoAcesso) -> None:
        with self.database.transaction() as connection:
            connection.execute(
                """INSERT INTO operacoes
                (operacao_id, pedido_id, chave_idempotencia, estado, payload_json, criada_em)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(operacao_id) DO UPDATE SET estado=excluded.estado, payload_json=excluded.payload_json""",
                (
                    operacao.operacao_id, operacao.pedido_id, operacao.chave_idempotencia,
                    operacao.estado.value, _json(operacao), iso(operacao.criada_em),
                ),
            )
            for tentativa in operacao.tentativas:
                connection.execute(
                    """INSERT INTO tentativas(tentativa_id, operacao_id, numero, payload_json)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(tentativa_id) DO UPDATE SET payload_json=excluded.payload_json""",
                    (tentativa.tentativa_id, operacao.operacao_id, tentativa.numero, _json(tentativa)),
                )
            if operacao.resultado:
                connection.execute(
                    """INSERT INTO resultados_operacoes(operacao_id, payload_json, salvo_em)
                    VALUES (?, ?, ?) ON CONFLICT(operacao_id) DO UPDATE SET
                    payload_json=excluded.payload_json, salvo_em=excluded.salvo_em""",
                    (operacao.operacao_id, _json(operacao.resultado), _now()),
                )

    async def obter(self, operacao_id: OperacaoId) -> OperacaoAcesso | None:
        with self.database.connection() as connection:
            row = connection.execute("SELECT payload_json FROM operacoes WHERE operacao_id=?", (operacao_id,)).fetchone()
        return OperacaoAcesso.model_validate_json(row["payload_json"]) if row else None

    async def registrar_resultado(self, resultado: ResultadoOperacao) -> None:
        with self.database.transaction() as connection:
            connection.execute(
                """UPDATE operacoes SET estado=?, payload_json=json_set(payload_json, '$.resultado', json(?))
                WHERE operacao_id=?""",
                ("concluida" if not resultado.requer_reconciliacao else "aguardando_reconciliacao", _json(resultado), resultado.operacao_id),
            )
            connection.execute(
                """INSERT INTO resultados_operacoes(operacao_id, payload_json, salvo_em)
                VALUES (?, ?, ?) ON CONFLICT(operacao_id) DO UPDATE SET
                payload_json=excluded.payload_json, salvo_em=excluded.salvo_em""",
                (resultado.operacao_id, _json(resultado), _now()),
            )


class AuditoriaSqliteRepository:
    def __init__(self, database: Database):
        self.database = database

    async def registrar(self, evento: EventoAuditoria) -> None:
        with self.database.transaction() as connection:
            connection.execute(
                """INSERT INTO auditoria(evento_id, pedido_id, sequencia, ocorrido_em, payload_json)
                VALUES (?, ?, ?, ?, ?)""",
                (evento.evento_id, evento.pedido_id, evento.sequencia, iso(evento.ocorrido_em), _json(evento)),
            )

    async def registrar_novo(self, evento: EventoAuditoria) -> EventoAuditoria:
        """Persiste um fato com sequência por pedido dentro da mesma transação."""
        with self.database.transaction() as connection:
            row = connection.execute(
                "SELECT COALESCE(MAX(sequencia), -1) + 1 AS proxima FROM auditoria WHERE pedido_id = ?",
                (evento.pedido_id,),
            ).fetchone()
            persisted = evento.model_copy(update={"sequencia": row["proxima"]})
            connection.execute(
                """INSERT INTO auditoria(evento_id, pedido_id, sequencia, ocorrido_em, payload_json)
                VALUES (?, ?, ?, ?, ?)""",
                (
                    persisted.evento_id, persisted.pedido_id, persisted.sequencia,
                    iso(persisted.ocorrido_em), _json(persisted),
                ),
            )
        return persisted

    async def listar_por_pedido(self, pedido_id: PedidoId) -> Sequence[EventoAuditoria]:
        with self.database.connection() as connection:
            rows = connection.execute(
                "SELECT payload_json FROM auditoria WHERE pedido_id=? ORDER BY sequencia, ocorrido_em, evento_id",
                (pedido_id,),
            ).fetchall()
        return tuple(EventoAuditoria.model_validate_json(row["payload_json"]) for row in rows)


def create_adk_session_service(database: Database):
    """Cria a sessão nativa persistente do ADK sem expor ADK ao domínio."""
    from google.adk.sessions.sqlite_session_service import SqliteSessionService

    database.initialize()
    return SqliteSessionService(str(database.settings.path))
