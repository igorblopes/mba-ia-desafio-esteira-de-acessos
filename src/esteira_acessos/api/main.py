from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from ..application.audit import AuditService
from ..application.http_workflow import HttpWorkflowService
from ..infrastructure.persistence.database import Database, DatabaseSettings
from ..infrastructure.persistence.repositories import (
    AuditoriaSqliteRepository, PedidoSqliteRepository, PendenciaSqliteRepository,
)
from .routes import router


def create_app(
    workflow_service: HttpWorkflowService | None = None,
    workflow_executor=None,
) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if workflow_service is None:
            database = Database(DatabaseSettings.from_environment())
            database.initialize()
            app.state.database = database
            audit_repository = AuditoriaSqliteRepository(database)
            app.state.workflow_service = HttpWorkflowService(
                PedidoSqliteRepository(database),
                PendenciaSqliteRepository(database),
                audit_repository,
                executor=workflow_executor,
                audit=AuditService(audit_repository),
            )
        else:
            app.state.workflow_service = workflow_service
        try:
            yield
        finally:
            app.state.workflow_service = None

    app = FastAPI(
        title="Nimbus — Esteira de acessos",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.include_router(router)
    return app


app = create_app()


__all__ = ["app", "create_app"]
