import asyncio
from google.adk import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.workflow import FunctionNode, JoinNode, START, Workflow
from google.genai import types


def branch(name):
    def run(ctx, node_input):
        return {"branch": name, "complete": True}
    return run


async def main() -> None:
    left, right = (FunctionNode(func=branch(name), name=name) for name in ("left", "right"))
    workflow = Workflow(name="poc08", edges=[(START, (left, right)), ((left, right), JoinNode(name="join"))])
    service = InMemorySessionService()
    runner = Runner(node=workflow, session_service=service)
    session = await service.create_session(app_name="poc08", user_id="poc")
    events = [event async for event in runner.run_async(user_id="poc", session_id=session.id, new_message=types.Content(role="user", parts=[types.Part.from_text(text="start")]))]
    print("joined", [event.output for event in events if event.node_info and event.node_info.path.endswith("join@1")])


asyncio.run(main())
