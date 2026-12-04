# Validação do RequestInput

`src/esteira_acessos/workflows/approval_nodes.py` retorna o `google.adk.events.RequestInput` com schema estrito booleano. `src/esteira_acessos/application/execution/adk.py` captura o `long_running_tool_id`, associa o interrupt à pendência, persiste o checkpoint e entrega a resposta por `FunctionResponse` na retomada.

A prova controlada `experimentos/adk/validar_retomada_processos.py` confirmou o mecanismo real do ADK, mas isoladamente do grafo completo e da API.
