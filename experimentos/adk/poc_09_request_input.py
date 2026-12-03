import asyncio
from google.adk import Runner
from google.adk.events import RequestInput
from google.adk.sessions import InMemorySessionService
from google.adk.workflow import FunctionNode, START, Workflow
from google.genai import types


def ask(ctx, node_input):
    return RequestInput(message="Aprovar?", responseSchema={"type": "OBJECT", "properties": {"approved": {"type": "BOOLEAN"}}})


def finish(ctx, node_input):
    return {"received": node_input}


async def main() -> None:
    first, second = FunctionNode(func=ask, name="ask"), FunctionNode(func=finish, name="finish")
    workflow = Workflow(name="poc09", edges=[(START, first), (first, second)])
    service = InMemorySessionService()
    runner = Runner(node=workflow, session_service=service)
    session = await service.create_session(app_name="poc09", user_id="poc")
    interrupt = None
    async for event in runner.run_async(user_id="poc", session_id=session.id, new_message=types.Content(role="user", parts=[types.Part.from_text(text="start")])):
        interrupt = next(iter(event.long_running_tool_ids), None) if event.long_running_tool_ids else interrupt
    response = types.Content(role="user", parts=[types.Part(function_response=types.FunctionResponse(name="adk_request_input", id=interrupt, response={"approved": True}))])
    resumed = [event async for event in runner.run_async(user_id="poc", session_id=session.id, new_message=response)]
    print("interrupt", interrupt, "resumed", [event.output for event in resumed if event.output])


asyncio.run(main())
