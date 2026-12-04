# Arquitetura real

FastAPI coordena HttpWorkflowService, App/Runner do Google ADK, serviços de aplicação, domínio determinístico, MCP, adaptadores HTTP e SQLite.

O grafo em workflows/main_graph.py contém receber_pedido, interpretar_pedido, validar_pedido, rotear_pedido, executar_admissao, executar_desligamento, solicitar_esclarecimento, registrar_falha e consolidar_resultado. provisioning_graph.py possui os quatro ramos e JoinNode; OffboardingService descobre e revoga recursos efetivos.

Limitação real: a instância padrão da API não compõe o executor completo; create_app aceita uma composição por injeção.
