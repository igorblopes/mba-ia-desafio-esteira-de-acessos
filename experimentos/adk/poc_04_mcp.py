import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


async def main() -> None:
    async with streamable_http_client("http://127.0.0.1:8765/mcp") as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("tools", [tool.name for tool in tools.tools])
            for name, args in [("listar_times", {}), ("consultar_time", {"nome_ou_id": "Risco"}), ("consultar_time", {"nome_ou_id": "Jurídico"}), ("listar_cargos", {}), ("consultar_colaborador", {"nome_ou_email": "Marcos Vieira"})]:
                result = await session.call_tool(name, args)
                print(name, result.structuredContent)


asyncio.run(main())
