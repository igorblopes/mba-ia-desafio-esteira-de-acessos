# Repositórios

Implementações em infrastructure/persistence/repositories.py:

- PedidoSqliteRepository: grava e recupera agregado, com versionamento otimista.
- SessaoPedidoSqliteRepository: associa pedido, app, usuário e sessão.
- PendenciaSqliteRepository: recupera ativa, grava histórico e consome atomicamente.
- DecisaoSqliteRepository e PlanoSqliteRepository: persistem decisão e plano.
- OperacaoSqliteRepository: preserva operação, tentativas, chave e resultado.
- AuditoriaSqliteRepository: grava e consulta por pedido em ordem estável.

Os contratos do Passo 6 permanecem portas; os repositórios não são importados pelo domínio.
