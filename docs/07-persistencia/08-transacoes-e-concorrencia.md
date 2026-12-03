# Transações e concorrência

SQLite é configurado com WAL, foreign keys e busy timeout. Repositórios usam conexões curtas; BEGIN IMMEDIATE cobre operações críticas e nunca envolve chamadas externas.

Consumo de pendência combina registro da resposta e mudança para consumida na mesma transação. Chaves únicas e atualização condicional impedem duplicidade. Pedidos usam versão para detectar conflito.

Limitação: concorrência entre processos depende do lock do SQLite; a execução concorrente de pedidos distintos está fora do escopo oficial.
