"""Prova controlada: RequestInput suspende num processo e retoma em outro."""

from __future__ import annotations

import argparse
import asyncio
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from google.adk import Runner
from google.adk.events import RequestInput
from google.adk.workflow import FunctionNode, START, Workflow
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.genai import types

from esteira_acessos.application.execution import DurableExecutionService
from esteira_acessos.domain.models import Pedido
from esteira_acessos.infrastructure.persistence import (
    Database, DatabaseSettings, PedidoSqliteRepository, WorkflowExecutionSqliteRepository,
)


APP = "pass17_durable_approval"
USER = "rh"
SESSION = "pass17-session-tiago"
PEDIDO = "pass17-pedido-tiago"


def workflow() -> Workflow:
    async def ask(ctx, node_input):
        return RequestInput(
            message="Sofia Arantes, aprova os acessos sensíveis?",
            responseSchema={
                "type": "OBJECT",
                "properties": {"aprovado": {"type": "BOOLEAN"}},
                "required": ["aprovado"],
            },
        )

    async def finish(ctx, node_input):
        return {"decision": node_input}

    ask_node = FunctionNode(func=ask, name="solicitar_aprovacao")
    finish_node = FunctionNode(func=finish, name="processar_decisao")
    return Workflow(name=APP, edges=[(START, ask_node), (ask_node, finish_node)])


async def initial(path: Path) -> dict:
    database = Database(DatabaseSettings(path))
    database.initialize()
    now = datetime.now(timezone.utc)
    await PedidoSqliteRepository(database).salvar(
        Pedido(pedido_id=PEDIDO, texto_original="Admissão Tiago Prado", criado_em=now, atualizado_em=now)
    )
    execution = DurableExecutionService(WorkflowExecutionSqliteRepository(database))
    await execution.register(
        pedido_id=PEDIDO, app_name=APP, user_id=USER, session_id=SESSION, workflow_name=APP,
        node_name="solicitar_aprovacao",
    )
    sessions = SqliteSessionService(str(path))
    await sessions.create_session(app_name=APP, user_id=USER, session_id=SESSION)
    runner = Runner(node=workflow(), session_service=sessions)
    interrupt = None
    invocation = None
    async for event in runner.run_async(
        user_id=USER, session_id=SESSION,
        new_message=types.Content(role="user", parts=[types.Part.from_text(text="iniciar")]),
    ):
        invocation = event.invocation_id or invocation
        if event.long_running_tool_ids:
            interrupt = next(iter(event.long_running_tool_ids))
    if interrupt is None:
        raise RuntimeError("RequestInput não produziu interrupt")
    await execution.suspend(
        PEDIDO, interrupt_id=interrupt, invocation_id=invocation, node_name="solicitar_aprovacao",
    )
    return {"phase": "initial", "pid": __import__("os").getpid(), "interrupt": interrupt, "session": SESSION}


async def resume(path: Path, interrupt: str) -> dict:
    database = Database(DatabaseSettings(path))
    database.initialize()
    execution = DurableExecutionService(WorkflowExecutionSqliteRepository(database))
    recovered = await execution.recover(PEDIDO)
    if recovered.session_id != SESSION or recovered.interrupt_id != interrupt:
        raise RuntimeError("correlação recuperada diverge da suspensão")
    await execution.resume(PEDIDO, interrupt_id=interrupt)
    sessions = SqliteSessionService(str(path))
    restored = await sessions.get_session(app_name=APP, user_id=USER, session_id=SESSION)
    if restored is None:
        raise RuntimeError("sessão ADK não foi recuperada")
    runner = Runner(node=workflow(), session_service=sessions)
    response = types.Content(
        role="user",
        parts=[types.Part(function_response=types.FunctionResponse(
            name="adk_request_input", id=interrupt, response={"approved": True},
        ))],
    )
    outputs = []
    async for event in runner.run_async(user_id=USER, session_id=SESSION, new_message=response):
        if event.output:
            outputs.append(event.output)
    await execution.complete(PEDIDO)
    return {
        "phase": "resume", "pid": __import__("os").getpid(), "session_recovered": True,
        "same_session": recovered.session_id == SESSION, "outputs": outputs,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["initial", "resume", "parent"])
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--interrupt")
    args = parser.parse_args()
    if args.phase == "initial":
        print(json.dumps(asyncio.run(initial(args.db))))
        return
    if args.phase == "resume":
        if not args.interrupt:
            raise SystemExit("--interrupt é obrigatório na retomada")
        print(json.dumps(asyncio.run(resume(args.db, args.interrupt))))
        return
    first = subprocess.run(
        [sys.executable, __file__, "initial", "--db", str(args.db)],
        check=True, capture_output=True, text=True,
    )
    initial_result = json.loads(first.stdout.strip().splitlines()[-1])
    second = subprocess.run(
        [sys.executable, __file__, "resume", "--db", str(args.db), "--interrupt", initial_result["interrupt"]],
        check=True, capture_output=True, text=True,
    )
    resumed_result = json.loads(second.stdout.strip().splitlines()[-1])
    print(json.dumps({"initial": initial_result, "resumed": resumed_result}))


if __name__ == "__main__":
    main()
