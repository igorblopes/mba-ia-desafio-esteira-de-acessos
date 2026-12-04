# Tratamento de erros

McpConfigurationError representa URL ou timeout inválido. McpProtocolError representa ferramenta ausente, erro do protocolo ou resposta estruturada inadequada. DirectoryResponseError representa payload incompatível; DirectoryIntegrationError representa falha técnica do adaptador.

Entidade inexistente retorna ResultadoConsulta.INEXISTENTE. O adaptador não escolhe substitutos, gestor padrão ou entidade aproximada. Reconexão automática e retry definitivo permanecem fora do escopo.
