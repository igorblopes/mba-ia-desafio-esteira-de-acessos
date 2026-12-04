# Gerenciamento de sessões

As sessões usam `SqliteSessionService`. O identificador é estável por pedido:
`sessao-{pedido_id}`. `SessaoPedidoSqliteRepository` mantém a associação entre
pedido, App, usuário e sessão; uma retomada não cria nova sessão silenciosamente.
