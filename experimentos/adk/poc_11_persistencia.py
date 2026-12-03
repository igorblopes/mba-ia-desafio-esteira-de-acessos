import asyncio
import tempfile
from pathlib import Path
from google.adk import Runner
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.adk.workflow import FunctionNode, START, Workflow
from google.genai import types


def persist(ctx, node_input):
    ctx.state["marker"] = "persisted"
    return {"ok": True}


async def main() -> None:
    path = Path(tempfile.gettempdir()) / "adk-poc-11.sqlite3"
    service = SqliteSessionService(str(path))
    workflow = Workflow(name="poc11", edges=[(START, FunctionNode(func=persist, name="persist"))])
    runner = Runner(node=workflow, session_service=service)
    session = await service.create_session(app_name="poc11", user_id="poc", session_id="poc11-session")
    _ = [event async for event in runner.run_async(user_id="poc", session_id=session.id, new_message=types.Content(role="user", parts=[types.Part.from_text(text="start")]))]
    restored = await SqliteSessionService(str(path)).get_session(app_name="poc11", user_id="poc", session_id="poc11-session")
    print({"db": str(path), "state": restored.state})


asyncio.run(main())
