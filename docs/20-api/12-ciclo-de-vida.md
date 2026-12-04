# Ciclo de vida

`create_app` usa lifespan do FastAPI. A inicialização cria o SQLite de modo
não destrutivo e os repositórios compartilham a mesma configuração. A API não
mantém uma lista de pedidos em memória. A composição e encerramento dos
recursos ADK/MCP serão concluídos no Passo 21.
