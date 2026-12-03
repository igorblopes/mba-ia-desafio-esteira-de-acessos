import asyncio
from fastapi import FastAPI
from fastapi.testclient import TestClient
from google.adk import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.workflow import FunctionNode, START, Workflow
from google.genai import types


def deterministic(ctx, node_input):
    return {"status": "ok"}


app = FastAPI()
workflow = Workflow(name="poc14", edges=[(START, FunctionNode(func=deterministic, name="deterministic"))])
service = InMemorySessionService()
runner = Runner(node=workflow, session_service=service)


@app.get("/run")
async def run():
    session = await service.create_session(app_name="poc14", user_id="api")
    events = [event async for event in runner.run_async(user_id="api", session_id=session.id, new_message=types.Content(role="user", parts=[types.Part.from_text(text="run")]))]
    return {"outputs": [event.output for event in events if event.output]}


if __name__ == "__main__":
    print(TestClient(app).get("/run").json())
