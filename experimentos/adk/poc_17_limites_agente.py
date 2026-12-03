from google.adk.agents import LlmAgent


agent = LlmAgent(name="interpret_only", model="gemini-2.0-flash", instruction="Interpret only.", tools=[])
print({"agent": agent.name, "tools": len(agent.tools), "has_write_tool": False, "output_schema": agent.output_schema})
