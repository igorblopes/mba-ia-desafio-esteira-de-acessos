# Persistência dos planos

PlanoAcessos continua serializável e compatível com PlanoSqliteRepository do Passo 7. O hash da política é preservado junto ao payload do plano, permitindo identificar a versão de conteúdo usada no cálculo.

Persistir o plano não executa acessos nem transforma recursos sensíveis em autorizados. Recuperação e efeitos externos continuam separados.
