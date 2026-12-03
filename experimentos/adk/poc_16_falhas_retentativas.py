import asyncio
from google.adk import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.workflow import FunctionNode, RetryConfig, START, Workflow
from google.genai import types


attempts = 0


def flaky(ctx, node_input):
    global attempts
    attempts += 1
    if attempts < 3:
        raise RuntimeError("transient")
    return {"attempts": attempts}


async def main():
    node = FunctionNode(func=flaky, name="flaky", retry_config=RetryConfig(max_attempts=3, initial_delay=0.001, max_delay=0.001, backoff_factor=1))
    workflow = Workflow(name="poc16", edges=[(START, node)])
    service = InMemorySessionService()
    runner = Runner(node=workflow, session_service=service)
    session = await service.create_session(app_name="poc16", user_id="poc")
    events = [event async for event in runner.run_async(user_id="poc", session_id=session.id, new_message=types.Content(role="user", parts=[types.Part.from_text(text="run")]))]
    print({"attempts": attempts, "outputs": [event.output for event in events if event.output]})


asyncio.run(main())
