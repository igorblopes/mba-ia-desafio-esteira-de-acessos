# 09 — Persistência e retomada

`SqliteSessionService` persistiu estado de sessão em processo separado e permitiu que uma nova instância lesse o marcador salvo. Outro POC suspendeu em `RequestInput`, encerrou o primeiro runner e retomou com nova sessão/runner.

A prova valida a mecânica de sessão e retomada, não substitui o armazenamento transacional de negócio. A solicitação de aprovação, efeitos externos e idempotência precisam de tabelas e transações próprias.

