# Matriz de rastreabilidade

| Requisito | Componente | Evidência | Status |
|---|---|---|---|
| Identidade canônica | MCP/`OffboardingService` | Marcos e Priscila encontrados | integrado |
| Descoberta efetiva | `OffboardingService._discover` | 9 e 8 recursos | integrado |
| Revogação dos quatro sistemas | strategies/adapters | estados finais vazios | integrado |
| Atribuições físicas | `CloudHttpAdapter` | IDs `atr-*` removidos | integrado |
| Isolamento | operações por colaborador | snapshot de Priscila preservado | integrado |
| Retry de remoção | `ResilientOperationExecutor` | 2×503 + 204 | integrado |
| G5 | workflow de desligamento | verificadores código 0 | comprovado |
| G2/G3/G4 completas | API/grafo | limitações anteriores | pendente |
