# Arquitetura da integração

```mermaid
flowchart LR
  HTTP[API FastAPI] --> S[HttpWorkflowService]
  S --> X[ADKWorkflowExecution]
  X --> R[Runner]
  R --> A[App]
  A --> G[grafo_principal_nimbus]
  R --> SS[SqliteSessionService]
  X --> D[SQLite: sessões e checkpoints]
```

O adaptador traduz comandos de aplicação para o ADK; não implementa política,
provisionamento, revogação ou retentativas.
