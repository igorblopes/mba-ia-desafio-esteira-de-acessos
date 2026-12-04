# Arquitetura real

A API FastAPI coordena `HttpWorkflowService` e, por padrão, compõe `ADKWorkflowExecution` em `src/esteira_acessos/application/default_workflow.py`. O executor constrói um `App`, executa o workflow pelo `Runner` e usa `SqliteSessionService` para persistir sessões e retomar `RequestInput` após reinício.

`src/esteira_acessos/workflows/main_graph.py` define `receber_pedido`, `interpretar_pedido`, `validar_pedido`, `rotear_pedido`, `executar_admissao`, `executar_desligamento`, `solicitar_esclarecimento`, `registrar_falha` e `consolidar_resultado`. O agente Gemini somente extrai fatos para o schema de `PedidoInterpretado`; validação do diretório e decisões de negócio são feitas em código.

`src/esteira_acessos/workflows/provisioning_graph.py` contém os quatro ramos de provisionamento e o `JoinNode`. A parte comum é executada antes da aprovação; a parte sensível usa um subworkflow com nome independente para que o ADK não reaproveite o resultado do primeiro ramo. `src/esteira_acessos/workflows/offboarding_nodes.py` implementa os quatro ramos de revogação e constrói `OffboardingWorkflowResult` após a junção.

`create_app` permite injetar um executor em cenários de composição alternativa; sem injeção, usa `build_default_workflow_executor`. Os adaptadores em `infrastructure/mcp` consultam o diretório apenas via MCP. A API e o ADK compartilham persistência SQLite de negócio, sessão e auditoria.
