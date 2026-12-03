# 4. Configuração do ambiente

`.env.example` contém nomes sem segredos: `GOOGLE_API_KEY`, `GOOGLE_GENAI_USE_VERTEXAI`, `GEMINI_MODEL`, URLs dos simuladores, host/porta da futura API, `DATABASE_URL` e `LOG_LEVEL`.

Não foi criado `.env` porque nenhuma credencial local foi necessária nesta etapa. Para uso posterior, copiar `.env.example` para `.env` e preencher `GOOGLE_API_KEY` localmente, sem enviá-la ao chat ou ao Git.

Os valores padrão dos simuladores são `http://localhost:8100` e `http://localhost:8765/mcp`. A API e persistência ainda não existem; suas variáveis são preparatórias.

