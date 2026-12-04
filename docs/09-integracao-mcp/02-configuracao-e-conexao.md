# Configuração e conexão

Endpoint padrão: http://localhost:8765/mcp. Pode ser alterado por NIMBUS_DIRETORIO_MCP_URL. Timeouts são NIMBUS_DIRETORIO_MCP_TIMEOUT_SECONDS e NIMBUS_DIRETORIO_MCP_SSE_READ_TIMEOUT_SECONDS.

NimbusMcpClient usa streamablehttp_client, inicializa ClientSession, faz initialize, descobre ferramentas e encerra com AsyncExitStack. O adaptador pode manter uma conexão apenas dentro de um contexto assíncrono; não persiste conexões durante espera humana.

SDK observado: mcp 1.30.0.
