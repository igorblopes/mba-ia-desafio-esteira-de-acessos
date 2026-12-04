# Fontes de verdade

| Informação | Fonte |
|---|---|
| Pedido, plano e estado de negócio | SQLite da aplicação |
| Pendência e decisão | SQLite da aplicação |
| Sessão e eventos ADK | `SqliteSessionService` |
| Correlação pedido-execução | `workflow_execucoes` |
| Operações e efeitos | repositórios de operações e sistemas externos |
| Auditoria | repositório de auditoria |

O checkpoint não duplica eventos do ADK; ele guarda apenas referências
necessárias para localizar e validar a execução.
