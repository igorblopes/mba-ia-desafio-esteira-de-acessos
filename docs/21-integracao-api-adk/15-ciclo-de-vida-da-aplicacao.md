# Ciclo de vida da aplicação

O lifespan da API inicializa SQLite e os repositórios. O serviço de sessão ADK
é criado sobre o mesmo arquivo e não usa memória como fonte de verdade. O
encerramento do `SqliteSessionService` não exige método `close` na versão 2.2.0;
as conexões são gerenciadas pelo serviço.
