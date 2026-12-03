# 02 — Versão e compatibilidade

- Python efetivo: **3.12.15** via `.python-version`.
- Pacote: **`google-adk==2.2.0`**.
- `uv sync --locked`: passou.
- `google.adk`, FastAPI, HTTPX e MCP: importações passaram.
- `SqliteSessionService` existe em `google.adk.sessions.sqlite_session_service`; não foi assumido que ele é reexportado pelo pacote `sessions`.
- `DatabaseSessionService` exige dependências SQLAlchemy não instaladas neste recorte; SQLite é a alternativa comprovada para o POC.

O contrato utilizado deve ser fixado pelo lockfile e revalidado quando o ADK for atualizado. Fonte de releases: [ADK releases](https://github.com/google/adk-python/releases).

