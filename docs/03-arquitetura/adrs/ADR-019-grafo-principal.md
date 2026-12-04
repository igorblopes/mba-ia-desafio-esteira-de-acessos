# ADR-019 — Grafo principal de execução

## Contexto

O produto possui interpretação assistida por modelo, validação determinística,
provisionamento, aprovação humana e desligamento. Esses componentes precisam de
um único ponto de entrada sem transformar o modelo em supervisor das regras de
negócio.

## Decisão

O ponto de entrada será um `Workflow` ADK chamado `grafo_principal_nimbus`,
composto pelos nós:

1. recebimento;
2. interpretação;
3. validação determinística;
4. roteamento por tipo e situação;
5. execução do subfluxo de admissão ou desligamento;
6. solicitação de esclarecimento com `RequestInput`;
7. registro de falha;
8. consolidação do resultado.

O interpretador somente produz `PedidoInterpretado`. A decisão de seguir para
admissão ou desligamento é tomada exclusivamente pelo `PedidoValidator` e pelo
roteador determinístico. Os subfluxos são recebidos como dependências, evitando
duplicação de orquestração e permitindo que a aplicação conecte os serviços de
provisionamento, aprovação e revogação já implementados.

## Consequências

- Existe uma forma uniforme de iniciar e consolidar os dois tipos de pedido.
- Dados faltantes e ambiguidades retornam ao solicitante pelo mecanismo nativo
  de suspensão do ADK.
- A integração operacional completa depende da composição das dependências e
  do executor durável em uma camada de aplicação posterior.
- Não há endpoint HTTP nesta etapa.
