import asyncio
from google.adk import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.workflow import DEFAULT_ROUTE, FunctionNode, START, Workflow
from google.adk.events import Event, EventActions
from google.genai import types


def route(ctx, node_input):
    value = node_input.parts[0].text
    return Event(actions=EventActions(route=value), output={"route": value})


def mark(ctx, node_input):
    return {"executed": "selected-target"}


async def main() -> None:
    router = FunctionNode(func=route, name="router")
    admission = FunctionNode(func=mark, name="admissao")
    offboarding = FunctionNode(func=mark, name="desligamento")
    invalid = FunctionNode(func=mark, name="invalid")
    workflow = Workflow(name="poc06", edges=[(START, router), (router, {"admissao": admission, "desligamento": offboarding, DEFAULT_ROUTE: invalid})])
    service = InMemorySessionService()
    runner = Runner(node=workflow, session_service=service)
    for value in ("admissao", "desligamento", "invalido"):
        session = await service.create_session(app_name="poc06", user_id=value)
        events = [event async for event in runner.run_async(user_id=value, session_id=session.id, new_message=types.Content(role="user", parts=[types.Part.from_text(text=value)]))]
        print(value, [event.node_info.path for event in events])


asyncio.run(main())
