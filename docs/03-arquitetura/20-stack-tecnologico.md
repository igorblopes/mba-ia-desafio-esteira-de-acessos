# 20. Stack tecnológico

| Categoria | Proposta | Status |
|---|---|---|
| Linguagem | Python >=3.12 | obrigatório, confirmado |
| Gerenciamento | uv | obrigatório, confirmado |
| Agentes | Google ADK série 2, versão exata >=2.2.0 | obrigatório; versão a fixar no Passo 4 |
| Modelo | Gemini | obrigatório; modelo exato pendente Passo 5 |
| API | FastAPI/uvicorn | já usado pelos simuladores; proposta |
| Schemas | Pydantic | já dependência base; proposta |
| HTTP | httpx assíncrono | já dependência base; proposta |
| MCP | cliente MCP compatível com série escolhida | endpoint confirmado; API a validar |
| Persistência | SQLite | proposta sem novo serviço |
| Concorrência | asyncio + fan-out/join ADK quando validado | proposta/fallback |
| Logging | `logging` estruturado | proposta |
| Configuração | ambiente + `.env.example` | obrigatório em segurança |

Não são declaradas versões novas nesta etapa. A resolução exata do ADK e compatibilidade com Python deverão ser verificadas antes da instalação.

