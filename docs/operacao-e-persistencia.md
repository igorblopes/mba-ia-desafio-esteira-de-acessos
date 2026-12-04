# Operação e persistência

NIMBUS_DATABASE_PATH configura o SQLite da aplicação. A inicialização cria schema, mas não apaga dados. Há repositórios para pedidos, sessões, execuções, pendências, decisões, planos, operações, tentativas, resultados e auditoria.

SqliteSessionService preserva contexto ADK. Para retomar, mantenha o banco e não execute reset entre RequestInput e resposta.
