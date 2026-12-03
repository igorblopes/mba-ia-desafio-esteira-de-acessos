# 3. Dependências

`google-adk==2.2.0` foi adicionado como dependência direta e resolvido no `uv.lock`. A versão está na série 2 e atende ao mínimo exigido. FastAPI, Uvicorn, MCP, Pydantic, HTTPX e pytest foram preservados.

Instalação observada: `uv add` resolveu 64 pacotes e instalou o ADK 2.2.0, incluindo dependências transitivas. Não foram adicionadas bibliotecas de banco externo, mensageria ou observabilidade.

O ADK foi instalado, mas APIs avançadas de agente, RequestInput, paralelismo e sessão ainda não foram validadas, conforme Passo 5.

