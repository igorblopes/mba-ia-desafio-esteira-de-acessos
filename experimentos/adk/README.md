# Provas de conceito Google ADK 2.2.0

Experimentos isolados; não são código da solução. Executar a partir da raiz com `uv run python experimentos/adk/<arquivo>.py`.

POC-01/02/18/19 exigem `GOOGLE_API_KEY` e um modelo Gemini configurado. Como essa credencial não está presente no ambiente, os scripts encerram com `BLOCKED_NO_API_KEY` sem fazer chamada. Os demais experimentos usam APIs determinísticas do ADK ou o servidor MCP local.

Descobertas confirmadas na versão instalada:

- `Workflow` aceita edges em tuplas; uma tupla de destinos faz fan-out.
- `JoinNode` agrega saídas em um dicionário e aguarda os ramos.
- `RequestInput` produz evento interrompível; a retomada usa `FunctionResponse` com o id do interrupt.
- `SqliteSessionService` está disponível em `google.adk.sessions.sqlite_session_service`, mas não é reexportado no pacote `sessions`.
- `DatabaseSessionService` importa SQLAlchemy, ausente no conjunto base.

