# Passo 19 — Grafo principal de execução

Status: **parcialmente concluído**.

Foi implementado o ponto único de entrada do workflow ADK em
`src/esteira_acessos/workflows/main_graph.py`. O grafo recebe o pedido textual,
reutiliza o `InterpretationService`, passa pelo `PedidoValidator` determinístico
e roteia o resultado para os subfluxos de admissão ou desligamento. Pedidos
incompletos, inválidos ou ambíguos seguem para `RequestInput`; falhas técnicas
seguem para o resultado uniforme de falha.

Os subfluxos existentes são injetados como callbacks (`run_admission` e
`run_offboarding`). Isso mantém a orquestração centralizada sem duplicar os
workflows já implementados. A persistência e a retomada continuam sendo
responsabilidade do executor durável do Passo 17, que deve ser usado pelo
callback de admissão quando houver suspensão por aprovação humana.

## Validação realizada

- `uv run python -m compileall -q src`: aprovado.
- Instanciação do `Workflow` ADK 2.2.0: aprovada.
- Nós estruturais: 10.
- Arestas estruturais: 12.
- `uv run pytest -q`: 10 testes aprovados.

Ainda não foi executado um cenário completo ponta a ponta através deste grafo
com Gemini, MCP, aprovação humana e retomada. Por isso esta etapa não é marcada
como concluída integralmente. A exposição HTTP permanece fora do escopo deste
passo.
