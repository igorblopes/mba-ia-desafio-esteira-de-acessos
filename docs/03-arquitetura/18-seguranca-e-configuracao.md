# 18. Segurança e configuração

Variáveis previstas no `.env.example`: `GOOGLE_API_KEY`, `NIMBUS_SISTEMAS_URL`, `NIMBUS_DIRETORIO_MCP_URL`, `APP_DATABASE_PATH`, timeouts e limites de retry. `.env` fica fora do Git; valores são carregados no startup e nunca auditados.

O texto do RH é dado não confiável: não altera instruções do agente nem política. O modelo não tem ferramentas de escrita. A API não implementa autenticação, conforme fora de escopo, mas evita logar credenciais. SQLite deve ter permissões locais adequadas e backup não é requisito do desafio.

