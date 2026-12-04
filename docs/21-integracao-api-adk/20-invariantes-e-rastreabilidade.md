# Invariantes e rastreabilidade

| Invariante | Componente | Status |
|---|---|---|
| App usa grafo principal | `ADKWorkflowExecution` | implementado |
| Sessão persistente | `SqliteSessionService` | validado isoladamente |
| Interrupt correlacionado | `DurableExecutionService` + pendência | implementado |
| Replay sem Runner | `HttpWorkflowService` | coberto por contrato |
| Auditoria completa | Passo 22 | pendente |
