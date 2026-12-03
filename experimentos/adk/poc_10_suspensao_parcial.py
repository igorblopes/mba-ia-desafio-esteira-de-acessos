import asyncio
from google.adk import Runner
from google.adk.events import RequestInput
from google.adk.sessions import InMemorySessionService
from google.adk.workflow import FunctionNode, JoinNode, START, Workflow
from google.genai import types


def human(ctx, node_input):
    return RequestInput(message="decisão")


async def sibling(ctx, node_input):
    await asyncio.sleep(0.01)
    return {"sibling": "completed"}


async def main() -> None:
    human_node = FunctionNode(func=human, name="human")
    sibling_node = FunctionNode(func=sibling, name="sibling")
    workflow = Workflow(name="poc10", edges=[(START, (human_node, sibling_node)), ((human_node, sibling_node), JoinNode(name="join"))])
    service = InMemorySessionService()
    runner = Runner(node=workflow, session_service=service)
    session = await service.create_session(app_name="poc10", user_id="poc")
    events = [event async for event in runner.run_async(user_id="poc", session_id=session.id, new_message=types.Content(role="user", parts=[types.Part.from_text(text="start")]))]
    print({"interrupts": [list(event.long_running_tool_ids) for event in events if event.long_running_tool_ids], "outputs": [event.output for event in events if event.output]})


asyncio.run(main())
