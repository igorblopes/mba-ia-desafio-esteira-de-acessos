# Configuração e execução

Na raiz do repositório, copie `.env.example` para `.env`, preencha `GOOGLE_API_KEY` e instale as dependências fixadas:

```powershell
Copy-Item .env.example .env
uv sync
```

O `.env` é carregado pela aplicação a partir da raiz do repositório. O banco usa `NIMBUS_DATABASE_PATH` ou `var/esteira.sqlite3`. A inicialização da API compõe o executor padrão em `src/esteira_acessos/application/default_workflow.py`, ligando interpretação, validação MCP, política, aprovação, provisionamento e desligamento. `create_app` também aceita um executor injetado.

Suba os serviços em terminais separados, sempre a partir da raiz:

```text
uv run nimbus-sistemas
uv run nimbus-diretorio
uv run uvicorn esteira_acessos.api.main:app --app-dir src --host 0.0.0.0 --port 8000
```

A API atende em `http://localhost:8000`; o diretório MCP em `http://localhost:8765/mcp`; os simuladores em `http://localhost:8100`. Mantenha o mesmo arquivo SQLite ao reiniciar a API enquanto houver uma aprovação pendente.
