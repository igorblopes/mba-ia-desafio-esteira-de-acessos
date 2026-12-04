# Arquitetura da auditoria

```mermaid
flowchart TD
  ADK[Runner/App ADK] --> PL[AuditPlugin]
  DOM[Serviços de aplicação] --> EX[Registros explícitos]
  HTTP[Executor resiliente/MCP/HTTP] --> EX
  PL --> AS[AuditService]
  EX --> AS
  AS --> DB[AuditoriaSqliteRepository]
  DB --> API[GET /pedidos/id/trilha]
```

Auditoria não executa efeitos, autoriza acessos ou altera o grafo.
