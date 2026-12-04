# Matriz de rastreabilidade

| Requisito | Componente | Evidência | Status |
|---|---|---|---|
| Sensíveis determinísticos | `PolicyEngine`/política | matriz do Passo 23 | validado isoladamente |
| Gestor via MCP | `ApprovalService`/adapter MCP | consulta Plataforma | validado isoladamente |
| RequestInput real | `approval_nodes.py`/ADK | prova cross-process | validado isoladamente |
| Persistência de sessão/checkpoint | SQLite/ADK | PIDs distintos e mesma sessão | validado isoladamente |
| Beatriz recusa | API/executor | nenhum | pendente |
| Tiago reinício e replay | API/executor | nenhum | pendente |
| Auditoria pós-reinício | `AuditService` | validação anterior isolada | pendente no cenário oficial |
