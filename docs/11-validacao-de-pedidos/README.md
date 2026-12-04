# Passo 11 — Validação de pedidos

Esta etapa estabelece a barreira determinística entre `PedidoInterpretado` e `PedidoValidado`.
O agente apenas interpreta; o código confirma entidades pelo gateway MCP, classifica problemas e cria esclarecimentos.

## Componentes

- `src/esteira_acessos/application/validation/pedido_validator.py`: validação por tipo.
- `src/esteira_acessos/application/clarification/questions.py`: perguntas e pendências de dado faltante.
- `src/esteira_acessos/application/clarification/responses.py`: consumo e combinação conservadora de respostas.
- `src/esteira_acessos/domain/models.py`: contratos de resultado e problemas.

Consulte os documentos numerados para os detalhes e `evidencias/execucao.json` para os cenários controlados observados.

Status da etapa: **parcialmente concluído**. A barreira e os contratos estão implementados; a integração definitiva com workflow/API permanece nas etapas previstas.
