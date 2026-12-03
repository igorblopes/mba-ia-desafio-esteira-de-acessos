import asyncio
from google.adk import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.workflow import FunctionNode, START, Workflow
from google.genai import types


def validate(ctx, node_input):
    return {"nivel": "pleno"}


def calculate(ctx, node_input):
    return {"acessos": ["acesso-basico", "acesso-pleno"] if node_input["nivel"] == "pleno" else ["acesso-basico"]}


async def main() -> None:
    validate_node = FunctionNode(func=validate, name="validate")
    calculate_node = FunctionNode(func=calculate, name="calculate")
    workflow = Workflow(name="poc05", edges=[(START, validate_node), (validate_node, calculate_node)])
    service = InMemorySessionService()
    runner = Runner(node=workflow, session_service=service)
    session = await service.create_session(app_name="poc05", user_id="poc")
    events = [event async for event in runner.run_async(user_id="poc", session_id=session.id, new_message=types.Content(role="user", parts=[types.Part.from_text(text="perfil")]))]
    print([event.output for event in events if event.output is not None])


asyncio.run(main())
