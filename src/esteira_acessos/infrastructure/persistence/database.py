from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

from .errors import StorageConfigurationError

SCHEMA_VERSION = 1


@dataclass(frozen=True)
class DatabaseSettings:
    path: Path
    busy_timeout_ms: int = 5_000
    wal: bool = True

    @classmethod
    def from_environment(cls, project_root: Path | None = None) -> "DatabaseSettings":
        configured = os.getenv("NIMBUS_DATABASE_PATH")
        if configured:
            path = Path(configured).expanduser()
        else:
            root = project_root or Path.cwd()
            path = root / "var" / "esteira.sqlite3"
        if path.name in {"", ".", ".."} or path.suffix.lower() not in {".db", ".sqlite", ".sqlite3"}:
            raise StorageConfigurationError("NIMBUS_DATABASE_PATH deve apontar para um arquivo SQLite")
        return cls(path=path.resolve())


class Database:
    """Inicializa e fornece conexões curtas para o banco da aplicação."""

    def __init__(self, settings: DatabaseSettings):
        self.settings = settings

    def initialize(self) -> None:
        self.settings.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as connection:
            current = connection.execute("SELECT version FROM schema_version ORDER BY version DESC LIMIT 1").fetchone()
            if current is None:
                connection.execute("INSERT INTO schema_version(version) VALUES (?)", (SCHEMA_VERSION,))
            elif current[0] != SCHEMA_VERSION:
                raise StorageConfigurationError(
                    f"schema incompatível: encontrado {current[0]}, esperado {SCHEMA_VERSION}"
                )

    def connection(self) -> sqlite3.Connection:
        connection = sqlite3.connect(
            self.settings.path,
            timeout=self.settings.busy_timeout_ms / 1000,
            isolation_level=None,
            check_same_thread=False,
        )
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute(f"PRAGMA busy_timeout = {self.settings.busy_timeout_ms}")
        if self.settings.wal:
            connection.execute("PRAGMA journal_mode = WAL")
        connection.executescript(SCHEMA_SQL)
        return connection

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        connection = self.connection()
        try:
            connection.execute("BEGIN IMMEDIATE")
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS schema_version (
    version INTEGER PRIMARY KEY,
    applied_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE IF NOT EXISTS pedidos (
    pedido_id TEXT PRIMARY KEY,
    texto_original TEXT NOT NULL,
    estado TEXT NOT NULL,
    session_id TEXT,
    payload_json TEXT NOT NULL,
    version INTEGER NOT NULL DEFAULT 1,
    criado_em TEXT NOT NULL,
    atualizado_em TEXT NOT NULL,
    concluido_em TEXT
);

CREATE TABLE IF NOT EXISTS pedido_sessoes (
    pedido_id TEXT PRIMARY KEY REFERENCES pedidos(pedido_id) ON DELETE CASCADE,
    session_id TEXT NOT NULL UNIQUE,
    app_name TEXT NOT NULL,
    user_id TEXT NOT NULL,
    adk_session_key TEXT NOT NULL,
    associado_em TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS workflow_execucoes (
    pedido_id TEXT PRIMARY KEY REFERENCES pedidos(pedido_id) ON DELETE CASCADE,
    app_name TEXT NOT NULL,
    user_id TEXT NOT NULL,
    session_id TEXT NOT NULL UNIQUE,
    workflow_name TEXT NOT NULL,
    estado TEXT NOT NULL,
    interrupt_id TEXT,
    invocation_id TEXT,
    node_name TEXT,
    atualizado_em TEXT NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_workflow_interrupt
ON workflow_execucoes(interrupt_id) WHERE interrupt_id IS NOT NULL;

CREATE TABLE IF NOT EXISTS pendencias (
    pendencia_id TEXT PRIMARY KEY,
    pedido_id TEXT NOT NULL REFERENCES pedidos(pedido_id),
    tipo TEXT NOT NULL,
    estado TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    criada_em TEXT NOT NULL,
    resposta_em TEXT,
    consumida_em TEXT,
    version INTEGER NOT NULL DEFAULT 1
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_pendencia_ativa_por_pedido
ON pendencias(pedido_id) WHERE estado = 'aguardando_resposta';

CREATE TABLE IF NOT EXISTS respostas_humanas (
    resposta_id INTEGER PRIMARY KEY AUTOINCREMENT,
    pendencia_id TEXT NOT NULL UNIQUE REFERENCES pendencias(pendencia_id),
    pedido_id TEXT NOT NULL REFERENCES pedidos(pedido_id),
    payload_json TEXT NOT NULL,
    recebida_em TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS decisoes (
    pendencia_id TEXT PRIMARY KEY REFERENCES pendencias(pendencia_id),
    pedido_id TEXT NOT NULL REFERENCES pedidos(pedido_id),
    payload_json TEXT NOT NULL,
    decidida_em TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS planos (
    pedido_id TEXT PRIMARY KEY REFERENCES pedidos(pedido_id),
    payload_json TEXT NOT NULL,
    salvo_em TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS operacoes (
    operacao_id TEXT PRIMARY KEY,
    pedido_id TEXT NOT NULL REFERENCES pedidos(pedido_id),
    chave_idempotencia TEXT NOT NULL UNIQUE,
    estado TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    criada_em TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tentativas (
    tentativa_id TEXT PRIMARY KEY,
    operacao_id TEXT NOT NULL REFERENCES operacoes(operacao_id),
    numero INTEGER NOT NULL,
    payload_json TEXT NOT NULL,
    UNIQUE(operacao_id, numero)
);

CREATE TABLE IF NOT EXISTS resultados_operacoes (
    operacao_id TEXT PRIMARY KEY REFERENCES operacoes(operacao_id),
    payload_json TEXT NOT NULL,
    salvo_em TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS auditoria (
    evento_id TEXT PRIMARY KEY,
    pedido_id TEXT NOT NULL REFERENCES pedidos(pedido_id),
    sequencia INTEGER NOT NULL,
    ocorrido_em TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    UNIQUE(pedido_id, sequencia)
);
CREATE INDEX IF NOT EXISTS ix_auditoria_pedido ON auditoria(pedido_id, sequencia);
"""


def iso(value) -> str:
    return value.isoformat()
