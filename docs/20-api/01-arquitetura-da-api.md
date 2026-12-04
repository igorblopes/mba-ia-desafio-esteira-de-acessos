# Arquitetura da API

FastAPI é o adaptador de entrada. As rotas delegam em `HttpWorkflowService`, que
usa os repositórios de pedido, pendência e auditoria. A execução externa não é
duplicada: o serviço depende de `WorkflowExecutionPort`, cuja implementação
será composta com o grafo ADK no Passo 21.

```mermaid
flowchart LR
  C[Cliente] --> R[Rotas FastAPI]
  R --> S[HttpWorkflowService]
  S --> P[Repositórios SQLite]
  S --> X[WorkflowExecutionPort]
  X --> G[Grafo principal ADK]
```
