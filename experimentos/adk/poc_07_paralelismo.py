import asyncio
import time
from google.adk import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.workflow import FunctionNode, JoinNode, START, Workflow
from google.genai import types


def worker(name):
    async def run(ctx, node_input):
        started = time.perf_counter()
        await asyncio.sleep(0.08)
        return {"name": name, "start": started, "end": time.perf_counter()}
    return run


async def main() -> None:
    workers = tuple(FunctionNode(func=worker(name), name=name) for name in ("email", "github", "chat", "nuvem"))
    workflow = Workflow(name="poc07", edges=[(START, workers), (workers, JoinNode(name="join"))])
    service = InMemorySessionService()
    runner = Runner(node=workflow, session_service=service)
    session = await service.create_session(app_name="poc07", user_id="poc")
    events = [event async for event in runner.run_async(user_id="poc", session_id=session.id, new_message=types.Content(role="user", parts=[types.Part.from_text(text="start")]))]
    outputs = [event.output for event in events if event.output]
    print(outputs)


asyncio.run(main())
