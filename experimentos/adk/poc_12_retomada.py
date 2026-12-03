import asyncio
import tempfile
from pathlib import Path
from google.adk import Runner
from google.adk.events import RequestInput
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.adk.workflow import FunctionNode, START, Workflow
from google.genai import types


def ask(ctx, node_input):
    return RequestInput(message="decisão")


def finish(ctx, node_input):
    return {"decision": node_input}


async def main() -> None:
    path = Path(tempfile.gettempdir()) / "adk-poc-12.sqlite3"
    ask_node, finish_node = FunctionNode(func=ask, name="ask"), FunctionNode(func=finish, name="finish")
    workflow = Workflow(name="poc12", edges=[(START, ask_node), (ask_node, finish_node)])
    first_service = SqliteSessionService(str(path))
    first_runner = Runner(node=workflow, session_service=first_service)
    session = await first_service.create_session(app_name="poc12", user_id="poc", session_id="poc12-session")
    interrupt = None
    async for event in first_runner.run_async(user_id="poc", session_id=session.id, new_message=types.Content(role="user", parts=[types.Part.from_text(text="start")])):
        interrupt = next(iter(event.long_running_tool_ids), None) if event.long_running_tool_ids else interrupt
    second_runner = Runner(node=workflow, session_service=SqliteSessionService(str(path)))
    response = types.Content(role="user", parts=[types.Part(function_response=types.FunctionResponse(name="adk_request_input", id=interrupt, response={"approved": True}))])
    resumed = [event async for event in second_runner.run_async(user_id="poc", session_id=session.id, new_message=response)]
    print({"interrupt": interrupt, "resumed": [event.output for event in resumed if event.output]})


asyncio.run(main())
