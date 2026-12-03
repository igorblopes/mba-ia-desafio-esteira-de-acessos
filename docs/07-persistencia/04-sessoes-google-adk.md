# Sessões Google ADK

create_adk_session_service usa exclusivamente a API observada no ADK 2.2.0: SqliteSessionService recebe o caminho do arquivo. O serviço nativo conserva eventos, estado e suspensões conforme seu próprio schema.

pedido_sessoes guarda somente a associação necessária à retomada e impede que uma sessão seja ligada a dois pedidos. Não há cópia autoritativa dos eventos ADK no banco da aplicação.

O POC confirmou criação, nova instância e recuperação de estado de sessão no mesmo arquivo.
