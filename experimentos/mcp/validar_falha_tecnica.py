import asyncio

from esteira_acessos.infrastructure.mcp import DiretorioMcpAdapter, McpSettings, NimbusMcpClient
from esteira_acessos.infrastructure.mcp.directory import DirectoryIntegrationError


async def main() -> None:
    try:
        async with DiretorioMcpAdapter(NimbusMcpClient(McpSettings(
            url="http://127.0.0.1:8766/mcp", timeout_seconds=0.2, sse_read_timeout_seconds=0.2,
        ))) as directory:
            await directory.listar_times()
    except DirectoryIntegrationError:
        print("technical failure classified")


if __name__ == "__main__":
    asyncio.run(main())
