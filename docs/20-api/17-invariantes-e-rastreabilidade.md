# Invariantes e rastreabilidade

| Invariante | Componente | Evidência |
|---|---|---|
| Política fora da API | `WorkflowExecutionPort` | Rotas não importam política |
| Aprovação explícita | `StrictBool` + consumo atômico | validação isolada |
| Consultas sem efeitos | `consultar_*` | somente repositórios |
| Identidade estável | `novo_id("pedido")` + SQLite | schema `pedidos` |
| Trilha isolada | `AuditoriaSqliteRepository` | filtro por pedido |
